"""从 V18 完整制作目录构建 GitHub Pages 静态站点。需要 Python 3.10+、NumPy。"""
import gzip
import hashlib
import json
import shutil
import struct
from pathlib import Path

import numpy as np

work = Path(__file__).resolve().parent
root = work.parent
out = work / "pages18"
out.mkdir(exist_ok=True)


def pack_model():
    """按字节平面重排顶点数据，对索引做差分，再逐块压缩。解码后仍是原 GLB。"""
    raw = bytearray((root / "01_模型与发布/DawuCampus.glb").read_bytes())
    digest = hashlib.sha256(raw).hexdigest()
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20+size])
    seen = set()
    for a in doc["accessors"]:
        view = a["bufferView"]
        assert view not in seen
        seen.add(view)
        b = doc["bufferViews"][view]
        pos = 28 + size + b["byteOffset"]
        n = a["count"]
        width = {5121: 1, 5125: 4, 5126: 4}[a["componentType"]]
        stride = width * {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        assert b["byteLength"] == n * stride and not a.get("byteOffset")
        if a["componentType"] == 5125:
            assert stride == 4
            indices = np.frombuffer(raw, "<u4", n, pos)
            indices[1:] = indices[1:] - indices[:-1]
        plane = np.frombuffer(raw, np.uint8, n*stride, pos)
        plane[:] = plane.reshape(n, stride).T.copy().ravel()
    step = 16 * 1024 * 1024
    parts = []
    for i in range(0, len(raw), step):
        data = gzip.compress(raw[i:i+step], compresslevel=5, mtime=0)
        name = "campus-" + hashlib.sha256(data).hexdigest()[:14] + ".bin"
        (out / name).write_bytes(data)
        parts.append([name, len(data), i])
    print("Model bytes:", sum(p[1] for p in parts), digest)
    return {"size": len(raw), "parts": parts, "step": step, "sha256": digest}


def build():
    page = (work / "page18walk.html").read_text("utf-8-sig")

    def replace(old, new):
        nonlocal page
        if page.count(old) != 1:
            raise ValueError("检查网页模板 " + old[:50])
        page = page.replace(old, new)

    def until(start, end, new):
        i = page.index(start)
        replace(page[i:page.index(end, i)], new)

    # 实景照片和对照 UI 只在离线版中使用。
    until('const refs=', 'let state,anim', '')
    until('<section id="comparison"', '<dialog>', '')
    replace('slide=0;syncPhoto();', '')
    replace('&&(!refOn||u<innerWidth*.68)', '')
    replace('点击“实景对照”可切换当前区域的参考照片，点击照片可放大。', '')
    replace('<button id="compare">实景对照</button>',
            '<button onclick="location.href=\'video.html\'">看视频</button>')
    replace('ATLAS_DATA', 'reflections.webp')
    replace('WEATHER_DATA', 'sky.png')
    replace('<script>/*THREE*/</script>', '<script src="three.js"></script><script src="loader.js"></script>')
    replace("const data='DATAHERE';", '')
    until('const bytes=Uint8Array.from(atob(data)', "$('#download').onclick",
          "const buf=await loadCampus(MODEL_INFO);\n")
    until("init().catch(", "</script></body>", "init().catch(campusError);\n")
    replace('</style>', '</style><link rel="stylesheet" href="site.css"><link rel="icon" href="data:,">')
    replace('<div id="loading">正在载入三维校园…</div>', '''
<div id="loading">
 <div class="intro">
  <small>DAWU NO. 1 HIGH SCHOOL</small>
  <h2>大悟县第一中学</h2>
  <p>从校门出发，沿林荫道漫游校园</p>
  <progress aria-label="校园加载进度" max="100" value="0"></progress>
  <div id="phase" role="status">正在准备三维校园…</div>
  <a href="video.html">▶　观看漫游影片　1:58</a>
  <button id="retry" hidden onclick="location.reload()">重新加载</button>
 </div>
</div>''')
    assert 'PHOTO_ARRAY' not in page and 'data:image/jpeg' not in page
    assert 'syncPhoto(' not in page and 'refOn' not in page
    replace("MODEL_INFO", json.dumps(pack_model(), separators=(',', ':')))
    (out / "index.html").write_text(page, encoding="utf8")
    (out / ".nojekyll").touch()
    for src, target in [('three.min.js', 'three.js'), ('license.txt', 'license.txt'),
                        ('reflections18.webp', 'reflections.webp'), ('weather11.png', 'sky.png'),
                        ('pages18.js', 'loader.js'), ('pages18.css', 'site.css'), ('video18.html', 'video.html')]:
        shutil.copyfile(work / src, out / target)
    shutil.copyfile(next((root / "02_其他成片").glob("*V18横屏封面.jpg")), out / "gate.jpg")


if __name__ == "__main__":
    build()

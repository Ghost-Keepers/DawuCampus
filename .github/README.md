<div align="center">

# 大悟一中 · 三维校园

**[进入三维校园](https://ghost-keepers.github.io/DawuCampus/)**　·　**[观看漫游影片（1 分 58 秒）](https://ghost-keepers.github.io/DawuCampus/video.html)**　·　**[下载 Blender 工程](../01_模型与发布/公开版/大悟一中-V18.blend)**

V18　·　Blender 5.3.1　·　Three.js　·　Python

</div>

[![点击校门，进入大悟县第一中学三维校园](../02_其他成片/大悟一中·一镜漫游校园-V18横屏封面.jpg)](https://ghost-keepers.github.io/DawuCampus/)

从校门穿过雕塑广场，沿林荫道走到教学楼，再到田径场看台上看夕阳。这个模型依据卫星图、航拍和校园实景照片还原了湖北省大悟县第一中学的室外空间。你可以在 **83 个视角**间切换，也可以点「漫游」，自己选一条路走走。

## 如何漫游

| 设备 | 行走与环顾 | 切换地点 |
| --- | --- | --- |
| 电脑 | 按 WASD 行走，按住 Shift 加速，拖动鼠标环顾 | 按 M 打开地图，按 Esc 退出漫游 |
| 手机 | 用左下角摇杆行走，滑动画面环顾 | 点小地图选择目的地 |

首次加载约 76 MB，建议使用 Wi-Fi 和支持 WebGL 2 的新版浏览器。也可以直接[播放或下载晴日字幕版](https://ghost-keepers.github.io/DawuCampus/video.html)（1080p、60 帧/秒、约 93.6 MB）。

## 校园掠影

| 教学楼间的林荫道 | 篮球场与田径场 |
| :---: | :---: |
| ![教学楼外廊旁的成排行道树](../01_模型与发布/V18预览/Class.jpg) | ![篮球场和田径场旁的林带](../01_模型与发布/V18预览/Field.jpg) |

在同一机位切换右上角的日照菜单，可以观察晨光、晴日和夕照下树影与楼体颜色的变化。

| 晴日 | 夕照 |
| :---: | :---: |
| ![晴日的校门与广场](../02_其他成片/大悟一中·一镜漫游校园-V18横屏字幕版封面.jpg) | ![夕照下的校门与广场](../02_其他成片/大悟一中·一镜漫游校园-V18横屏字幕版（夕照）封面.jpg) |

[查看完整校园图集](../01_模型与发布/V18预览/)

## 模型与源码

- **编辑模型**　用 Blender 打开 [V18 工程](../01_模型与发布/公开版/大悟一中-V18.blend)（约 73 MiB），按 `Z` 选择「材质预览」。在线漫游的「模型说明」中也可下载 GLB。
- **查看源码**　[场景建模](../work/model18.py) · [第一人称漫游](../work/walk.js) · [网页构建](../work/pages18.py) · [模型加载](../work/pages18.js) · [影片路线](../work/short18/route.py)

<details>
<summary>在本机运行已发布的网页</summary>

安装 Python 3 后，运行以下命令，再打开 [本地预览](http://127.0.0.1:8000/)。

```bash
git clone --depth 1 --branch gh-pages https://github.com/Ghost-Keepers/DawuCampus.git DawuCampus-site
cd DawuCampus-site
python -m http.server 8000 --bind 127.0.0.1
```

静态站点、分块模型和影片位于 [gh-pages 分支](https://github.com/Ghost-Keepers/DawuCampus/tree/gh-pages)。主分支提供 Blender 工程和制作代码，重新构建需要额外的模型及贴图素材。

</details>

校园建筑、树位与局部尺寸依据不同时期的影像估算，仅供外景展示。第三方库许可见 [Three.js MIT License](../work/license.txt)。

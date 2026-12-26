# 行道树更新

GitHub 的 [V18 公开工程](../01_模型与发布/公开版/大悟一中-V18.blend) 已内嵌贴图，可直接打开。下述制作步骤使用本地完整素材目录。部分脚本沿用早期编号，V18 仍会调用，例如 `network9.py` 负责道路坐标，`page17.html` 提供网页基础模板，`sites15.py` 至 `sites17.py` 提供影片机位。

在 DawuCampus/work 中先运行 `python -X utf8 restore_inputs.py` 准备工作副本，已有文件不会被覆盖。V18 以原 V17 Blender 文件、v17/DawuCampus.glb、v17 快照、page17.html 和已有几何遮罩为输入。离线网页在上级目录，其余模型和发布文件在上级目录的 01_模型与发布 中。V17 输入位于工作副本 v17 内。

1. bounds18.py 从 V17 几何提取草地，扣除建筑、道路、运动场与水池，并对边界留出余量。groves18.py 沿校门内侧和绿地排布树列。坐标按原校园地面计算，plan18.png 的蓝色为整理后的树列。
2. trees18.py 按原始批次分离树干、树冠与 V17 根系、叶簇细节，生成 templates18.npz、plants18.json、layout18.json 与 campus18.glb。仅替换第 15 组。
3. audit18.py 用 Blender 读取 V17 生成原始对象校验值。再用 Blender 后台运行 model18.py 和 audit18.py，第二次传入 -- --check --proof。工程使用共享树形、单独对象，网页为提高帧率按材质合批。
4. 用 Python 运行 bake18.py、walkgrid18.py、compose18.py、verify18.py。sites18.py 为相机。walk18.py 嵌入新版贴图、漫游网格、小地图和 GLB。用 trial18.py 75 76 77 78 查看校门，用 checkwalk18.py 测试漫游。
5. views18.py 输出对比图，release18.py 更新根目录交付文件，delivery18.py 和 finaltest18.py 校验。手动在 Blender 中修改的内容不会自动反映到网页。重新生成前备份手动改动。一次性生成脚本已归入历史脚本压缩包。

## 宣传片制作

在本目录运行 `python -X utf8 restore_inputs.py --video`。脚本读取上级目录的离线网页并生成三个相机页面，保留已有的校园工作副本。视频制作需要本机 Python、Edge 和显卡支持。常用工具依赖放在 `deps` 内。

| 目录 | 内容 |
| --- | --- |
| `reel18` | 竖屏分镜、字幕合成、配乐和环境音。该版相机模板也供横屏版使用。 |
| `wide18` | 三分钟横屏版的连续相机轨迹、渲染、配乐和导出脚本。 |
| `short18` | 118 秒横屏版的等速轨迹、字幕、音乐混音和导出脚本。`titles.py` 是字幕来源，生成 `captions.srt` 和 `layers.json`。 |

重做横屏字幕时先运行 `python -X utf8 short18/titles.py`，再恢复相机页面。使用 `python -X utf8 short18/render.py render` 生成视频分段，`python -X utf8 short18/export.py mux thumb` 在工作目录内生成成片和封面。渲染程序会跳过已有分段，改动路线或字幕后应先另存旧分段。

## 归档

- `历史脚本与原版说明.zip` 保留整理前的建模源码、模板、版本说明和早期制作资料，历史相对路径按原目录保存。旧版全部中间输出已精简，旧脚本仅供查阅。
- `补充参考素材.zip` 保留工作阶段的参考图片。用户提供的原始图片与图集仍在上一级「校园实景图片」目录，`原图校验.json` 记录其 SHA-256 校验值。
- 下载或分发成品只需使用上级目录中列出的发布文件，无需附带工作目录。

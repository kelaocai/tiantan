# Gujian 古建工具包

[English](TOOLKIT.en.md) · [中文首页](../README.md) · [打开三维装配台](https://kelaocai.github.io/tiantan/explore/?lang=zh) · [纪录片工作台](../README.md#film)

Gujian 用米制参数搭建木构。可以从原片特写里的七件斗栱、两柱一梁的开间或多边形亭子开始。每个新工程都有自己的参数、模型、装配清单和浏览页。天坛原片继续用 `tt.py`。

[![祈年殿三重檐在装配台中逐层拆开](images/studio-zh.jpg)](https://kelaocai.github.io/tiantan/explore/?lang=zh&model=hall&open=100)

## 建立第一个工程

使用 Python 3.10 或更高版本。在仓库根目录可以直接运行 `python3 -m gujian`。要在任意目录使用 `gujian` 命令，可以安装到虚拟环境里。Windows 上把 `python3` 换成 `py`，用 `.venv\Scripts\activate` 激活环境。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install .
gujian init garden
gujian check garden
gujian build garden --animate
```

安装包自带七件斗栱的网格和 Three.js 查看器。源码安装时可能需要联网获取打包工具。建模命令只用 Python 标准库，建模、检查和看模型都能离线完成。[渲染与逐帧验收](RENDERING.md)另需可选的媒体工具。

用支持 WebGL 2 和 gzip 解压的较新浏览器打开 `garden/out/index.html`。单独发送这一个 HTML 文件，对方就能离线拆装。修改 `garden/building.json`、重新构建并刷新页面，就能看到变化。

| 命令 | 结果 |
|---|---|
| `gujian init study --template bracket` | 用原片斗栱特写建一个新工程。另有开间 `bay` 和默认的亭子 `pavilion`。 |
| `gujian schema` | 打印 JSON Schema。新工程也自带供编辑器使用的 `building.schema.json`。 |
| `gujian check garden` | 校验字段、解算支承位置，并在内存中生成几何。 |
| `gujian build garden -o output/garden` | 输出 `assembly.json`、`assembly.glb` 和 `index.html`。默认输出到 `garden/out/`。 |
| `gujian preview garden` | 构建并尝试唤起默认浏览器。也可以打开命令行打印的本地文件地址。 |
| `gujian export garden --animate -o garden.glb` | 新建二进制 glTF 2.0 文件，附带 5 秒拆开、停留、合拢的循环动画。 |
| `gujian export garden --animate -o garden.blend` | 启动空白的 Blender 后台进程，导入并另存可编辑工程。已在 Blender 5.3 实测。必要时用 `BLENDER` 指定可执行文件。 |

除 `init` 和 `schema` 外，命令都接受工程目录或 JSON 文件，默认使用当前目录。网页始终带拆解滑杆。`--animate` 给外部播放器增加动画轨道。导出的 Blender 工程包含装配后的模型、材质和可选的关键帧，拍摄时可以自行布光和加相机。

**自己的文件请放在输出目录之外。** 初始化只接受新目录或空目录。构建只在空目录或含 `.gujian` 标记的受管目录中替换固定名称的输出。单文件导出遇到同名模型会停止。

## 三种模板

| 字段 | 含义与取值 | 默认值 |
|---|---|---|
| `sides` | 亭子边数，4、6 或 8 | 6 |
| `radius` | 亭心至柱心的半径，1.8–8 米 | 2.65 |
| `column_height` | 柱础顶面以上的柱高，1.8–10 米 | 3.15 |
| `column_radius` | 柱半径，0.09–0.36 米 | 0.16 |
| `column_finish` | 柱面，朱漆 `vermilion`、木色 `timber` 或深红 `oxblood` | `vermilion` |
| `doukou` | 简化斗栱的尺寸单位，0.04–0.12 米 | 0.066 |
| `steps` | 简化斗栱的出挑层数，1–4 | 3 |
| `overhang` | 从柱心向外增加的出檐半径，0.6–2.4 米 | 1.05 |
| `rise` | 顺单坡中线从檐口到顶的高差，0.8–13.6 米 | 2.42 |
| `upturn` | 檐角起翘量，大于 0、最多 2.04 米 | 0.43 |
| `tiles` | 绿 `green`、蓝 `blue`、赭黄 `ochre` 或灰 `charcoal` | `green` |
| `railings` | 是否安装栏杆，南面留入口 | `true` |
| `span` | 仅开间使用的柱心距，1.6–8 米 | 3.2 |
| `scale` | 仅原片斗栱使用的等比缩放倍数，0.05–10 | 1 |

[亭子](../examples/pavilion/building.json)使用前十二项。[开间](../examples/bay/building.json)使用 `span`、`column_height` 和 `doukou`。[原片斗栱](../examples/bracket/building.json)只接受 `scale`。省略的参数采用默认值。未知字段、重复 JSON 键和非有限数会报错。边数和层数用整数。

亭子每一跨的柱心距为 `2 × radius × sin(π / sides)`。相邻柱础相碰或斗栱宽度超出跨度时会停止装配。出檐半径增量必须小于柱心半径。屋面高差必须大于起翘量的 1.6 倍，且不超过柱心半径的 1.7 倍。起翘量最多为出檐增量的 85%。修改后执行 `check` 校验这些组合关系。

## 安装点与坐标

`Pose(x, y, z, yaw)` 采用右手坐标系，Z 轴向上，绕 Z 轴逆时针旋转为正，角度单位为弧度。每个构件在自己的局部坐标系里给安装点命名。先放好提供支承的父件。

```python
from gujian import Assembly, Beam, Column, Joint, Pose, save

bay = Assembly("跨度试验")
bay.add("left", Column(), Pose(x=-1.8))
bay.add("right", Column(), Pose(x=1.8))
bay.add("beam", Beam(3.6), joints=(
    Joint("left", "top", "start"),
    Joint("right", "top", "end"),
))
save(bay, "span-study", animate=True)
```

把梁改成 `Beam(3.61)`，第二个安装点就会报错。第一处连接将子件的 `plug` 对到父件的 `socket`，解出位姿。后续每处连接都要核对，位置和转角的容差分别是 0.000001 米和 0.000001 弧度。`attach` 默认把子件的 `base` 接到父件的 `top`。

| 构件 | 安装点 |
|---|---|
| `Platform` 台基 | `base`、`top`、`post-1` 至 `post-N` |
| `Footing` 柱础、`Boards` 望板、`Roof` 瓦面、`Finial` 宝顶、`BracketPiece` 斗栱分件 | `base`、`top` |
| `Column` 柱 | `base`、`top`、挂落用的 `head` 和栏杆用的 `rail` |
| `Dougong` 简化斗栱 | `base`、`top`、`course-1` 至 `course-N` |
| `Beam` 梁 | `start`、`end`、`base`、`top` |
| `Railing` 栏杆、`Frieze` 挂落 | `start`、`end` |
| `Rafters` 椽架 | `tie-1` 至 `tie-N`、`top` |

默认六角亭有 40 个逻辑构件、61 处连接。这里整片瓦面计一件。换成 `Pavilion(sides=8).build()`，会得到 52 件、81 处连接。装配表记录设计上的连接和顺序。实际接触、强度、稳定性和历史尺寸仍需独立复核。

自定义构件按 [`Component` 接口](../gujian/assembly.py)写成冻结、可哈希的 dataclass，提供 `layer` 字符串、返回局部安装点的 `anchors()` 和返回 [`Mesh`](../gujian/mesh.py) 的 `mesh()`。参数要能写入 JSON。同种同参的构件在 GLB 中共用网格，实例各有节点、编号、变换和连接信息。`assembly.json` 保持 Z 轴向上。GLB 采用 Y 轴向上，把 `(x, y, z)` 转成 `(x, z, -y)`。

## 把祈年殿斗栱装到新建筑

安装后运行[这个 19 件的例子](../examples/reuse.py)。

```sh
python3 examples/reuse.py new-bay
```

`HallBracket(scale=0.48).install(frame, parent="left-post", prefix="left-")` 把七件斗栱接在左柱上。最上层承托点向柱外挑出。让一根梁跨接两攒斗栱时，梁会随承托点向外移动。每攒设置不同前缀，实例编号各自独立，`source` 仍可追到原片构件。

原片的七块网格合计 10,420 个三角面。[打包脚本](../tools/showcase/pack_bracket.py)读取原片安装比例、构件编号和材质槽，把网格转换到各自的局部安装坐标，附带缩小的彩绘贴图。独立斗栱保留原形与次序，着色做了简化。亭子里的 `Dougong` 可以改变出挑层数，单独按参数生成。

## 在线拆解与追溯

- 在祈年殿视图点「看 15 秒短片」，暂停后点「从这一帧进入三维」。[第 105 帧](https://kelaocai.github.io/tiantan/explore/?lang=zh&frame=105)在檐下，[第 190 帧](https://kelaocai.github.io/tiantan/explore/?lang=zh&frame=190)可见三重檐完全拆开。网页沿用影片的机位、焦距和每层屋面 48 个分区的位移。材质、外围坛台和窄屏取景与成片略有差异。拖动滑杆回到自由拆装。
- [钻到檐下](https://kelaocai.github.io/tiantan/explore/?lang=zh&view=joint)、[进殿仰看](https://kelaocai.github.io/tiantan/explore/?lang=zh&view=inside)，或[直接选中一件翘昂](https://kelaocai.github.io/tiantan/explore/?lang=zh&model=bracket&part=arm-2&open=80)。拖动旋转，滚轮或双指缩放。
- 在七件斗栱中任选一件，点「在祈年殿中定位」，再点「拆开一攒斗栱」就能往返对照，原片编号相同。若从殿上其他位置的斗栱进入，会打开同一攒示例，保留未选中状态。
- 拖动下方滑杆，看各层离开原位。点层名可单独看一层，点眼睛切换显隐。手机上先点「构件分层」。选中构件后，点连接名称可追到相应父件。复制网页地址，可分享模型、预设视角、拆解进度和所选构件。
- [下载源码](https://github.com/kelaocai/tiantan)后在本地打开 [`explore/index.html`](explore/index.html)，三个模型都能离线浏览。祈年殿的编号与原片一致，运行 `python3 tt.py world` 后可用 `python3 tt.py parts p-6606f5230016cd-01` 查找。
- 网页祈年殿用 320 份网格原型显示 39,294 个实例，包括 32,256 件板瓦和筒瓦、144 件瓦垄底板。曲线细分和彩绘为网页做了简化。祈年殿 GLB 需要支持 `EXT_mesh_gpu_instancing` 和 `KHR_mesh_quantization`。三色瓦只在同一模型上试配色，早期建筑的形制另有差异。

## 重建展示镜头与网页模型

想先看镜头运动，可以[从关键帧和 3 fps 预览开始](RENDERING.md)。下方保留了直接渲染整段的流程。

只有重新生成原片衍生资源时才需要这一步。使用 Python 3.10–3.12、[原片依赖](../requirements.txt)、Blender 5.3、带 libx264 的 FFmpeg 和 ffprobe。从仓库根目录开始，为 Blender 工程选择一个新文件名。

```sh
python3 -m pip install -r requirements.txt
python3 tt.py world
python3 tools/showcase/pack_bracket.py
python3 tools/showcase/web_model.py --glb work/models
mkdir -p work/frames
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P tools/showcase/build.py -- "$PWD/work/assembly.blend"
blender -b work/assembly.blend -o "//frames/####" -a
python3 tools/showcase/encode.py work/frames --movie work/assembly.mp4 --preview work/assembly.webp
```

[镜头表](../tools/showcase/shot.json)记录摄影机、焦距、取景和采样数。每秒 24 帧，第 1 帧对应零秒，第 361 帧是下一轮的首帧。输出第 1–360 帧。影片包含三层坛台，共 40,261 个对象。15 秒影片与 GLB 中的 5 秒动画独立。`encode.py` 逐张检查 PNG，并校验两种输出。默认输出位置是仓库的两份预览，替换已有预览须加 `--replace`。

需要重建锁定版本的 Three.js 脚本或校验 GLB 时，安装 Node.js 和 npm，按需运行下面的命令。

```sh
npm ci --prefix tools/viewer
npm run build --prefix tools/viewer
node tools/viewer/validate.mjs work/models/*.glb
```

发布静态站点前，可在已提交的源码目录执行 `python3 tools/showcase/stage_site.py work/site --revision "$(git rev-parse HEAD)"`。它会新建一个独立目录，包含 MP4 和指向该次提交的手册链接，不会主动发布。

[验证方法](TESTS.md) · [原片场景手册](SCENE.md) · [考据](EVIDENCE.md) · [许可与致谢](../NOTICE.md)

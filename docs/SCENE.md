# 搭建三维场景与重拍

**简体中文** · [English](SCENE.en.md)

[首页](../README.md) / [剪辑手册](EDITING.md) / [证据与尺度](EVIDENCE.md)

## 安装边界

离线分镜台、分镜校验、SRT 和剪辑表处理仅用 Python 标准库。媒体操作使用 FFmpeg 与 ffprobe，需提供 libx264、libx264rgb、AAC、lut3d 和 setts。测试版本见[验证记录](TESTS.md)。

创建隔离环境后再构建模型和图文。以下示例在工程根目录执行。

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 tt.py check
python3 tt.py world
```

Windows 可直接运行 `.venv\Scripts\python.exe` 代替激活后的 `python3`。可编辑三维场景与剪辑工程使用 Blender 5.3。程序先查找 `BLENDER` 指向的可执行文件，再查找 PATH 与常规 macOS 安装目录。原生三维摄影使用 Metal 3.1，需要 macOS、兼容 GPU、Xcode Command Line Tools 与 `xcrun`。其他平台可生成 Blender 工程、使用镜头缓存、接入外部底片。

需要排印字幕时，从[小米 MiSans](https://hyperos.mi.com/font/zh/)取得原版字体并遵守许可。请将 `MISANS_DIR` 设为含 `MiSans-Regular.ttf`、`MiSans-Normal.ttf`、`MiSans-Medium.ttf` 和 `MiSans-Demibold.ttf` 的目录。macOS 默认尝试当前用户的字体目录。`--bare` 可不安装字体。网页优先从系统读取 MiSans，未安装时由浏览器选择后备字体。

## 从模型到单镜

```sh
python3 tt.py parts 明镜
python3 tt.py parts --group 藻井 --clock 99.88
python3 tt.py blender --verify -o renders/tiantan.blend
```

以米为单位。祈年殿平面中心为原点，X 向东，Y 向北，Z 向上。`build/scene.json` 描述构件、所属组、原型索引、装配变换、显隐区间及关键点。`build/scene.bin` 是几何数据。三维导出会从磁盘重新打开文件，核对 91 个标记、构件变换、显隐、机位、灯光和内嵌纹理，并在 `qa/blender_validation.json` 留下记录。

三维场景保留 91 个原始镜位。Blender 第 1 帧对应片中第 0 帧，镜头的「首帧」「末帧」都包括在预览范围内。第 64 镜从 9817 至 9984 帧。`edits/` 里重排、复用和裁短后的版本由剪辑工程承接。三维场景和剪辑台的职责各自独立。Cycles 的光照、雾、材质与原生摄影程序会有差异，档案画面、声音、字幕和图解在后期制作。

在 macOS 上可用下面的命令先拍一帧，确认后再算一镜。

```sh
python3 tt.py world --metal
python3 tt.py proof 56 -f 74 --bare --fresh -w 1920 -o renders/frame.png
python3 tt.py render 56 --bare -w 960
```

`proof` 默认先找本镜可用的底片，再查公开样例，最后才会启用三维摄影。`--fresh` 从几何单独拍一帧，结果不写入完整镜头的缓存。`-w` 支持 320、640、960、1280、1920、3840。4K 逐帧采样开销大，建议先在低分辨率打样。

## 光绪复建固定机位延时短片

这是以现有光绪复建时序制作的约 24 秒**程序化施工演绎**，不是逐步施工影像或实测级 1:1 记录。前段从旧址清理、立柱起步，后段依次呈现脚手架、大木、斗栱、椽望、琉璃瓦和落成态。整段只用一个固定外景机位（取原第 89 镜落成时的视角），不改变原有 91 镜，也不覆盖可编辑场景。源场景的台基与前段残迹属于既有时间轴；若要展示真正未建台基的现场，须另建考据场景。

```sh
python3 tt.py world
python3 tt.py blender -o renders/tiantan.blend
blender -b renders/tiantan.blend -t 2 --python-exit-code 1 --python tools/render_construction_timelapse.py
python3 tools/construction_ambience.py
python3 tools/encode_construction_timelapse.py --sound renders/timelapse_sound.wav
```

连续施工的 53 个关键状态输出在 `renders/祈年殿_营造延时帧/`，完成后才生成时间映射 `timing.json`；中断后再次执行渲染脚本会跳过已完成图片。短片为 960×540、24 帧/秒；每个施工状态按延时摄影节奏保持约 0.4 秒，末帧延长。声音由项目代码合成，不引用现场录音。图片和视频属于本地生成物，不纳入 Git。这个短片不展示所有隐蔽榫卯的真实安装动作或施工人员的逐步操作。

强机可另外制作不覆盖预览帧的高清版本。默认 1920×1080、48 次 Cycles 采样、209 个施工状态和 24 秒成片；`--profile high` 要求 Cycles 支持的 GPU，否则会明确报错并可显式加 `--device cpu`。显存不足时先用 `--width 1280 --samples 24`，再视实际速度提高；`--width 3840 --samples 64` 是更昂贵的 4K 可选档，不代表更准确的建筑测绘。

```sh
blender -b renders/tiantan.blend -t 0 --python-exit-code 1 --python tools/render_construction_timelapse.py -- --profile high
python3 tools/encode_construction_timelapse.py --frames renders/祈年殿_营造高清帧 --output renders/祈年殿_营造高清.mp4 --sound renders/timelapse_sound.wav
```

脚本自动探测 OptiX、CUDA、HIP、Metal 与 oneAPI；真实可用的后端、显存占用和耗时取决于机器。可使用 `--output` 指定独立帧目录，同样适用于多台机器分别渲染不同版本；不能将不同来源的 PNG 混合编码。高清版增加的是像素、采样和施工时间采样密度，不能代替对隐藏结构的实测。

## 演练一次局部改机位

```sh
python3 tt.py demo
python3 tt.py new dragon dragon-lens
python3 tt.py adjust dragon-lens 50 68 --lens 0.9
python3 tt.py adjust dragon-lens 50 68 --lens 0.9 --apply
python3 tt.py plan dragon-lens --bare --json
python3 tt.py render dragon-lens --bare
python3 tt.py cut dragon-lens --bare -o renders/detail.mp4
```

第 50 至 67 帧增加 0.9 毫米焦距，两端默认各做 4 帧缓变。命中的第 2 个秒段是帧区间 `[48,72)`，从零开始编号。补片会读取原镜旧底片并写入新镜目录，保留其余 144 帧的视频包。最后两条命令中的重新摄影须使用支持 Metal 的电脑。`--offset X Y Z` 平移机位与瞄点，`--stops` 按档改变曝光，`--ramp 0` 关掉缓变。每次 `--apply` 都在当前值上累加，旧设置保存在 `local/history/<镜头代号>/`。

手编 `scene.json` 时，`camera` 数组按镜内帧递增。每个通道独立线性插值，首尾之外保持端值。只填一个焦距点会让这一镜始终用该焦距。局部修改优先用 `adjust`，它会保留区间外的原值。

## 替换某一镜的彩画

画师可以从 `build/textures/` 取一张底样，另存到本机目录。第 18 镜的檐下能看到双龙蓝枋。下面给这张彩样建立一个单独的试拍版本。

```sh
python3 tt.py world
python3 tt.py new change change-blue
mkdir -p local/paint/change-blue
cp build/textures/hxdragon.png local/paint/change-blue/hxdragon.png
```

修改复制出来的 `hxdragon.png`，导出为 1024 × 1024 的 RGB 静态 PNG，合并底色。保持原名和构图方向。执行下面的命令检查它会影响哪些镜头，拍一帧看颜色与光照。

```sh
python3 tt.py plan change,change-blue --bare
python3 tt.py proof change-blue -f 72 --bare --fresh
```

| 目录 | 作用范围 |
|---|---|
| `local/paint/change-blue/` | 只用于这个版本。移走文件即可恢复继承 |
| `local/paint/change/` | 原镜和没有另选同名彩样的衍生镜 |
| `local/paint/_all/` | 共享材质，供所有镜头、浮雕生成器和 Blender 母场景使用 |

材质名见 `build/tex.json` 和 [颜色表](../src/palette.py)。单镜彩样只在摄影时替换对应的材质页，不修改共享文件，也不改变立体轮廓或 Blender 母场景。`dragonpost.png` 还用于生成西番莲的沥粉起伏，若浮雕也需更新，使用共享目录。共享变化会使所有使用原生场景的镜头重新评估。

工作稿留在 `local/`，这个目录不纳入版本管理。希望贡献新纹样时，先说明部位、画法、出处和许可。后续可将原创路径或绘制程序合入共享场景，避免带入他人照片。

## 构件修订

```json
{
  "grade": "inside",
  "parts": [
    {"id": "p-4e5303581a47c3-01", "offset": [0.006, 0, 0]}
  ],
  "camera": []
}
```

这个示例使龙凤明镜沿 X 移动 6 毫米，用于测试边界。`hide: true` 可隐藏本镜的指定构件，`delay` 以工序时钟的刻度推迟构件动作。此时钟将漫长的工序压缩到若干段落，一刻度不一定对应一秒。可据 `camera.csv` 中的 `clock` 选择取样点。

ID 来自组名、部件名、初始安装变换和同一位置的序号。改组名、基准位置或同名同位构件的插入顺序后请用 `parts` 重新定位。直接改共享原型会影响它的全部实例。只要局部变更，就把指令写到该镜目录里。构件移位与隐藏会改变遮挡和投影，需重算本镜。

## 在 Blender 中调整机位

1. 在「脚本」工作区打开 [tools/blender_shot.py](../tools/blender_shot.py)，阅读后运行。脚本只为当前会话添加「营造」侧栏，无需安装插件或打开自动执行。
2. 选中摄影机，或将时间线移到目标镜。按 N 打开侧栏，点「仅预览此镜」。选中构件可以查看构件 ID。
3. 编辑相机关键帧或约束，使用 36 毫米横向透视、零移轴、数值对焦。导出本镜机位到 `renders/dragon.json`。
4. 在命令行先检查受影响的秒段，再按需要加 `--apply` 进行导入。

```sh
python3 tt.py import-camera dragon-lens renders/dragon.json
python3 tt.py import-camera dragon-lens renders/dragon.json --apply
```

也可从已保存的三维场景导出。

```sh
blender -b renders/tiantan.blend --python-exit-code 1 -P tools/blender_shot.py -- dragon renders/dragon.json
```

相机交换传回位置、朝向、焦距和对焦距离。灯光、工序、构件改动、光圈与图解继续使用本镜设置。应用时以原镜或衍生镜的当前状态为准，请用与之匹配的场景导出。Blender 对网格的直接编辑可保存到个人副本或独立渲染后用 `import-plate` 接入。

## 模块导航

| 工作 | 入口 |
|---|---|
| 尺度、坛墙与空间 | [measures.py](../src/measures.py)、[siteplan.py](../src/siteplan.py)、[stone.py](../src/stone.py) |
| 柱网、梁架与屋面 | [tiantan.py](../src/tiantan.py)、[dome.py](../src/dome.py)、[joinery.py](../src/joinery.py) |
| 工地与绳索 | [works.py](../src/works.py)、[rigging.py](../src/rigging.py) |
| 龙凤雕稿、浮雕、柱身沥粉 | [longfeng.py](../src/longfeng.py)、[carvingmesh.py](../src/carvingmesh.py)、[raised_line.py](../src/raised_line.py) |
| 天空、材质、摄影 | [sky.py](../src/sky.py)、[textures.py](../src/textures.py)、[frame.mm](../src/frame.mm)、[temple.metal](../src/temple.metal) |
| 摄影参数来源 | [cameras.py](../src/cameras.py) 保留原始轨迹算法。实际生产读取各镜 `camera.csv` 和覆盖项 |
| 后期与声音 | [captions.py](../src/captions.py)、[tracing.py](../src/tracing.py)、[media.py](../workshop/media.py) |
| 版本、缓存与互换 | [project.py](../workshop/project.py)、[cache.py](../workshop/cache.py)、[interchange.py](../workshop/interchange.py) |

可在 `local/skies/` 放置自有的 2∶1 等距柱状 HDR 全景，文件名为 `morning.hdr`、`clear.hdr`、`dusk.hdr`、`noon.hdr`。缺省时使用程序绘制的天空。匾额、档案照片及权利边界参见 [NOTICE](../NOTICE.md)。

## 按类查看殿内构件

在生成 `build/scene.json` 并导出 `renders/tiantan.blend` 后，可在 Blender 5.3 中拍摄光绪落成态殿内构件的每类代表原型：

```sh
blender -b renders/tiantan.blend -t 2 --python-exit-code 1 --python tools/render_components.py
python3 tools/package_components.py
```

图册输出到 `renders/祈年殿_殿内构件分类图册.html`（单文件、可检索）；`renders/祈年殿_殿内构件分类图包.zip` 含每类一张代表图、离线浏览页与清单。清单记录同类全部实例的构件 ID、原型编号与安装矩阵；名称归类不保证同类尺寸或纹饰完全一致。组合网格内的纹饰或榫卯尚不可单独拆解，缺测细节仍为推定。

需要高清检视时，按原型编号重拍少量代表性构件，例如：`blender -b renders/tiantan.blend -t 2 --python-exit-code 1 --python tools/render_components.py -- --indices 11,91,201 --resolution 1600 --samples 48 --output renders/component_catalog/高清样图`。高清重拍不会覆盖图册缩略图。

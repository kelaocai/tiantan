# 分轮渲染与逐帧验收

[English](RENDERING.en.md) · [古建首页](../README.md) · [工具包手册](TOOLKIT.md) · [天坛原工程](../README.md#film)

## 先用现成短片试一遍

第一条命令只用 Python 3.10 或更高版本。第二条需要 Pillow 10.2 以上版本，以及命令行可用的 FFmpeg、ffprobe。安装工具包时可用 `python3 -m pip install '.[media]'` 一起安装 Pillow。下文示例都在仓库根目录运行。

```sh
python3 -m gujian render showcase --progressive --plan
python3 -m gujian inspect examples/assembly.mp4 --showcase -o renders/review
```

双击 **`renders/review/index.html`** 离线审片。点「关键帧」里的第 **105** 帧，用左右方向键看哪些构件掠过镜头。点「变化峰值」找变化最大的地方。点「原版三维机位」会联网打开[祈年殿装配台](https://kelaocai.github.io/tiantan/explore/?lang=zh&frame=105)的对应机位。三维页面使用轻量模型。画面检查和播放都在本地完成。

[![祈年殿 15 秒镜头的关键帧与变化曲线](images/render-review.webp)](../examples/assembly.mp4?raw=true)

`inspect` 生成一份内嵌缩略图、可单独打开的 HTML，另存结构化的 `report.json`。分享前检查 HTML 中的画面和记录，可能包含相机名、构件编号、任务编号与图像校验值。只有 MP4 时，无法检查三维几何。

## 先看机位，再决定是否渲完 360 帧

祈年殿预设沿用[原有机位表](../tools/showcase/shot.json)。帧号从 1 开始，第 361 帧属于下一轮。每一轮都按原设定渲染 1920 × 1080、24 采样的 Cycles 静帧。前几轮只降低预览视频的尺寸。可在任何一轮结束时暂停。

| 轮次 | 新渲 PNG | 累计核验 | 预览视频 | 建议观察 |
|---|---:|---:|---|---|
| `beats` | 14 | 14 | 14 个画面按原时间保持，共 360 帧 | 第 105 帧檐下净空，第 190 帧三重檐间距 |
| `3` | 41 | 55 | 45 帧，3 fps | 运镜路径和屋面拆开的时机 |
| `6` | 45 | 100 | 90 帧，6 fps | 掠过斗栱的速度 |
| `12` | 90 | 190 | 180 帧，12 fps | 转折和短暂停顿 |
| `24` | 170 | 360 | 360 帧，24 fps | 跳变、闪烁和首尾接缝 |

3 fps 对应第 1、9、17……353 帧。第 105 帧正好落在采样点上，可以复用。第 190 帧保留在逐帧查看里。五段无声预览都是 **15 秒**。同一任务中，每张合格原帧只渲一次。全部完成仍需要渲完整段，并额外编码预览。

需要 Blender 5.3、Cycles 和带 libx264 的 FFmpeg。找不到 Blender 时，用环境变量 `BLENDER` 指向可执行文件。自动搭建祈年殿需使用源码仓库、Python 3.10–3.12 及[原片依赖](../requirements.txt)。前两条命令准备原片资产，已有最新资产时可以跳过。

```sh
python3 -m pip install -r requirements.txt
python3 tt.py world
python3 -m gujian render showcase --progressive --until 3
python3 -m gujian render showcase --progressive
python3 -m gujian inspect renders/showcase --strict -o renders/final-review
```

默认用 CPU。使用显卡时，在每条渲染命令上保持相同的 `--device METAL`、`CUDA`、`OPTIX`、`HIP` 或 `ONEAPI` 选项。指定设备不可用时任务会停止。即使只渲关键时刻，也需要 FFmpeg 编码预览。想按时间顺序一次渲完，可另选目录，去掉 `--progressive`。

Blender 启动后，打开命令行给出的 **`renders/showcase/index.html`**。渲染中每四秒读取一次同目录的 `progress.js`。页面跟随最新核验的画面，手动选帧后保持在所选位置。续跑后重新打开页面。下拉框可以切换已完成的预览。请把这个页面与 `frames/` 和 `previews/` 放在一起。最终视频为 `previews/24.mp4`。

### 暂停、续跑与复用

- 用 `--until beats`、`3`、`6`、`12` 或 `24` 指定停在哪轮。意外中断后重跑原命令。去掉限制即可补齐余下画面。指定更早的轮次不会覆盖已完成的后续报告。
- `-o` 指向空目录或同一任务的目录。场景、镜头表、Blender 构建版本、设备和采样设置要保持一致。同一时间只有一个进程可写该目录。请与原始素材、原片渲染目录和工作台输出分开保存。
- `receipts/` 中的记录包含场景和原帧的 SHA-256、构建版本、相机、设备、采样和耗时。续跑会核对原帧字节并实际解码。损坏的本地文件先备份至 `replaced/`，再换入验证合格的新文件。任务总耗时栏只统计本轮新渲染的耗时。逐帧详情显示该帧最初的渲染耗时。
- 导入其他任务时，指定**原来那份打包场景**和另一个输出目录。重新构建的文件可能有不同的校验值。`--reuse-from` 读取相匹配的 `frames/` 和 `receipts/`，也支持有 `.lan/receipts/` 记录的编号 PNG。缺帧会补渲，有图但记录无效或不匹配时会停止。来源目录只读。

```sh
python3 -m gujian render showcase --scene work/hall.blend --progressive \
  --reuse-from work/previous-job -o renders/replay
```

### 视觉验收

默认检查全部帧。验收中间轮次时明确指定进度。例如，用同一尺寸的旧版 PNG 序列作为基准，检查当前 3 fps 阶段。基准可以来自另一次渲染。

```sh
python3 -m gujian inspect renders/showcase --until 3 \
  --reference work/approved/frames --tolerance 1 -o renders/comparison
```

点「检查结果」定位标记。「放大差异」显示最大差异附近的无损局部图，点「查看基准帧」可以在同一位置切换两版画面。坐标原点是左上角（0, 0）。数值通过原分辨率 RGB 逐像素计算。报告给出 0–255 范围内的最大、平均通道绝对差，以及任一通道超出容差的像素数量。默认容差为 0。

| 信号 | 含义 |
|---|---|
| 错误 | 缺帧、多余帧、损坏、尺寸或 RGB 位深错误、记录无效、缺少基准帧、MP4 时间戳异常。普通序列从 `0001.png` 开始，需给出 `--shot` 或 `--showcase`。 |
| 画面提醒 | 接近全黑或全白、异常紫块、亮度跳变、短时闪烁、画面突变、连续相似帧、反复出现的批次色差和循环接缝。使用缩小后的图像，仅将帧号相邻的画面做时序比较。循环镜头完整后才判断接缝。 |
| 相机提醒 | Blender 渲染时，沿镜头中心投射到近裁剪距离，再沿前后两帧相机位置之间的线段检测当前姿态。命中时记录构件编号或物体名。审片时读取已记录的结果。射线可能漏掉边缘、运动物体或偏离镜头中心的遮挡。 |
| 退出码 | `0` 表示检查完成且无错误。存在错误或启用 `--strict` 后有提醒时为 `1`。输入、环境或执行失败为 `2`。渲染中按 Ctrl+C 退出为 `130`。 |

变化大可能是正常运镜。验收时结合相邻帧和三维结构判断。MP4 检查使用解码缩略图和显示时间戳，逐像素比对请使用 PNG。

## 换成自己的场景

使用可信、已打包的 Cycles `.blend`。相机固定为一台，帧号从 1 开始，每帧可独立求值。避免切换相机、外部引用、模拟、序列编辑器片段和合成器文件输出。动画、色彩管理和灯光取自场景。JSON 中给出偶数 `width`、`height`，整数 `fps`，以及 `frames`（1–9999）或以秒计的 `duration`。可选填 `title`、`samples`、递增的 `beats` 和 `loop`。渲染前会核对场景和镜头表。无法保持原时长和整数帧率的中间轮次会跳过。祈年殿三维链接仅用于祈年殿预设。

可以用[一秒测试场景](../tests/blender_progressive.py)和[镜头表](../tests/progressive-shot.json)实际试验。选择未占用的文件名。第 6 帧相机刻意靠近立方体，第 7 帧穿过表面。在检查结果中查找 `probe-01`。

```sh
mkdir -p renders
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 \
  -P tests/blender_progressive.py -- "$PWD/renders/probe.blend"
python3 -m gujian render renders/probe.blend --shot tests/progressive-shot.json \
  --progressive --until 3 -o renders/probe
python3 -m gujian render renders/probe.blend --shot tests/progressive-shot.json \
  --progressive -o renders/probe
python3 -m gujian inspect renders/probe -o renders/probe-review
```

单独安装工具包后，请明确指定场景和 JSON。自动搭建祈年殿需要仓库源码。[验证与回归测试](TESTS.md)

## 对照材质与光照

[![从白石栏杆到三重蓝瓦，祈年殿三维渲染全景。点击查看 6000 × 4000 大图。](daylight/images/marble-B.webp)](daylight/full/marble.webp?raw=true)

<a href="https://kelaocai.github.io/tiantan/daylight/?lang=zh&amp;mode=M#rafter"><img src="daylight/images/rafter-M.webp" width="52%" alt="蓝琉璃瓦、滴水与椽头，点击对照材质变化"></a>
<a href="daylight/full/angle.webp?raw=true"><img src="daylight/images/angle-B.webp" width="46.2%" alt="光照下的朱漆隔扇，点击查看 4824 × 3618 大图"></a>

[在同一机位切换光照](https://kelaocai.github.io/tiantan/daylight/?lang=zh#marble)

# 怎样验证改动

**简体中文** · [English](TESTS.en.md)

[首页](../README.md) / [剪辑手册](EDITING.md) / [贡献指南](../CONTRIBUTING.md)

以下是基准工程的复查方法与一次实测结果。验证分成时间线、媒体、几何与资料四部分。通过技术检查并不能证明复原中的历史判断正确。

## 快速复查

```sh
python3 tt.py check
python3 -m unittest discover -s tests -v
python3 tt.py demo
python3 tt.py plan edit:workbench --bare --deep
python3 tt.py desk
```

基准工程有 91 镜、20 章、14,400 帧、196 条镜内字幕，公开文献表 61 项。`demo` 的剪辑单依次取 77、96、84 帧，共 257 帧，每声道 514,000 个采样点。示例原片各有 168 帧，只有一条视频流。安装 FFmpeg 后，单元测试还会解码样例并核对完整镜头之间插入 1 帧、2 帧短段的时码。

## 独立检查工具包

```sh
python3 -m unittest discover -s tests -p 'test_gujian*.py' -v
python3 -m unittest discover -s tests -p 'test_showcase.py' -v
python3 -m unittest discover -s tests -p 'test_progressive.py' -v
python3 -m gujian check examples/pavilion
python3 -m gujian check examples/bracket
```

默认六角亭有 40 件、61 处连接。七件斗栱有六处顺序连接。对照[手册](TOOLKIT.md)检查示例，把生成的 HTML 移出仓库后断网打开，下载 GLB，与 HTML 旁的模型逐字节比对。在[装配台](explore/index.html)的整殿和分件视图中点选同一件斗栱，核对原片编号。维护源数据时，要检查七个特写编号都出现在网页的 39,294 个实例里。

可选的[浏览器检查](../tools/viewer/check-studio.js)需要 Playwright CLI 和支持 WebGL 2、H.264 的 Chrome。用[手册](TOOLKIT.md)末尾的发布命令生成 `work/site`，在一个终端运行 `python3 -m http.server 8010 --bind 127.0.0.1 --directory work/site`。在另一个终端从仓库根目录运行以下命令。检查在线版本时，把网址换成正式装配台地址。

```sh
playwright-cli -s=tiantan-check open http://127.0.0.1:8010/ --browser=chrome
playwright-cli -s=tiantan-check run-code --filename=tools/viewer/check-studio.js
playwright-cli -s=tiantan-check close
```

确认输出中有暂停帧、指定的第 105 帧、七个不重复的原片编号和 `pavilion: OK`。检查结束后在第一个终端按 Ctrl+C 停止服务。

## 检查拼装游戏和复建短片

运行 `python3 -m unittest discover -s tests -p 'test_construction.py' -v`。安装 FFmpeg 后会按两档节奏分别编码，核对全部 576 帧、工序切换次数和片尾停留时间。其他检查覆盖损坏的帧校验文件、双语名称及发布目录保护。

打开[线上游戏](https://kelaocai.github.io/tiantan/assemble/?lang=zh)，或用 HTTP 访问[本地暂存目录](SCENE.md#离线祈年殿拼装游戏)。浏览器测试使用独立上下文，装完 184 个单元，验证逆序拆回、短片跳至斗栱和手机布局。

```sh
playwright-cli -s=assembly-check open https://kelaocai.github.io/tiantan/assemble/ --browser=chrome
playwright-cli -s=assembly-check run-code --filename=tools/viewer/check-game.js
playwright-cli -s=assembly-check close
```

点 **下载离线版**，关闭网络后直接打开 HTML，复查两种语言、进度保存和许可。短片和考据链接需联网查看。

## 对照原片

工具包接入时与 `131807a` 做过一次对照。在相同缓存条件下，91 镜的重建计划一致。场景、贴图、天空数据、三镜样片和字幕逐字节一致。每镜取 `frames // 2` 的中间帧，在 960 × 540 下带字重渲，91 对 PNG 全部一致。另对第 2、54、55、57、60、89 镜的第 74 帧做了六组无字对照。以上为同一台 Mac 上的抽帧检查，其余帧及其他图形设备未纳入此次对照。

接入工具包后从干净副本运行 `tt.py blender --verify`，重新打开了 66,959 个构件、45 张内嵌贴图和 91 台相机。352 个采样时点全部通过，最大位置误差为 0.0000304 米。这里的数量对应当前源码生成的场景，与下文旧版公开模型的构件拆分方式有差异。

## 渲染和审片验收

[渲染手册](RENDERING.md)提供了一秒的 Cycles 测试场景和祈年殿 MP4 检查命令。媒体测试需要 Pillow、带 libx264 的 FFmpeg 和 ffprobe。单元测试模拟渲染器，实际执行编码、中断续跑、损坏检测和基准帧比对。另用 Blender 运行测试场景，检查第 6 帧近裁剪遮挡和第 7 帧相机穿越。

在 Playwright CLI 中打开祈年殿短片生成的 `renders/review/index.html`，执行 `playwright-cli run-code --filename=tools/viewer/check-review.js`。用[浏览器检查脚本](../tools/viewer/check-review.js)核对 360 帧、14 个关键时刻、第 105 帧中英文链接和手机布局。

## 中英文复查

修改原文或 `desk/en.json` 后运行 `python3 tools/guide.py`，检查中英文分镜与文献索引共四份文件。测试会比对生成结果、镜头编号与文献链接。

在 `renders/index.html` 分别用「龙须」和 `dragon whiskers` 找第 64 镜。入点填 12，出点填 108，加入选段并记一笔。切换语言，检查当前镜头、帧号、入出点、剪辑队列、标题和笔记是否保留。将剪辑单导出为 `edits/review.json`。备好示例缓存后，运行 `python3 tt.py cut edit:review --bare -o renders/review.mp4`，应得到 96 帧、4 秒的视频。刷新前先导出笔记。

## 逐层修改实验

冷启动验收还要确认先生成西番莲彩样，再从彩样提取贴金浮雕。

在独立副本中先做一次 `demo --text`。保存 `cache/960/`、`cache/pcm/` 各个媒体回执中的 `sha256`，每次只做一项改动。检查变更前的 `plan`、实际输出散列和完成后的 `plan --deep`。

| 实验 | 基准结果 |
|---|---|
| 改第 64 镜角注第三行 | 该镜图文画面改变 |
| 只更换该镜的录音 | 该镜混音改变 |
| 只改镜内帧 50 至 67 的焦距 | 仅重拍 48 至 71 帧，其余 144 包逐一相同。重印该镜图文 |
| 重排三镜、裁成 442 帧 | 原有镜头缓存未变 |
| 龙凤明镜沿 X 轴移 6 毫米 | 仅指定镜的底片与图文改变 |
| 单独替换第 18 镜的双龙蓝枋彩样 | 仅本镜的底片与画面改变。共享纹理库不变，移走试样后校样帧散列恢复 |
| 原样派生一镜 | 继承原镜已完成的层 |

补片会先核对 H.264 参数，再逐包核对保留区域，最后完整解码。剪辑封装另检查每帧的展示时间与解码时间。对整镜之间插入极短片段的情况，另外测试了 1 至 26 帧的连续组合。

## 三维与互换

```sh
python3 tt.py world
python3 tt.py blender --verify
blender -b renders/tiantan.blend --python-exit-code 1 -P tests/blender_preview.py
python3 tt.py timeline edit:workbench --bare
python3 tt.py vse edit:workbench --bare
```

原始公开模型用 Blender 5.3 复开。核对 31,914 个构件、45 张内嵌贴图、91 台相机和 352 个取样时刻。抽查位置的最大差异约为 0.031 毫米，这是软件间数值误差，不代表实物的测绘精度。三镜剪辑工程复开后有 6 条音画片段，片长 257 帧。分轨模式下同一剪辑单有 12 条片段。OpenTimelineIO 回读时逐段检查入点、时长和媒体引用。

Blender 侧栏另按不同顺序跳过全部 91 台相机，检查当前帧、预览起止点和活动相机。四轨剪辑还实测了 26 秒连续画面，使用 48 kHz 的 1,248,000 个有效采样点比对原混音。

分镜台在桌面浏览器中用 320 至 1440 像素的九种视口宽度检查布局。用同一时钟的 600 秒样片测试了全部 91 个跳转位置、资料对应、单帧前进、选段首尾、导入和导出。浏览器预览取决于播放器寻址，最终剪辑以帧号和封装校验为准。

## 实测条件与重拍样例

开发与复查使用 macOS、Apple M1 Max、Python 3.10 和 3.12、FFmpeg 8.1.2、Blender 5.3.0、OpenTimelineIO 0.18.1。独立 Python 3.12 环境使用 numpy 1.26.4、Pillow 12.3.0、scipy 1.15.3、opencv-python-headless 4.11.0.86 和 resvg-py 0.5.0。尚未逐项实测 Windows 或 Linux。不同 GPU、光照环境和编码器版本可能产生不同的像素或码流。

`python3 tools/refresh_examples.py` 查看重拍计划。只在没有 `local/` 的独立副本中运行 `python3 tools/refresh_examples.py --apply`。完整重拍后，以实际生成文件的回执和人工看图为准。新文献与数字仍需逐条复核，见[证据与尺度](EVIDENCE.md)。

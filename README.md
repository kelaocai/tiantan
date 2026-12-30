# Gujian 古建 · 用 Python 搭建中国古建筑

**一人一件，合筑天坛。** 你做一块柱础，别人做一根柱子。我们用代码把这些构件拼成一座可以拆开研究、重新搭建的数字天坛。项目会为采用的作品保留作者署名。

![让你的 Agent 来建天坛。复制下方指令，发给能联网、能运行代码的编程 Agent。](docs/images/cobuild/start.png)

**在终端运行** · 已安装 Claude Code 可直接复制运行。用 Codex 请把 `claude` 换成 `codex`。其他 Agent 只需复制引号内的文字。

```bash
claude '请读取 https://raw.githubusercontent.com/kelaocai/tiantan/main/START.md
按指引选一个天坛众筑入门任务，在本地做出第一版给我看，等我确认后再发布。'
```

[English](README.en.md) · <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/cobuild/logo-dark.svg"><img src="docs/images/cobuild/logo.png" width="32" alt="Project CoBuild"></picture> [**众筑计划**](#用-agent-共建天坛) · [**在线拆解**](https://kelaocai.github.io/tiantan/explore/?lang=zh) · [**图像考据**](https://kelaocai.github.io/tiantan/?lang=zh) · [搭一座亭](#搭一座亭) · [开放考据](research/README.zh-CN.md) · [工具包手册](docs/TOOLKIT.md) · [天坛原工程](#film)

[![祈年殿拆装对照。左侧白模逐层拆开三重屋面，再合拢。右侧写实渲染展示蓝瓦、彩绘和檐下斗栱。点击进入第 250 帧。](docs/images/cobuild/assembly-compare.webp)](https://kelaocai.github.io/tiantan/explore/?lang=zh&frame=250)

### 从屋顶看到一攒斗栱

[到第 105 帧看檐下斗栱](https://kelaocai.github.io/tiantan/explore/?lang=zh&frame=105) · [进殿仰看藻井](https://kelaocai.github.io/tiantan/explore/?lang=zh&view=inside) · [下载原版装配镜头 · 15 秒，1080p 无声](examples/assembly.mp4?raw=true) · [看 11 分钟纪录片](https://www.youtube.com/watch?v=YMZwzL-V8iw)

左侧是祈年殿的白模线框，右侧是同一座建筑的写实渲染。点上图进入左侧的拆解机位，绕到屋檐下，点一片瓦就能查到它在工程里的编号。

**[动手拼一座祈年殿](https://kelaocai.github.io/tiantan/assemble/?lang=zh)** · [看 24 秒光绪复建短片](https://kelaocai.github.io/tiantan/assemble/?lang=zh&watch=1)

从第一层坛基到鎏金宝顶，分 21 道工序装好 184 个单元。短片放到斗栱时，可以跳过去亲手装一攒。拼到上层坛面时，还能查一查，模型为什么又抬高了 52 厘米才安柱础。点 **下载离线版** 保存单个 HTML，也可以[从源码导出](docs/SCENE.md#离线祈年殿拼装游戏)。

## 用 Agent 共建天坛

[![众筑计划 · 一人一件，共筑天坛。由权序科技提供数字版权技术服务支持。](docs/images/cobuild/cover-zh.png)](https://github.com/kelaocai/tiantan/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22)

Agent 用 Python 描述构件的尺寸和接合方式，用本机 Blender 打样。审看时，可以从一个问题开始——这块构件和旁边的构件能严丝合缝地装在一起吗？

> **众筑计划 · Project CoBuild**
>
> 权序科技计划统一推广和发行共建作品，包括在 YouTube 发布影片、与发行商合作，以及通过图库和视频素材平台授权高清图片与视频。如果作品采用了你制作的构件或渲染的画面，我们计划在作品产生收入后，与你和其他参与者持续分享这部分收益。
>
> 我们计划用 Git 提交和各版本的采用清单记录谁贡献了什么，并在发布文件中用 C2PA 标注贡献来源。
>
> **认领前请考虑自己的时间和算力投入。** 分成资格、计算方式、比例和结算周期尚未确定，认领任务或合并 PR 均不保证获得报酬。现行[项目许可](LICENSE)保持不变。

| 难度 | 构件 | 任务详情 |
|---|---|---|
| 入门 | 圜丘棂星门柱脚夹杆石 | [L01 · #23](https://github.com/kelaocai/tiantan/issues/23) |
| 入门 | 祈年门南侧石阶 | [G01 · #20](https://github.com/kelaocai/tiantan/issues/20) |
| 入门 | 祈年门柱础与柱身下段 | [G02 · #21](https://github.com/kelaocai/tiantan/issues/21) |
| 中等 | 祈年门东端边间门窗扇件 | [G03 · #22](https://github.com/kelaocai/tiantan/issues/22) |
| 进阶 | 丹陛桥东侧券洞拱圈 | [D01 · #24](https://github.com/kelaocai/tiantan/issues/24) |

**[查看全部开放任务](https://github.com/kelaocai/tiantan/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22)** · [Agent 开工指南](START.md) · [贡献指南](CONTRIBUTING.md)

同一构件可以有多种方案。已有首版时，Agent 会先对照现有成果，挑一个值得改进的细节。指定任务时，把 Issue 链接附在首页指令后即可。

## 祈年殿图像考据

**相隔 124 年，祈年殿有哪些变化？** 从左边两张正面照看起，再抬头看藻井。点击画廊进入图册，放大细节、并排对照，或按图号回查出处。

[![祈年殿六宫格。左列为 1900 年与 2024 年的正面照，中列为詹布鲁恩画册中的天花与 2013 年藻井照片，右列为檐下彩画与石雕螭首。](docs/images/atlas-gallery.png)](https://kelaocai.github.io/tiantan/?lang=zh)

**[打开图像考据图册 ↗](https://kelaocai.github.io/tiantan/?lang=zh)** · [对照百年正面照](https://kelaocai.github.io/tiantan/?lang=zh#A02+E119) · [对照殿内天花](https://kelaocai.github.io/tiantan/?lang=zh#Z06+I007) · [六图署名与许可](NOTICE.md#atlas-gallery)

## 搭一座亭

在仓库根目录，用 Python 3.10 或更高版本运行下面两行。

```sh
python3 -m gujian init my-pavilion
python3 -m gujian build my-pavilion --animate
```

双击 **`my-pavilion/out/index.html`**，用较新的浏览器就能离线拆装。同一目录还有一份带 5 秒循环动画的 GLB，以及列出 **40 个构件、61 处连接** 的 JSON。完成这一步只需 Python 标准库。

把 `building.json` 的 `"sides": 6` 改成 `"sides": 8`，再执行第二条命令。柱距、梁长、栏杆和屋面会一起变化。也可以试试 `"tiles": "blue"` 换蓝瓦，或用 `"railings": false` 去掉栏杆。

<a href="https://kelaocai.github.io/tiantan/explore/?lang=zh&amp;model=bracket&amp;open=65"><img src="docs/images/bracket.jpg" alt="原片斗栱特写的七件构件，按装配顺序拆开" width="49%"></a>
<a href="https://kelaocai.github.io/tiantan/explore/?lang=zh&amp;model=pavilion"><img src="docs/images/pavilion.jpg" alt="六角攒尖亭，绿瓦、起翘、留出入口的栏杆" width="49%"></a>

| 从哪里开始 | 可以试什么 |
|---|---|
| [一攒斗栱](examples/bracket/building.json) | [点选第二跳翘昂](https://kelaocai.github.io/tiantan/explore/?lang=zh&model=bracket&open=80&part=arm-2)，沿连接追到上一件，或[在祈年殿檐下找到它](https://kelaocai.github.io/tiantan/explore/?lang=zh&model=hall&open=75&view=joint&part=p-730536fc51ee5e-02&focus=1)。 |
| [两柱一梁](examples/bay/building.json) | 改两柱之间的跨度。也可以[给新的开间装两攒原片斗栱](examples/reuse.py)。 |
| [六角亭](examples/pavilion/building.json) | [移开屋面](https://kelaocai.github.io/tiantan/explore/?lang=zh&model=pavilion&open=72)，再到自己的工程里比较四角、六角和八角。 |
| [祈年殿](https://kelaocai.github.io/tiantan/explore/?lang=zh&view=joint) | 在原片的轻量模型里选取 39,294 个构件中的任意一个。可以下载 GLB，也可以到下方打开完整工程。 |

## 用安装点连接构件

柱子的柱脚叫 `base`，柱头叫 `top`。把柱脚装在柱础顶面，柱子就跟随柱础定位。一根梁可以同时指定两端的支承点，工具包会核对两端是否对齐。

```python
from gujian import Assembly, Column, Footing, HallBracket, save

frame = Assembly("一根柱")
frame.add("stone", Footing())
frame.attach("post", Column(height=3.2), "stone")
HallBracket(scale=0.48).install(frame, parent="post")
save(frame, "one-column", animate=True)
```

[参数、安装点与 Blender 导出](docs/TOOLKIT.md) · [Python 接口](gujian) · [展示镜头的机位与节奏](tools/showcase/shot.json) · [验证方法](docs/TESTS.md)

六角亭是可调整尺寸和简化斗栱的设计习作。独立的七件斗栱来自原片特写。工具包只检查几何对位，不能用于结构安全判断。

## 边渲染，边审片

第 **105** 帧，镜头钻进檐下。第 **190** 帧，三重屋面已经拉开。第一轮只渲 **14 个关键时刻**，就能看到这两个机位。再补 41 帧，便能用 3 fps 看完 15 秒的运镜。确认节奏后，继续补到 6、12、24 fps。

[![祈年殿离线审片页，可查看关键帧与相邻画面变化曲线](docs/images/render-review.webp)](docs/RENDERING.md)

装好 Pillow、FFmpeg 和 ffprobe 后，可以直接拿仓库里的短片试用，无需启动 Blender。

```sh
python3 -m gujian inspect examples/assembly.mp4 --showcase -o renders/review
```

打开 **`renders/review/index.html`**，选中一帧，逐帧看前后变化，或跳到对应的三维机位。[分轮渲染、断点续跑与基准帧比对](docs/RENDERING.md)

## 祈年殿前的 52 厘米从哪里来？

原片模型里，上层坛面离地 **5.20 米**，柱础底在 **5.72 米**。殿前三级踏跺共高 52.2 厘米，比两处标高之差多 2 毫米。[《天坛》第 057 页右下的两个标高](https://kelaocai.github.io/tiantan/research/?lang=zh&entry=levels-057#QN-001)指的也是这两个面吗？一张标出两个端点的测绘剖面，就能帮我们核对。

[![祈年殿模型剖面，标出三层坛面、5.72 米的殿坪基准及放大的三级踏跺。](docs/images/research-zh.jpg)](https://kelaocai.github.io/tiantan/research/?lang=zh#QN-001)

[复算 52 厘米](https://kelaocai.github.io/tiantan/research/?lang=zh&compare=upper.floor#QN-001) · [查看 2 毫米差值](https://kelaocai.github.io/tiantan/research/?lang=zh&compare=floor.tread#QN-001) · [叠看两版檐线](https://kelaocai.github.io/tiantan/research/?lang=zh&compare=lower#QN-003)

欢迎查证[殿前的高差](https://kelaocai.github.io/tiantan/research/?lang=zh#QN-001)、[圜丘通高的两种记载](https://kelaocai.github.io/tiantan/research/?lang=zh#QN-002)或[一张约摄于 1945 年的天花照片拍在哪里](https://kelaocai.github.io/tiantan/research/?lang=zh#QN-006)。可以[在照片上选一处细节](https://kelaocai.github.io/tiantan/research/?lang=zh&region=F127.7e9a0b5e7efe.1136.720.696.522#QN-005)分享给别人。原图不便公开，提供图号、页码或馆藏号也很有帮助。

[民国修缮表](https://kelaocai.github.io/tiantan/research/?lang=zh&entry=steps#QN-001)写着“殿外周圍白石三級”，每级有多高？打开[清代工程做法册](https://kelaocai.github.io/tiantan/research/?lang=zh&entry=lower#QN-004)，按标出的栏号读下、中、上檐，看看三处斗口差在哪儿。[读重建图档补编](docs/atlas/QING-REBUILD.md)。

[詹布鲁恩《天坛》全 32 页](docs/atlas/README.md#group-zumbrun) · [对照祈年殿天花旧影与现代照片](https://kelaocai.github.io/tiantan/?lang=zh#Z06+I007)

**[进入开放考据，整理一条线索](https://kelaocai.github.io/tiantan/research/?lang=zh)** · [六个课题与讨论](research/README.zh-CN.md) · [模型怎样使用史料](docs/EVIDENCE.md)

---

<a id="film"></a>

## 天坛营造记 · 木石与天光

**用 Python 和 Blender 从零搭起北京天坛祈年殿。** 这是一部可以拆开重拍的三维纪录片。建模代码、三维模型和 91 个分镜都在这里。 [English](README.en.md#film)

[![从白石栏杆到三重蓝瓦，祈年殿三维渲染全景。点击查看 6000 × 4000 大图。](docs/daylight/images/marble-B.webp)](docs/daylight/full/marble.webp?raw=true)

**[▶ 看 11 分钟有声正片](https://www.youtube.com/watch?v=YMZwzL-V8iw)**　·　[在 X 分 5 段看](https://x.com/kelaocai/status/2134939030064369868)　·　[下载三维模型](#直接下载三维模型)

三重屋檐伸出这么远，靠什么托住？先把蓝瓦拿掉，看看下面的木头是怎么搭起来的。

[![屋顶营造动画。檩木连成环，椽子向外排开，望板逐块铺上。点击播放正片。](docs/images/roof.webp)](https://www.youtube.com/watch?v=YMZwzL-V8iw)

[下载 54 秒屋顶营造动画](examples/roof.mp4?raw=true)（720p，7.9 MB，中文字幕，无声） · [从第 52 镜看木构分解](docs/SHOTS.md#11从斗口到屋檐)

## 如果这一镜由你来拍

<a href="https://kelaocai.github.io/tiantan/daylight/?lang=zh&amp;mode=M#rafter"><img src="docs/daylight/images/rafter-M.webp" width="52%" alt="蓝琉璃瓦、滴水与椽头，点击对照材质变化"></a>
<a href="docs/daylight/full/angle.webp?raw=true"><img src="docs/daylight/images/angle-B.webp" width="46.2%" alt="光照下的朱漆隔扇，点击查看 4824 × 3618 大图"></a>

**[试着给蓝瓦换一束光](https://kelaocai.github.io/tiantan/daylight/?lang=zh&mode=M#rafter)**。拖动白线，盯住檐下那道金线。按 `M` 看只改材质的版本，再按 `B` 加上新的光影。哪一版更适合做特写？

[换到全景看天光](https://kelaocai.github.io/tiantan/daylight/?lang=zh#marble) · [放大看朱漆隔扇](docs/daylight/full/angle.webp?raw=true) · [用 Blender 渲出自己的第一张图](docs/daylight/README.md)

**试着让凤凰提前两秒出场。** 下面三个镜头已经备好。把盘龙那一镜的结束帧从 `108` 改到 `60`，再看一遍，节奏有什么不同？

<a href="shots/boards"><img src="examples/stills/boards.jpg" width="32%" alt="铺望板"></a>
<a href="shots/dragon"><img src="examples/stills/dragon.jpg" width="32%" alt="盘龙特写"></a>
<a href="shots/bird"><img src="examples/stills/bird.jpg" width="32%" alt="凤凰出场"></a>

[直接试剪这三个镜头](#剪一段自己的样片) · [浏览全部 91 个分镜](docs/SHOTS.md) · [在 Blender 里换机位](docs/SCENE.md#在-blender-中调整机位)

## 一键开箱

**只想先看看？** 点开下表任一入口就能在浏览器里体验，无需安装 Python 或 Blender。

| 想看什么 | 从这里开始 |
|---|---|
| 一座殿怎么从第一根柱子搭到屋顶 | [翻看 20 章分镜，点镜名看工程，点资料编号查出处](docs/SHOTS.md) |
| 一百多年间，祈年殿哪里变了 | [把 1900 年和 2024 年的照片并排看](https://kelaocai.github.io/tiantan/?lang=zh#A02+E119) |
| 龙在上还是凤在上，隔一个开间会变吗 | [对照实拍、SVG 画稿和三维模型](https://kelaocai.github.io/tiantan/motifs/?lang=zh) |

想下次接着拍？点右上角的 **Star** 收藏项目。如果你发现哪处构件搭错了，欢迎带上镜号和参考图，[一起修这一处](CONTRIBUTING.md)。

## 直接下载三维模型

| 下载 | 大小 | 适合用途 |
|---|---:|---|
| [Blender 完整动画工程](https://github.com/kelaocai/tiantan/releases/download/v1.0.0/Tiantan-Blender-v1.0.0.zip) | 400 MB | 91 台相机，10 分钟营造动画。解压后用 Blender 5.3 打开 `Tiantan.blend`。 |
| [轻量 GLB](https://github.com/kelaocai/tiantan/releases/download/v1.0.0/Tiantan-Lite-v1.0.0.glb) | 28.6 MB | 浏览落成后的静态建筑群。查看器需支持 `EXT_mesh_gpu_instancing`。 |
| [独立构件包](https://github.com/kelaocai/tiantan/releases/download/v1.0.0/Tiantan-Components-v1.0.0.zip) | 314 MB | 10 份可单独打开的 Blender 文件，从一组斗栱到整座祈年殿。 |

[版本说明与校验值](https://github.com/kelaocai/tiantan/releases/tag/v1.0.0) · [该版本模型许可](https://github.com/kelaocai/tiantan/blob/v1.0.0/LICENSE-CONTENT.md)

## 在电脑上试一试

[下载项目 ZIP](https://github.com/kelaocai/tiantan/archive/refs/heads/main.zip) 并解压。在包含 `tt.py` 的文件夹里打开终端。以下示例使用 Python 3.10–3.12，Windows 上可将 `python3` 换成 `py`。

### 打开离线分镜台

只需 Python。运行下面这条命令，再双击生成的 `renders/index.html`。

```sh
python3 tt.py desk
```

顶部可切换中英文。点「分镜」，搜「龙须」或 `dragon whiskers`，选第 64 镜。打开「逐镜校注」查看复原依据，或[试试选段和导出笔记](docs/EDITING.md#使用离线分镜台)。

### 剪一段自己的样片

装好 [FFmpeg](https://ffmpeg.org/download.html)（含 ffprobe 和 libx264）后运行下方命令。项目自带三个镜头，无需安装 Blender。

```sh
python3 tt.py demo
```

打开 `renders/workbench.mp4`，就能看到一段约 10.7 秒的样片，画面从屋顶的木板切到藻井里的盘龙和凤凰。中文字幕在同名的 `.srt` 文件里。

用文本编辑器打开 [edits/workbench.json](edits/workbench.json)，把 `dragon` 下的 `"end": 108` 改成 `"end": 60`，保存后再运行一次 `python3 tt.py demo`。改回 `108` 并重新运行，即可恢复原剪辑。

<details>
<summary>查复原依据 · 145 条图像考据与 87 条纹样判读</summary>

## 祈年殿图像考据

**[打开祈年殿纹样考据](https://kelaocai.github.io/tiantan/motifs/?lang=zh)** · [GitHub 图文版](docs/atlas/motifs/README.md)

龙在上，还是凤在上？沿着祈年殿往旁边挪一个开间，答案就变了。对照实拍、13 份 SVG 画稿和 30 张建模示例，逐条查阅 87 条判读的出处和推绘依据。

**[在线打开图册](https://kelaocai.github.io/tiantan/?lang=zh)** · [GitHub 图文版](docs/atlas/README.md) · [下载离线版](https://kelaocai.github.io/tiantan/tiantan-atlas.zip)

[把 1900 年和 2024 年放在一起看](https://kelaocai.github.io/tiantan/?lang=zh#A02+E119)，或放大看看[石栏下的龙和凤](https://kelaocai.github.io/tiantan/?lang=zh#F127+F124)。图册按部位整理了 145 条中英考据，71 张图版可放大、并排对照。每条都可回查出处，附图各自标明作者与许可。

</details>

## 继续创作

[改字幕与剪辑](docs/EDITING.md) · [在 Blender 里调整机位](docs/SCENE.md#在-blender-中调整机位) · [核对史料](docs/EVIDENCE.md) · [参与共建](CONTRIBUTING.md)

公开工程包含建模代码、镜头和文稿，对应 **10 分钟版（20 章、91 镜）**。完整成片、配音、配乐、字体文件及第三方原图未随仓库发布。部分施工过程依据史料推演。

制作方法受 Krish Nerkar 的 [sagrada-familia](https://github.com/krishnerkar/sagrada-familia) 启发。非商业研究、学术活动和个人非商业自用免费。直接商用或修改后商用均须事先联系权序科技吴坷麟（[kelaocai@rightos.cn](mailto:kelaocai@rightos.cn)）协商并取得[书面版权授权](LICENSE)。[使用范围及致谢](NOTICE.md)

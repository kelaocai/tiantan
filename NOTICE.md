# 使用范围及致谢

**简体中文** · [English](NOTICE.en.md)

[首页](README.md) / [代码许可](LICENSE) / [图形和文字许可](LICENSE-CONTENT.md) / [文献目录](docs/SOURCES.md)

非商业研究、学术活动和个人非商业自用免费。直接商用或修改后商用均须事先联系权序科技吴坷麟（[kelaocai@rightos.cn](mailto:kelaocai@rightos.cn)）协商并取得[书面版权授权](LICENSE)。

## 仓库中有什么

| 内容 | 适用许可 |
|---|---|
| [祈谷坛凤首侧照与六张视频帧](research/phoenix-spout.md) | 新京报实习生赖艺萌摄（侧照）、新京报「知道视频」（视频帧）。首帧另标社交平台来源。仅作考据引用，不随项目许可转授。 |
| Python、Objective-C++、Metal、脚本、网页程序和测试 | [项目许可协议](LICENSE) |
| 原创图文、模型造型、纹样设计、摄影编排、调色表及示例画面 | [项目许可协议](LICENSE) |
| 装配台上的[权序科技标志](https://cdn.common.cblink.net/cblink/common/quanxu_logo.png) | 权序科技保留标志的相关权利 |
| [图像考据](docs/atlas/README.md)中的第三方浏览图 | 逐图列明署名及原许可或权利状态，不适用项目许可 |
| 题名、短引文、文献出处、客观数据 | 各自原有的权利状态 |
| 本机添加的图像、字形、字体、音视频、个人工程 | 由相应权利人和素材协议决定 |

代码与艺术表达在同一文件中出现时，统一适用[项目许可协议](LICENSE)。程序可在本机生成几何和纹理。`examples/plates/` 中的三镜是由本项目的公开模型和程序天空拍摄的无字无声 RGB 示例。`examples/stills/` 的静帧与 [高清静帧](docs/images/hall.jpg) 同样来自公开场景。模型研究使用建筑实物和图文资料，未打包研究用的第三方原图、视频帧或出版物内页。

制作方法参考 Krish Nerkar 的 [sagrada-familia](https://github.com/krishnerkar/sagrada-familia) 及其[分镜工作说明](https://github.com/krishnerkar/sagrada-familia/blob/main/work/README.md)。本项目独立编写场景、摄影与剪辑程序。

## Gujian 工具包与装配台

[营造循环镜头](examples/assembly.mp4)、对应的 WebP 动图和[装配台](docs/explore/index.html)使用本项目自己的模型、程序纹理和新设计的机位。原片衍生的 `gujian/bracket.json.gz` 斗栱数据和三个网页模型沿用原设计署名，按 [项目许可协议](LICENSE-CONTENT.md) 授权。亭子是新设计的练习模型。材质简化、斗栱模板、竖向分层和三色瓦试配用于演示。

[首页拆装对照动图](docs/images/cobuild/assembly-compare.webp)左侧沿用装配镜头的机位与分层动画，以白模线框重新渲染。右侧取自本项目祈年殿九章写实渲染，按建筑部位剪辑。循环从左侧第 250 帧开始。

[Three.js 的许可](docs/explore/THREE.txt)也适用于 OrbitControls 和 GLTFLoader。版权声明保留在 `three.min.js` 中，导出单文件查看器时也会一起写入。用短镜头介绍程序生成场景的呈现方式参考了 [Cinematic City Blender](https://github.com/Prithvi-Web/cinematic-city-blender)。

## 拼装游戏与复建短片

[拼装游戏](https://kelaocai.github.io/tiantan/assemble/?lang=zh)选用公开模型的部分几何，重新分组、设色。导出的 HTML 内含 [Three.js r150.1 的 MIT 许可](tools/assets/three-LICENSE)、[Noto Sans SC 子集的 SIL OFL 1.1 许可](tools/assets/NotoSansSC-OFL.txt)和项目许可。权序科技标志的权利保留。

[24 秒复建短片](https://kelaocai.github.io/tiantan/assemble/?lang=zh&watch=1)沿用第 89 镜的视角，根据项目施工时序重新渲染。风声与敲击声由[程序合成](tools/construction_ambience.py)。公开模型沿用下文所述的匾心留白处理。

## 正片节选

[祈年殿屋面营造](examples/roof.mp4) 取自吴坷麟制作、权序科技提供技术支持的《天坛营造记 · 木石与天光》11 分钟手机版，保留第 52–59 镜的画面、字幕、出处和 RightOS 角标，移除全部音轨。片中 05:27 至 06:21 共 1,296 帧。[首页动图](docs/images/roof.webp) 取自其中第 56、57 镜，缩小尺寸并加速播放。

节选和动图中的原创图形与文字沿用 [项目许可协议](LICENSE-CONTENT.md)。RightOS 商标、引文等仍由各自权利人保留相应权利。外链正片中的配音和配乐不随仓库授权。

## 祈年殿静帧研究

[四机位小样与导演台取景截图](docs/director/images/shot-01.webp)为本项目公开全殿场景在本地 Blender Cycles 的渲染和 Three.js 离线模型的界面截图，并列展示但画质与场景细节不等同于正式成片。原创画面按[项目许可协议](LICENSE-CONTENT.md)分享。

[材质与光影](docs/daylight/README.md)中的两组对照和隔扇静帧为吴坷麟和《天坛营造记》项目的三维渲染作品。原创图文按 [项目许可协议](LICENSE-CONTENT.md) 分享。发布图不含据实物照片提取的题字。参照图仍按[考据图册](docs/atlas/README.md)各自的署名和许可使用。

- [Poly Haven · CC0](https://polyhaven.com/license) 的 [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) 由 Greg Zaal 制作、Jarod Guest 处理天空，[Kloofendal 28d Misty](https://polyhaven.com/a/kloofendal_28d_misty_puresky) 由 Jenelle van Heerden 拍摄、Greg Zaal 处理。均使用 4K Pure Sky 版。[Fine Grained Wood](https://polyhaven.com/a/fine_grained_wood) 作者为 Rob Tuytel。
- [ambientCG · CC0](https://docs.ambientcg.com/license/) 的 Marble025、Metal042A、Metal048C、SurfaceImperfections020 用作材质输入。[贴图清单](tools/daylight/maps.json)列明来源、分辨率和校验值。
- [LookDeck](https://extensions.blender.org/add-ons/pbr-lookdev/)、[Dynamic Sky](https://extensions.blender.org/add-ons/dynamic-sky/) 和 [BeamLab](https://extensions.blender.org/add-ons/beamlab/) 为独立安装的 Blender 扩展，按各自的 GPL-3.0-or-later 许可提供。仓库只含本项目的调用代码，不附扩展、外部贴图或环境原文件。

## 字体与题字

原片排印采用小米 [MiSans](https://hyperos.mi.com/font/zh/)。使用字体请阅读[官网说明](https://hyperos.mi.com/font/zh/faq)和随附许可。工程从本机读取 MiSans，仓库不附带该字体。构件图册、拼装游戏和导演台另附各自的 Noto 字体子集；导演台使用 © 2010–2012 Google Corporation 的 Noto Sans CJK SC 子集，许可见 [图册及导演台](tools/assets/NotoSansCJK-LICENSE)和[游戏](tools/assets/NotoSansSC-OFL.txt)。字幕和匾额字形分属不同工序。

公开版对没有字样依据的题额保留空白。要研究原物字形，可参看下列记录。使用照片或其改编成果时须另外履行相应授权、署名、修改标识和相同方式共享等义务。

- Daniel Case，[Hall of Prayer for Good Harvests tight vertical](https://commons.wikimedia.org/wiki/File:Hall_of_Prayer_for_Good_Harvests_tight_vertical.jpg)，2014 年 3 月 31 日，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。
- Daniel Case，[Imperial Vault of Heaven at Temple of Heaven, Beijing](https://commons.wikimedia.org/wiki/File:Imperial_Vault_of_Heaven_at_Temple_of_Heaven,_Beijing.jpg)，同日，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。
- C. E. O’Keefe，[Temple of Heaven in 1900](https://commons.wikimedia.org/wiki/File:Temple_of_Heaven_in_1900_(111-SC-75017).jpg)，美国国家档案馆，111-SC-75017。馆藏页面标示为公有领域，原图不随本仓库分发。

`local/letters/祈年殿.png` 和 `local/letters/皇穹宇.png` 接受透视校正后的正面灰度图，黑底白字。`local/letters/档案.png` 用于历史远景的明暗起伏。第 70、71 镜的档案取景针对上述 1900 年照片原构图，接口为 `local/archive.jpg`，尺寸 3020 × 2290。替换其他图像时请同步调整构图、角注和旁白。

## 环境、声音与导出

公开版以程序计算天光。研究照明曾参照 [Poly Haven](https://polyhaven.com/hdris/skies) 的 Kloofendal 28d Misty Puresky、Kloofendal 48d Partly Cloudy Puresky、Qwantani Dusk 2 Puresky、Qwantani Mid Morning Puresky 等 [CC0 环境贴图](https://polyhaven.com/license)。原文件不随仓库发布。

声音接口默认静音。若加入本地录音或外部配乐，须在发布新作品前确认相应使用范围。片尾可由 `local/credits.json` 分别覆盖第 90 和 91 镜的 `title`、`lines` 与 `footer`。每屏最多五行，每行为两个字符串组成的数组。请保留必须的署名及授权信息。

FFmpeg、Blender、OpenTimelineIO 和其他依赖由使用者按各自许可安装。衍生工程打包前检查纹理、字体、音频、历史副本、元数据和个人路径。网页校注中点击外部链接才会离开本机。

<a id="atlas-gallery"></a>

## 首页画廊

六张照片均按画廊窗口取景，叠加图号和渐变。Z06 的年份为画册估年。各图保留原有许可，点击图号查看原题及来源。

- [A02](https://kelaocai.github.io/tiantan/?lang=zh#A02) · Capt. C. E. O’Keefe · National Archives, 111-SC-75017 / National Museum of the U.S. Navy · [PD](https://commons.wikimedia.org/wiki/File:Temple_of_Heaven_in_1900_(111-SC-75017).jpg#Licensing)
- [E119](https://kelaocai.github.io/tiantan/?lang=zh#E119) · N509FZ · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- [Z06](https://kelaocai.github.io/tiantan/?lang=zh#Z06) · John D. Zumbrun · University of California · Shuge · [PD](https://openmuseum.tw/muse/digi_object/bae39b44a34e41c5c688e70f0ff6d111)
- [I007](https://kelaocai.github.io/tiantan/?lang=zh#I007) · © Xiquinho Silva (xiquinhosilva) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
- [F119](https://kelaocai.github.io/tiantan/?lang=zh#F119) · Vmenkov · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
- [F127](https://kelaocai.github.io/tiantan/?lang=zh#F127) · Vmenkov · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)

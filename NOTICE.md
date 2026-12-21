# 使用范围及致谢

**简体中文** · [English](NOTICE.en.md)

[首页](README.md) / [代码许可](LICENSE) / [图形和文字许可](LICENSE-CONTENT.md) / [文献目录](docs/SOURCES.md)

## 仓库中有什么

| 内容 | 适用许可 |
|---|---|
| Python、Objective-C++、Metal、脚本、网页程序和测试 | MIT |
| 原创图文、模型造型、纹样设计、摄影编排、调色表及示例画面 | CC BY 4.0 |
| 题名、短引文、文献出处、客观数据 | 各自原有的权利状态 |
| 本机添加的图像、字形、字体、音视频、个人工程 | 由相应权利人和素材协议决定 |

代码与艺术表达在同一文件中出现时，按[内容许可](LICENSE-CONTENT.md)划分。程序可在本机生成几何和纹理。`examples/plates/` 中的三镜是由本项目的公开模型和程序天空拍摄的无字无声 RGB 示例。`examples/stills/` 的静帧与 [高清静帧](docs/images/hall.jpg) 同样来自公开场景。模型研究使用建筑实物和图文资料，未打包研究用的第三方原图、视频帧或出版物内页。

制作方法参考 Krish Nerkar 的 [sagrada-familia](https://github.com/krishnerkar/sagrada-familia) 及其[分镜工作说明](https://github.com/krishnerkar/sagrada-familia/blob/main/work/README.md)。本项目独立编写场景、摄影与剪辑程序。

## 正片节选

[祈年殿屋面营造](examples/roof.mp4) 取自吴坷麟制作、权序科技提供技术支持的《天坛营造记 · 木石与天光》11 分钟手机版，保留第 52–59 镜的画面、字幕、出处和 RightOS 角标，移除全部音轨。片中 05:27 至 06:21 共 1,296 帧。[首页动图](docs/images/roof.webp) 取自其中第 56、57 镜，缩小尺寸并加速播放。

节选和动图中的原创图形与文字沿用 [CC BY 4.0](LICENSE-CONTENT.md)。RightOS 商标、引文等仍由各自权利人保留相应权利。外链正片中的配音和配乐不随仓库授权。

## 字体与题字

排印采用小米 [MiSans](https://hyperos.mi.com/font/zh/)。使用字体请阅读[官网说明](https://hyperos.mi.com/font/zh/faq)和随附许可。工程从本机读取字体，仓库没有字体文件。字幕和匾额字形分属不同工序。

公开版对没有字样依据的题额保留空白。要研究原物字形，可参看下列记录。使用照片或其改编成果时须另外履行相应授权、署名、修改标识和相同方式共享等义务。

- Daniel Case，[Hall of Prayer for Good Harvests tight vertical](https://commons.wikimedia.org/wiki/File:Hall_of_Prayer_for_Good_Harvests_tight_vertical.jpg)，2014 年 3 月 31 日，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。
- Daniel Case，[Imperial Vault of Heaven at Temple of Heaven, Beijing](https://commons.wikimedia.org/wiki/File:Imperial_Vault_of_Heaven_at_Temple_of_Heaven,_Beijing.jpg)，同日，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。
- C. E. O’Keefe，[Temple of Heaven in 1900](https://commons.wikimedia.org/wiki/File:Temple_of_Heaven_in_1900_(111-SC-75017).jpg)，美国国家档案馆，111-SC-75017。馆藏页面标示为公有领域，原图不随本仓库分发。

`local/letters/祈年殿.png` 和 `local/letters/皇穹宇.png` 接受透视校正后的正面灰度图，黑底白字。`local/letters/档案.png` 用于历史远景的明暗起伏。第 70、71 镜的档案取景针对上述 1900 年照片原构图，接口为 `local/archive.jpg`，尺寸 3020 × 2290。替换其他图像时请同步调整构图、角注和旁白。

## 环境、声音与导出

公开版以程序计算天光。研究照明曾参照 [Poly Haven](https://polyhaven.com/hdris/skies) 的 Kloofendal 28d Misty Puresky、Kloofendal 48d Partly Cloudy Puresky、Qwantani Dusk 2 Puresky、Qwantani Mid Morning Puresky 等 [CC0 环境贴图](https://polyhaven.com/license)。原文件不随仓库发布。

声音接口默认静音。若加入本地录音或外部配乐，须在发布新作品前确认相应使用范围。片尾可由 `local/credits.json` 分别覆盖第 90 和 91 镜的 `title`、`lines` 与 `footer`。每屏最多五行，每行为两个字符串组成的数组。请保留必须的署名及授权信息。

FFmpeg、Blender、OpenTimelineIO 和其他依赖由使用者按各自许可安装。衍生工程打包前检查纹理、字体、音频、历史副本、元数据和个人路径。网页校注中点击外部链接才会离开本机。

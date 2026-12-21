# 天坛营造记 · 木石与天光

[![祈年殿屋面施工延时预览。檩木成环，椽子排开，望板依次铺上。点击下载 54 秒正片节选。](docs/images/roof.webp)](examples/roof.mp4?raw=true)

**[下载 54 秒正片节选](examples/roof.mp4?raw=true)**　·　720p MP4，7.9 MB，中文字幕，无声　·　[查看高清静帧](docs/images/hall.jpg)

祈年殿的屋檐伸得这么远，靠什么托住？从坐斗的一道槽口看起，跟着斗栱、檩木和椽子，一直看到蓝瓦铺上屋顶。节选自 11 分钟手机版的 **05:27–06:21**，对应 [第 52–56 镜](docs/SHOTS.md#11从斗口到屋檐) 和 [第 57–59 镜](docs/SHOTS.md#12瓦下的水路)。

[在 X 连看 5 段有声正片](https://x.com/kelaocai/status/2134939030064369868)　·　[直接看这段的有声版（第 3 段 01:06 起）](https://x.com/kelaocai/status/2134939033977713012)

## 开源工程

一根柱子落在石础上，六百年的故事从这里开始。跟着一块扇面石、一根椽和一块逐渐收窄的筒瓦，看北京天坛怎样从天地合祀的方殿，变成今天的圆坛与圆殿。

**仓库版本 · 20 章 · 91 镜 · 10 分钟 · 24 帧每秒**

项目按镜头开放。可以只改一条角注、重拍一秒机位、另剪一版解说，也可以从程序生成三维场景，在 Blender 中逐件研究。

[按镜浏览](docs/SHOTS.md)　·　[查阅文献](docs/EVIDENCE.md)　·　[动手改一镜](docs/EDITING.md)　·　[搭建三维场景](docs/SCENE.md)　·　[参与共建](CONTRIBUTING.md)

## 用三条命令上手

在工程根目录执行。Python 3.10 至 3.12 可运行分镜台和校验。试剪还需能调用带 libx264 的 FFmpeg、ffprobe。

```sh
python3 tt.py check
python3 tt.py desk
python3 tt.py demo
```

1. `check` 核对镜号、帧号、摄影参数、字幕、文献编号和剪辑单。
2. 打开 [renders/index.html](#离线分镜台)，看 91 张独立拍摄的分镜卡。搜「龙须」，点击资料卡，或把这一镜的局部选段加入剪辑单。
3. 播放 `renders/workbench.mp4`。随仓库提供三条无字无声的 RGB 底片，这次试剪从中取出 257 帧，另附 SRT。整个过程在本机完成。

| [57 椽望](shots/boards) | [64 龙须与鳞甲](shots/dragon) | [65 凤羽](shots/bird) |
|:--|:--|:--|
| ![椽和望板](examples/stills/boards.jpg) | ![金色盘龙](examples/stills/dragon.jpg) | ![仰头的凤](examples/stills/bird.jpg) |

公开版提供场景的生成代码、逐帧机位、原创造型、文稿、资料索引和上面的样例。**不含配音、配乐、字体文件、第三方照片或完整成片**。匾额只保留额框与底板，可接入有权使用的字样。第 70 镜保留档案取景方向的三维视角。

## 只改需要改的部分

```sh
python3 tt.py list chapter:well
python3 tt.py new dragon dragon-study
python3 tt.py plan dragon-study --bare
python3 tt.py proof dragon-study -f 44 --bare
python3 tt.py cut boards,dragon-study,bird --bare -o renders/review.mp4
```

在已有示例缓存的情况下，上面的衍生镜头直接沿用原镜头。随后编辑 `shots/dragon-study/` 中的文件，再运行 `plan` 检查影响范围。用独立的 `edits/*.json` 选择版本、排列顺序和修剪长度。

| 改动 | 更新内容 | 可以保留 |
|---|---|---|
| 字幕、纪年、右下角文献 | 本镜的图文合成 | 三维底片与音频 |
| 更换旁白、调电平 | 本镜 48 kHz 混音 | 所有画面 |
| 镜内某一段摄影机运动 | 涉及的 24 帧组与本镜图文 | 同镜其他帧组及声音 |
| 为单镜[另绘一张彩样](docs/SCENE.md#替换某一镜的彩画) | 目标版本的三维底片与画面 | 共享材质与其他镜位 |
| 仅在本镜移动、延后、隐藏一个构件 | 本镜三维底片与画面 | 其他镜头和本镜声音 |
| 改顺序或删镜头 | 重新封装、更新目录与时码 | 完整镜头的视频码流 |
| 改共用几何、材质或渲染器 | 重新评估受影响的底片 | 独立音轨和剪辑单 |

快门积分会取下一帧。恰在整秒边界修改机位，前一组的最后一帧也可能受影响。拼接时核对未改动视频包的 SHA-256，编码参数不兼容会中止替换。

## 离线分镜台

`python3 tt.py desk` 生成一个可直接打开的 HTML 文件。无需登录或启动服务。载入与原始时码一致的本机影片后，可以逐帧步进、循环一镜、剪取局部、试播选段、导出带镜号和帧号的 Markdown 审片记录。静帧模式也能选时码、查资料、导出单镜字幕和剪辑单。

将导出的 `review.json` 存进 `edits/`，运行 `python3 tt.py list edit:review` 检查。若所选镜头已有裸画缓存，执行 `python3 tt.py cut edit:review --bare`。先用样例试手时，请选 57、64、65 镜。

## 制作与研究

- **文献校订**　从 [逐镜索引](docs/SHOTS.md) 找到镜头目录、解说、资料编号。复核时区分公园讲解、书刊实测、旧照片、文献推算和工序演示。
- **剪辑与声音**　[剪辑手册](docs/EDITING.md) 说明镜内时码、声部替换、字幕、外部底片、OpenTimelineIO 和 Blender 剪辑工程。加 `--stems` 可在剪辑软件中分别处理旁白、现场声和音乐。
- **三维与摄影**　[场景手册](docs/SCENE.md) 说明构件 ID、局部工序、相机往返与源代码。公开基准模型含 31,914 个构件实例。原生摄影程序使用 macOS Metal，其他平台可走 Blender 或导入自制底片。
- **共同维护**　[贡献指南](CONTRIBUTING.md) 介绍怎样独立改一镜、提证据、递交尽量小的改动。[验证记录](docs/TESTS.md) 给出可复查的实验和边界。

## 来源与许可

分期组装、以帧组织镜头的工作方式受 [Krish Nerkar 的 sagrada-familia](https://github.com/krishnerkar/sagrada-familia) 启发。此处的北京天坛模型、镜头、渲染和分镜工具独立制作。

软件采用 [MIT](LICENSE)，原创图形和文字采用 [CC BY 4.0](LICENSE-CONTENT.md)。引文、历史图片、题字来源、字体与外部资料见 [使用范围及致谢](NOTICE.md)。本项目为建筑史可视化，施工动作、已佚建筑及未测细节包含推演，不能据此放样施工。

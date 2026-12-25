# 天坛营造记 · 木石与天光

**简体中文** · [English](README.en.md)

祈年殿的屋檐伸出这么远，靠什么托住？这部开源三维纪录片带你从第一根柱子看起，一直看到蓝瓦铺上屋顶。你也可以挑一镜，自己改、自己剪。

**[在 YouTube 播放《天坛营造记 · 木石与天光》](https://www.youtube.com/watch?v=YMZwzL-V8iw)**

[![祈年殿的檩木连成环，椽子排开，望板依次铺上。点击下载正片节选。](docs/images/roof.webp)](examples/roof.mp4?raw=true)

**[下载 54 秒节选](examples/roof.mp4?raw=true)**（720p，7.9 MB，中文字幕，无声） · [在 X 看 11 分钟有声正片（共 5 段）](https://x.com/kelaocai/status/2134939030064369868)

## 直接下载三维模型

| 下载 | 大小 | 适合用途 |
|---|---:|---|
| [Blender 完整动画工程](https://github.com/kelaocai/tiantan/releases/download/v1.0.0/Tiantan-Blender-v1.0.0.zip) | 400 MB | 91 台相机，10 分钟营造动画。解压后用 Blender 5.3 打开 `Tiantan.blend`。 |
| [轻量 GLB](https://github.com/kelaocai/tiantan/releases/download/v1.0.0/Tiantan-Lite-v1.0.0.glb) | 28.6 MB | 浏览落成后的静态建筑群。查看器需支持 `EXT_mesh_gpu_instancing`。 |
| [独立构件包](https://github.com/kelaocai/tiantan/releases/download/v1.0.0/Tiantan-Components-v1.0.0.zip) | 314 MB | 10 份可单独打开的 Blender 文件，从一组斗栱到整座祈年殿。 |

[版本说明与校验值](https://github.com/kelaocai/tiantan/releases/tag/v1.0.0) · [模型许可 · CC BY 4.0](LICENSE-CONTENT.md)

## 直接看分镜，免安装

[打开全部 91 个分镜](docs/SHOTS.md)，对照画面看解说、查出处。想看屋顶怎么搭，可以从[第 52 镜](docs/SHOTS.md#11从斗口到屋檐)开始。点镜名看工程文件，点资料编号查原始出处。

## 在电脑上试一试

[下载项目 ZIP](https://github.com/kelaocai/tiantan/archive/refs/heads/feat/tiantan.zip) 并解压。在包含 `tt.py` 的文件夹里打开终端。以下示例使用 Python 3.10–3.12，Windows 上可将 `python3` 换成 `py`。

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

**试着让凤凰提前两秒出现。** 用文本编辑器打开 [edits/workbench.json](edits/workbench.json)，把 `dragon` 下的 `"end": 108` 改成 `"end": 60`，保存后再运行一次 `python3 tt.py demo`。改回 `108` 并重新运行，即可恢复原剪辑。

## 继续创作

[改字幕与剪辑](docs/EDITING.md) · [在 Blender 里调整机位](docs/SCENE.md#在-blender-中调整机位) · [核对史料](docs/EVIDENCE.md) · [参与共建](CONTRIBUTING.md)

开源工程包含建模代码、镜头和文稿，对应 **10 分钟版（20 章、91 镜）**。完整成片、配音、配乐、字体文件及第三方原图未随仓库发布。部分施工过程依据史料推演。

制作方法受 Krish Nerkar 的 [sagrada-familia](https://github.com/krishnerkar/sagrada-familia) 启发。代码采用 [MIT](LICENSE)，原创图形和文字采用 [CC BY 4.0](LICENSE-CONTENT.md)。[使用范围及致谢](NOTICE.md)

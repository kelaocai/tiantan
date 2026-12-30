# Gujian 古建 · 用代码复原天坛

**一人一件，合筑天坛。** 我们用 Python 和 Blender 把北京天坛做成能拆装的三维模型，拍成可以重剪、重拍的纪录片。你可以从一块柱础开始，让 Agent 做出第一版，你看过再决定是否提交。采用的作品保留作者署名。

<a id="用-agent-共建天坛"></a>

![让你的 Agent 来建天坛。复制下方指令，发给能联网、能运行代码的编程 Agent。](docs/images/cobuild/start.png)

用 Claude Code 可直接在终端运行。用 Codex 把 `claude` 换成 `codex`，其他 Agent 只需复制引号内的文字。

```bash
claude '请读取 https://raw.githubusercontent.com/kelaocai/tiantan/main/START.md
按指引选一个天坛众筑入门任务，在本地做出第一版给我看，等我确认后再发布。'
```

[English](README.en.md) · [查看开放任务](https://github.com/kelaocai/tiantan/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22) · [在线拼装](https://kelaocai.github.io/tiantan/assemble/?lang=zh) · [观看纪录片](https://www.youtube.com/watch?v=YMZwzL-V8iw) · [下载三维模型](https://github.com/kelaocai/tiantan/releases/tag/v1.0.0)

[![祈年殿拆装对照。左侧白模逐层拆开三重屋面，再合拢。右侧写实渲染展示蓝瓦、彩绘和檐下斗栱。点击进入第 250 帧。](docs/images/cobuild/assembly-compare.webp)](https://kelaocai.github.io/tiantan/explore/?lang=zh&frame=250)

## 参与时注意这三点

- **选小任务。** 想指定构件，就把 Issue 链接放在命令的结束引号前。同一构件欢迎不同方案。先估算时间和算力，收益分配方案尚未确定，合并不保证报酬。[共建规则](CONTRIBUTING.md)
- **先查图，再定尺寸。** 点下方图册，并排放大同一位置，按图号查出处。看不清的地方标明推定。有新证据就到[开放考据](https://kelaocai.github.io/tiantan/research/?lang=zh)补充图号或页码。
- **看接缝。** 点上方拆装图，转到构件侧面。对照 Agent 的样图，检查有无悬空、穿插或错位，再决定是否提交。

[![祈年殿六宫格。左列为 1900 年与 2024 年的正面照，中列为詹布鲁恩画册中的天花与 2013 年藻井照片，右列为檐下彩画与石雕螭首。](docs/images/atlas-gallery.png)](https://kelaocai.github.io/tiantan/?lang=zh)

[图像考据](https://kelaocai.github.io/tiantan/?lang=zh) · [纹样对照](https://kelaocai.github.io/tiantan/motifs/?lang=zh) · [图片署名与许可](NOTICE.md#atlas-gallery)

<a id="film"></a>

## 自己动手重拍一镜

[下载工程](https://github.com/kelaocai/tiantan/archive/refs/heads/main.zip)并解压，在 `tt.py` 所在目录打开终端。下面以[第 64 镜「龙须与鳞甲」](shots/dragon)为例，用 Python 3.10 或更高版本操作。

### 1. 改镜头

复制一份镜头，在第 50 至 67 帧把焦距增加 0.9 毫米。原镜保留，第二条命令每运行一次都会累加。

```bash
python3 tt.py new dragon dragon-lens
python3 tt.py adjust dragon-lens 50 68 --lens 0.9 --apply
```

### 2. 写脚本

打开 `shots/dragon-lens/shot.json`，改写 `narration` 里的旁白，例如「光从龙角滑到长须，鳞片一层层亮了起来。」再到同目录的 `text.json`，同步修改 `subtitles` 里的字幕文字和起止帧。改完运行 `python3 tt.py check`。[分镜表](docs/SHOTS.md) · [剪辑手册](docs/EDITING.md)

想用 Python 搭自己的构件？从[两柱一梁的脚本](examples/reuse.py)开始，修改 `span` 就能改变柱距。[建模手册](docs/TOOLKIT.md)

### 3. 先看一帧，再渲染整镜

使用支持 Metal 的 Mac，先按[三维手册](docs/SCENE.md)安装依赖。下面的命令只出画面，不烧录字幕。使用 Blender 可走[单帧渲染教程](docs/daylight/README.md)。

```bash
python3 tt.py world --metal
python3 tt.py proof dragon-lens -f 60 --bare --fresh -w 960 -o renders/frame.png
```

打开 `renders/frame.png` 检查构图。满意后再运行以下命令，导出 `renders/detail.mp4`。

```bash
python3 tt.py render dragon-lens --bare -w 960
python3 tt.py cut dragon-lens --bare -w 960 -o renders/detail.mp4
```

[光照对照与审片](docs/RENDERING.md) · [Agent 开工指南](START.md) · [使用范围与致谢](NOTICE.md)

个人非商业自用、非商业研究和学术活动免费。商用须事先取得[书面授权](LICENSE)。

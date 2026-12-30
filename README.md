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

## 让 Agent 围着天坛拍照

**[打开祈年殿导演台 ↗](https://kelaocai.github.io/tiantan/director/)** · 拖动鼠标选机位，调好焦距和画幅，点「拍摄」下载脚本，交给 Agent [在本地渲染](docs/director/README.md)。

**[参加构件高清摄影](docs/STILLS.md)** · 从琉璃瓦、朱门或格扇中选一个角度，交一张原生 4K 图就能参与。

[![点击进入导演台。左侧为 02 侧面机位的线上操作截图，右侧为同一 48 mm 机位的 Blender 渲染。](docs/director/images/director-example.webp)](https://kelaocai.github.io/tiantan/director/)

也可以把下面这段发给 Agent，让它帮你选景。

```text
请在本地打开 https://github.com/kelaocai/tiantan，缺少工程就克隆一份。
按 docs/daylight/README.md 用 Blender 搭好祈年殿全殿，围着它找四个固定机位。
从正面、侧面、斜后方和台阶下各拍一张小样，拼成带编号的四宫格给我挑。
如果我已指定机位，只拍该角度的小样。等我选定后，锁定机位、焦距和光照，
按原构图渲染一张长边 3840 像素的 PNG，附上机位参数。只在本地拍单帧，不做动画、不发布。
```

<details>
<summary>对照四个机位的网页取景与 Blender 小样</summary>

左侧是 Blender 渲染，右侧是网页取景。网页轻量模型省略了部分台基和环境，适合预览构图。

![01 正面：左侧 Blender 全殿小样，右侧导演台正面取景与 32 mm 焦距设置。](docs/director/images/shot-01.webp)

![02 侧面：左侧 Blender 全殿小样，右侧导演台侧面取景与 48 mm 焦距设置。](docs/director/images/shot-02.webp)

![03 斜后方：左侧 Blender 全殿小样，右侧导演台斜后方取景与 39 mm 焦距设置。](docs/director/images/shot-03.webp)

![04 台阶下：左侧 Blender 全殿小样，右侧导演台仰视取景与 44 mm 焦距设置。](docs/director/images/shot-04.webp)

</details>

<a id="film"></a>

## 让 Agent 帮你改镜头、加镜头

以[第 64 镜「龙须与鳞甲」](shots/dragon)为例。选「改镜头」或「新增镜头」，把指令复制给编程 Agent。再把写脚本和渲染的指令发到同一对话里。

### 1. 改镜头

```text
请在本地打开 https://github.com/kelaocai/tiantan，缺少工程就克隆一份。
复制第 64 镜「龙须与鳞甲」，保留原镜。在光掠过龙须时稍微拉近，让鳞片更清楚。
请按工程规范调整机位，保持过渡平滑。检查后告诉我改了哪几秒，先不渲染整镜。
```

### 2. 新增镜头

```text
请在本地打开 https://github.com/kelaocai/tiantan，缺少工程就克隆一份。
在第 64 镜「龙须与鳞甲」和第 65 镜「凤羽」之间加一个 3 秒的过渡镜头。
从龙鳞特写缓缓拉远，露出藻井里的龙凤图案，为凤羽特写做铺垫。
给新镜头独立代号，插入单独的剪辑单，保留原镜和原片顺序。
校验时长和前后衔接，给我看三镜分镜表，先不渲染整镜。
```

### 3. 写脚本

```text
请为 https://github.com/kelaocai/tiantan 中刚新增或修改的镜头写中文旁白。
如果还没选镜头，就用第 64 镜的副本。跟着画面写，语气克制，在镜头时长内自然读完。
把旁白和分句字幕写进本地工程，对齐画面并校验。给我看新旧文案和每句字幕的时间。
```

### 4. 渲染样片

```text
请在本地渲染 https://github.com/kelaocai/tiantan 中刚新增或修改的镜头。未指定时用第 64 镜。
检查本机环境，先渲染镜头中间的一帧给我看。等我确认构图后，再导出整镜 MP4 和配套字幕。
检查成片能否播放、字幕是否同步，给我文件链接。遇到缺少依赖或算力不足时先告诉我，不租机、不发布。
```

[浏览全部分镜](docs/SHOTS.md) · [光照对照与审片](docs/RENDERING.md) · [Agent 开工指南](START.md) · [使用范围与致谢](NOTICE.md)

个人非商业自用、非商业研究和学术活动免费。商用须事先取得[书面授权](LICENSE)。

# 从一镜到一版片子

**简体中文** · [English](EDITING.en.md)

[首页](../README.md) / [镜头表](SHOTS.md) / [三维手册](SCENE.md) / [验收方法](TESTS.md)

## 文件跟着镜头走

```text
project.json              帧率、采样率和原始分镜顺序
chapters/well.json        藻井一章的镜头清单
edits/film.json           影片的章节顺序
edits/workbench.json      三个镜头的局部选段
shots/dragon/
  shot.json               固定 ID、镜次、旁白、文献和原始时钟
  camera.csv              每帧的摄影、工序时钟、环境和灯光
  scene.json              本镜调色、摄影通道和构件改动
  text.json               纪年、角注、字幕起止帧和图解开关
  mix.json                旁白、环境、音乐各自的分贝调整
sources.json              文献题名、作者或机构、定位和链接
desk/en.json              分镜台与分镜、文献索引共用的英文译文
local/                    个人有权使用的素材，默认忽略
build/                    按程序构造的场景、纹理、环境和编译结果
cache/                    每镜独立的媒体与校验回执
renders/                  面向剪辑和观看的文件
```

原始时钟始于第 0 帧。`dragon` 是第 64 镜，原始入点 9,816 帧，即 06:49:00。这个时码按「分、秒、帧」书写。其 168 帧编号为 0 到 167。`start=12, end=108` 取第 12 至第 107 帧，共 96 帧。画面每帧对应 2,000 个 48 kHz 音频采样点。

调整放映顺序请写独立剪辑单。原始 `anchor`、`slot`、`frames` 以及 `camera.csv` 内的工序时钟将继续定位构件、图解和模拟事件。剪辑单可以重复引用同一镜头。

## 先做一份试剪

下面写作 `edits/lantern.json`。代号使用小写英文字母开头，可加数字、连字符和下划线。

```json
{
  "title": "仰看明镜",
  "sequence": [
    {"shot": "boards", "start": 28, "end": 82},
    {"shot": "bird", "start": 12, "end": 106},
    {"shot": "dragon", "start": 27, "end": 155}
  ]
}
```

```sh
python3 tt.py demo
python3 tt.py list edit:lantern
python3 tt.py cut edit:lantern --bare -o renders/lantern.mp4
python3 tt.py srt edit:lantern -o renders/lantern.srt
```

剪辑表也可写 `{"chapter":"well"}` 引用一整章。命令行选择器支持 `64`、`61-66`、`chapter:well`、`edit:film` 及逗号组合。`list --json` 输出每段落在新版时间线中的位置。

`--bare` 保留调色，省去图文、档案影像和片尾字卡，同时输出独立 SRT。已有全镜的画面直接复制码流。被裁短的区间重新编码以确保帧准确。音频在 PCM 域按采样点裁剪、拼接，最后编码 AAC。全部视频包和章节时刻核对通过后才会替换输出。

## 使用离线分镜台

运行 `python3 tt.py desk`，双击 `renders/index.html`。首次打开时跟随浏览器语言，顶部可选「English」或「简体中文」。浏览器允许本地存储时会记住选择。

1. 在「分镜」搜「龙须」或 `dragon whiskers`，点第 64 镜。打开「逐镜校注」查看解说、复原说明和出处。导出的字幕与角注 JSON 保留中文原稿。
2. 在「剪辑单」填入点 `12`、出点 `108`，点「加入选段」。也可以点「选入剪辑单」加入整镜。同一镜可以重复加入，导入的选段会追加到队尾，用箭头调整顺序。
3. 点「导出」，将 `review.json` 放到 `edits/`。只选第 57、64、65 镜时，先运行 `python3 tt.py demo`，再运行 `python3 tt.py cut edit:review --bare -o renders/review.mp4`。其他镜头需另备对应缓存。
4. 点「记一笔」把意见记在当前帧。切换语言会保留操作进度，刷新或关闭页面会清空选段和笔记，请先分别导出剪辑单和 Markdown 笔记。

静帧模式可选时码，图片固定。「选取影片」需要与原始时码一致的 600 秒本机影片。11 分钟发行版和短样片的时码不匹配。空格播放或暂停，左右键逐帧，方向键上下换镜。I/O 标记首尾帧，L 循环，N 记笔记，F 全屏，M 静音。

## 只修字幕或出处

1. 按[场景手册](SCENE.md)安装图文依赖及小米 MiSans。`python3 tt.py demo --text -o renders/text.mp4` 会使用同一批底片。
2. 运行 `python3 tt.py new dragon dragon-study`。已有此目录就直接使用。选择 `shots/dragon-study/text.json`，编辑对应行。`citation` 的三行依次写机构或作者、篇名与具体位置、事实口径或推定说明。
3. 在合适帧上打样，再只重做图文。对照原始帧、留白和下方字幕，确认角注在亮底和暗底都清晰。

```sh
python3 tt.py check
python3 tt.py proof dragon-study -f 44 -o renders/note.png
python3 tt.py plan dragon-study --json
python3 tt.py render dragon-study --layer picture
python3 tt.py cut dragon-study -o renders/dragon-study.mp4
```

`shot.json` 中的 `sources` 指向 `sources.json`。持续维护时请同步检查角注、文字和旁白，新的配音应当跟着新稿一起放入本机素材目录。更改文献链接本身无需改画面。`text.json` 的 `graphics` 控制测线与图解。片头片尾和档案画面的逻辑在 `src/captions.py`。

## 替换声音

在 `local/audio/dragon-study/` 下放置自己的录音。每层支持 WAV 或 FLAC，同名同时存在时优先 WAV。衍生镜按层继承原镜录音，缺少的层为静音。

| 文件主名 | 音源 | 电平字段 |
|---|---|---|
| `voice` | 旁白 | `voice_db` |
| `ambience` | 现场、动作或拟音 | `ambience_db` |
| `music` | 已获授权的音乐剪辑 | `music_db` |

使用单声道或双声道。建议 48 kHz，并按分镜原长准备。短录音尾端补静音，过长会报告错误。音量参数是相对分贝，0 表示原电平。工程不会依据文稿联网生成声音。跨镜延续的声音宜先在总线上剪好，再按每镜的整帧边界分开。

```sh
python3 tt.py plan dragon-study --bare
python3 tt.py render dragon-study --bare --layer sound
python3 tt.py cut dragon-study --bare -o renders/sound-check.mp4
```

## 使用自己的渲染器

可以把 Blender、其他三维工具或摄影制作的单镜放到独立版本中。先用 `new` 派生版本。片源需为恒定 24 fps、16∶9、与当前镜头等长的 SDR 视频，宽度可取 320、640、960、1280、1920、3840。输入支持 MOV、MP4 和 MKV，导入只取首条视频，音频另按上一节处理。

```sh
python3 tt.py import-plate dragon-study my-render.mov
python3 tt.py plan dragon-study -w 1920 --bare
python3 tt.py render dragon-study -w 1920 --bare
python3 tt.py cut dragon-study -w 1920 --bare -o renders/mine.mp4
```

这里假设输入为 1920 × 1080。已调色的画面可将 `scene.json` 中的 `grade` 改为 `"off"`。外部片源保存到 `local/plates/1920/dragon-study.mkv`，不修改三维源数据。重新导入已有文件需明确给出 `--replace`。外部底片优先于程序摄影，移走该文件即可恢复。图解投影仍按本镜机位计算，若改了摄影机，请同步对应参数或关掉不适用的测线。

## 检查缓存

```sh
python3 tt.py plan edit:film -w 3840 --dirty --deep
python3 tt.py render 64 --layer picture -w 3840
python3 tt.py cut edit:film -w 3840 -o renders/new-film.mp4
```

以上以已有 4K 缓存为前提。公开示例的宽度是 960。`cut` 默认只读有效缓存。加 `--build` 才会为缺失或已变更的镜头调用构建，整片计算量很大。

- `cache/3840/dragon/{plate.mkv,picture.mp4,bare.mp4}` 分别存调色前 RGB、图文成品、无字画面。`cache/pcm/dragon/sound.wav` 独立于分辨率。
- 每份媒体旁有同主名 JSON，记录输入指纹、字节数和内容散列。常规判断读取输入和文件长度，`--deep` 同时复核缓存内容。中断后重新运行 `plan`，没有完整回执的文件不会被当作可复用结果。
- 局部补片只对机位变化启用。共享几何、渲染器、天空或本镜的构件修订变化会使相关三维底片失效。用 `plan` 先检查范围。更换编码器版本导致补片头信息不一致时，可对单镜运行 `render dragon-study --force`。
- 多位贡献者宜在独立工作副本中生产，合并源文件和剪辑单。避免两个进程同时覆盖同一缓存或同时构建同一份公共场景。

## 交给剪辑软件

```sh
python3 -m pip install -r requirements-otio.txt
python3 tt.py timeline edit:workbench --bare -o renders/workbench.otio
python3 tt.py vse edit:workbench --bare -o renders/workbench.blend
```

两者都引用相对路径。搬家时保留工程根目录下的 `cache/` 与 `renders/` 的相对位置。OpenTimelineIO 带一条画面轨、一条混音轨、对白标记和分镜元数据。Blender 5.3 剪辑工程包含原生视频条、音频条与定位标记。`vse` 和 `blender` 分别处理时间线与三维构件。交换文件由剪辑单导出，外部编辑不会自行写回源文件。

### 独立交付三个声部

```sh
python3 tt.py timeline edit:workbench --bare --stems -o renders/score.otio
python3 tt.py vse edit:workbench --bare --stems -o renders/score.blend
```

加 `--stems` 后得到画面、旁白、环境与拟音、配乐四轨。脚本按 `mix.json` 的各轨电平生成双声道 48 kHz、24 位 PCM，单声道居中，缺声部补等长静音。文件放在 `cache/stems/镜头代号/`。换录音或调某一轨的电平后再次导出，旧的分轨文件会保留，方便回到旧版时间线。建议每次另取工程名。

分轨导出不叠加已有混音，也不经过总线限幅。增加电平时先看峰值，避免单轨削波或多轨叠加过载。只需完整混音时省略 `--stems`。

Blender 剪辑工程从第 **0** 帧起，三维母场景从第 **1** 帧起。原始第 64 镜在剪辑台的帧区间是 `[9816,9984)`，三维场景中是第 9817 至 9984 帧。拆镜后按 `镜头ID`、镜内帧和剪辑单里的入出点对应。

若用 Blender 5.3 独立混出 WAV，实测短片末尾可能补齐到 1024 采样点的整数倍。用成片帧数乘 2000 核对每声道的样点，按精确时长取用。例如 257 帧只取前 514000 个采样。`tt.py cut` 直接在整帧边界拼接分镜混音，并检查时间戳。

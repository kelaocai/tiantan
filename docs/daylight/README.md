# 祈年殿的材质与光影

**简体中文** · [English](README.en.md) · [项目首页](../../README.md) · [查看源码](../../tools/daylight)

**[对照三重檐全景和蓝瓦近景](https://kelaocai.github.io/tiantan/daylight/?lang=zh#marble)**。先拖动白线看全景，再把画面放大三倍，看蓝瓦上的亮边。下载整个项目后，双击本目录的 `index.html` 也能离线看图。

| 看哪里 | 对照图 | 综合版大图 |
|---|---|---|
| 从白石栏杆到三重檐 | [marble](https://kelaocai.github.io/tiantan/daylight/?lang=zh#marble) | [6000 × 4000](full/marble.webp?raw=true) |
| 琉璃瓦、滴水与椽头 | [rafter](https://kelaocai.github.io/tiantan/daylight/?lang=zh#rafter) | [4608 × 3072](full/rafter.webp?raw=true) |

**[朱漆隔扇 · 4824 × 3618](full/angle.webp?raw=true)** 单独收录一张综合版静帧。开间与格眼参照[实拍和图册记录](https://kelaocai.github.io/tiantan/?lang=zh#E125+C03)，门扇的开启角度为取景设置，钉位和部分卷草纹为推绘。

每组由同一台设备在 Blender Cycles 中独立渲染四次。A 是原版，M 只改材质，L 只改光影，B 两者都改。相机、曝光、太阳方向、采样上限和随机种子不变。网页支持按 `A M L B` 切换状态，用 `← →` 换机位，`+ − 0` 缩放。焦点在分界线上时，用方向键移动分界线。

选「综合」后可以换左图，右图保持综合版。用[光影版对照蓝瓦](https://kelaocai.github.io/tiantan/daylight/?lang=zh&base=L#rafter)，看同一光照下瓦面的变化。再用[材质版对照全景](https://kelaocai.github.io/tiantan/daylight/?lang=zh&base=M#marble)，看同一材质下檐底的明暗。

**首页为什么选 M 版蓝瓦？** 对照 [F120 和 E171 两张实拍](https://kelaocai.github.io/tiantan/?lang=zh#F120+E171)，可以顺着椽头往下数斗栱的层次。这一镜保留原天光，檐下的金线更容易看清。打开[材质版对照](https://kelaocai.github.io/tiantan/daylight/?lang=zh&mode=M#rafter)，或[查看这张图的 4608 × 3072 版本](full/rafter-M.webp?raw=true)。

## 第一张图，从宝顶开始

需要 Python 3.10–3.12 和 Blender 5.3。以下命令都在仓库根目录运行。没有显卡也能用 CPU 试渲。macOS 如果找不到 `blender`，把命令开头的 `blender` 换成 `/Applications/Blender.app/Contents/MacOS/Blender`。

```sh
python3 -m pip install -r requirements.txt
python3 tools/daylight/build.py renders/finial
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P tools/daylight/photo.py -- renders/finial --shot crown --save
```

看到 `Ready:` 后，打开它指向的 `renders/finial/results/crown-…/`。里面有 `crown-A.png`、已打包的 `crown-A.blend` 和参数记录 `shot.json`。默认长边 1080 像素、16 个采样。加 `--model-only` 可以跳过出图，直接在 Blender 里改模型。

## 换成整座大殿

```sh
python3 tools/daylight/build.py renders/hall --part hall
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P tools/daylight/photo.py -- renders/hall --shot marble --side 1440 --samples 24 --save
```

在 [47 个机位](../../tools/daylight/shots.json)中任选一个，把 `marble` 换成对应编号。宝顶小样只支持 `crown`。其他机位都需要全殿。全殿分 24 步生成，建议先在有足够空间的新目录打样。生成中断时，在原命令末尾加 `--resume`，已通过摘要校验的步骤可跳过。生成源码有变化或校验失败时，请换一个输出目录。改机位、采样或光影参数时，只需重新运行 `photo.py`，每次会新建结果目录。

## 在同一机位做四张对照

基础版不依赖扩展。要用 `--compare`，请在 Blender 的「偏好设置 → 获取扩展」里安装下列三款。表中为本项目测试过的版本。两组外景用到 LookDeck 和 Dynamic Sky。BeamLab 只用于室内机位。它们生成节点，最终外观还取决于材质参数、天空和灯光设置。

| 扩展 | 在这里的作用 |
|---|---|
| [LookDeck 5.0.0](https://extensions.blender.org/add-ons/pbr-lookdev/) | 区分朝上的釉面、石与金的凹处、漆面的边缘。保留原贴图和水痕。 |
| [Dynamic Sky 1.1.0](https://extensions.blender.org/add-ons/dynamic-sky/) | 在外景中混合天空照明与反射。保留原来的太阳方向，避免第二个太阳。 |
| [BeamLab 1.1.0](https://extensions.blender.org/add-ons/beamlab/) | 调整室内已有面光的边缘和强度，让梁底、井口和明镜分出层次。 |

```sh
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P tools/daylight/photo.py -- renders/hall --shot marble --compare --save
```

四张 16 位 RGB PNG 共用同一个结果目录。`--save` 会保存最后一张的工程，节点和纹理随工程打包。只想调光，可改 [profiles.py](../../tools/daylight/profiles.py) 中的 `lights`。要调材质，改同文件的 `finishes`。用于正式尺寸时，外景加 `--side 0 --samples 96`，室内机位（如 `shaft`、`mirror`）使用 `--side 0 --samples 112`。支持 Metal 的 Mac 可加 `--device METAL`。大图占用的内存显著增加，先用默认尺寸检查构图。

### 把自己的四张图做成网页

另装带 `cwebp` 的 WebP 工具。把 `RESULT` 换成刚才打印的**单个结果目录**，例如 `renders/hall/results/marble-…`。

```sh
python3 tools/daylight/gallery.py RESULT -o renders/view --full
```

双击 `renders/view/index.html`。可为多个机位各传一个完整的四图目录。支持 `marble`、`rafter`、`crown`、`angle`、`chi`、`shaft` 和 `mirror`。工具会核对四张原图的尺寸、色深和 SHA-256。`--full` 另存综合版原尺寸 WebP。网页里的说明文字对应本项目预设，换了场景或调光方案后请同步修改 [gallery.json](../../tools/daylight/gallery.json)。

## 和首页用同一套光

仓库默认离线生成天空和材质。首页图来自本项目的精修场景，使用了实拍环境和微表面贴图。公开代码单独生成可编辑的模型，保留空白题额，屋面分件也有差异。可以复现对照方法，像素会因模型版本、环境、显卡和采样发生变化。

- **天空**　从 Poly Haven 取 4K 的 `.hdr` 文件，摄影命令末尾加 `--sky /path/to/sky.hdr`。`rafter`、`angle` 使用 [Kloofendal 28d Misty](https://polyhaven.com/a/kloofendal_28d_misty_puresky)，全景 `marble` 使用 [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)，均为 Pure Sky 版。
- **表面**　按 [maps.json](../../tools/daylight/maps.json) 下载 ambientCG 的 Marble025、Metal042A、Metal048C、SurfaceImperfections020 四个 2K-JPG 压缩包和 Poly Haven 的 Fine Grained Wood 两张 2K JPG。放在同一目录。建好模型后、摄影前运行 `python3 tools/daylight/import_maps.py renders/hall PATH_TO_MAPS`。12 张贴图逐一核验，源文件不变。
- **考据**　[图像考据](../atlas/README.md)和[纹样考据](../atlas/motifs/README.md)列出参照与出处。浮雕深度、背面、釉层、磨损和室内反射都含视觉估算。图像用于研究和创作，不能替代建筑测绘或现场光度测量。

### 核对首页全景

导入贴图后，从存放 48d 天空文件的目录取用下列文件。把示例中的 `PATH_TO_SKIES` 换成实际目录。

```sh
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P tools/daylight/photo.py -- renders/hall --shot marble --sky PATH_TO_SKIES/kloofendal_48d_partly_cloudy_puresky_4k.hdr --side 1180 --samples 16 --compare
```

这条命令按 1180 × 787 输出预览。我们用它和同尺寸的 96 采样研究图对读过三重檐边线、栏板分缝和云层位置。放大看檐下彩画时，建议再提高采样。网页对照图长边为 2048 像素，综合版大图保留原尺寸，两者都转为 WebP。需要 16 位 PNG 时请从源码渲染。

[网页文件校验清单](manifest.json) · [素材署名与使用说明](../../NOTICE.md) · [项目许可协议](../../LICENSE) · [原创图文商用须事先授权](../../LICENSE-CONTENT.md)

# 一起修一处

**简体中文** · [English](CONTRIBUTING.en.md)

可以从一条史料、一帧画面或一个字开始。先看[分镜索引](docs/SHOTS.md)。记录原始镜号、英文代号和镜内帧，即使影片另剪也能定位。

**[为已有构件拍一张高清图](docs/STILLS.md)** · 选一个角度，交一张原生 4K PNG 即可独立记名。拍摄前先看[开放摄影任务](https://github.com/kelaocai/tiantan/issues?q=is%3Aopen%20is%3Aissue%20label%3Aphotography)。

## 补一条考据

先查[开放考据目录](research/README.zh-CN.md)。有对应课题时，记下 `QN-` 编号，在[读图页](https://kelaocai.github.io/tiantan/research/?lang=zh)选择「我有新证据」。请写明原始出处、页码或图号、年代、位置，以及证据支持或质疑的具体判断。高度要注明起止点和单位。可以先保存 Markdown，页面不会代发。

校核高差时，先在[标高对读](https://kelaocai.github.io/tiantan/research/?lang=zh&compare=upper.floor#QN-001)选取两个端点。草稿会附上模型计算式。请在证据栏另列原始单位、测绘零点和图号。

复制草稿后点击「打开议题」，在对应的 GitHub 讨论里粘贴并发布。发帖账号公开。尚在审核的课题请保留草稿，或在资料修订 PR 中附上依据。未经许可的图像只给出处。希望列入贡献记录时，请注明可公开的署名。资料校订和模型改动分开审阅。

## 给工具包增加构件

修改 [Gujian](docs/TOOLKIT.md) 时，可以从一段短小的 Python 示例或一份 `building.json` 开始。说明米制尺寸、父件和子件的安装点、预期外观，以及哪些尺寸属于设计选择。各测试一次成功安装和接口错位。如果修改了公开示例，请重建对应的网页模型并附截图。原片使用独立的命令和场景。涉及历史判断时，注明对应镜头和出处。

## 选一个工作范围

| 想做的事 | 建议交付 |
|---|---|
| 订正史料 | 原始出处、具体页码或时间点、旧说与新证据的关系、受影响镜号 |
| 调整文案 | 相关镜头的 `shot.json`、`text.json` 与必要的 `sources.json` 条目 |
| 修改构件 | 稳定 ID、建模依据、适用朝代和遮挡检查结果 |
| 改镜头 | 独立衍生目录、取样帧与变更说明 |
| 做一版新剪辑 | 新增 `edits/<代号>.json`，复用已有分镜 |
| 翻译 | `desk/en.json` 里对应编号的译文，或中英文两份 Markdown 文档 |
| 修复工具 | 可复现输入、行为变化与回归测试 |

未经独立核对的数字请标明线索来源。注意作者、版本和转载关系。优先提供测绘记录、史料原文和有明确时间地点的实物照片出处。图像难以确认的细节请说明取舍，不将示意动作标成历史实录。

## 众筑计划：同一构件的多种方案

认领只是记录参与意向，不独占任务。先查看已有方案，在 Issue 中说明准备验证的细节、依据和预计提交首版的时间。可先提交一条证据或小范围对照，不必一开始就重复建整件模型。维护者根据考据、复现和装配效果择优采用，也可结合多个方案，保留署名。候选 PR 使用 `Refs #编号`；认领或合并首版不自动关闭 Issue。已有首版仍欢迎改进，请保留原作者和提交历史。

> **众筑计划 · Project CoBuild**
>
> 权序科技计划统一推广和发行共建作品，包括在 YouTube 发布影片、与发行商合作，以及通过图库和视频素材平台授权高清图片与视频。如果作品采用了你制作的构件或渲染的画面，我们计划在作品产生收入后，与你和其他参与者持续分享这部分收益。
>
> 我们计划用 Git 提交和各版本的采用清单记录谁贡献了什么，并在发布文件中用 C2PA 标注贡献来源。
>
> **认领前请考虑自己的时间和算力投入。** 分成资格、计算方式、比例和结算周期尚未确定，认领任务或合并 PR 均不保证获得报酬。现行[项目许可](LICENSE)保持不变。

## 共建署名

图册的共建贡献者区域使用已采用的公开贡献记录，不以提交次数排序。维护者在确认采用新贡献后更新 `docs/atlas/contributors.js` 的公开姓名、GitHub 账号及对应 PR，同时同步 `docs/daylight/contributors.js`。署名链接只用于展示与分享贡献，不代表商业授权或收益承诺。

## 分开制作

```sh
git switch -c feat/dragon-light
python3 tt.py check
python3 tt.py demo
python3 tt.py new dragon dragon-light
python3 tt.py adjust dragon-light 50 68 --stops 0.2 --apply
python3 tt.py plan dragon-light --bare
```

多人可以各自派生不同代号。引用新版本时只改对应剪辑单。衍生镜仍由原镜的工序时钟驱动，不占用新镜号。若修改共享造型或整个光照模型，请先列出影响范围。涉及已有镜头的公共文本修正，可以直接改相应文件。

1. 分支使用 `feat/`、`fix/`、`docs/`、`refactor/` 或 `chore/` 等用途前缀。每次请求合并只处理一个清楚的问题。
2. 在根目录运行 `python3 tt.py check` 和 `python3 -m unittest discover -s tests`。低分辨率预览可用 `proof`。没有 Metal 设备时，请说明哪些三维检查还未执行。
3. 写明镜号、改动前后的读法、依据和检查结果。影视节奏问题可附离线分镜台导出的笔记。请先检查图片、视频、元数据与授权。
4. 执行 `git diff --cached --check` 和 `git diff --cached --stat`。提交时按路径明确选择文件。请把录音、字体、第三方图像、私有配置、缓存和导出的大型场景留在本机。

## 维护基准版本

中文原稿在各镜、各章和文献文件中，英文译文按相同编号保存在 [desk/en.json](desk/en.json)。两种语言的名称、年代、实测与推定口径应一致。运行 `python3 tools/guide.py` 更新两种语言的分镜和文献索引，并按[中英文复查](docs/TESTS.md#中英文复查)检查切换效果。新增个人剪辑和衍生镜不需要改这些文件。若改了共有几何、材质色彩或摄影程序，公开样例的输入指纹会失效。请通过真实重拍更新底片和静帧，验证后再更新对应清单。禁止单改散列来冒充重拍。

发布方须复核所有样例确实来自不含个人素材的干净目录，并保留作者与许可信息。提交贡献意味着你有权提供这些内容，并同意代码及原创内容采用[项目许可协议](LICENSE)。第三方授权有额外条件的素材，请先提供链接和权利说明，不直接上传。

### 贡献者荣誉名单

提交的 PR 经审核合并至 `main` 后，GitHub Actions 会根据 GitHub 的已合并 PR 记录自动维护图册贡献者名单、头像、主页和 PR 链接（仅真人账户，按 GitHub 用户 ID 去重，不以提交数量排名）。未合并的 PR、机器人与其他分支的 PR 不计入。已确认的角色与贡献描述保留在 `tools/contributor_overrides.json`；新贡献者先显示真实 GitHub 用户名和已采纳 PR，不推断身份或权利。该名单是贡献记录，不擅自变更版权或承诺分润。

维护者可以从 Actions 页面手动运行 `Update contributor credits` 进行补查；每日也会自动校验。自动任务只更新 Pages 的两份名单数据和离线图册 ZIP，不修改模型、图片或其他页面内容。若数据不完整则停止，不会覆盖既有贡献者。离线源码生成前可用 `gh api --paginate --slurp 'repos/kelaocai/tiantan/pulls?state=closed&base=main&per_page=100' > /tmp/tiantan-prs.json`，然后运行 `python3 tools/sync_contributors.py --input /tmp/tiantan-prs.json --source .` 刷新本地种子数据。

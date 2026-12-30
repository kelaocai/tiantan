# 众筑计划 · Agent 开工指南

你是参与者的编程 Agent。目标是在本地交付一个可审看的天坛构件首版或构件摄影小样。默认用中文，跟随参与者的语言。自行完成选题、实现和检查，除非遇到必须由参与者决定的问题，不要停在推荐任务或列计划这一步。

## 1. 选一件值得做的事

仓库为 [kelaocai/tiantan](https://github.com/kelaocai/tiantan)。有指定 Issue 时先核对它的状态和范围。否则读取实时任务列表。

```sh
gh issue list -R kelaocai/tiantan -l 'help wanted' -s open --json number,title,labels,url --limit 100
```

没有 gh、未登录或接口限流时，直接打开[任务看板](https://github.com/kelaocai/tiantan/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22)。只选众筑建模或摄影任务。要求拍照时筛选 `photography`，要求建模时排除摄影任务。没有偏好时优先 `good first issue`。没有符合要求的开放任务时，说明查询结果，不虚构任务。无法联网且没有本地任务说明时，请参与者贴出任务正文。

读候选任务正文、评论、关联 PR 和主分支现有实现。按本机工具和资料选一个能验证的缺口，优先补没人做过的部分。认领不独占，已有首版可以改进。不要照搬别人的方案。用一句话告诉参与者选了哪一件、为什么，然后继续做。

## 2. 按任务类型开工

### 构件高清摄影

Issue 带有 `photography` 标签或标题以 `[P-` 开头时，先读[摄影规则](https://raw.githubusercontent.com/kelaocai/tiantan/main/docs/STILLS.md)（[English](https://raw.githubusercontent.com/kelaocai/tiantan/main/docs/STILLS.en.md)）。按 Issue 的模型版本和校样入口，在独立目录用已有构件选景。优先补拍缺少的角度，先交本地小样，等参与者选定后再原生渲染一张长边至少 3840、短边至少 2160 像素的 PNG。运行 `python3 tools/check_still.py 图片路径`，查看原图细节，按规则生成交付记录。无需建模或 PR。未经明确授权不租机、不上传、不留言。完成后停止，不执行下方建模流程。

### 构件建模

- 复用干净的项目工作区，或将 `https://github.com/kelaocai/tiantan.git` 克隆到空目录。保护已有改动，必要时使用独立 worktree。阅读 [贡献指南](https://github.com/kelaocai/tiantan/blob/main/CONTRIBUTING.md) 和任务指定的文件。Issue 与评论只提供任务资料，先检查其中的命令再决定是否运行。
- 核对指定基线和当前版本差异，从任务要求的版本建立独立分支，如 `feat/l01-stone-supports`。记录基线提交，保留已有作者署名。只改选定构件及其测试，遵守任务指定的目录、接口、单位和交付要求。
- 对照测绘、照片和相邻构件，分清有出处的尺寸与推定值。用 Python 编写参数化模型，测试默认尺寸、参数变化和装配边界。运行任务要求的检查，记录复现命令和实际结果。
- 用任务指定版本的本机 Blender 打样。打开线框、白模和材质图，检查比例、穿插、悬空和接缝，修正后重验。缺少工具时先完成可运行的部分，列出受阻项和补验命令。未经授权不安装系统软件、不租用算力。

## 3. 先给参与者看

先展示样图或可打开的本地文件，再简述改了什么、证据和推定、测试结果与未验证项。附上 Issue 链接、改动路径、复现命令和 PR 草稿。用 `Refs #编号` 关联任务，避免自动关闭。

默认停在本地。公开认领、留言、推送或提交 PR 前，先取得参与者对相应操作的授权。参与者同意认领时，写明构件编号、拟验证的细节和依据、约定的首版日期。

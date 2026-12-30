# Sculta experiment · G02 柱础建模与双层审核试验

**Independent proof, not a G02 contribution or a replacement for the historical model.**
独立试验，不认领 G02、不改正式构件、不改影片、不代替史料考证或项目验收。

## Reproduce / 复现

Requires Python 3.10+, Node.js 18+ and Blender. The first run retrieves the pinned
MIT-licensed [sculta-3d@0.6.0](https://www.npmjs.com/package/sculta-3d/v/0.6.0)
package via npm; there is no global install or MCP configuration. Blender is
used only for independent GLB import and verification, not for Sculta modeling.
Run trusted repository code and review external dependencies before use. This is
a **manual** proof, not a workflow executing code from untrusted pull requests.

需要 Python 3.10+、Node.js 18+ 与 Blender。首次运行 npm 会下载固定版本，
不做全局安装或 MCP 配置。命令默认在临时目录生成全部文件；无需 GPU 渲染。

```sh
python3 tools/proofs/sculta-g02/run.py
# macOS with Blender.app:
python3 tools/proofs/sculta-g02/run.py --blender /Applications/Blender.app/Contents/MacOS/Blender
```

Use `--output /path/to/new-directory` to retain the generated Sculta scripts,
GLBs, Sculta JSON observations/lint reports, PNG preview, editable Blender file,
timing data and `assembly-report.json`. Use a new or empty directory; generated
files are not committed to the repository. No project integration or external
PR execution is performed.

## Baseline & uncertainties / 基准与证据边界

[G02 Issue #21](https://github.com/kelaocai/tiantan/issues/21)
and [pinned siteplan.py](https://github.com/kelaocai/tiantan/blob/80861e5ba1288e75ac21ffeb55c2f187afe9303d/src/siteplan.py#L37-L41):
local metre coordinates, X east, Y north, Z up. Shaft/base radii 0.253/0.39 m,
base height 0.26 m, column axes X=±2.95 and Y=−5.44 m. These are model-fit
parameters rather than independent survey measurements.

The baseline platform top is approximately 0.5905 m. Earlier simple cylinders
start at 0.582 m (base) and 0.572 m (shaft), meaning the scene intentionally
contains overlapping primitives. The trial instead uses a flush bearing plane
at 0.8505 m, a 0.9 m lower shaft segment and a demonstrative lathed stone profile.
These values/shape choices are **not a historical correction**. The global
translation (0, −85.66, 0.036) is not applied.

模型试装采用原柱半径 0.253、原础半径 0.39、础高 0.26 米和两柱的局部坐标
X=±2.95、Y=−5.44 米。台面取原模型近似值 0.5905 米，试验中采用无重叠承托
面、0.9 米截取柱段及示意性石础轮廓，不宣称为实测数据。与真实场景尚未合装。

## Actual results / 实测结果

| Input | Sculta strict + lint | Independent Blender assembly gate |
|---|---|---|
| Correct sample / 正确 | PASS (4 watertight solids; 2 flush contacts) | PASS |
| Wrong parent + north side / 父件及位置错 | PASS | REJECT: PARENT, Y_CENTER |
| 1/10 scale / 缩小十倍 | PASS | REJECT: DIAMETER, BASE_HEIGHT, SHAFT_HEIGHT, JOINT_HEIGHT |

The standalone generator and the independent verifier were run with Sculta
0.6.0, Node 22.17.0 and **Blender 5.3.0 on macOS**. Each eval exported GLB in
0.77–0.80 s wall-clock after the package was available; lint took 0.73–0.86 s.
Blender imported and checked three files and saved the correct file in 2.64 s
including startup. On a separate Linux proof, Node 24.24.0 with Blender 4.3.2
also gave the same three pass/reject outcomes. These are small-sample
measurements, not an AI token or production speed comparison. The tolerance of
0.05 mm is for numerical checks only, not field measurement accuracy.

三组都通过 Sculta 的封闭网格及接触检查。正确样本导入后通过世界坐标、尺寸、
安装点与组层级的独立检查；两个对照样本均被准确拒绝。Mac 实测每组生成+导出
GLB 约 0.8 秒，三组 Blender 导入/审核并保存正确工程共 2.64 秒（含启动）。
未测复杂古建、整片渲染或 AI 编写效率。

## Decision / 建议

Sculta is a promising optional first-stage geometry checker and compact
parametric modeling aid. It **cannot establish historical accuracy, identify
the requested building by itself, or approve a contribution**. Keep the
existing repository tests, task-specific interfaces and human visual/source
review. This demonstration uses independent checks against G02's local
parameters; the checked GLB is not converted into the project's native Mesh
API. A future generic review workflow should use trusted manifests, safe
isolated runners, and separately test open decorative surfaces.

Sculta 适合第一道几何筛选；第二道必须检查可信任务清单、尺寸、父件、坐标、
连接面，之后仍需要考据和视觉审核。不会在此 PR 中启用 CI、改变分支保护、
运行外部贡献者代码、自动批准 PR 或替换现有 Mesh 接口。

Upstream docs: [CLI](https://github.com/wrong-nebula/sculta/blob/main/docs/reference/cli.md),
[units and mesh processing](https://github.com/wrong-nebula/sculta/blob/main/docs/how-to/units-and-mesh-processing.md).

## Repository checks / 仓库检查

`python3 tt.py check` passed (91 shots). The existing suite ran 121 tests:
120 passed and one failed, `test_gujian_cli.ProjectTests.test_embedded_preview_has_own_geometry_and_safe_title`
(embedded preview license-text assertion). The same failure was reproduced on
the unchanged base commit with this entire proof directory removed. No attempt
was made to fix the unrelated license/preview failure in this experiment.

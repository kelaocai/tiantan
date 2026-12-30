# G06 · 祈年门明间朱门

[众筑计划 #29](https://github.com/kelaocai/tiantan/issues/29) · 首版作者 [elevenwd](https://github.com/elevenwd) · 分支 `feat/gate-leaves`。沿用首版路径，独立校样不依赖其他构件 PR。基准 [0872faf](https://github.com/kelaocai/tiantan/tree/0872fafde36e8a18f8366ea64a32f90316cddc34)。未修改共享函数、合装入口或原片。

| Issue 建议 | 首版及本次实际路径 |
| --- | --- |
| `src/parts_g06.py` | [src/parts_gate_door.py](../../../src/parts_gate_door.py) |
| `tests/test_parts_g06.py` | [tests/test_parts_gate_door.py](../../../tests/test_parts_gate_door.py) |
| `tools/proofs/g06/` | [tools/proofs/gate_door/](./) |

## 定位及尺寸

[祈年门](../../../src/siteplan.py#L145)五开间，模型宽 29.5、深 10.88、高参数 7.22。门心地面为原点，X 东、Y 北、Z 上，除另注均以米计。合装端仅加一次世界平移 (0, −85.66, 0.036)。`build(**params)` 返回项目 `geom.Mesh`，`anchors(**params)` 同参返回门心坐标下的三维安装点。

[图版目录 M06](../../../docs/atlas/QING-REBUILD.md#L29-L36) 按[书页照片](https://mp.weixin.qq.com/s/d2IigO335K_fsxJxx6OWyQ)正文编号。王其亨主编、曹鹏编著《天坛》，2021 年。02 明间剖面、03 侧立面、04 正立面用于辨认明间与两侧柱列。01 是祈年殿，未套用其标高。未核原书页码与测绘零点，未按照片像素定尺，不附第三方图版。

| 依据 | 端点、数值及限制 |
| --- | --- |
| 模型沿用 | [柱列](../../../src/siteplan.py#L35-L39)的明间两柱 X=±2.95、Y=−5.44，柱半径 0.253，础半径 0.39。[台面](../../../src/siteplan.py#L9-L10)顶 Z=0.5905。 |
| 推定 | 南侧明间门洞中心 (0, −5.44)，框内净宽 4.40，台面至上枋下皮 4.55。门框两侧各宽 0.24，门槛高 0.112，门扇厚 0.168。 |
| 推定 | 双轴 X=±2.12，Y=−5.356，门槛顶至上枋下皮 Z=0.7025 至 5.1405。扇底离槛 8 mm、扇顶离枋 12 mm。闭合中缝 20 mm、两边缝各 10 mm。 |
| 待查 | 明间具体安装进深、门轴做法、槛高、启闭方向与实测门洞净宽。 |
| 待查 | 每扇门钉暂取 9×9，门环与吊扣各 1，铺首放射纹 16 瓣、同心圈 3 道、上下角片各 1、每片 2 钉。上枋门簪暂取 4 件。均为设计试排。 |

## 安装与复查

本件只试装南侧明间。与 [G03 边间格扇](https://github.com/kelaocai/tiantan/issues/22) 分开，不改动当前场景的通道。`left/right` 是内框脚，`sill` 为槛底中点，`threshold` 为槛顶，`lintel` 是上枋底，`left_bottom/top` 和 `right_bottom/top` 给出转轴两端。默认关闭，`angle` 以度计，两扇向北开启。

`clearances()` 对含五金的单扇逐顶点求 0° 至 90° 的 X 极值，考虑区间端点和驻点，再按镜像计算分离余量。默认扇间至少 8.33 mm，扇至框约 10 mm，扇至柱身至少 507 mm，至石础至少 370 mm。固定框脚至础至少 120 mm。净空为横向包络下界，不含五金内部的嵌固接触，也未模拟门轴受力。

`front`、`hardware` 为单件正视和五金近景。`closed/open` 为带原柱与槛的立面，`plan/swing/plan_open` 是 0°、55°、90° 平面，去掉上枋以显示门扇及轴线。`sill` 看下轴和槛，`resize` 改为 4.10×4.32、开启 60°。

## 复现

仓库根目录，项目依赖及独立虚拟环境。本地用 Python 3.12.10 和 Blender 5.3.1，Windows 下用 `python` 代替 `python3`。

```sh
python tt.py check
python -m unittest discover -s tests -p "test_parts_gate_door.py" -v
python -m unittest discover -s tests
blender -b --factory-startup --python-exit-code 1 -P tools/proofs/gate_door/preview.py
```

校样在 `renders/gate_door/`。`wire`、`clay`、`material` 使用同一网格与机位。可在末行后追加 `-- --draft --views material resize` 快速复核，或用 `--out` 指定相对于仓库根目录的输出路径。样图附 PR，缓存与导出物不入库。

© 2026 kelaocai 与《天坛营造记》贡献者。基于[原项目](https://github.com/kelaocai/tiantan)的几何工具与色板新增本构件、校样及测试。遵循[项目许可协议 1.0](../../../LICENSE)。

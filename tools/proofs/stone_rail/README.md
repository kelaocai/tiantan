# G05 · 祈年门石栏杆与踏跺收头

[众筑计划 #28](https://github.com/kelaocai/tiantan/issues/28) · 首版作者 [elevenwd](https://github.com/elevenwd) · 分支 `feat/gate-balustrade`。沿用首版路径，独立校样不依赖其他构件 PR。基准 [0872faf](https://github.com/kelaocai/tiantan/tree/0872fafde36e8a18f8366ea64a32f90316cddc34)。未修改共享函数、合装入口或原片。

| Issue 建议 | 首版及本次实际路径 |
| --- | --- |
| `src/parts_g05.py` | [src/parts_stone_rail.py](../../../src/parts_stone_rail.py) |
| `tests/test_parts_g05.py` | [tests/test_parts_stone_rail.py](../../../tests/test_parts_stone_rail.py) |
| `tools/proofs/g05/` | [tools/proofs/stone_rail/](./) |

## 定位及尺寸

[祈年门](../../../src/siteplan.py#L145)五开间，模型宽 29.5、深 10.88、高参数 7.22。门心地面为原点，X 东、Y 北、Z 上，除另注均以米计。合装端仅加一次世界平移 (0, −85.66, 0.036)。`build(**params)` 返回项目 `geom.Mesh`，`anchors(**params)` 同参返回门心坐标下的三维安装点。

[图版目录 M06](../../../docs/atlas/QING-REBUILD.md#L29-L36) 按[书页照片](https://mp.weixin.qq.com/s/d2IigO335K_fsxJxx6OWyQ)正文编号。王其亨主编、曹鹏编著《天坛》，2021 年。02 明间剖面、03 侧立面、04 正立面用于辨认台沿和开口关系。01 是祈年殿，未套用其标高。未核原书页码与测绘零点，未按照片像素定尺，不附第三方图版。

| 依据 | 端点、数值及限制 |
| --- | --- |
| 模型沿用 | [台面](../../../src/siteplan.py#L9-L10)顶 Z=0.51+0.161/2=0.5905，南缘 Y=−7.035，扣 21 mm 倒角后平面始于 −7.014。 |
| 推定 | 中出陛净宽 4.36。开口东界 X=2.18，端柱向东、向北各退 0.17，柱脚中心 (2.35, −6.844, 0.5905)。底座宽 0.296，离开口边和平面南缘各余 22 mm。 |
| 推定 | 标准段两柱轴距 1.86，柱身宽 0.235，栏板两端至柱心各 0.1175，净长 1.625。下枋避开柱脚后长 1.564。由柱脚至柱顶 1.35。 |
| 推定 | 东出陛轴 X=7.915、净宽 3.84，西收头柱心 X=5.825。与中央收头之间用两跨，每跨轴距 1.7375、栏板净长 1.5025。 |
| 待查 | 望柱实测尺寸、盘龙细部、柱脚榫接及真实开口定位。首版保留简化卷云和柱头，未复原盘龙。 |

## 安装与复查

[项目其他石作](../../../src/stone.py#L33-L54)仅供构造对照，未沿用其尺寸。[京报网祈年门段](https://news.bjd.com.cn/2025/06/24/11210505.shtml)记有汉白玉石栏及盘龙望柱。开口参数与 [G07](https://github.com/kelaocai/tiantan/issues/30) 四级兼容试样相配。独立打样用简化踏跺作位置参照，合装时只放真实栏杆。

`left/right` 是两柱底心，`left_top/right_top` 是柱顶，`panel_left/panel_right` 为栏板端点，`bed_left/bed_right` 为底部承托端点，`opening` 是台面开口东界。`between_openings()` 复用中间望柱，只生成三柱两板。斜栏保持柱身竖直，校正底座避让和剪切后的法线。

`front` 标出柱轴距、板长及落座标高，`opening`、`foot` 校核两端开口及柱脚。`resize` 固定首柱、轴距改为 2.24，净长 2.005，仅验证单跨。`raked` 为轴距 1.95、升高 0.63 的独立斜栏试样。未把斜栏叠加到平栏的开口。

## 复现

仓库根目录，项目依赖及独立虚拟环境。本地用 Python 3.12.10 和 Blender 5.3.1，Windows 下用 `python` 代替 `python3`。

```sh
python tt.py check
python -m unittest discover -s tests -p "test_parts_stone_rail.py" -v
python -m unittest discover -s tests
blender -b --factory-startup --python-exit-code 1 -P tools/proofs/stone_rail/preview.py
```

校样在 `renders/stone_rail/`。`wire`、`clay`、`material` 使用同一网格与机位。可在末行后追加 `-- --draft --views material resize` 快速复核，或用 `--out` 指定相对于仓库根目录的输出路径。样图附 PR，缓存与导出物不入库。

© 2026 kelaocai 与《天坛营造记》贡献者。基于[原项目](https://github.com/kelaocai/tiantan)的几何工具与色板新增本构件、校样及测试。遵循[项目许可协议 1.0](../../../LICENSE)。

# G04 · 祈年门南檐琉璃瓦

[众筑计划 #27](https://github.com/kelaocai/tiantan/issues/27) · 首版作者 [elevenwd](https://github.com/elevenwd) · 分支 `feat/gate-tiles`。沿用首版路径，独立校样不依赖其他构件 PR。基准 [0872faf](https://github.com/kelaocai/tiantan/tree/0872fafde36e8a18f8366ea64a32f90316cddc34)。未修改共享函数、合装入口或原片。

| Issue 建议 | 首版及本次实际路径 |
| --- | --- |
| `src/parts_g04.py` | [src/parts_glazed_tiles.py](../../../src/parts_glazed_tiles.py) |
| `tests/test_parts_g04.py` | [tests/test_parts_glazed_tiles.py](../../../tests/test_parts_glazed_tiles.py) |
| `tools/proofs/g04/` | [tools/proofs/glazed_tiles/](./) |

## 定位及尺寸

[祈年门](../../../src/siteplan.py#L145)五开间，模型宽 29.5、深 10.88、高参数 7.22。门心地面为原点，X 东、Y 北、Z 上，除另注均以米计。合装端仅加一次世界平移 (0, −85.66, 0.036)。`build(**params)` 返回项目 `geom.Mesh`，`anchors(**params)` 同参返回门心坐标下的三维安装点。

[图版目录 M06](../../../docs/atlas/QING-REBUILD.md#L29-L36) 按[书页照片](https://mp.weixin.qq.com/s/d2IigO335K_fsxJxx6OWyQ)正文编号。王其亨主编、曹鹏编著《天坛》，2021 年。02 明间剖面、03 侧立面、04 正立面用于辨认坡向与檐口。01 是祈年殿，未套用其标高。未核原书页码与测绘零点，未按照片像素定尺，不附第三方图版。

| 依据 | 端点、数值及限制 |
| --- | --- |
| 模型沿用 | [南坡](../../../src/siteplan.py#L42)半深 10.88/2+1.63=7.07，坡顶增高 7.22×0.419=3.02518，檐基 Z=7.22+0.946=8.166。 |
| 模型沿用 | [举折曲线](../../../src/rect.py#L8-L12)在明间中线的抬升量为 `3.02518 (0.47u + 0.53u^1.71)`，u 从南檐向北按半深归一化。 |
| 推定 | 板瓦左右外缘距 0.318，筒瓦两足外宽 0.180，轴距 0.320。板瓦间 2 mm 排缝由筒瓦覆盖，每边覆盖 89 mm。 |
| 推定 | 沿檐口初始切线量取，瓦首至尾 0.400，相邻瓦首间距 0.350，搭接 0.050。板瓦竖厚 23 mm，筒瓦 21 mm。首尾各削薄，两件间留 0.4 mm 装配余量。 |
| 待查 | 实物瓦号、瓦宽、灰背、瓦当纹样及排水性能。M06 不能据此定尺。 |

## 铺排与复查

`eave` 为 (0, −7.07, 8.166)，`left/right` 是 x=±0.8 的两端筒瓦轴线，`row_j` 为该排起点。`ridge` 沿用首版名，仅指样段上端，默认 (0, −5.64846, 8.55510)，未到实际正脊。默认 5 列、4 排，20 片板瓦、24 片筒瓦、6 件瓦当、5 件滴水。每排复用同一对瓦件。指定 `angle`（弧度）可改为恒坡试片。

沿中线取举折，横向为局部等高近似，未展开翼角。试装时让出对应的[旧坡皮和瓦垄](../../../src/rect.py#L21-L54)，共用屋顶生成函数保持原样。檐枋与瓦底参照只在校样中出现。

`adjacent` 检查相邻两垄，`eave` 和 `side` 看檐头与侧接，`lap` 从两片板瓦中心提取剖线，蓝为下排、红为上排。`slope` 展示九排顺坡样段。`resize` 改为四列六排、节距 0.32、搭接 0.08。测试另在 0.30、0.35、0.38 三种节距上逐列核对搭接端与倒角处的间隙，检查瓦体边界闭合及法线。

## 复现

仓库根目录，项目依赖及独立虚拟环境。本地用 Python 3.12.10 和 Blender 5.3.1，Windows 下用 `python` 代替 `python3`。

```sh
python tt.py check
python -m unittest discover -s tests -p "test_parts_glazed_tiles.py" -v
python -m unittest discover -s tests
blender -b --factory-startup --python-exit-code 1 -P tools/proofs/glazed_tiles/preview.py
```

校样在 `renders/glazed_tiles/`。`wire`、`clay`、`material` 使用同一网格与机位。可在末行后追加 `-- --draft --views material resize` 快速复核，或用 `--out` 指定相对于仓库根目录的输出路径。样图附 PR，缓存与导出物不入库。

© 2026 kelaocai 与《天坛营造记》贡献者。基于[原项目](https://github.com/kelaocai/tiantan)的几何工具与色板新增本构件、校样及测试。遵循[项目许可协议 1.0](../../../LICENSE)。

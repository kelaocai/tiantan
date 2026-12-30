# G07 · 祈年门南面三出陛与御路石

[众筑计划 #30](https://github.com/kelaocai/tiantan/issues/30) · 首版作者 [elevenwd](https://github.com/elevenwd) · 分支 `feat/gate-three-stairs`。沿用首版路径，独立校样不依赖其他构件 PR。基准 [0872faf](https://github.com/kelaocai/tiantan/tree/0872fafde36e8a18f8366ea64a32f90316cddc34)。未修改共享函数、合装入口或原片。

| Issue 建议 | 首版及本次实际路径 |
| --- | --- |
| `src/parts_g07.py` | [src/parts_three_flights.py](../../../src/parts_three_flights.py) |
| `tests/test_parts_g07.py` | [tests/test_parts_three_flights.py](../../../tests/test_parts_three_flights.py) |
| `tools/proofs/g07/` | [tools/proofs/three_flights/](./) |

## 定位及尺寸

[祈年门](../../../src/siteplan.py#L145)五开间，模型宽 29.5、深 10.88、高参数 7.22。门心地面为原点，X 东、Y 北、Z 上，除另注均以米计。合装端仅加一次世界平移 (0, −85.66, 0.036)。`build(**params)` 返回项目 `geom.Mesh`，`anchors(**params)` 同参返回门心坐标下的三维安装点。

[图版目录 M06](../../../docs/atlas/QING-REBUILD.md#L29-L36) 按[书页照片](https://mp.weixin.qq.com/s/d2IigO335K_fsxJxx6OWyQ)正文编号。王其亨主编、曹鹏编著《天坛》，2021 年。02 明间剖面、03 侧立面、04 正立面用于辨认台基及出陛位置。01 是祈年殿，未套用其标高。未核原书页码与测绘零点，未按照片像素定尺，不附第三方图版。

| 依据 | 端点、数值及限制 |
| --- | --- |
| 文献依据 | [《钦定大清会典》卷七十一](https://zh.wikisource.org/zh-hans/欽定大清會典/卷七十一)祈年门条记前后三出陛，各十一级。本件仅研究南面。 |
| 二手资料 | [京报网《天坛一共有多少座丹陛石呢？》祈年门段](https://news.bjd.com.cn/2025/06/24/11210505.shtml)记御路石约宽 1.35、长 4.20，有云纹与海水江崖。暂将长解释为斜长，未核实测端点。 |
| 推定 | 研究台基宽 37，南地坪至台面高 1.92，水平进深约 3.73545。按首版假设的明间与次间宽 9.25、6.58 取侧轴 X=±7.915。 |
| 推定 | 中间两颊内缘距 4.36，扣御路石后每侧步道宽 1.505。两侧出陛各净宽 3.84。颊石各宽 0.34，栏杆端柱轴距开口边 0.17。 |
| 模型沿用 | [南台沿及旧阶](../../../src/siteplan.py#L9-L16)外缘 Y=−7.035，旧阶首端 Y=−8.122。旧顶 Z=4×0.162=0.648，台面 Z=0.51+0.161/2=0.5905。 |
| 待查 | 实测高程、台宽、柱网、御路石长度量法及石作收头。雕纹、磨损和端部涡卷均为程序推演。 |

## 三种独立装配

- `mode="study"` 为首版研究模型，默认十一级，御路石按斜长放样。独立台基只用于参照，不能直接装到现模型。改变台高、级数和斜长时使用此模式。
- `mode="original"` 为现模型高差试装，踏面高出台面 57.5 mm。`mode="flush"` 为齐平试装，每级高 147.625 mm。两者保留旧阶首端和四级，在至南台沿的 1.087 米内等分，级深 0.27175。短斜面仅表示位置，不挤压复制研究版雕纹。
- 两套试装沿用 [G01](https://github.com/kelaocai/tiantan/issues/20) 的台基倒角、首端与原高差对照，替换其单跑布局和原节距。预览只建台基及新阶。合装时跳过南侧四个旧阶盒，不同时添加 G01，北阶不变。三种模式只选一种。

## 安装与复查

`bottom/top` 为御路石两端，`landing` 指台面。`west/center/east` 指三轴。各组左右附 `_left/right` 净边、`_post` 栏杆落点以及 `_0/1/2` 三个斜栏承托点。例如 `center_right_post` 在齐平版为 (2.35, −6.844, 0.5905)，与 [G05](https://github.com/kelaocai/tiantan/issues/28) 首柱相接。平栏柱脚边至开口及台面直边各留 22 mm，图中六个柱头为参照包络。

`assembly`、`plan`、`front`、`section` 为研究版合装、平面、正立面和纵剖。`ramp`、`side` 为御路和侧面。`original/flush` 同机位试装，`compare` 同尺度分列两套标高。剖线由网格相交得到，红色为御路主体，深色为邻接踏面，叠画两条平行剖线。`resize` 改为台高 1.67、十级、斜长 4.10。

## 复现

仓库根目录，项目依赖及独立虚拟环境。本地用 Python 3.12.10 和 Blender 5.3.1，Windows 下用 `python` 代替 `python3`。

```sh
python tt.py check
python -m unittest discover -s tests -p "test_parts_three_flights.py" -v
python -m unittest discover -s tests
blender -b --factory-startup --python-exit-code 1 -P tools/proofs/three_flights/preview.py
```

校样在 `renders/three_flights/`。`wire`、`clay`、`material` 使用同一网格与机位。可在末行后追加 `-- --draft --views material resize` 快速复核，或用 `--out` 指定相对于仓库根目录的输出路径。样图附 PR，缓存与导出物不入库。

© 2026 kelaocai 与《天坛营造记》贡献者。基于[原项目](https://github.com/kelaocai/tiantan)的几何工具与色板新增本构件、校样及测试。遵循[项目许可协议 1.0](../../../LICENSE)。

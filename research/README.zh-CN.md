# 天坛开放考据

[English](README.md) · [古建工具包](../README.zh-CN.md) · [文献目录](../docs/SOURCES.md) · [图像考据](../docs/atlas/README.md)

**一张剖面图能解开这 52 厘米的疑问吗？** 如果图上标有测绘年代和统一的地面零点，就有机会核对从上层坛面到殿坪的实际高差。找到一页原文、辨认一张老照片、复核一次加法，都是可以参与的工作。无需安装 Blender。

[![原片模型的坛面与殿坪标高，左侧放大显示三级踏跺](../docs/images/research-zh.jpg)](https://kelaocai.github.io/tiantan/research/?lang=zh#QN-001)

## 选一个问题

| 读图与讨论 | 要查什么 | 怎样的线索最有用 |
| --- | --- | --- |
| [QN-001](https://kelaocai.github.io/tiantan/research/?lang=zh#QN-001) · [#8](https://github.com/kelaocai/tiantan/issues/8) | 祈年殿前的 52 厘米从哪里来？ | 同时标出坛面、殿前踏跺与柱础的测绘剖面。 |
| [QN-002](https://kelaocai.github.io/tiantan/research/?lang=zh#QN-002) · [#9](https://github.com/kelaocai/tiantan/issues/9) | 圜丘通高是 5.17 米还是 5.71 米？ | 核查 2006 年版《天坛志》第 30–31 页或带标高的测绘记录。 |
| [QN-003](https://kelaocai.github.io/tiantan/research/?lang=zh#QN-003) · [#10](https://github.com/kelaocai/tiantan/issues/10) | 三重檐伸出多远，曲线又该怎么画？ | 标明柱心、椽架标高和最外瓦当的剖面。 |
| [QN-004](https://kelaocai.github.io/tiantan/research/?lang=zh#QN-004) · [#11](https://github.com/kelaocai/tiantan/issues/11) | 一攒斗栱里，哪些尺寸有实据？ | 查验资古建 00000745 的黄签、所在檐层和木样比例。 |
| [QN-005](https://kelaocai.github.io/tiantan/research/?lang=zh#QN-005) · [#12](https://github.com/kelaocai/tiantan/issues/12) | 雨水怎样穿过汉白玉螭首？ | 修缮剖面，或能看到同一处出水口两端的影像。 |
| [QN-006](https://kelaocai.github.io/tiantan/research/?lang=zh#QN-006) · [#13](https://github.com/kelaocai/tiantan/issues/13) | 这张约摄于 1945 年的天花照片拍在哪里？ | 同组底片的原始题记，或能辨认井口和构件关系的另一张照片。 |

## 查原文

每个课题都能点**查原文**。先选一条，按印本页码、影像号或图号找到出处，再点**引用这条补证**。草稿会带上定位、出处链接和待查问题。点**分享这一条**时，自己写的笔记不会带出去。两项操作都能离线完成，打开外部原页需要联网。

- [殿外白石三级](https://kelaocai.github.io/tiantan/research/?lang=zh&entry=steps#QN-001)见于同一张勘查表的两份影印。再看[祈谷坛大阶](https://kelaocai.github.io/tiantan/research/?lang=zh&entry=tiers#QN-001)，两组台阶各在哪里？
- [一笑堂分享的《天坛》第 057 页](../docs/atlas/QING-REBUILD.md#hall-057)有两处可以帮忙核读。右下的[两个标高](https://kelaocai.github.io/tiantan/research/?lang=zh&entry=levels-057#QN-001)分别指哪一层表面？图底的[横向尺寸](https://kelaocai.github.io/tiantan/research/?lang=zh&entry=width-057#QN-003)量到哪里？
- [重建前后，直径变了吗？](https://kelaocai.github.io/tiantan/research/?lang=zh&entry=diameter#QN-003)并排打开两张旧影，找一个两边都能认出的构件，留意拍摄角度的差别。
- [图十八下檐](https://kelaocai.github.io/tiantan/research/?lang=zh&entry=lower#QN-004)从右起第 4 栏读到第 5 栏。[故宫文物号](https://kelaocai.github.io/tiantan/research/?lang=zh&entry=labels#QN-004)对应的是另一件大木木样。

## 亲手复算一段高差

[![三层殿基的模型标高与三条不同记载并排显示，实测起止点仍待核实。](../docs/images/comparison-zh.jpg)](https://kelaocai.github.io/tiantan/research/?lang=zh&compare=ground.upper#QN-001)

打开「标高对读」，选取 A、B 两点。图上两条引线标出它们在模型中的位置。读数用 B 减 A，交换端点就会改变方向。分享课题或整理投稿时，所选端点与计算式会一起带上。

- [上层坛面到柱础底](https://kelaocai.github.io/tiantan/research/?lang=zh&compare=upper.floor#QN-001)是 5.72 − 5.20 = 0.52 米。改选[柱础底到最上一级踏面](https://kelaocai.github.io/tiantan/research/?lang=zh&compare=floor.tread#QN-001)，结果是 0.002 米。后者来自两个独立的建模取值，不能说明实物误差有多大。
- [圜丘三层合计](https://kelaocai.github.io/tiantan/research/?lang=zh&compare=ground.upper#QN-002)可同时查到公园介绍和文献转引。原文数字保留各自的精度，约数和转引单列。模型复算时不把史料读数当作坐标。
- [三重檐的两版半径](https://kelaocai.github.io/tiantan/research/?lang=zh&compare=lower#QN-003)以殿心为圆心，用实线表示原片、虚线表示光影研究版。切换下、中、上檐，检查每一层的拟合差异。测量出檐还需要相应支承的位置。

[文献读数表](readings.json)中的 `span` 供筛选同一部位的记载，实际测量端点仍需看原文。请用字符串保留原文米数和小数位。新增条目应注明来源、范围及读数类型，并在课题正文说明适用限制。运行[对读检查](../tools/viewer/check-comparison.js)可验证端点、引用、分享链接和投稿预览。

## 引用照片里的一个细节

对照[中层凤首的侧照与六帧记录](phoenix-spout.md)，可分辨张喙和内孔。上层螭首的水道仍待独立核实。

[放大 F127 的螭首嘴部](https://kelaocai.github.io/tiantan/research/?lang=zh&region=F127.eb5deaac60fe.1136.720.696.522#QN-005)，能看见开口。水道在石头里怎么走？还要找剖面，或者从背面拍到的照片。也可以看 [E171 的斗栱与彩画](https://kelaocai.github.io/tiantan/research/?lang=zh&region=E171.4019afd09723.276.684.1024.768#QN-004)或 [I007 的井口与格井](https://kelaocai.github.io/tiantan/research/?lang=zh&region=I007.ea5dea982e1e.10.148.1064.798#QN-006)。I007 是现代参照图，旧影 JS04-069 请到档案馆查看。

1. 在「实拍对照」中点照片下的「放大」。点小图移动选框，拖动滑块调整范围。方向键每次移动 1 像素，按住 Shift 每次移动 10 像素。
2. 「复制定位链接」能让别人直接看到同一处。「引用这处细节」会把位置、出处、作者和许可写入本地草稿。链接不含你的笔记和署名。
3. 四个数字依次表示以图册 WebP 的左上角为原点，向右、向下的偏移量和选框的宽、高。单位为像素，不能据此断定实物尺寸。局部和全图只算一次观察。

[示例选区](details.json)用图册预览图 SHA-256 的前 12 位标识版本。换图后需重新核对选区。打不开旧选区时，读图页会提示并回到课题。[浏览器检查](../tools/viewer/check-details.js)会比对小图选框和实际放大的位置，并验证双语、引用和分享隐私。

## 打开读图页

[在线读图](https://kelaocai.github.io/tiantan/research/?lang=zh)，或下载仓库，在浏览器打开 **`docs/atlas/research/index.html`**。在 GitHub 文件页看到的是源码。本地阅读无需账号或服务器，目录、图解与获准展示的图版都在一起。访问外部出处时需要联网。

- 选择标高或半径，或切换到实拍对照。图解说明模型取值，局部构造仅作示意。从殿心量到瓦当得出的是半径，计算出檐时还要扣除相应的支承半径。
- 可以搜构件、镜号、档案号或图号。按证据标记筛选时，只要课题中有一条判断符合就会列出。课题与具体判断的标记不同时，目录会注明匹配项。
- 有对应构件的课题可点「定位三维构件」。完整仓库带有三维装配台，小型图册 ZIP 只含图册和考据页。装配台选中构件后，可以从详情回到相关课题。
- 「分享课题」只复制公开的征集内容，个人草稿、署名和本机路径不随之分享。

## 补一条线索

1. 点「我有新证据」，写下版本、页码、图号、馆藏号或稳定的原始链接，说明年代和位置。尺寸请注明单位、比例、零点和起止点。照片可以补充拍摄角度、焦距和畸变校正情况。
2. 指明资料支持或质疑哪一条判断，还有哪些限制。同一照片的裁图与原图只算一次观察。受限资料只给出处，请勿上传无权公开的图像或填写私人联系方式。
3. 预览 Markdown，复制或保存到本机。不同课题的草稿分开保存在本标签页内，刷新后清空。**页面不会代为发帖或创建议题。** 署名留空时考据记录不另列姓名。在 GitHub 公开投稿仍会显示账号。
4. 点击「打开议题」，在对应的 GitHub 讨论中粘贴草稿并核对后发布。也可以在[文档修订 PR](../CONTRIBUTING.md) 中附上依据。

## 怎样理解五种标记

| 标记 | 哪一点有把握 |
| --- | --- |
| 已核实 | 具体原文、观察或计算已经核对。档案题名可以核实，题名所指的地点仍可能存疑。 |
| 有据复原 | 文献或图像支持这项复原，部分细节仍有取舍。 |
| 存在异说 | 资料记载不同，或统计与测量的口径可能不同。 |
| 推定 | 借助相关结构或影像作出的建模判断，仍需直接证据。 |
| 待考 | 现有材料还不能回答这个问题。 |

更新结论前，先核对原件、年代、适用范围、来源独立性及使用许可。把判断与日期写进 `history`，只在提供者愿意时署名。保留旧说与修订理由。改动几何、材质或机位另做画面对照并单独审阅。

[重建图档补编](../docs/atlas/QING-REBUILD.md)可查修缮表所列的级数、图十八的三段斗口和 1899 年派验谕旨。所传 1894 年图纸仍待单件目录与题签。

## 维护资料

在 [locators.json](locators.json) 里保持每条定位的编号稳定。引用集合应与某条判断完全一致，或由其中一组出处唯一定位到该判断。读图页沿用原判断的证据标记和原始链接。分别写明去哪里找、读到什么、局限在哪里、还缺哪一项证据。并排看图只使用有授权和署名的预览。[原文定位检查](../tools/viewer/check-locators.js)覆盖两种语言、引用、错误链接、笔记隐私和图册入口。

按[数据格式](schema.json)编辑[课题](questions/)，双语文本沿用图册的 `[中文, 英文]` 顺序。保持课题编号稳定。已有资料复用 [sources.json](../sources.json) 和 [catalog.json](../docs/atlas/catalog.json)，缺少的来源再补到 [references.json](references.json)。使用照片时，前两项放获准展示的图版，后续可以列仅供外链查阅的资料。

讨论尚未获准或尚未创建时，`issue` 保持 null。审核通过并建立对应讨论后再填入数字编号。构建过程离线生成双语议题草稿、读图页数据和三维入口索引，不直接修改生成文件。

```sh
python3 tools/atlas.py
python3 tools/atlas.py --check
python3 -m unittest discover -s tests -p 'test_research.py' -v
```

检查静态站点时选择新的空目录。第二条命令把装配台放到图册旁边，ZIP 内仍然只含图册和考据页。

```sh
python3 tools/atlas.py --check --site renders/atlas-preview
python3 tools/showcase/stage_site.py renders/atlas-preview/explore --revision "$(git rev-parse HEAD)"
python3 -m http.server 8732 --bind 127.0.0.1 --directory renders/atlas-preview
```

打开 `http://127.0.0.1:8732/research/?lang=zh#QN-001`。从该页或解压后的本地读图页运行[浏览器检查](../tools/viewer/check-research.js)，覆盖双语、图解、图片署名、筛选、草稿和导航。[原片与工具包的回归检查](../docs/TESTS.md)单独执行。

# From historical measurements to images

[简体中文](EVIDENCE.md) · **English**

[Home](../README.en.md) / [Shot index](SHOTS.en.md) / [Source catalogue](SOURCES.en.md)

A figure may be a design target, a survey measurement, a historical unit or a later symbolic interpretation. Each shot’s `shot.json` lists source IDs and locations. `text.json` holds the three short lines shown on screen. The notes below explain how this project handles differences between accounts.

## Square and round halls

The Altar of Heaven and Earth was completed in 1420 around the Hall of Great Sacrifice. After the separation of rites in 1530, a Circular Mound was built to the south. Demolition of the old hall, the start of the replacement in Jiajing 21 and its completion in Jiajing 24 are separate events. The reconstruction dates the Hall of Great Offering to 1542–1545, following [Visit Beijing](SOURCES.en.md#ref-v), [Stories of Beijing’s Central Axis](SOURCES.en.md#ref-g) and [Li Zhongyi, `4](SOURCES.en.md#ref-m). A variant date for the northern altar in `3 of Li’s paper was set aside for this purpose.

Blue, yellow and green eaves were associated with Heaven, Earth and all living things. Under Qianlong the three roofs became blue. The hall was renamed the Hall of Prayer for Good Harvests in 1751. The Imperial Vault of Heaven was remodelled the following year, changing from double to single eaves. The two buildings have distinct dates, roof types and colours. See [Beijing Stories](SOURCES.en.md#ref-q), [Beijing Parks](SOURCES.en.md#ref-h) and the [architectural survey](SOURCES.en.md#ref-c).

After the lightning fire of 1889, rebuilding began in 1890 and ended in 1896. Formal acceptance and later repairs are separate events. The rain, ignition point and charred remains in shots 38–41 are illustrative reconstructions. See the [repair history](SOURCES.en.md#ref-n) and [rebuilding account](SOURCES.en.md#ref-g2).

## Two rulers and three tiers

[Li Zhongyi’s study of the Circular Mound](https://wwj.beijing.gov.cn/bjww/362760/362770/436348561/index.html) is a key reference for spatial dimensions. Distinguish the white stone boundary, wall centreline, clear paving diameter and outside edge. The code stores layers bottom up. This table follows a visitor walking out from the centre. Dimensions are in metres.

| Tier | Estimated Jiajing diameter | Jiajing height | Qing diameter after rebuilding | Qing height | Fan-shaped stones |
|---|---:|---:|---:|---:|---:|
| Top | 18.70 | 2.85 | 23.65 | 1.87 | 405 |
| Middle | 28.53 | 2.56 | 39.31 | 1.63 | 1,134 |
| Bottom | 38.04 | 2.56 | 54.91 | 1.67 | 1,863 |

- The upper Ming tier uses the ivory ruler in Li’s study. Present dimensions were compared with [Beijing Parks](SOURCES.en.md#ref-y). A gazetteer quoted in the study gives a total height of 5.71 m, while the listed tiers sum to 5.17 m. The model preserves the tier values and uses their sum.
- Proposals, decrees, work and completion fell in different years. See the [chronology of temple works](SOURCES.en.md#ref-y4), [survey](SOURCES.en.md#ref-c) and Li’s study. The transition refers broadly to the Qianlong reign because the various structures had different schedules.
- In ancient measures the design diameters are 9, 15 and 21 zhang, totalling 45. Heights use the builder’s measure. Keep the two rulers separate and allow historical targets to differ from present measurements. See [Jin Liang](SOURCES.en.md#ref-y3).
- Each ring gains nine stones. The last has 243. All 27 rings give `9 × 27 × 28 ÷ 2 = 3,402`, excluding the Heart of Heaven stone. Each tier has nine steps in each of four directions. Level railing panels number 36, 72 and 108 from the top down, totalling 216. Accounts disagree about why the proposed 360 changed, so the film gives the proposal and result only. See the [survey](SOURCES.en.md#ref-c), [Zhou Qian](SOURCES.en.md#ref-y2) and [Book of Changes](SOURCES.en.md#ref-y5).

## Columns, bracket modules and the caisson

Shots 42–51 erect the floor-standing columns first. The four Dragon Well columns are approximately 1.2 m across and 19.2 m high. Two rings of twelve bring the floor-standing total to 28. Eight short posts rest on beams. The seasons, months, double hours, solar terms, lunar mansions and celestial spirits are symbolic readings. They do not establish the original builders’ instructions. See [Beijing Parks](SOURCES.en.md#ref-p) and the [China Grand Canal Museum model](SOURCES.en.md#ref-p3).

Li Jie compiled the *Yingzao Fashi* in the Northern Song. Liang Sicheng later studied and annotated it. The statement in shot 53 about the *cai* as the basis of proportion comes from [volume 4 on structural carpentry](SOURCES.en.md#ref-f4). The *doukou* notch in shot 54 comes from [volume 28 of the Qing Ministry of Works regulations](SOURCES.en.md#ref-doc). The film identifies the different periods and units.

A [modern edition of Liang’s commentary](SOURCES.en.md#ref-f6) includes a supplementary image of the Hall of Prayer caisson. Shot 61 credits the modern illustration. The caption cannot establish that Liang wrote instructions for this hall. The Song [octagonal caisson](SOURCES.en.md#ref-f5) offers a comparison. The Qing arrangement of two bracket layers per ceiling tier and the central dragon and phoenix follow [the park’s description](SOURCES.en.md#ref-f) and [CCTV-4 close-ups](SOURCES.en.md#ref-f2). The procedural drawing has 13 groups. Scales and claws in shadow, relief depth and the unseen reverse are inferred.

### Limits of component-level accuracy

[Piao Shiyu, “A Study of Surviving Structural Wooden Models in Qing Dynasty” (*Journal of Architecture History*, 2024, issue 3, §1.1 and figs. 1, 3–8)](https://www.jgcm.ac.cn/jah/cn/article/pdf/preview/10.12329/20969368.2024.03011.pdf) documents the Palace Museum's detachable Hall of Prayer timber model, with named and dimensioned labels on the components. The paper does not reproduce all label measurements. The park's published column diameter and height constrain the main columns; tile overlap, rafter spacing, decking courses, bracket profiles and most concealed joints remain procedural inferences, not component-level survey data.

In the completed Guangxu state, the three roofs expose individually selectable pan and barrel tiles by row and course, rafters and deck boards, and bracket components. Earlier periods retain the original sector-level installation animation and component IDs. Tile bedding and backing are still sector-level surfaces. The existing model's `H=5.72` m elevation datum differs from the park's published 5.2 m three-tier terrace height; do not silently move the entire site and established cameras without a survey using the same datum. A verifiable 1:1 reconstruction requires the museum model's labels and on-site profiles and measurements of tilework and joints.

## Inscriptions and sound

The team compared [C. E. O’Keefe’s 1900 photograph](SOURCES.en.md#ref-t1) with [Yamamoto’s plates](SOURCES.en.md#ref-t2) and [Li Zhongyi’s citations of the park gazetteer](SOURCES.en.md#ref-t). Unreadable historical lettering is left unresolved. See [asset notes](../NOTICE.en.md) for the two modern plaques and input files.

The Echo Wall uses one set of measurements, 61.5 m across, 3.72 m high and 0.9 m thick. The Three-Echo Stone is the third slab south of the main steps. The eighteenth is the Dialogue Stone. Shot 75 follows later tests linking the first echo to the bases of the east and west side halls and the next two to the round wall. Simulated sound illustrates these paths. Doors, windows, obstructions and crowds affect audibility. See the [retests](SOURCES.en.md#ref-h3), [Dialogue Stone account](SOURCES.en.md#ref-h4) and [listening conditions](SOURCES.en.md#ref-h2).

Shot 77 moves to a different sound path at the Heart of Heaven stone. For a top diameter of 23.65 m and sound speed near 340 m/s at room temperature, the round trip takes about 0.070 s. The sound uses this estimate. No on-site impulse response was recorded for it. See [the park account](SOURCES.en.md#ref-y6) and [Qi Rui](SOURCES.en.md#ref-i).

## Orientation and independent sources

[Danbi Bridge](SOURCES.en.md#ref-b1) is about 360 m long. The [72-bay corridor](SOURCES.en.md#ref-c3) turns a corner. The [critical edition of Yandu congkao](SOURCES.en.md#ref-cy) divides it into 27 and 45 bays. The aerial view places the two altars and the Altar of Agriculture relative to the Central Axis. Streets, trees and distant hills indicate landscape types only. They cannot establish historical property boundaries.

The [municipal video](https://www.beijing.gov.cn/shipin/qushuobeijing/19566.html) and the [interview reposted by Lizhi News](https://m.jstv.com/news/2026/5/14/1504495857398112256.html) both draw on Li Weiwei and count as one voice. The team checked figures against park records, surveys or museum notes. [Qi Rui’s Beijing News article](https://m.bjnews.com.cn/detail/1785671619168619.html) informs readings of circles and squares, star trails, suburban altars and numbers. The [Zhihu article](https://zhuanlan.zhihu.com/p/1972559169560229551) suggested details to examine. Numerical claims were traced to source material or reproducible calculations.

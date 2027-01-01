# Credits and usage notes

[简体中文](NOTICE.md) · **English**

[Home](README.en.md) / [Code licence](LICENSE) / [Content licence](LICENSE-CONTENT.en.md) / [Sources](docs/SOURCES.en.md)

Noncommercial research, academic activities and personal use are free. For commercial use, including modified versions, contact Wu Kelin at RightOS Technology ([kelaocai@rightos.cn](mailto:kelaocai@rightos.cn)) in advance to negotiate and obtain [written copyright permission](LICENSE).

## What the repository includes

| Material | Terms |
|---|---|
| [Phoenix spout photograph and six video frames](research/phoenix-spout.md) | Profile by Lai Yimeng, intern at The Beijing News. Frames from The Beijing News (知道视频). The first credits a social platform. Research references only, excluded from the project license. |
| Python, Objective-C++, Metal, scripts, web code and tests | [Project license](LICENSE) |
| Original illustrations and text, model forms, motifs, camera design, colour tables and sample images | [Project license](LICENSE) |
| [RightOS Technology logo](https://cdn.common.cblink.net/cblink/common/quanxu_logo.png) in the assembly studio | Rights retained by RightOS Technology |
| Third-party previews in the [visual atlas](docs/atlas/README.en.md) | Individual credits and terms on each plate |
| Titles, short quotations, references and factual data | Existing rights status |
| Locally added images, glyphs, fonts, media and personal projects | Respective owners and asset agreements |

For files mixing program code and artistic expression, see the [content licence](LICENSE-CONTENT.en.md). The program generates geometry and textures locally. The three unlettered, silent RGB plates in `examples/plates/` use the public model and procedural sky. The stills in `examples/stills/` and the [high-resolution view](docs/images/hall.jpg) come from the same scene. Original third-party image files, video frames and publication pages used in research are excluded. The visual atlas supplies separately credited WebP previews and links to the other sources.

Krish Nerkar’s [sagrada-familia](https://github.com/krishnerkar/sagrada-familia) and [workflow notes](https://github.com/krishnerkar/sagrada-familia/blob/main/work/README.md) informed the approach. This project’s scene, photography and editing software were developed independently.

## Gujian and the assembly viewer

The [assembly loop](examples/assembly.mp4), its WebP preview and the [viewer](docs/explore/index.html) use the project's own geometry, procedural textures and new camera work. The film-derived bracket asset in `gujian/bracket.json.gz` and the three web models are covered by [Project license](LICENSE-CONTENT.en.md). They retain the original design credit. The pavilion is a new design exercise. The simplified finishes, bracket recipes, vertical separation and three-colour study are teaching aids.

The [homepage comparison](docs/images/cobuild/assembly-compare.webp) pairs a new wireframe render of the assembly shot on the left with footage from the project’s nine-chapter CG film on the right. The two views follow the same architectural features from different camera positions. The loop opens at frame 250 of the assembly shot.

The pinned [Three.js licence](docs/explore/THREE.txt) also applies to OrbitControls and GLTFLoader. Its copyright notice is embedded in `three.min.js` and travels with each standalone HTML viewer. The [Cinematic City Blender](https://github.com/Prithvi-Web/cinematic-city-blender) project informed the presentation of a procedural scene through a short camera move.

## Assembly game and reconstruction film

The [assembly game](https://kelaocai.github.io/tiantan/assemble/?lang=en) regroups and recolors selected geometry from the public model. The exported HTML includes the project licence, the [MIT licence for Three.js r150.1](tools/assets/three-LICENSE) and the [SIL OFL 1.1 for the Noto Sans SC subset](tools/assets/NotoSansSC-OFL.txt). Rights to the RightOS mark are reserved.

The [24-second reconstruction](https://kelaocai.github.io/tiantan/assemble/?lang=en&watch=1) renders the project's construction timeline from the viewpoint of shot 89. A [local script](tools/construction_ambience.py) synthesizes the wind and knocks. The public model leaves the inscription blank as described below.

## Film excerpt

The [roof construction clip](examples/roof.mp4) comes from the 11-minute mobile edition of *Building the Temple of Heaven · Timber, Stone and Light*, produced by Wu Kelin (吴坷麟) with technical support from RightOS (权序科技). It retains shots 52–59, subtitles, references and the RightOS mark. All audio tracks were removed. The excerpt covers 05:27–06:21, or 1,296 frames. The [homepage animation](docs/images/roof.webp) uses reduced, accelerated images from shots 56 and 57.

Original art and text in both excerpts retain [Project license](LICENSE-CONTENT.en.md). Owners retain their rights to the RightOS trademark, quotations and other material. The linked film’s narration and score are outside the repository licence.

## Still renders of the Hall of Prayer

The two [light and material comparisons](docs/daylight/README.en.md) and the lattice door still are renders by Wu Kelin and the *Building the Temple of Heaven* project. The original artwork and text are shared under [Project license](LICENSE-CONTENT.en.md). The published views omit lettering extracted from photographs. Reference images retain their individual credits and terms in the [visual atlas](docs/atlas/README.en.md).

- [Poly Haven · CC0](https://polyhaven.com/license) supplied [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) by Greg Zaal with sky edits by Jarod Guest, and [Kloofendal 28d Misty](https://polyhaven.com/a/kloofendal_28d_misty_puresky) photographed by Jenelle van Heerden and processed by Greg Zaal. Both are the 4K Pure Sky editions. [Fine Grained Wood](https://polyhaven.com/a/fine_grained_wood) is by Rob Tuytel.
- [ambientCG · CC0](https://docs.ambientcg.com/license/) supplied Marble025, Metal042A, Metal048C and SurfaceImperfections020. See the [map inventory](tools/daylight/maps.json) for sources, resolutions and checksums.
- [LookDeck](https://extensions.blender.org/add-ons/pbr-lookdev/), [Dynamic Sky](https://extensions.blender.org/add-ons/dynamic-sky/) and [BeamLab](https://extensions.blender.org/add-ons/beamlab/) are separately installed Blender extensions distributed under GPL-3.0-or-later. This repository includes its own integration code. The extensions, external texture maps and environment files are distributed separately.

## Fonts and inscriptions

The film uses Xiaomi [MiSans](https://hyperos.mi.com/font/zh/). Read the [official FAQ](https://hyperos.mi.com/font/zh/faq) and supplied licence. MiSans loads locally and is excluded from the repository. The component catalogue, director desk and game ship separate Noto subsets. The director desk uses Noto Sans CJK SC (© 2010–2012 Google Corporation). See the [catalogue and director desk licence](tools/assets/NotoSansCJK-LICENSE) and [game font licence](tools/assets/NotoSansSC-OFL.txt). Subtitle typography and plaque lettering are separate production steps.

Public models leave unprovided lettering blank. The following records help study the originals. If reusing photographs or adaptations, check applicable permissions, attribution, change notices and share-alike obligations.

- Daniel Case, [Hall of Prayer for Good Harvests tight vertical](https://commons.wikimedia.org/wiki/File:Hall_of_Prayer_for_Good_Harvests_tight_vertical.jpg), 31 March 2014, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- Daniel Case, [Imperial Vault of Heaven at Temple of Heaven, Beijing](https://commons.wikimedia.org/wiki/File:Imperial_Vault_of_Heaven_at_Temple_of_Heaven,_Beijing.jpg), 31 March 2014, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- C. E. O’Keefe, [Temple of Heaven in 1900](https://commons.wikimedia.org/wiki/File:Temple_of_Heaven_in_1900_(111-SC-75017).jpg), US National Archives, 111-SC-75017. The archive record identifies the work as public domain. The original file is excluded.

Keep the exact filenames `local/letters/祈年殿.png` and `local/letters/皇穹宇.png`. Supply rectified, front-facing grayscale images with white letters on black. `local/letters/档案.png` controls tonal detail in the historic long shot. Shots 70 and 71 assume the original framing of the 1900 photograph at `local/archive.jpg`, 3020 × 2290. Adjust framing, citations and narration when substituting other imagery.

## Environment, sound and exports

The public scene generates daylight procedurally. Lighting studies referenced [Poly Haven](https://polyhaven.com/hdris/skies) skies including Kloofendal 28d Misty Puresky, Kloofendal 48d Partly Cloudy Puresky, Qwantani Dusk 2 Puresky and Qwantani Mid Morning Puresky. The [CC0 environments](https://polyhaven.com/license) are excluded.

Sound defaults to silence. Check permission for recordings and music before publishing a new cut. Override `title`, `lines` and `footer` separately for shots 90 and 91 in `local/credits.json`. Each card takes up to five rows, each an array of two strings. Retain required credits and licence information.

Install FFmpeg, Blender, OpenTimelineIO and other dependencies under their respective licences. Before distributing a derivative project check textures, fonts, audio, historical copies, metadata and personal paths. The storyboard opens external material only when you follow a link.

<a id="atlas-gallery"></a>

## Homepage gallery

The six photographs are cropped to fit, with plate labels and a gradient overlay. The date on Z06 refers to the album. Each plate retains its own terms. Follow its ID for the title and source.

- [A02](https://kelaocai.github.io/tiantan/?lang=en#A02) · Capt. C. E. O’Keefe · National Archives, 111-SC-75017 / National Museum of the U.S. Navy · [PD](https://commons.wikimedia.org/wiki/File:Temple_of_Heaven_in_1900_(111-SC-75017).jpg#Licensing)
- [E119](https://kelaocai.github.io/tiantan/?lang=en#E119) · N509FZ · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- [Z06](https://kelaocai.github.io/tiantan/?lang=en#Z06) · John D. Zumbrun · University of California · Shuge · [PD](https://openmuseum.tw/muse/digi_object/bae39b44a34e41c5c688e70f0ff6d111)
- [I007](https://kelaocai.github.io/tiantan/?lang=en#I007) · © Xiquinho Silva (xiquinhosilva) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
- [F119](https://kelaocai.github.io/tiantan/?lang=en#F119) · Vmenkov · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
- [F127](https://kelaocai.github.io/tiantan/?lang=en#F127) · Vmenkov · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)

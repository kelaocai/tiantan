# Credits and usage notes

[简体中文](NOTICE.md) · **English**

[Home](README.en.md) / [Code licence](LICENSE) / [Content licence](LICENSE-CONTENT.en.md) / [Sources](docs/SOURCES.en.md)

## What the repository includes

| Material | Terms |
|---|---|
| Python, Objective-C++, Metal, scripts, web code and tests | MIT |
| Original illustrations and text, model forms, motifs, camera design, colour tables and sample images | CC BY 4.0 |
| Titles, short quotations, references and factual data | Existing rights status |
| Locally added images, glyphs, fonts, media and personal projects | Respective owners and asset agreements |

For files mixing program code and artistic expression, see the [content licence](LICENSE-CONTENT.en.md). The program generates geometry and textures locally. The three unlettered, silent RGB plates in `examples/plates/` use the public model and procedural sky. The stills in `examples/stills/` and the [high-resolution view](docs/images/hall.jpg) come from the same scene. Third-party reference images, video frames and publication pages used in research are excluded.

Krish Nerkar’s [sagrada-familia](https://github.com/krishnerkar/sagrada-familia) and [workflow notes](https://github.com/krishnerkar/sagrada-familia/blob/main/work/README.md) informed the approach. This project’s scene, photography and editing software were developed independently.

## Film excerpt

The [roof construction clip](examples/roof.mp4) comes from the 11-minute mobile edition of *Building the Temple of Heaven · Timber, Stone and Light*, produced by Wu Kelin (吴坷麟) with technical support from RightOS (权序科技). It retains shots 52–59, subtitles, references and the RightOS mark. All audio tracks were removed. The excerpt covers 05:27–06:21, or 1,296 frames. The [homepage animation](docs/images/roof.webp) uses reduced, accelerated images from shots 56 and 57.

Original art and text in both excerpts retain [CC BY 4.0](LICENSE-CONTENT.en.md). Owners retain their rights to the RightOS trademark, quotations and other material. The linked film’s narration and score are outside the repository licence.

## Fonts and inscriptions

Typesetting uses Xiaomi [MiSans](https://hyperos.mi.com/font/zh/). Read the [official FAQ](https://hyperos.mi.com/font/zh/faq) and supplied licence. Fonts load locally and are excluded from the repository. Subtitle typography and plaque lettering are separate production steps.

Public models leave unprovided lettering blank. The following records help study the originals. If reusing photographs or adaptations, check applicable permissions, attribution, change notices and share-alike obligations.

- Daniel Case, [Hall of Prayer for Good Harvests tight vertical](https://commons.wikimedia.org/wiki/File:Hall_of_Prayer_for_Good_Harvests_tight_vertical.jpg), 31 March 2014, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- Daniel Case, [Imperial Vault of Heaven at Temple of Heaven, Beijing](https://commons.wikimedia.org/wiki/File:Imperial_Vault_of_Heaven_at_Temple_of_Heaven,_Beijing.jpg), 31 March 2014, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- C. E. O’Keefe, [Temple of Heaven in 1900](https://commons.wikimedia.org/wiki/File:Temple_of_Heaven_in_1900_(111-SC-75017).jpg), US National Archives, 111-SC-75017. The archive record identifies the work as public domain. The original file is excluded.

Keep the exact filenames `local/letters/祈年殿.png` and `local/letters/皇穹宇.png`. Supply rectified, front-facing grayscale images with white letters on black. `local/letters/档案.png` controls tonal detail in the historic long shot. Shots 70 and 71 assume the original framing of the 1900 photograph at `local/archive.jpg`, 3020 × 2290. Adjust framing, citations and narration when substituting other imagery.

## Environment, sound and exports

The public scene generates daylight procedurally. Lighting studies referenced [Poly Haven](https://polyhaven.com/hdris/skies) skies including Kloofendal 28d Misty Puresky, Kloofendal 48d Partly Cloudy Puresky, Qwantani Dusk 2 Puresky and Qwantani Mid Morning Puresky. The [CC0 environments](https://polyhaven.com/license) are excluded.

Sound defaults to silence. Check permission for recordings and music before publishing a new cut. Override `title`, `lines` and `footer` separately for shots 90 and 91 in `local/credits.json`. Each card takes up to five rows, each an array of two strings. Retain required credits and licence information.

Install FFmpeg, Blender, OpenTimelineIO and other dependencies under their respective licences. Before distributing a derivative project check textures, fonts, audio, historical copies, metadata and personal paths. The storyboard opens external material only when you follow a link.

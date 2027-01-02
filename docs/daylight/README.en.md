# Light and materials at the Hall of Prayer

[简体中文](README.md) · **English** · [Project home](../../README.en.md) · [Source code](../../tools/daylight)

**[Compare the hall and the glazed tiles](https://kelaocai.github.io/tiantan/daylight/?lang=en#marble)**. Drag the divider across the roofs, then zoom in to follow the glints along the blue tiles. To browse offline, download the repository and open `index.html` in this folder.

| Detail | Compare | Full-size combined render |
|---|---|---|
| From the stone terrace to the three roofs | [marble](https://kelaocai.github.io/tiantan/daylight/?lang=en#marble) | [6000 × 4000](full/marble.webp?raw=true) |
| Glazed tiles, drip ends and rafters | [rafter](https://kelaocai.github.io/tiantan/daylight/?lang=en#rafter) | [4608 × 3072](full/rafter.webp?raw=true) |

**[Vermilion lattice doors · 4824 × 3618](full/angle.webp?raw=true)** is a separate still with both changes applied. The bays and lattice follow [the atlas references](https://kelaocai.github.io/tiantan/?lang=en#E125+C03). The opening angle was chosen for this view. Pin positions and parts of the scrollwork are inferred.

Each view has four separate Cycles renders on the same machine. A is the original. M changes the surface, L changes the lighting, B combines both. Camera, exposure, sun direction, sample limit and seed stay fixed. Press `A M L B` to switch, `← →` to change shots and `+ − 0` to zoom or reset. With the divider in focus, the arrow keys move it.

In **Both**, change the left image while keeping the combined render on the right. [Compare the tiles under the same light](https://kelaocai.github.io/tiantan/daylight/?lang=en&base=L#rafter) or [see how the eaves catch the light with the same surfaces](https://kelaocai.github.io/tiantan/daylight/?lang=en&base=M#marble).

**Why use M for the tiles on the homepage?** In [photographs F120 and E171](https://kelaocai.github.io/tiantan/?lang=en#F120+E171) you can trace the layers of brackets below the rafter ends. Keeping the original sky makes the thin gold outlines easier to follow in this view. [Compare the surface change](https://kelaocai.github.io/tiantan/daylight/?lang=en&mode=M#rafter) or [open the 4608 × 3072 image](full/rafter-M.webp?raw=true).

## Start with the finial

Use Python 3.10–3.12 and Blender 5.3. Run the commands from the repository root. CPU rendering works without a dedicated GPU. On macOS, replace `blender` with `/Applications/Blender.app/Contents/MacOS/Blender` if it is not on your path.

```sh
python3 -m pip install -r requirements.txt
python3 tools/daylight/build.py renders/finial
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P tools/daylight/photo.py -- renders/finial --shot crown --save
```

Open the `renders/finial/results/crown-…/` directory printed after `Ready:`. It contains `crown-A.png`, a packed `crown-A.blend` and a `shot.json` record. The default long edge is 1080 pixels with a limit of 16 samples. Add `--model-only` to skip the still and start editing in Blender.

## Build the hall

```sh
python3 tools/daylight/build.py renders/hall --part hall
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P tools/daylight/photo.py -- renders/hall --shot marble --side 1440 --samples 24 --save
```

Replace `marble` with any of the [47 camera IDs](../../tools/daylight/shots.json). The small finial build supports only `crown`. All other views need the hall. Use a fresh directory with room for 24 build stages. To resume after an interruption, append `--resume` to the same build command. Each completed stage is checked before reuse. Choose a new output directory if the generator changes or a check fails. To change cameras, samples or lighting, rerun just `photo.py`. Each run gets a separate results directory.

## Make all four renders

The baseline runs without extensions. To use `--compare`, install these three in Blender under **Preferences → Get Extensions**. The table lists the versions tested. The extensions build nodes. Settings for the surfaces, sky and fill lights determine how those nodes affect the image.

The two exterior comparisons use LookDeck and Dynamic Sky. BeamLab controls interior lights only.

| Extension | Role in this study |
|---|---|
| [LookDeck 5.0.0](https://extensions.blender.org/add-ons/pbr-lookdev/) | Distinguishes upward-facing glaze, recesses in stone and gold, and painted edges. Preserves the original maps and runoff marks. |
| [Dynamic Sky 1.1.0](https://extensions.blender.org/add-ons/dynamic-sky/) | Blends sky light and reflections outside, keeping one directional sun. |
| [BeamLab 1.1.0](https://extensions.blender.org/add-ons/beamlab/) | Shapes the edges of the existing area lights inside. Their power is tuned separately for the beams and the gilded centre. |

```sh
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P tools/daylight/photo.py -- renders/hall --shot marble --compare --save
```

The four 16-bit RGB PNGs land in one directory. `--save` packs the final state with native nodes and textures. Adjust `lights` or `finishes` in [profiles.py](../../tools/daylight/profiles.py). For native size, add `--side 0 --samples 96` outdoors or `--side 0 --samples 112` for interiors such as `shaft` and `mirror`. On a Mac with Metal support you can add `--device METAL`. Large frames use considerably more memory, so check the framing at the default size first.

### Build a viewer for your own renders

Install the WebP command-line tools including `cwebp`. Replace `RESULT` with **one results directory** printed by the previous command, such as `renders/hall/results/marble-…`.

```sh
python3 tools/daylight/gallery.py RESULT -o renders/view --full
```

Open `renders/view/index.html`. Supply one directory with all four passes per camera. Supported presets are `marble`, `rafter`, `crown`, `angle`, `chi`, `shaft` and `mirror`. The tool checks dimensions, bit depth and SHA-256 for all four PNGs. `--full` adds a native-size WebP of each combined render. The notes describe the project presets. Edit [gallery.json](../../tools/daylight/gallery.json) if you change the scene or lighting.

## Match the environments used in the gallery

The default build generates its own sky and materials offline. The gallery uses a detailed production scene with photographic skies and surface maps. The public generator produces an editable model with blank inscription panels and a different division of some roof elements. You can reproduce the comparison method. Pixels vary with model revisions, lighting assets, hardware and samples.

- **Sky** — Get the 4K `.hdr` file from Poly Haven and add `--sky /path/to/sky.hdr` to the Blender command. The `rafter` and `angle` views use [Kloofendal 28d Misty](https://polyhaven.com/a/kloofendal_28d_misty_puresky). The wide view (`marble`) uses [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky). Choose the Pure Sky editions.
- **Surfaces** — Follow [maps.json](../../tools/daylight/maps.json) to download four 2K-JPG archives from ambientCG (Marble025, Metal042A, Metal048C and SurfaceImperfections020) and the two 2K Fine Grained Wood JPEGs from Poly Haven into one directory. After building the hall, run `python3 tools/daylight/import_maps.py renders/hall PATH_TO_MAPS` before rendering. The importer checks each of the twelve files and leaves the originals intact.
- **Evidence** — The [visual atlas](../atlas/README.en.md) and [motif studies](../atlas/motifs/README.en.md) identify the sources. Relief depth, hidden faces, glazing, wear and bounced light include visual estimates. Use the studies for visualisation and research. Architectural dimensions and illuminance require on-site measurements.

### Check the homepage view

Import the maps first. Replace `PATH_TO_SKIES` with the folder containing the 48d sky.

```sh
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P tools/daylight/photo.py -- renders/hall --shot marble --sky PATH_TO_SKIES/kloofendal_48d_partly_cloudy_puresky_4k.hdr --side 1180 --samples 16 --compare
```

This gives you a preview at 1180 × 787. We used this setup to check the roof edges, balustrade joints and cloud positions against a 96-sample reference of the same size. Raise the sample count for a closer look at the painted beams. The viewer uses WebP with a 2048-pixel long edge for comparisons and native dimensions for the combined views. Render from source for 16-bit PNGs.

[Image checksums](manifest.json) · [Credits](../../NOTICE.en.md) · [Project license](../../LICENSE) · [Use of original text and artwork](../../LICENSE-CONTENT.en.md)

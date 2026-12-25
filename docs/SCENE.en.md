# Build a 3D scene and reshoot a detail

[简体中文](SCENE.md) · **English**

[Home](../README.en.md) / [Editing](EDITING.en.md) / [Evidence](EVIDENCE.en.md)

## Choose the tools you need

The offline storyboard, project checks, SRT files and edit lists use the Python standard library. For media, install FFmpeg and ffprobe with libx264, libx264rgb, AAC, lut3d and setts. See [tested versions](TESTS.en.md).

For models and graphics, create a virtual environment. Run these commands in the project root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 tt.py check
python3 tt.py world
```

On Windows you can invoke `.venv\Scripts\python.exe` directly in place of the activated `python3`. The editable 3D scene and timeline use Blender 5.3. The tools check the `BLENDER` environment variable first, then PATH and common macOS installation folders. The native renderer uses Metal 3.1 on macOS with a compatible GPU, Xcode Command Line Tools and `xcrun`. Other platforms can work with Blender exports, cached shots or [imported plates](EDITING.en.md#use-your-own-renderer). See the [platform test notes](TESTS.en.md).

To render text, obtain [Xiaomi MiSans](https://hyperos.mi.com/font/zh/) under its licence. Set `MISANS_DIR` to the folder containing `MiSans-Regular.ttf`, `MiSans-Normal.ttf`, `MiSans-Medium.ttf` and `MiSans-Demibold.ttf`. On macOS the tools also look in the current user’s fonts folder. For `--bare` you can skip fonts. The storyboard uses the system copy of MiSans when available and falls back to browser fonts.

## From model to shot

The model’s original component names are in Chinese. Copy `明镜` to find the central medallion and `藻井` to select the caisson group.

```sh
python3 tt.py parts 明镜
python3 tt.py parts --group 藻井 --clock 99.88
python3 tt.py blender --verify -o renders/tiantan.blend
```

The origin is the plan centre of the Hall of Prayer. Coordinates are in metres, with X east, Y north and Z up. `build/scene.json` describes parts, groups, prototype indices, assembly transforms, visibility intervals and key points. Geometry lives in `build/scene.bin`. With `--verify` the exporter reopens the scene to check 91 markers, component transforms, visibility, cameras, lighting and embedded textures. See `qa/blender_validation.json`.

The 3D master keeps all 91 original camera positions. Blender frame 1 maps to film frame 0. Both ends of a shot preview are inclusive. Shot 64 runs from frame 9817 through 9984. Use the [editing timeline](EDITING.en.md#send-a-cut-to-editing-software) for reordered, repeated or trimmed shots in `edits/`. Cycles lighting, fog and materials may differ from the native renderer. Archive images, sound, subtitles and diagrams are added in post.

On a compatible Mac, try one frame before a whole shot.

```sh
python3 tt.py world --metal
python3 tt.py proof 56 -f 74 --bare --fresh -w 1920 -o renders/frame.png
python3 tt.py render 56 --bare -w 960
```

`proof` looks for a usable plate, then a bundled example, then renders in 3D. `--fresh` renders a single frame directly from geometry without writing to the full shot cache. Supported `-w` values are 320, 640, 960, 1280, 1920 and 3840. Start small before sampling every frame in 4K.

## Fixed-camera Guangxu reconstruction timelapse

This approximately 24-second film is a **procedural reconstruction of the existing construction timeline**, not period footage or a measured 1:1 record. It moves from site clearance and column raising to scaffolding, timber, bracket sets, roof and completion. The fixed exterior view is copied from the completed state of original shot 89; all 91 source cameras remain untouched. The opening platform and fire remnants belong to the original timeline, so this is not a reconstruction of the site before any foundation existed.

```sh
python3 tt.py world
python3 tt.py blender -o renders/tiantan.blend
blender -b renders/tiantan.blend -t 2 --python-exit-code 1 --python tools/render_construction_timelapse.py
python3 tools/construction_ambience.py
python3 tools/encode_construction_timelapse.py --sound renders/timelapse_sound.wav
```

The renderer writes 53 construction snapshots into `renders/祈年殿_营造延时帧/` and, when complete, writes their `timing.json` mapping; rerunning skips completed frames. Encoding produces a 960×540, 24 fps MP4 with roughly 0.4 seconds per construction state and a longer final hold. Audio is synthesized by the project, not taken from a field recording. Generated images and video are not committed. Individual hidden joints and every real-world construction motion are not depicted.

On a faster computer, a separate high-quality preset produces 1920×1080 images at 48 Cycles samples and 209 construction states for a film of about 24 seconds. `--profile high` requires a compatible Cycles GPU; use `--device cpu` explicitly to allow CPU fallback. If GPU memory is tight, try `--width 1280 --samples 24` first. A costly 4K option is `--width 3840 --samples 64`; higher render quality does not confer survey accuracy.

```sh
blender -b renders/tiantan.blend -t 0 --python-exit-code 1 --python tools/render_construction_timelapse.py -- --profile high
python3 tools/encode_construction_timelapse.py --frames renders/祈年殿_营造高清帧 --output renders/祈年殿_营造高清.mp4 --sound renders/timelapse_sound.wav
```

The renderer probes OptiX, CUDA, HIP, Metal and oneAPI; throughput and memory needs depend on the machine. `--output` sets a separate frame directory. The encoder refuses frames from different source versions. Extra pixels, samples and temporal construction states do not replace measurements of hidden structures.

## Change a short camera move

```sh
python3 tt.py demo
python3 tt.py new dragon dragon-lens
python3 tt.py adjust dragon-lens 50 68 --lens 0.9
python3 tt.py adjust dragon-lens 50 68 --lens 0.9 --apply
python3 tt.py plan dragon-lens --bare --json
python3 tt.py render dragon-lens --bare
python3 tt.py cut dragon-lens --bare -o renders/detail.mp4
```

Add 0.9 mm of focal length to frames 50–67. The default ramp covers four frames at each end. The affected one-second block is `[48,72)`, block 2 counting from zero. The patch reads the original plate and writes the variant separately, retaining the other 144 video packets. The final render needs Metal. Use `--offset X Y Z` to shift camera and target, `--stops` to change exposure or `--ramp 0` to disable easing. Each `--apply` adds to current values. Previous settings go to `local/history/<shot-id>/`.

When editing `scene.json` by hand, sort the `camera` array by local frame. Channels interpolate linearly and independently, holding the nearest endpoint outside the specified range. A single focal-length point sets the entire shot. Use `adjust` for a local change that preserves values outside the interval.

## Repaint one shot

Start with a texture from `build/textures/`. Shot 18 shows a blue beam with two dragons under the eaves. Create a separate version to try another design.

```sh
python3 tt.py world
python3 tt.py new change change-blue
mkdir -p local/paint/change-blue
cp build/textures/hxdragon.png local/paint/change-blue/hxdragon.png
```

Edit the copied `hxdragon.png`. Flatten the background and save a static 1024 × 1024 RGB PNG with the same name and orientation. Check the affected shots, then render a proof to judge colour and lighting.

```sh
python3 tt.py plan change,change-blue --bare
python3 tt.py proof change-blue -f 72 --bare --fresh
```

| Folder | Scope |
|---|---|
| `local/paint/change-blue/` | This variant only. Remove the file to inherit again. |
| `local/paint/change/` | The parent and variants with no override of the same name. |
| `local/paint/_all/` | Shared by all shots, relief generators and the Blender master. |

Find material names in `build/tex.json` and the [palette](../src/palette.py). A per-shot override replaces one texture during rendering. Shared files, silhouettes and the Blender master stay intact. `dragonpost.png` also generates the raised lotus pattern. To update the relief too, use the shared folder. A shared change triggers re-evaluation of all shots using the native scene.

Keep drafts in the ignored `local/` folder. To contribute a pattern, document the location, technique, source and rights. Original paths or drawing code can be merged into the shared scene without including third-party photos.

## Change a component

```json
{
  "grade": "inside",
  "parts": [
    {"id": "p-4e5303581a47c3-01", "offset": [0.006, 0, 0]}
  ],
  "camera": []
}
```

This `scene.json` example moves the dragon and phoenix medallion 6 mm along X as a boundary test. Use `"hide": true` to hide a component in one shot or `delay` to postpone its motion in construction-clock units. The clock compresses long operations into scenes. A unit need not equal one second. Choose sample points from `clock` in `camera.csv`.

IDs depend on group, part name, initial transform and sequence number at the same location. Run `parts` again after changing a group, position or insertion order for matching parts. Editing a shared prototype changes all its instances. Keep local instructions in the shot folder. Changing position or visibility affects occlusion and projection and requires a new plate.

## Move the camera in Blender

1. In Blender’s Scripting workspace, open and review [tools/blender_shot.py](../tools/blender_shot.py), then run it. It adds the **营造** sidebar for this session only. You can leave automatic script execution off.
2. Select a camera or move to the shot. Press N and choose **仅预览此镜** (Preview this shot only). Select a component to see its ID.
3. Edit camera keys or constraints. Use perspective with a 36 mm horizontal sensor, zero lens shift and numeric focus distance. Choose **导出本镜机位** (Export shot camera) and save `renders/dragon.json`.
4. Check the affected blocks before adding `--apply`. This example uses the `dragon-lens` variant created above.

```sh
python3 tt.py import-camera dragon-lens renders/dragon.json
python3 tt.py import-camera dragon-lens renders/dragon.json --apply
```

You can also export from a saved scene.

```sh
blender -b renders/tiantan.blend --python-exit-code 1 -P tools/blender_shot.py -- dragon renders/dragon.json
```

The camera exchange carries position, orientation, focal length and focus distance. The shot retains its own lighting, construction timing, component overrides, aperture and diagrams. Export from a scene matching the current source or variant. Keep direct Blender mesh edits in a separate copy or render them and bring them back with `import-plate`.

## Source map

| Task | Files |
|---|---|
| Dimensions, walls and site | [measures.py](../src/measures.py), [siteplan.py](../src/siteplan.py), [stone.py](../src/stone.py) |
| Columns, frame and roof | [tiantan.py](../src/tiantan.py), [dome.py](../src/dome.py), [joinery.py](../src/joinery.py) |
| Site and rigging | [works.py](../src/works.py), [rigging.py](../src/rigging.py) |
| Dragon, phoenix, relief and raised lines | [longfeng.py](../src/longfeng.py), [carvingmesh.py](../src/carvingmesh.py), [raised_line.py](../src/raised_line.py) |
| Sky, materials and photography | [sky.py](../src/sky.py), [textures.py](../src/textures.py), [frame.mm](../src/frame.mm), [temple.metal](../src/temple.metal) |
| Camera paths | [cameras.py](../src/cameras.py) preserves the original algorithm. Production reads each shot’s `camera.csv` and overrides. |
| Post and sound | [captions.py](../src/captions.py), [tracing.py](../src/tracing.py), [media.py](../workshop/media.py) |
| Versions, cache and interchange | [project.py](../workshop/project.py), [cache.py](../workshop/cache.py), [interchange.py](../workshop/interchange.py) |

You can put your own 2:1 equirectangular HDR skies in `local/skies/` under `morning.hdr`, `clear.hdr`, `dusk.hdr` and `noon.hdr`. Otherwise the sky is procedural. See [credits and usage notes](../NOTICE.en.md) for plaques and archival images.

## Browse interior part types

After generating `build/scene.json` and exporting `renders/tiantan.blend`, photograph one representative mesh per named interior part type in the completed Guangxu-era state with Blender 5.3:

```sh
blender -b renders/tiantan.blend -t 2 --python-exit-code 1 --python tools/render_components.py
python3 tools/package_components.py
```

The searchable, self-contained catalog is written to `renders/祈年殿_殿内构件分类图册.html`; the `renders/祈年殿_殿内构件分类图包.zip` archive includes one representative image per type, an offline browser and a manifest of all instance IDs, mesh prototype numbers and installation matrices. Grouping by part name does not imply identical dimensions or ornament in every instance. Decorative details and joints within a combined mesh are not separately dismantlable; forms without survey evidence remain inferred.

For selected high-resolution inspections, rerender representative mesh prototypes, for example: `blender -b renders/tiantan.blend -t 2 --python-exit-code 1 --python tools/render_components.py -- --indices 11,91,201 --resolution 1600 --samples 48 --output renders/component_catalog/high_resolution`. This does not overwrite catalog thumbnails.

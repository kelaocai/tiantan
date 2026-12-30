# Gujian toolkit

[简体中文](TOOLKIT.md) · [Home](../README.en.md) · [Open the 3D viewer](https://kelaocai.github.io/tiantan/explore/?lang=en) · [Documentary workbench](../README.en.md#film)

Gujian builds timber assemblies in metres. Start with the seven pieces of the film’s **dougong** (a bracket set between the post and roof), a two-post bay, or a polygonal pavilion. Each project has its own parameters, model, assembly record and viewer. The original film still uses `tt.py`.

[![The three roofs of the Hall of Prayer lifted apart in the assembly viewer](images/studio-en.jpg)](https://kelaocai.github.io/tiantan/explore/?lang=en&model=hall&open=100)

## First project

Use Python 3.10 or newer. From this repository you can run `python3 -m gujian` directly. For a command available outside the checkout, install in a virtual environment. Windows users can substitute `py` for `python3` and activate with `.venv\Scripts\activate`.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install .
gujian init garden
gujian check garden
gujian build garden --animate
```

The installed package includes seven meshes and the Three.js viewer. Building, checking and viewing a project requires no network connection. Installing from source may fetch the build backend. The modelling commands use the standard library. [Rendering and frame review](RENDERING.en.md) have optional media dependencies.

Open `garden/out/index.html` in a recent browser with WebGL 2 and gzip decompression support. Send that single HTML file to share a working model offline. To try a change, edit `garden/building.json`, build again and reload the file.

| Command | Result |
|---|---|
| `gujian init study --template bracket` | New project from the film close-up. Other choices are `bay` and the default `pavilion`. |
| `gujian schema` | Print the JSON Schema. New projects also include `building.schema.json` for editors. |
| `gujian check garden` | Validate fields, resolve the supports and generate the geometry in memory. |
| `gujian build garden -o output/garden` | Write `assembly.json`, `assembly.glb` and `index.html`. The default output is `garden/out/`. |
| `gujian preview garden` | Build and request the default browser. The printed file URL also works. |
| `gujian export garden --animate -o garden.glb` | Export a new binary glTF 2.0 file with a five-second open–hold–close loop. |
| `gujian export garden --animate -o garden.blend` | Import into a new, empty Blender background process and save an editable project. Tested with Blender 5.3. Set `BLENDER` to the executable if needed. |

All project commands except `init` and `schema` accept a directory or a JSON file and default to the current directory. The HTML slider always works. `--animate` adds a track for external players. A Blender export includes the assembled meshes, materials and optional keys. Add your own camera and lights for a new film.

**Keep source files outside the output directory.** Initialization accepts only a new or empty directory. A build replaces its own named files in an empty or previously managed directory, marked by `.gujian`. Export refuses to replace an existing model.

## Three recipes

| Field | Meaning and accepted values | Default |
|---|---|---|
| `sides` | Pavilion sides, 4, 6 or 8 | 6 |
| `radius` | Pavilion centre to post centre, 1.8–8 m | 2.65 |
| `column_height` | Post height above its footing, 1.8–10 m | 3.15 |
| `column_radius` | Post radius, 0.09–0.36 m | 0.16 |
| `column_finish` | `vermilion`, `timber` or `oxblood` | `vermilion` |
| `doukou` | Size unit for the simplified bracket, 0.04–0.12 m | 0.066 |
| `steps` | Courses of simplified bracket arms, 1–4 | 3 |
| `overhang` | Additional radius to the eaves, 0.6–2.4 m | 1.05 |
| `rise` | Roof rise along a facet centreline, 0.8–13.6 m | 2.42 |
| `upturn` | Corner lift, greater than 0 and up to 2.04 m | 0.43 |
| `tiles` | `green`, `blue`, `ochre` or `charcoal` | `green` |
| `railings` | Rails between posts, leaving the south entrance open | `true` |
| `span` | Bay only, distance between post centres, 1.6–8 m | 3.2 |
| `scale` | Film bracket only, uniform multiplier, 0.05–10 | 1 |

[The pavilion](../examples/pavilion/building.json) uses the first twelve fields. [The bay](../examples/bay/building.json) uses `span`, `column_height` and `doukou`. [The film bracket](../examples/bracket/building.json) accepts only `scale`. Unspecified parameters take their defaults. Unknown fields, duplicate JSON keys and non-finite numbers fail validation. Use integers for sides and steps.

The pavilion derives each span from `2 × radius × sin(π / sides)`. The generator rejects adjacent bases that overlap or brackets that exceed the available span. Overhang must be smaller than radius. Rise must exceed 1.6 times the corner lift and stay within 1.7 times the radius. Corner lift is limited to 85% of overhang. Run `check` after edits to catch these combined constraints.

## Assembly and coordinates

`Pose(x, y, z, yaw)` uses right-handed coordinates with Z up. Yaw is counterclockwise about Z in radians. Each component supplies named local frames. The parent must already be present.

```python
from gujian import Assembly, Beam, Column, Joint, Pose, save

bay = Assembly("Span study")
bay.add("left", Column(), Pose(x=-1.8))
bay.add("right", Column(), Pose(x=1.8))
bay.add("beam", Beam(3.6), joints=(
    Joint("left", "top", "start"),
    Joint("right", "top", "end"),
))
save(bay, "span-study", animate=True)
```

Change the beam to `Beam(3.61)` and the second joint fails. The first joint sets the pose by aligning the child’s plug with the parent’s socket. Every additional joint must agree in position and yaw within 0.000001 m and 0.000001 rad. `attach` defaults to parent `top` and child `base`.

| Component | Named installation frames |
|---|---|
| `Platform` | `base`, `top`, and `post-1` through `post-N` |
| `Footing`, `Boards`, `Roof`, `Finial`, `BracketPiece` | `base`, `top` |
| `Column` | `base`, `top`, `head` for the frieze and `rail` for the railing |
| `Dougong` | `base`, `top` and `course-1` through `course-N` |
| `Beam` | `start`, `end`, `base`, `top` |
| `Railing`, `Frieze` | `start`, `end` |
| `Rafters` | `tie-1` through `tie-N` and `top` |

The default pavilion has 40 logical components and 61 joints. A complete tile surface counts as one component here. Switch to `Pavilion(sides=8).build()` for 52 components and 81 joints. Assemblies track design connections and order. Contacts, strength, stability and historical dimensions need independent review.

For a new component, implement [`Component`](../gujian/assembly.py) as a frozen, hashable dataclass with a `layer` string, an `anchors()` map of local poses and a `mesh()` method returning a [`Mesh`](../gujian/mesh.py). Use JSON-compatible parameters. Identical recipes share a mesh in the GLB. Each occurrence has its own node, ID, transformation and joint metadata. `assembly.json` keeps Z up. The GLB uses Y up and maps `(x, y, z)` to `(x, z, -y)`.

## Reuse the Hall's bracket

[Run this 19-component example](../examples/reuse.py) after installation.

```sh
python3 examples/reuse.py new-bay
```

`HallBracket(scale=0.48).install(frame, parent="left-post", prefix="left-")` attaches seven pieces to the post. The last bearing sits forward of the post. A beam spanning two such bearings inherits that offset. Give each set a different prefix. Local occurrence IDs change while each `source` continues to point to its counterpart in the film.

The original seven meshes contain 10,420 triangles in total. The [packer](../tools/showcase/pack_bracket.py) reads the installed scale, source IDs and material slots from the film, rebases the meshes to local frames and packs a reduced paint texture. The bracket example preserves the shapes and order with simplified shading. The pavilion’s `Dougong` is separately parameterized for a variable number of courses.

## Explore and trace a part

- In the Hall, select **Watch 15 s**, pause, then select **Explore this frame in 3D**. [Frame 105](https://kelaocai.github.io/tiantan/explore/?lang=en&frame=105) is under the eaves. [Frame 190](https://kelaocai.github.io/tiantan/explore/?lang=en&frame=190) shows all three roof tiers separated. The viewer reuses the film’s camera, lens and 48 sector offsets per roof. Its materials, surrounding terrace and framing on narrow screens differ from the film. Move the slider to return to free assembly.
- [Look under the eaves](https://kelaocai.github.io/tiantan/explore/?lang=en&view=joint), [step inside](https://kelaocai.github.io/tiantan/explore/?lang=en&view=inside) or [inspect a projecting arm](https://kelaocai.github.io/tiantan/explore/?lang=en&model=bracket&part=arm-2&open=80). Drag to orbit. Use the wheel or pinch to zoom.
- Pick any of the seven pieces and choose **Find this piece in the hall**. Its film ID stays the same in both views. **Open one bracket set** brings you back to that piece. Selecting a different set around the hall opens the seven-piece example with no part selected.
- Drag the lower slider. Select a layer name to isolate it or use its eye to toggle visibility. On a phone open **Layers** first. Click a component and follow its support where one is defined. Copy the address bar to share the model, preset view, separation and selected part.
- [Download the source tree](https://github.com/kelaocai/tiantan) and open [`explore/index.html`](explore/index.html) locally to browse all three models offline. In the Hall, the IDs match `python3 tt.py parts p-6606f5230016cd-01` after `python3 tt.py world`.
- The browser Hall uses 320 mesh prototypes and 39,294 instances, including 32,256 tile pieces and 144 tile substrates. Fine curves and paint are simplified for the screen. The Hall GLB requires `EXT_mesh_gpu_instancing` and `KHR_mesh_quantization`. The three-colour study changes tiles on the same geometry. The earlier building had a different form.

## Rebuild the showcase

To check a camera move early, [start with key poses and a 3 fps pass](RENDERING.en.md). The commands below still build the entire sequence directly.

Only maintainers rebuilding the film-derived assets need this section. Use Python 3.10–3.12, the [film dependencies](../requirements.txt), Blender 5.3, FFmpeg with libx264 and ffprobe. Start in the repository root. Choose a new Blender filename.

```sh
python3 -m pip install -r requirements.txt
python3 tt.py world
python3 tools/showcase/pack_bracket.py
python3 tools/showcase/web_model.py --glb work/models
mkdir -p work/frames
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P tools/showcase/build.py -- "$PWD/work/assembly.blend"
blender -b work/assembly.blend -o "//frames/####" -a
python3 tools/showcase/encode.py work/frames --movie work/assembly.mp4 --preview work/assembly.webp
```

The [shot file](../tools/showcase/shot.json) specifies the camera, lens, framing and sample count. At 24 fps, frame 1 is time zero. Frame 361 is the next cycle’s first pose. Export frames 1–360. The movie uses 40,261 objects including the three terraces. Its 15-second motion is separate from the five-second GLB track. `encode.py` checks every PNG and validates both outputs. Its default destinations are the two repository previews. Replacing existing previews requires `--replace`.

To regenerate the pinned Three.js bundle or check the GLBs, run these optional commands with Node.js and npm.

```sh
npm ci --prefix tools/viewer
npm run build --prefix tools/viewer
node tools/viewer/validate.mjs work/models/*.glb
```

To stage the viewer for static hosting, run `python3 tools/showcase/stage_site.py work/site --revision "$(git rev-parse HEAD)"` from a committed checkout. This makes a new self-contained directory with the MP4 and guide links pinned to that commit. It does not publish the site.

[Verification](TESTS.en.md) · [Film scene guide](SCENE.en.md) · [Evidence](EVIDENCE.en.md) · [Licences and credits](../NOTICE.en.md)

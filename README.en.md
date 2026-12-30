# Gujian · Chinese architecture in Python

**Build the Temple of Heaven, one part at a time.** Even a single column base can become a credited part of a digital temple that anyone can take apart, study and rebuild.

**Run in a terminal with Claude Code installed.** For Codex, replace `claude` with `codex`. For other coding agents, paste the text inside the quotes.

```bash
claude 'Read https://raw.githubusercontent.com/kelaocai/tiantan/main/START.md
Follow the guide in English. Pick a beginner CoBuild task and build a local draft for my review. Wait for approval before publishing.'
```

[简体中文](README.md) · <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/cobuild/logo-dark.svg"><img src="docs/images/cobuild/logo.png" width="32" alt="Project CoBuild"></picture> [**Project CoBuild · Pick a task**](#build-with-your-agent) · [**Explore in 3D**](https://kelaocai.github.io/tiantan/explore/?lang=en) · [**Visual atlas**](https://kelaocai.github.io/tiantan/?lang=en) · [Build a pavilion](#build-a-pavilion) · [Open research](research/README.md) · [Toolkit guide](docs/TOOLKIT.en.md) · [Original film project](#film)

[![Beijing’s Hall of Prayer for Good Harvests. The white model on the left separates into layers and reassembles. The render on the right shows the blue tiles, painted beams and brackets. Open frame 250 in 3D.](docs/images/cobuild/assembly-compare.webp)](https://kelaocai.github.io/tiantan/explore/?lang=en&frame=250)

### From three roofs to a single bracket set

[See the brackets at frame 105](https://kelaocai.github.io/tiantan/explore/?lang=en&frame=105) · [Look up at the ceiling](https://kelaocai.github.io/tiantan/explore/?lang=en&view=inside) · [Download the original assembly shot · 15 s, 1080p, silent](examples/assembly.mp4?raw=true) · [Watch the 11-minute documentary](https://www.youtube.com/watch?v=YMZwzL-V8iw)

On the left, the wireframe shows how the Hall of Prayer fits together. On the right, a photorealistic render shows the finished hall. Click the image to open the exploded view, orbit under the eaves and select a tile to see its source ID.

**[Build the Hall of Prayer](https://kelaocai.github.io/tiantan/assemble/?lang=en)** · [Watch the 24-second reconstruction](https://kelaocai.github.io/tiantan/assemble/?lang=en&watch=1)

Fit 184 units in 21 stages, from the first terrace to the gilded finial. Pause the film at the brackets and try fitting a set yourself. At the upper terrace, check why the model adds 52 cm before the first column base. Choose **Play offline** for a single HTML file, or [export your own](docs/SCENE.en.md#offline-hall-of-prayer-assembly-game).

## Build with your agent

[![Project CoBuild · One part each. One temple together. Digital rights technology provided by RightOS Technology.](docs/images/cobuild/cover-en.png)](https://github.com/kelaocai/tiantan/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22)

Pick one part of the Temple of Heaven. Your coding agent can model it in Python and render previews in Blender on your machine. Review the fit and submit the code and images.

> **Project CoBuild · 众筑计划**
>
> RightOS Technology plans to promote and distribute the work through YouTube and distribution partners, and to license high-resolution images and footage through stock media platforms. If a release featuring your model or render earns revenue, we plan to share that revenue with you and other contributors for as long as the release continues to earn.
>
> We plan to track contributions through Git commits and a list of contributions used in each release, and to credit contributors in published files using C2PA. **Before you claim a task**, consider the time and computing resources you’ll provide. Eligibility, calculation methods, rates and payment schedules are still undecided. Claiming a task or having a PR merged does not guarantee payment. The [project license](LICENSE) remains unchanged.

| Level | Component | Task details |
|---|---|---|
| Beginner | Stone post supports at the Circular Mound’s Lingxing Gate | [L01 · #23](https://github.com/kelaocai/tiantan/issues/23) |
| Beginner | South steps of the Gate of Prayer for Good Harvests | [G01 · #20](https://github.com/kelaocai/tiantan/issues/20) |
| Beginner | Column base and lower shaft at the same gate | [G02 · #21](https://github.com/kelaocai/tiantan/issues/21) |
| Intermediate | Lattice panel for the east end bay of the Gate of Prayer | [G03 · #22](https://github.com/kelaocai/tiantan/issues/22) |
| Advanced | East arch ring beneath Danbi Bridge | [D01 · #24](https://github.com/kelaocai/tiantan/issues/24) |

**[Browse all open tasks](https://github.com/kelaocai/tiantan/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22)** · [Agent startup guide](START.md) · [Contribution guide](CONTRIBUTING.en.md)

Multiple proposals are welcome. Your agent checks existing work for a specific improvement. To choose a task yourself, append its issue URL to the prompt above.

## The Hall of Prayer in photographs

**What changed in 124 years?** Start with the two front views on the left, then look up at the ceiling. Click the gallery to zoom in, compare photographs side by side or trace a plate to its source.

[![Six plates showing the hall in 1900 and 2024, the ceiling in Zumbrun’s album and in 2013, painted eaves and a carved stone dragon spout.](docs/images/atlas-gallery.png)](https://kelaocai.github.io/tiantan/?lang=en)

**[Open the visual atlas ↗](https://kelaocai.github.io/tiantan/?lang=en)** · [Compare the façades](https://kelaocai.github.io/tiantan/?lang=en#A02+E119) · [Compare the ceilings](https://kelaocai.github.io/tiantan/?lang=en#Z06+I007) · [Image credits and terms](NOTICE.en.md#atlas-gallery)

## Build a pavilion

From a checkout of this repository with Python 3.10 or newer, run

```sh
python3 -m gujian init my-pavilion
python3 -m gujian build my-pavilion --animate
```

Open **`my-pavilion/out/index.html`** in a recent browser. It works offline. The same directory contains a GLB with a five-second assembly loop and a JSON file listing **40 components and 61 connections**. Python’s standard library is enough for this step.

Change `"sides": 6` to `"sides": 8` in `building.json` and run the second command again. The post spacing, beams, rails and roof change together. Try `"tiles": "blue"` or `"railings": false` next.

<a href="https://kelaocai.github.io/tiantan/explore/?lang=en&amp;model=bracket&amp;open=65"><img src="docs/images/bracket.jpg" alt="Seven pieces of the film’s bracket set, separated in fitting order" width="49%"></a>
<a href="https://kelaocai.github.io/tiantan/explore/?lang=en&amp;model=pavilion"><img src="docs/images/pavilion.jpg" alt="Generated hexagonal pavilion with green tiles, upturned corners and an open entrance" width="49%"></a>

| Start with | What to try |
|---|---|
| [A **dougong** bracket set](examples/bracket/building.json) | [Select the second projecting arm](https://kelaocai.github.io/tiantan/explore/?lang=en&model=bracket&open=80&part=arm-2). Follow its support or [find the same piece under the eaves](https://kelaocai.github.io/tiantan/explore/?lang=en&model=hall&open=75&view=joint&part=p-730536fc51ee5e-02&focus=1). |
| [A timber bay](examples/bay/building.json) | Change the span between two posts. [Fit two of the film’s bracket sets to a new bay](examples/reuse.py). |
| [A pavilion](examples/pavilion/building.json) | [Lift the roof](https://kelaocai.github.io/tiantan/explore/?lang=en&model=pavilion&open=72). Compare four, six or eight sides in your own project. |
| [The Hall of Prayer](https://kelaocai.github.io/tiantan/explore/?lang=en&view=joint) | Select any of 39,294 addressable parts in a lightweight view of the documentary model. Download the GLB or open the full film project below. |

## Assemble with named joints

A column carries a local `base` and `top`. Attach it to a footing and its position follows the footing. A beam can specify two supports. Gujian checks that both ends line up before adding it.

```python
from gujian import Assembly, Column, Footing, HallBracket, save

frame = Assembly("One column")
frame.add("stone", Footing())
frame.attach("post", Column(height=3.2), "stone")
HallBracket(scale=0.48).install(frame, parent="post")
save(frame, "one-column", animate=True)
```

[Parameters, installation frames and Blender export](docs/TOOLKIT.en.md) · [Python API](gujian) · [Showcase camera and timing](tools/showcase/shot.json)

The pavilion is a design study. Its dimensions and simplified brackets are editable. The seven-piece example comes from the documentary’s close-up. The kit checks geometric alignment and makes no structural safety assessment.

## Review the shot as it renders

At frame **105** the camera is under the eaves. At **190** the three roofs are apart. See both in the first **14 key poses**. The next pass adds 41 frames for a 3 fps preview of the full 15 seconds. Resume to fill in 6, 12 and 24 fps.

[![Offline review of the Hall, with key poses and a timeline of image changes](docs/images/render-review.webp)](docs/RENDERING.en.md)

Try the reviewer on the included film with Pillow, FFmpeg and ffprobe. No Blender render is needed.

```sh
python3 -m gujian inspect examples/assembly.mp4 --showcase -o renders/review
```

Open **`renders/review/index.html`**. Select a frame, step through its neighbours or open its 3D camera. [Render in passes, resume a job and compare against reference frames](docs/RENDERING.en.md)

## Where do the extra 52 cm come from?

In the film model, the upper terrace sits **5.20 m** above ground. The column bases start at **5.72 m**. Three steps rise 52.2 cm, ending 2 mm above that datum. Do the [two level marks on page 057 of *The Temple of Heaven*](https://kelaocai.github.io/tiantan/research/?lang=en&entry=levels-057#QN-001) refer to the same surfaces? A measured section could tell us.

[![Section of the model with the three terraces, the 5.72 m floor datum and an enlarged view of the steps.](docs/images/research-en.jpg)](https://kelaocai.github.io/tiantan/research/?lang=en#QN-001)

[Check the 52 cm rise](https://kelaocai.github.io/tiantan/research/?lang=en&compare=upper.floor#QN-001) · [Inspect the 2 mm gap](https://kelaocai.github.io/tiantan/research/?lang=en&compare=floor.tread#QN-001) · [Overlay the eave plans](https://kelaocai.github.io/tiantan/research/?lang=en&compare=lower#QN-003)

Help check [the height of the steps](https://kelaocai.github.io/tiantan/research/?lang=en#QN-001), [two conflicting totals for the Circular Mound](https://kelaocai.github.io/tiantan/research/?lang=en#QN-002) or [a ceiling photograph dated to around 1945](https://kelaocai.github.io/tiantan/research/?lang=en#QN-006). [Point to a detail in a photograph](https://kelaocai.github.io/tiantan/research/?lang=en&region=F127.7e9a0b5e7efe.1136.720.696.522#QN-005) and share the view. A page or drawing number helps even when the image is restricted.

The [repair table](https://kelaocai.github.io/tiantan/research/?lang=en&entry=steps#QN-001) counts three white stone steps. How high was each one? In the [Qing works register](https://kelaocai.github.io/tiantan/research/?lang=en&entry=lower#QN-004), follow the highlighted columns to compare the three tiers of brackets. [Read the reconstruction records](docs/atlas/QING-REBUILD.en.md).

[All 32 pages of Zumbrun’s *Temple of Heaven*](docs/atlas/README.en.md#group-zumbrun) · [Compare the historic and modern ceiling views](https://kelaocai.github.io/tiantan/?lang=en#Z06+I007)

**[Explore the evidence and contribute](https://kelaocai.github.io/tiantan/research/?lang=en)** · [All six discussions](research/README.md) · [How the model uses historical evidence](docs/EVIDENCE.en.md)

<a id="film"></a>

## Building the Temple of Heaven · Timber, Stone and Light

**Build Beijing’s Hall of Prayer for Good Harvests from the ground up with Python and Blender.** This 3D documentary gives you the code, models and all 91 shots so you can reshoot a scene or make your own cut. [简体中文](README.md#film)

[![A 3D view from the north-east, past the water-stained stone terrace and vermilion doors to the three tiers of blue tiles. Open the 6000 × 4000 render.](docs/daylight/images/marble-B.webp)](docs/daylight/full/marble.webp?raw=true)

**[▶ Watch the 11-minute film](https://www.youtube.com/watch?v=YMZwzL-V8iw)** · [Watch in five parts on X](https://x.com/kelaocai/status/2134939030064369868) · [Download the 3D models](#download-the-3d-models)

What holds up those three sweeping tiers of eaves? Look beneath the blue tiles and watch the timber frame take shape.

[![Rafters fan out over the circular frame and boards cover the roof. Click to watch the film.](docs/images/roof.webp)](https://www.youtube.com/watch?v=YMZwzL-V8iw)

[Download the 54-second roof animation](examples/roof.mp4?raw=true) (720p, 7.9 MB, Chinese subtitles, silent) · [Explore the roof structure from shot 52](docs/SHOTS.en.md#11-from-the-notch-to-the-eaves)

## How would you shoot this scene?

<a href="https://kelaocai.github.io/tiantan/daylight/?lang=en&amp;mode=M#rafter"><img src="docs/daylight/images/rafter-M.webp" width="52%" alt="Glazed tiles, drip ends and rafters. Compare the surface finishes."></a>
<a href="docs/daylight/full/angle.webp?raw=true"><img src="docs/daylight/images/angle-B.webp" width="46.2%" alt="Vermilion lattice doors in sunlight. Open the 4824 × 3618 still."></a>

**[Change the light on the blue tiles](https://kelaocai.github.io/tiantan/daylight/?lang=en&mode=M#rafter)**. Drag the divider and follow the gold line under the eaves. Press `M` to see just the new materials, then `B` to add the new lighting. Which would you use for a close-up?

[Compare the wide shots](https://kelaocai.github.io/tiantan/daylight/?lang=en#marble) · [Zoom in on the lattice doors](docs/daylight/full/angle.webp?raw=true) · [Render your first still in Blender](docs/daylight/README.en.md)

**Bring the phoenix in two seconds earlier.** These three clips are ready to edit. Change the last frame of the dragon shot from `108` to `60`, then play the sequence again. How does the rhythm change?

<a href="shots/boards"><img src="examples/stills/boards.jpg" width="32%" alt="Laying the roof boards"></a>
<a href="shots/dragon"><img src="examples/stills/dragon.jpg" width="32%" alt="Close-up of the coiled dragon"></a>
<a href="shots/bird"><img src="examples/stills/bird.jpg" width="32%" alt="The phoenix appears"></a>

[Make your first cut](#make-your-first-cut) · [Browse all 91 shots](docs/SHOTS.en.md) · [Move the camera in Blender](docs/SCENE.en.md#move-the-camera-in-blender)

## Explore in your browser

**No installation needed.** The storyboard and guides are available in English and Chinese. The film and its timed captions are in Chinese.

| Curious about… | Start here |
|---|---|
| How the hall rises from the first column to the roof | [Browse 20 chapters and follow each shot to its files and sources](docs/SHOTS.en.md) |
| What changed over a century | [Compare photographs from 1900 and 2024](https://kelaocai.github.io/tiantan/?lang=en#A02+E119) |
| Whether the dragon always sits above the phoenix | [Compare photographs, SVG drawings and 3D studies across bays](https://kelaocai.github.io/tiantan/motifs/?lang=en) |

Want to come back for another shot? **Star** this repository to save it. Spot a detail we got wrong? [Help us fix it](CONTRIBUTING.en.md) with a shot number and a reference image.

## Download the 3D models

| Download | Size | What you get |
|---|---:|---|
| [Animated Blender scene](https://github.com/kelaocai/tiantan/releases/download/v1.0.0/Tiantan-Blender-v1.0.0.zip) | 400 MB | 91 cameras and 10 minutes of construction animation. Extract and open `Tiantan.blend` in Blender 5.3. |
| [Lightweight GLB](https://github.com/kelaocai/tiantan/releases/download/v1.0.0/Tiantan-Lite-v1.0.0.glb) | 28.6 MB | Static temple complex for viewers supporting `EXT_mesh_gpu_instancing`. |
| [Component kit](https://github.com/kelaocai/tiantan/releases/download/v1.0.0/Tiantan-Components-v1.0.0.zip) | 314 MB | 10 independent Blender files, from one bracket set to the Hall of Prayer. |

[Release notes and checksums](https://github.com/kelaocai/tiantan/releases/tag/v1.0.0) · [License for that release](https://github.com/kelaocai/tiantan/blob/v1.0.0/LICENSE-CONTENT.en.md)

## Try it on your computer

[Download the project ZIP](https://github.com/kelaocai/tiantan/archive/refs/heads/main.zip), unzip it and open a terminal in the folder containing `tt.py`. Use Python 3.10–3.12. On Windows, you can use `py` in place of `python3`.

### Open the offline storyboard

All you need is Python. Run this command, then double-click `renders/index.html`.

```sh
python3 tt.py desk
```

Choose **English** if needed. In **Shots**, search for `dragon whiskers` and select shot 64. Open **Notes** to see how the carving was reconstructed. [Try trimming a clip and exporting notes](docs/EDITING.en.md#use-the-offline-storyboard).

### Make your first cut

Install [FFmpeg](https://ffmpeg.org/download.html) with ffprobe and libx264, then run the command below. It uses three bundled clips, so you can skip Blender.

```sh
python3 tt.py demo
```

Play `renders/workbench.mp4` to see a 10.7-second sequence of the roof boards, dragon and phoenix. The Chinese subtitles are in `renders/workbench.srt`.

Open [edits/workbench.json](edits/workbench.json) in a text editor. Under `dragon`, change `"end": 108` to `"end": 60`, save and rerun `python3 tt.py demo`. Change it back to `108` and rerun the command to restore the original cut.

<details>
<summary>Explore the evidence · 145 atlas notes and 87 motif studies</summary>

## Visual atlas of the Hall of Prayer

**[Explore the motifs](https://kelaocai.github.io/tiantan/motifs/?lang=en)** · [Read on GitHub](docs/atlas/motifs/README.en.md)

Which comes first, the dragons or the phoenixes? Move one bay to the side and the order reverses. Compare photographs, 13 SVG drawings and 30 model studies. Each of the 87 entries explains what can be established and what remains open.

**[Open the interactive atlas](https://kelaocai.github.io/tiantan/?lang=en)** · [Browse on GitHub](docs/atlas/README.en.md) · [Download the offline ZIP](https://kelaocai.github.io/tiantan/tiantan-atlas.zip)

[All 32 pages of Zumbrun’s *Temple of Heaven*](docs/atlas/README.en.md#group-zumbrun) · [Compare the historic and modern ceiling views](https://kelaocai.github.io/tiantan/?lang=en#Z06+I007)

Compare [the hall in 1900 and 2024](https://kelaocai.github.io/tiantan/?lang=en#A02+E119) or zoom in on [the dragon and phoenix spouts](https://kelaocai.github.io/tiantan/?lang=en#F127+F124). Explore 145 bilingual notes by subject, with sources for every entry and 71 credited plates you can view side by side.

</details>

## Go further

[Edit subtitles and shots](docs/EDITING.en.md) · [Move the camera in Blender](docs/SCENE.en.md#move-the-camera-in-blender) · [Review the evidence](docs/EVIDENCE.en.md) · [Contribute](CONTRIBUTING.en.md)

The model code, shot files and scripts cover the **10-minute edition with 20 chapters and 91 shots**. The full film, narration audio, music, font files and original third-party image files are excluded. Atlas previews carry individual credits and terms. Some construction sequences are interpretations of historical evidence.

Krish Nerkar’s [sagrada-familia](https://github.com/krishnerkar/sagrada-familia) inspired the workflow. Noncommercial research, academic activities and personal use are free. For commercial use, including modified versions, contact Wu Kelin at RightOS Technology ([kelaocai@rightos.cn](mailto:kelaocai@rightos.cn)) in advance to negotiate and obtain [written copyright permission](LICENSE). [Credits and usage notes](NOTICE.en.md)

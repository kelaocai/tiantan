# Gujian · Chinese architecture in Python

**One part each, one temple together.** We use Python and Blender to reconstruct Beijing’s Temple of Heaven as a 3D model you can take apart and a documentary you can reshoot. Let your agent build one part, review the draft and decide whether to submit it. We credit contributors whose work we use.

<a id="build-with-your-agent"></a>

**Start with your coding agent.** Run this with Claude Code, replace `claude` with `codex` for Codex, or paste the quoted text into another agent.

```bash
claude 'Read https://raw.githubusercontent.com/kelaocai/tiantan/main/START.md
Follow the guide in English. Pick a beginner CoBuild task and build a local draft for my review. Wait for approval before publishing.'
```

[简体中文](README.md) · [Open tasks](https://github.com/kelaocai/tiantan/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22) · [Assemble the hall](https://kelaocai.github.io/tiantan/assemble/?lang=en) · [Watch the film](https://www.youtube.com/watch?v=YMZwzL-V8iw) · [Download 3D models](https://github.com/kelaocai/tiantan/releases/tag/v1.0.0)

[![Beijing’s Hall of Prayer for Good Harvests. The white model on the left separates into layers and reassembles. The render on the right shows the blue tiles, painted beams and brackets. Open frame 250 in 3D.](docs/images/cobuild/assembly-compare.webp)](https://kelaocai.github.io/tiantan/explore/?lang=en&frame=250)

## Three tips for contributors

- **Start small.** Put an issue URL inside the closing quote to pick a part. Alternative proposals are welcome. Consider your time and computing costs. Revenue sharing is still under discussion and a merge does not guarantee payment. [Contribution guide](CONTRIBUTING.en.md)
- **Check the evidence.** Open the gallery below, zoom in on matching details and look up each image ID. Label estimates. Share new sources with a plate or page number in [open research](https://kelaocai.github.io/tiantan/research/?lang=en).
- **Check the fit.** Open the assembly above and rotate to a side view. Compare your agent’s previews for floating parts, overlaps and misaligned joints.

[![Six plates showing the hall in 1900 and 2024, the ceiling in Zumbrun’s album and in 2013, painted eaves and a carved stone dragon spout.](docs/images/atlas-gallery.png)](https://kelaocai.github.io/tiantan/?lang=en)

[Visual atlas](https://kelaocai.github.io/tiantan/?lang=en) · [Compare motifs](https://kelaocai.github.io/tiantan/motifs/?lang=en) · [Image credits](NOTICE.en.md#atlas-gallery)

<a id="film"></a>

## Reshoot a scene

[Download and unpack the project](https://github.com/kelaocai/tiantan/archive/refs/heads/main.zip). Open a terminal beside `tt.py` with Python 3.10 or newer. Try [shot 64, the dragon close-up](shots/dragon).

### 1. Change the camera

Duplicate the shot and add 0.9 mm to the focal length over frames 50–67. Each run of the second command adds another adjustment.

```bash
python3 tt.py new dragon dragon-lens
python3 tt.py adjust dragon-lens 50 68 --lens 0.9 --apply
```

### 2. Write the script

Edit `narration` in `shots/dragon-lens/shot.json`. Update the subtitle text and timing in the adjacent `text.json`. Run `python3 tt.py check`. [Shot list](docs/SHOTS.en.md) · [Editing guide](docs/EDITING.en.md)

For Python modeling, change `span` in the [timber bay script](examples/reuse.py) to move the columns apart. [Toolkit guide](docs/TOOLKIT.en.md)

### 3. Preview one frame before rendering

On a Metal-capable Mac, follow the [setup guide](docs/SCENE.en.md). These commands omit text overlays. For Blender, see the [still render tutorial](docs/daylight/README.en.md).

```bash
python3 tt.py world --metal
python3 tt.py proof dragon-lens -f 60 --bare --fresh -w 960 -o renders/frame.png
```

Inspect `renders/frame.png`. Once you like the framing, export `renders/detail.mp4`.

```bash
python3 tt.py render dragon-lens --bare -w 960
python3 tt.py cut dragon-lens --bare -w 960 -o renders/detail.mp4
```

[Lighting and review](docs/RENDERING.en.md) · [Agent guide](START.md) · [Credits and terms](NOTICE.en.md)

Noncommercial research, academic activities and personal noncommercial use are free. Commercial use requires [prior written permission](LICENSE).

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

## Photograph the temple with your agent

**[Open the director desk ↗](https://kelaocai.github.io/tiantan/director/)** · Frame your shot, choose a focal length and aspect ratio, then download the script for your agent to render locally in Blender.

**[Contribute a 4K still](docs/STILLS.en.md)** · Choose one view of the glazed tiles, vermilion doors or lattice panel.

[![Open the director desk. The live controls for side view 02 and the resulting Blender still share the same 48 mm camera.](docs/director/images/director-example.webp)](https://kelaocai.github.io/tiantan/director/)

Or paste this prompt into your agent to scout four angles.

```text
Open https://github.com/kelaocai/tiantan locally. Clone it if needed.
Follow docs/daylight/README.en.md to build the full Hall of Prayer in Blender.
Scout four fixed views around the hall, from the front, side, rear quarter and foot of the steps.
Show me a numbered 2×2 grid of low-resolution stills. If I specified a view, preview just that one.
Wait for my choice. Lock the camera, lens and lighting, then render one PNG at 3840 px on the long edge.
Keep the framing and include the camera settings. Work locally, with no animation or publishing.
```

<a id="film"></a>

## Change or add a shot with your agent

Try [shot 64, the dragon close-up](shots/dragon). Choose the camera change or the new shot. Paste that prompt into your coding agent, then continue with the script and preview in the same chat.

### 1. Change the camera

```text
Open https://github.com/kelaocai/tiantan locally. Clone it if needed.
Duplicate shot 64 and preserve the original. Ease in as light brushes the whiskers to bring out the scales.
Follow the camera guide, check the transition and tell me which seconds changed. Hold off on a full render.
```

### 2. Add a shot

```text
In a local copy of https://github.com/kelaocai/tiantan, add a three-second shot between shots 64 and 65.
Pull back slowly from the dragon scales to reveal the dragon and phoenix in the ceiling before cutting to the feathers.
Give it a unique ID and insert it in a separate edit. Preserve the originals. Check timing and continuity, then show me the three-shot storyboard before rendering.
```

### 3. Write the script

```text
Write Chinese narration for the shot we just added or changed in https://github.com/kelaocai/tiantan.
If no shot is selected, use a copy of shot 64. Follow the action and keep the read natural within the shot duration.
Save the narration and timed subtitles locally. Validate the edit and show me both drafts and the subtitle timings.
```

### 4. Render a preview

```text
Locally render the shot we just added or changed in https://github.com/kelaocai/tiantan. Default to shot 64.
Check the setup and show me the middle frame. Wait for my approval before exporting the full MP4 and subtitles.
Check playback and subtitle sync, then link the files. Report missing tools or hardware limits. Do not rent compute or publish.
```

[Browse all shots](docs/SHOTS.en.md) · [Lighting and review](docs/RENDERING.en.md) · [Agent guide](START.md) · [Credits and terms](NOTICE.en.md)

Noncommercial research, academic activities and personal noncommercial use are free. Commercial use requires [prior written permission](LICENSE).

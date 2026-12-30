# Render and review a shot

[简体中文](RENDERING.md) · [Gujian](../README.en.md) · [Toolkit guide](TOOLKIT.en.md) · [Film workbench](../README.en.md#film)

## Start with the finished film

The first command only needs Python 3.10+. For the second, install Pillow 10.2+ and put FFmpeg and ffprobe on your path. The optional `media` extra installs Pillow with the package (`python3 -m pip install '.[media]'`). Run these examples from the repository root.

```sh
python3 -m gujian render showcase --progressive --plan
python3 -m gujian inspect examples/assembly.mp4 --showcase -o renders/review
```

Open **`renders/review/index.html`** offline. Select **Key poses** and frame **105**. Step left or right to see what passes the lens. Select **High motion** to find the largest changes. **Original 3D camera** opens the [online Hall viewer](https://kelaocai.github.io/tiantan/explore/?lang=en&frame=105) at that frame. The 3D view uses a lighter model. All checks and playback work locally.

[![Reviewing key poses on the 15-second Hall shot](images/render-review.webp)](../examples/assembly.mp4?raw=true)

`inspect` writes a portable HTML file with embedded thumbnails, plus a separate `report.json`. The HTML contains frame data and may include camera names, part IDs, job IDs and image hashes. Review it before sharing. An MP4 alone provides no scene geometry.

## Check the framing before committing to 360 frames

The Hall preset uses the [original camera table](../tools/showcase/shot.json). Frames start at 1 and the next loop begins at 361. Every pass uses the full 1920 × 1080 Cycles settings at 24 samples. The early movies are smaller. Rendering stops at the selected pass.

| Pass | New PNGs | PNGs checked so far | Movie | What to check |
|---|---:|---:|---|---|
| `beats` | 14 | 14 | 14 poses held over 360 frames | Clearance under the eaves at 105 and roof separation at 190 |
| `3` | 41 | 55 | 45 frames at 3 fps | Path and timing of the reveal |
| `6` | 45 | 100 | 90 at 6 fps | Movement past the bracket sets |
| `12` | 90 | 190 | 180 at 12 fps | Transitions and short holds |
| `24` | 170 | 360 | 360 at 24 fps | Cuts, flashes and the loop boundary |

The 3 fps grid is 1, 9, 17 … 353. A pose like 105 already fits. Off-grid poses like 190 stay available as stills. All five silent movies run for **15 seconds**. On the same job each source PNG is rendered at most once unless it needs repair. Finishing all passes still takes a full render plus preview encoding.

Use Blender 5.3 with Cycles and FFmpeg with libx264. Set `BLENDER` to the executable if needed. For the built-in Hall, use a source checkout, Python 3.10–3.12 and the [film dependencies](../requirements.txt). The first two commands prepare the film assets. Skip them if those assets are already current.

```sh
python3 -m pip install -r requirements.txt
python3 tt.py world
python3 -m gujian render showcase --progressive --until 3
python3 -m gujian render showcase --progressive
python3 -m gujian inspect renders/showcase --strict -o renders/final-review
```

The default device is CPU. To use a GPU, add the same `--device METAL`, `CUDA`, `OPTIX`, `HIP` or `ONEAPI` choice to each render command. An unavailable device stops the job. Preview encoding needs FFmpeg even if you stop at the key poses. Omit `--progressive` for one pass in frame order, using a separate output directory.

Open the printed **`renders/showcase/index.html`** after Blender starts. While rendering, the page reads the adjacent `progress.js` every four seconds. It follows the newest verified frame until you choose a frame yourself. Reopen the page when resuming a stopped job. Use the selector to switch to a completed preview. Keep this page beside `frames/` and `previews/`. The final movie is `previews/24.mp4`.

### Pause, resume and reuse

- Stop after a pass with `--until beats`, `3`, `6`, `12` or `24`. After an interruption, rerun the same command. Remove the limit to finish. An earlier limit cannot replace a later completed pass.
- Use an empty directory or a matching job with `-o`. Keep the same scene, shot, Blender build, device and sampling settings. One process writes a job at a time. Keep the original sources, film renders and workbench outputs separate.
- Each numbered PNG has a receipt in `receipts/` with the SHA-256 hashes of the scene and frame, build, camera, device, samples and timing. Resume verifies the bytes and decodes each frame. It saves invalid local files in `replaced/` before switching in a verified replacement. Job totals count only newly rendered time. The displayed per-frame time is the original capture time.
- To reuse another job, supply **the same packed scene** and a different output folder. A rebuilt scene can have a different hash. `--reuse-from` reads matching `frames/` and `receipts/` or numbered PNGs with `.lan/receipts/`. It renders missing frames and stops on invalid or incompatible source records. The source stays read-only.

```sh
python3 -m gujian render showcase --scene work/hall.blend --progressive \
  --reuse-from work/previous-job -o renders/replay
```

### Visual acceptance

A normal inspection checks all frames. To review an early pass, state its limit explicitly. For example, use a previous PNG sequence with the same shot dimensions as a visual reference. It can come from a different render.

```sh
python3 -m gujian inspect renders/showcase --until 3 \
  --reference work/approved/frames --tolerance 1 -o renders/comparison
```

Select **Findings** to jump to a flagged frame. Use **Peak detail** to enlarge a lossless crop around the largest difference. **Show reference** switches between the same area in both images. Coordinates start at the upper left (0, 0). Measurements compare the decoded, full-resolution RGB channels. The report records the maximum and mean absolute difference on the 0–255 scale and the number of pixels where any channel exceeds the tolerance. The default tolerance is 0.

| Signal | Interpretation |
|---|---|
| Errors | Missing, extra or corrupt frames, wrong dimensions or RGB depth, invalid receipts, missing references and irregular MP4 timing. A standalone sequence uses `0001.png` onwards and needs `--shot` or `--showcase`. |
| Image warnings | Near-black or white frames, magenta patches, brightness jumps, transient flashes, unusually large changes, repeated images, recurring batch colour shifts and loop seams. They use reduced images and consecutive frame numbers. Only full loops get a seam check. |
| Camera warnings | During rendering Blender casts one ray to the near clip distance and another along the camera displacement against the current pose. A hit includes the part ID or object name. Inspection reads recorded hits. A ray can miss an edge, moving object or obstruction outside the centre. |
| Exit status | `0` for a completed check with no errors, `1` for errors or any warning under `--strict`, `2` for invalid input, setup or processing failures. Ctrl+C during rendering exits with `130`. |

Large changes can be intentional. Inspect the adjoining frames and the original geometry before approving a camera move. MP4 checks use decoded thumbnails and presentation timestamps. Use PNGs for pixel comparisons.

## Bring your own scene

Use a trusted, packed Cycles `.blend` with one camera, independent frames starting at 1, no cuts, external references, simulations, sequencer strips or compositor file outputs. The scene defines the animation, colour management and lighting. Supply a JSON file with even `width` and `height`, integer `fps`, and `frames` (1–9999) or `duration` in seconds. Optional fields are `title`, `samples`, ascending `beats` and `loop`. The renderer checks the scene against this table. Sparse passes that cannot preserve duration and an integer frame rate are skipped. The built-in Hall camera links are for the Hall preset only.

Try the [one-second fixture](../tests/blender_progressive.py) with its [shot table](../tests/progressive-shot.json). Choose a fresh filename. It deliberately puts the camera close to a cube at frame 6 and through its surface at 7. Check for `probe-01` in the findings.

```sh
mkdir -p renders
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 \
  -P tests/blender_progressive.py -- "$PWD/renders/probe.blend"
python3 -m gujian render renders/probe.blend --shot tests/progressive-shot.json \
  --progressive --until 3 -o renders/probe
python3 -m gujian render renders/probe.blend --shot tests/progressive-shot.json \
  --progressive -o renders/probe
python3 -m gujian inspect renders/probe -o renders/probe-review
```

For a standalone package installation, supply the scene and JSON explicitly. The automatic Hall builder uses source files from this repository. [Verification and regression checks](TESTS.en.md)

## Compare materials and lighting

[![A 3D view from the north-east, past the water-stained stone terrace and vermilion doors to the three tiers of blue tiles. Open the 6000 × 4000 render.](daylight/images/marble-B.webp)](daylight/full/marble.webp?raw=true)

<a href="https://kelaocai.github.io/tiantan/daylight/?lang=en&amp;mode=M#rafter"><img src="daylight/images/rafter-M.webp" width="52%" alt="Glazed tiles, drip ends and rafters. Compare the surface finishes."></a>
<a href="daylight/full/angle.webp?raw=true"><img src="daylight/images/angle-B.webp" width="46.2%" alt="Vermilion lattice doors in sunlight. Open the 4824 × 3618 still."></a>

[Switch lighting at the same camera position](https://kelaocai.github.io/tiantan/daylight/?lang=en#marble)

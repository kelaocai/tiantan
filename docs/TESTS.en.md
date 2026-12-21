# Verify your changes

[简体中文](TESTS.md) · **English**

[Home](../README.en.md) / [Editing](EDITING.en.md) / [Contributing](../CONTRIBUTING.en.md)

These checks cover timing, media, geometry and references. The results below describe a baseline run. Historical judgments require separate review.

## Quick checks

```sh
python3 tt.py check
python3 -m unittest discover -s tests -v
python3 tt.py demo
python3 tt.py plan edit:workbench --bare --deep
python3 tt.py desk
```

The baseline has 91 shots, 20 chapters, 14,400 frames, 196 subtitle cues and 61 sources. The demo takes 77, 96 and 84 frames for a total of 257 frames and 514,000 samples per channel. The three supplied plates are each 168 frames with a single video stream. With FFmpeg installed, the tests also decode samples and check timecodes for one- and two-frame inserts between complete shots.

## Check both languages

Run `python3 tools/guide.py` after editing source text or `desk/en.json`. Check changes to all four generated files. Unit tests compare the published indexes with the generated output, including IDs and source links.

Open `renders/index.html`. Find shot 64 with `龙须` and `dragon whiskers`. Set In to 12 and Out to 108. Add the clip and a note. Switch languages and check the selected shot, frame, trim, queue, edit title and note. Export the list to `edits/review.json`. With the demo cache ready, run `python3 tt.py cut edit:review --bare -o renders/review.mp4`. The result should contain 96 frames, or four seconds. Export notes before reloading the page.

## Change one layer at a time

For a cold build, check that the scrolling lotus texture is generated before extracting the gilded relief.

In a separate working copy run `python3 tt.py demo --text`. Record the `sha256` values in the media records in `cache/960/` and `cache/pcm/`. Make one change per experiment. Compare the initial `plan` with the actual hashes and final `plan --deep`.

| Experiment | Baseline result |
|---|---|
| Edit citation line 3 in shot 64 | Only this shot’s composited picture changes. |
| Replace its recording | Only this shot’s mix changes. |
| Change focal length on frames 50–67 | Rerender frames 48–71 and reapply graphics. The other 144 packets match individually. |
| Reorder three shots and trim to 442 frames | Existing shot caches stay unchanged. |
| Move the dragon and phoenix medallion 6 mm along X | Only the target shot’s plate and picture change. |
| Override the blue dragon beam texture for shot 18 | Only this plate and picture change. Shared textures remain intact. Removing the override restores the proof hash. |
| Create an unmodified variant | It inherits completed layers from its parent. |

Patching checks H.264 parameters, verifies retained packets individually and decodes the full result. Assembly checks presentation and decoding times for each frame. Tests also covered combinations of short inserts from 1 to 26 frames between complete shots.

## Geometry and interchange

```sh
python3 tt.py world
python3 tt.py blender --verify
blender -b renders/tiantan.blend --python-exit-code 1 -P tests/blender_preview.py
python3 tt.py timeline edit:workbench --bare
python3 tt.py vse edit:workbench --bare
```

The original public model was reopened in Blender 5.3. Checks covered 31,914 components, 45 embedded textures, 91 cameras and 352 sample times. The largest sampled position difference was about 0.031 mm. This measures numerical agreement between programs and says nothing about physical survey precision. The three-shot edit reopened with six video and audio strips spanning 257 frames, or twelve strips with separate stems. Each OpenTimelineIO clip was checked on readback for In, duration and media reference.

All 91 cameras were visited in different orders in the Blender sidebar. Checks included frame, preview bounds and active camera. A 26-second four-track edit was compared with the original mix using 1,248,000 valid samples at 48 kHz.

The original storyboard layout was checked at nine desktop browser widths from 320 to 1440 pixels. A 600-second test film with matching timecodes was used to check all 91 jumps, references, single-frame steps, trim boundaries and import/export. Browser seeking can vary. Frame numbers and container checks determine the final cut.

## Test environment and refreshing examples

Baseline development and verification used macOS, Apple M1 Max, Python 3.10 and 3.12, FFmpeg 8.1.2, Blender 5.3.0 and OpenTimelineIO 0.18.1. A separate Python 3.12 environment used numpy 1.26.4, Pillow 12.3.0, scipy 1.15.3, opencv-python-headless 4.11.0.86 and resvg-py 0.5.0. Windows and Linux have not been exhaustively tested. GPUs, lighting environments and encoder versions may produce different pixels or streams.

Preview the reshoot plan with `python3 tools/refresh_examples.py`. Use `python3 tools/refresh_examples.py --apply` only in a separate copy without `local/`. Verify regenerated media records and inspect the images. Review new references and numbers individually using the [evidence guide](EVIDENCE.en.md).

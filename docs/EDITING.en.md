# From one shot to a finished cut

[简体中文](EDITING.md) · **English**

[Home](../README.en.md) / [Shot index](SHOTS.en.md) / [3D guide](SCENE.en.md) / [Checks](TESTS.en.md)

## Find your files

Run commands in the folder that contains `tt.py`. The [first cut](#make-a-first-cut) uses the three supplied shots and requires only Python 3.10–3.12, FFmpeg and ffprobe. The [3D guide](SCENE.en.md) covers extra dependencies.

```text
project.json              Frame rate, sample rate and original shot order
chapters/well.json        Shots in the caisson chapter
edits/film.json           Chapters in screening order
edits/workbench.json      Three trimmed clips for the demo
shots/dragon/
  shot.json               ID, shot number, narration, sources and original timing
  camera.csv              Camera, construction clock, environment and light per frame
  scene.json              Grade, camera channels and component overrides
  text.json               Date, citations, subtitle frames and diagrams
  mix.json                Gain in dB for voice, ambience and music
sources.json              Authors, titles, source locations and links
desk/en.json              English text for the storyboard and generated indexes
local/                    Your licensed assets, ignored by Git
build/                    Generated scene, textures, environment and binaries
cache/                    Media and validation records for each shot
renders/                  Files for viewing and editing
```

Frame numbers start at 0. Shot 64 (`dragon`) starts at frame 9,816, or 06:49:00 in minutes, seconds and frames. Its 168 frames run from 0 to 167. The range `start=12, end=108` includes frames 12 through 107, a total of 96. Each frame spans 2,000 samples per channel at 48 kHz.

Use a separate edit list to change the running order or repeat a shot. Keep `anchor`, `slot`, `frames` and the construction clock in `camera.csv` intact. Components, overlays and simulated events depend on them.

## Make a first cut

Save this as `edits/lantern.json`. Start the filename with a lowercase letter. Use lowercase letters, digits, hyphens and underscores.

```json
{
  "title": "Looking up at the medallion",
  "sequence": [
    {"shot": "boards", "start": 28, "end": 82},
    {"shot": "bird", "start": 12, "end": 106},
    {"shot": "dragon", "start": 27, "end": 155}
  ]
}
```

```sh
python3 tt.py demo
python3 tt.py list edit:lantern
python3 tt.py cut edit:lantern --bare -o renders/lantern.mp4
python3 tt.py srt edit:lantern -o renders/lantern.srt
```

Open `renders/lantern.mp4`. The three ranges give 276 frames, or 11.5 seconds. The matching SRT contains the original Chinese captions.

An entry such as `{"chapter":"well"}` includes a whole chapter. Command-line selectors accept `64`, `61-66`, `chapter:well`, `edit:film` or a comma-separated combination. Use `list --json` to find each clip on the new timeline.

`--bare` keeps colour grading, skips graphics, lettering, archive images and credit cards, and writes a separate SRT. Whole shots reuse their encoded video. Trimmed sections are encoded again for frame accuracy. Audio is cut and joined in PCM at sample boundaries before AAC encoding. The output is replaced after the video packets and chapter times pass validation.

## Use the offline storyboard

Run `python3 tt.py desk` and open `renders/index.html`. The first visit follows the browser language. Use **English** or **简体中文** in the header to switch. The page remembers your choice when local storage is available.

1. In **Shots**, type `dragon whiskers` or `龙须`. Select shot 64 and open **Notes** for narration, reconstruction decisions and source links. **Export original captions (Chinese)** preserves the production JSON.
2. In **Edit list**, set In to `12` and Out to `108`. Choose **+ Add clip**. Repeat for other shots or use **+ Add shot** for the whole shot. Import appends clips. The arrows reorder them.
3. Choose **Export** and save `review.json` in `edits/`. For shots 57, 64 and 65, run `python3 tt.py demo`, then `python3 tt.py cut edit:review --bare -o renders/review.mp4`. Other shots need matching media in the cache.
4. Use **Note** to pin feedback to a frame. Export your Markdown notes and edit list before closing. Language changes keep your work on the page. Reloading clears it.

Stills support time selection but stay fixed. For playback, use **Open film** with a local 600-second cut matching the original timecodes. The 11-minute release and short demos have different timing. Space toggles playback, left/right step frames, up/down change shots, I/O mark the first and last included frames, L loops, N adds a note, F toggles full screen and M toggles sound.

## Change a caption or source

1. Install the graphics dependencies and MiSans using the [3D guide](SCENE.en.md). Run `python3 tt.py demo --text -o renders/text.mp4` to reuse the same plates.
2. Run `python3 tt.py new dragon dragon-study` once. Edit `shots/dragon-study/text.json`. The three `citation` lines give the institution or author, title and precise location, then the measurement convention or inference.
3. Check a proof frame and rebuild the picture. Check spacing against the original frame and the bottom subtitles. Test citations on both light and dark backgrounds.

```sh
python3 tt.py check
python3 tt.py proof dragon-study -f 44 -o renders/note.png
python3 tt.py plan dragon-study --json
python3 tt.py render dragon-study --layer picture
python3 tt.py cut dragon-study -o renders/dragon-study.mp4
```

`sources` in `shot.json` refers to `sources.json`. Check captions, narration and references together and place new voice recordings in the local asset folder. Changing only a source URL leaves the picture intact. `graphics` in `text.json` controls measurement lines and diagrams. See `src/captions.py` for opening titles, credits and archival images. The English reading text in `desk/en.json` is separate from the timed film captions.

## Replace the sound

Put WAV or FLAC files in `local/audio/dragon-study/`. WAV takes precedence when both exist. A variant inherits each missing layer from its parent. Unavailable layers are silent.

| Filename stem | Material | Gain |
|---|---|---|
| `voice` | Narration | `voice_db` |
| `ambience` | Location sound, action or Foley | `ambience_db` |
| `music` | Licensed music | `music_db` |

Use mono or stereo, preferably 48 kHz, matched to the full shot. Short files are padded with silence. Longer files raise an error. Gain is relative in dB, with 0 preserving the original level. The project makes no online speech requests. For continuous sound, edit across shots first and split at whole-frame boundaries.

```sh
python3 tt.py plan dragon-study --bare
python3 tt.py render dragon-study --bare --layer sound
python3 tt.py cut dragon-study --bare -o renders/sound-check.mp4
```

## Use your own renderer

Create a variant with `new`. Supply a Blender render, other render or filmed shot as constant 24 fps, 16:9 SDR video matching the shot length. Supported widths are 320, 640, 960, 1280, 1920 and 3840. MOV, MP4 and MKV imports use the first video stream. Add sound separately as above.

```sh
python3 tt.py import-plate dragon-study my-render.mov
python3 tt.py plan dragon-study -w 1920 --bare
python3 tt.py render dragon-study -w 1920 --bare
python3 tt.py cut dragon-study -w 1920 --bare -o renders/mine.mp4
```

This example assumes 1920 × 1080. For graded footage set `grade` in `scene.json` to `"off"`. The imported plate at `local/plates/1920/dragon-study.mkv` takes priority over procedural rendering. Remove it to return to the native scene. Replacing an existing import requires `--replace`. When changing the camera, update its parameters for diagram projections or disable incompatible measurement lines.

## Inspect the cache

```sh
python3 tt.py plan edit:film -w 3840 --dirty --deep
python3 tt.py render 64 --layer picture -w 3840
python3 tt.py cut edit:film -w 3840 -o renders/new-film.mp4
```

This example assumes an existing 4K cache. The supplied examples are 960 pixels wide. By default `cut` reads valid cached files. Add `--build` to build missing or changed shots. A full film can be expensive to render.

- `cache/3840/dragon/` holds `plate.mkv` (ungraded RGB), `picture.mp4` (graphics included) and `bare.mp4` (clean picture). `cache/pcm/dragon/sound.wav` is independent of resolution.
- Each media file has a JSON record of inputs, size and content hash. Normal checks use the inputs and file length. `--deep` also checks the contents. After interruption rerun `plan`. Incomplete records cannot be reused.
- Partial patches apply to camera changes only. Shared geometry, renderer, sky or shot-specific component changes invalidate affected plates. Check `plan` first. If encoder versions produce incompatible headers, rebuild a single shot with `python3 tt.py render dragon-study --force`.
- Use separate working copies for parallel production. Merge sources and edit lists. Avoid simultaneous writes to the same cache or shared scene.

## Send a cut to editing software

```sh
python3 -m pip install -r requirements-otio.txt
python3 tt.py timeline edit:workbench --bare -o renders/workbench.otio
python3 tt.py vse edit:workbench --bare -o renders/workbench.blend
```

Both exports use relative paths. Keep `cache/` and `renders/` in the same relative positions when moving the project. OpenTimelineIO stores a video track, a mix track, dialogue markers and shot metadata. Blender 5.3 receives native video and audio strips plus markers. Use `vse` for the timeline and `blender` for the 3D scene. Edits made in another application do not automatically update the source files.

### Deliver separate audio stems

```sh
python3 tt.py timeline edit:workbench --bare --stems -o renders/score.otio
python3 tt.py vse edit:workbench --bare --stems -o renders/score.blend
```

`--stems` gives four tracks covering picture, narration, ambience including Foley, and music. Gains from `mix.json` produce stereo 48 kHz, 24-bit PCM. Mono is centred and missing stems are silent. Exports go to `cache/stems/<shot-id>/`. Re-export after changing a gain or recording. Older stems remain available for earlier timelines. Give each export a new project name.

Stem exports omit the existing mix and master limiter. Check peaks before raising gains to prevent clipping or overload when tracks are summed. Omit `--stems` for a single mix.

Blender’s editor starts at frame **0** and the 3D master scene at frame **1**. Original shot 64 spans `[9816,9984)` in the editor and frames 9817 through 9984 inclusive in 3D. Match edited segments by ID, local frame and In/Out values.

Blender 5.3 WAV mixdowns can pad short films to multiples of 1,024 samples. Multiply the frame count by 2,000 to find the exact per-channel length. Keep the first 514,000 samples for 257 frames. `tt.py cut` joins shot mixes on frame boundaries and verifies timestamps.

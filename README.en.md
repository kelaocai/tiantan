# Building the Temple of Heaven · Timber, Stone and Light

[简体中文](README.md) · **English**

What holds up the sweeping eaves of Beijing’s Hall of Prayer for Good Harvests? This open-source 3D documentary follows the build from the first column to the last blue roof tile. Pick a shot to explore or cut your own sequence.

[![Rafters fan out over the circular frame of the hall and boards cover the roof. Click to download the excerpt.](docs/images/roof.webp)](examples/roof.mp4?raw=true)

**[Download a 54-second clip](examples/roof.mp4?raw=true)** (720p, 7.9 MB, Chinese subtitles, silent) · [Watch the 11-minute film with sound on X in five parts](https://x.com/kelaocai/status/2134939030064369868)

## Download the 3D models

| Download | Size | What you get |
|---|---:|---|
| [Animated Blender scene](https://github.com/kelaocai/tiantan/releases/download/v1.0.0/Tiantan-Blender-v1.0.0.zip) | 400 MB | 91 cameras and 10 minutes of construction animation. Extract and open `Tiantan.blend` in Blender 5.3. |
| [Lightweight GLB](https://github.com/kelaocai/tiantan/releases/download/v1.0.0/Tiantan-Lite-v1.0.0.glb) | 28.6 MB | Static temple complex for viewers supporting `EXT_mesh_gpu_instancing`. |
| [Component kit](https://github.com/kelaocai/tiantan/releases/download/v1.0.0/Tiantan-Components-v1.0.0.zip) | 314 MB | 10 independent Blender files, from one bracket set to the Hall of Prayer. |

[Release notes and checksums](https://github.com/kelaocai/tiantan/releases/tag/v1.0.0) · [Model licence · CC BY 4.0](LICENSE-CONTENT.en.md)

## Explore the storyboard in your browser

[Browse all 91 shots](docs/SHOTS.en.md) or [jump to shot 52](docs/SHOTS.en.md#11-from-the-notch-to-the-eaves) to see how the roof takes shape. Read the narration and check the sources alongside each still. Click a shot title for its files or a reference code for the source.

The storyboard and guides are available in English and Chinese. The film and its timed captions are in Chinese.

## Try it on your computer

[Download the project ZIP](https://github.com/kelaocai/tiantan/archive/refs/heads/feat/tiantan.zip), unzip it and open a terminal in the folder containing `tt.py`. Use Python 3.10–3.12. On Windows, you can use `py` in place of `python3`.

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

**Try bringing the phoenix in two seconds earlier.** Open [edits/workbench.json](edits/workbench.json) in a text editor. Under `dragon`, change `"end": 108` to `"end": 60`, save and rerun `python3 tt.py demo`. Change it back to `108` and rerun the command to restore the original cut.

## Go further

[Edit subtitles and shots](docs/EDITING.en.md) · [Move the camera in Blender](docs/SCENE.en.md#move-the-camera-in-blender) · [Review the evidence](docs/EVIDENCE.en.md) · [Contribute](CONTRIBUTING.en.md)

The model code, shot files and scripts cover the **10-minute edition with 20 chapters and 91 shots**. The full film, narration audio, music, font files and third-party images are excluded. Some construction sequences are interpretations of historical evidence.

Krish Nerkar’s [sagrada-familia](https://github.com/krishnerkar/sagrada-familia) inspired the workflow. [MIT](LICENSE) covers the code and [CC BY 4.0](LICENSE-CONTENT.en.md) covers original artwork and text. [Credits and usage notes](NOTICE.en.md)

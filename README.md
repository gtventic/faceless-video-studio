# Faceless Video Studio

A [Claude](https://claude.ai) skill that turns a topic into a finished faceless video: script, voiceover, animation, captions, music and sound effects, as an MP4 for YouTube, Shorts, TikTok or Reels.

One scene file renders in three looks. Click a preview to open the full video with sound.

| Stick man | Flat 2D | 3D clay |
|---|---|---|
| [![Stick man sample](samples/stick.gif)](samples/stick.mp4) | [![2D sample](samples/2d.gif)](samples/2d.mp4) | [![3D sample](samples/3d.gif)](samples/3d.mp4) |

Vertical Short:

[![Vertical stick man sample](samples/short-stick.gif)](samples/short-stick.mp4)

All four were made by Claude with this skill, with no video editor and no image or video generator. Their scene files are [wide.json](faceless-video-studio/examples/wide.json) and [short.json](faceless-video-studio/examples/short.json). For the 2D and 3D versions, only the `look` value changes.

## What it does

- Writes the hook and script, checks the facts and keeps the sources
- Speaks it with a free voice that runs locally, or uses your own recording
- Animates characters with 20 poses and 9 moods, over 40 props, and 9 places
- Times poses, props and graphics to the spoken words
- Adds animated counters, bar charts, line charts and lists
- Adds word-by-word captions, and an `.srt` file for upload
- Makes its own music and sound effects
- Writes titles, a thumbnail concept and a description
- Renders 1920x1080 or 1080x1920

## Install

### Claude on the web or desktop

1. Download [faceless-video-studio.zip](https://github.com/gtventic/faceless-video-studio/raw/main/faceless-video-studio.zip).
2. In Claude, turn on code execution and network access under **Settings > Capabilities**.
3. Upload the zip as a skill. [Claude's guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude) shows where.

### Claude Code

```bash
git clone https://github.com/gtventic/faceless-video-studio.git
mkdir -p ~/.claude/skills
cp -r faceless-video-studio/faceless-video-studio ~/.claude/skills/
```

## Use

Ask Claude in plain words:

> Make a 45-second 3D Short about why we wake up at 3 a.m.

> Give me five video ideas for a stick man psychology channel.

> Turn this script into a 2D explainer. Use my voice recording.

Claude shows you the script and a sheet of test frames first, then renders after your OK.

## Run it without Claude

Put a `video.json` in an empty folder and run:

```bash
python3 path/to/faceless-video-studio/scripts/make.py check   # test frames and warnings
python3 path/to/faceless-video-studio/scripts/make.py video   # out/video.mp4
```

You need Python 3.10 or newer and Node.js with npm. The first run downloads the rest. Every field is described in [video-json.md](faceless-video-studio/references/video-json.md).

On 4 processor cores, one minute of video took about 30 seconds to render in stick man or 2D and about 2 minutes in 3D. It was tested on Linux.

## Good to know

- Word timing is estimated inside each sentence, so captions are close but not exact to the frame.
- Listen to the result before you publish, especially to names and unusual words.
- YouTube accepts faceless videos but doesn't pay for [mass-produced, repetitive ones](https://support.google.com/youtube/answer/1311392). Bring your own angle.

## License

[MIT](LICENSE) for everything in this repository.

These are downloaded on first use, are not included here, and keep their own licenses:

| Component | Used for | License |
|---|---|---|
| [three.js](https://github.com/mrdoob/three.js) | 3D | MIT |
| [Baloo 2](https://fontsource.org/fonts/baloo-2), [Patrick Hand](https://fontsource.org/fonts/patrick-hand) | Text | OFL 1.1 |
| [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) | Voice model | Apache 2.0 |
| [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | Runs the voice | MIT |
| [Playwright](https://playwright.dev), [FFmpeg](https://ffmpeg.org) | Rendering and encoding | Apache 2.0, LGPL/GPL |

Python packages that these pull in have their own licenses too.

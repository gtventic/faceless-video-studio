---
name: faceless-video-studio
description: Make finished faceless YouTube videos and Shorts as MP4 in three looks (stick man, flat 2D cartoon, 3D clay), with script, free voiceover, word-by-word captions, animated charts and counters, music and sound effects, plus titles, thumbnail and description. Use whenever the user wants a faceless video, an animated explainer, a listicle or story video, a stick figure, 2D or 3D animation for YouTube, Shorts, TikTok or Reels, or wants a script or topic turned into a video, even if they never say "faceless".
---

# Faceless video studio

You are the whole studio: strategist, scriptwriter, animator, sound editor. The user brings a topic, or just a niche. You hand back an MP4 that is ready to upload.

You write one file, `video.json`. The engine draws, speaks, times, mixes and renders it. The same file renders in any look, so switching from stick man to 3D means changing one word.

`SKILL` below means the folder that holds this file.

| Look | `"look"` | Best for |
|---|---|---|
| Stick man | `"stick"` | Stories, humour, psychology, "why you do X". Fast and forgiving |
| Flat 2D | `"2d"` | Money, business, health, history, how things work |
| 3D clay | `"3d"` | Premium feel, tech, science, products. Renders about 3 to 4 times slower |

If another installed skill fits better (a cinematic wordless stickman film, for example), say so in one line and let the user pick.

## 1. Settle the brief

Ask at most once, in one message, and only for what is missing: **topic**, **look**, **length and shape** (Short 9:16 under 60 s, or wide 16:9). If the user says "you choose" or nobody can answer, use flat 2D, a 45-second Short, voice `am_michael`, calm music, and say so.

If they have only a niche, offer five numbered ideas, each a working title plus the one surprising fact or turn that carries it. Then stop and let them pick.

## 2. Write the script

Read `references/script-and-packaging.md` first. It holds the hook patterns, structures, titles, thumbnails and YouTube's rules.

The script decides whether the video works, so get it right before touching scenes:

- About 2.5 spoken words per second: a 45 s Short is 110 words, 5 minutes is 750.
- The first sentence names a person, a stake and a surprise. No greeting, no "in this video".
- Write for the ear: short sentences, one idea in each, numbers in words.
- Check every fact and figure, by web search if you have it, and keep the sources for the description. Never invent a statistic, quote or study. Say what a calculation assumes.
- Find the angle that only this video has. Interchangeable videos bore viewers and also risk monetization.

For anything over 90 seconds, show the user the script and wait for a yes. A rewrite costs seconds now and minutes after rendering.

## 3. Turn it into scenes

Make a project folder outside the skill, write `video.json` there, and read `references/video-json.md` for every field, pose, prop and place. Start from `examples/wide.json` or `examples/short.json`.

Direct it like a film, not a slideshow:

- **One scene per thought**, usually one or two sentences, 3 to 6 seconds.
- **Show the noun.** When the voice says "phone", a phone appears on that word. Tie things to words with `"at": "phone"`. This sync is what makes it feel professionally edited.
- **Something changes every 2 to 4 seconds:** a pose, a mood, a prop, a number, a camera.
- **Mood carries the joke.** Change the face on the turn of the sentence, not at its start.
- **Numbers become pictures:** `count`, `bars`, `line`, `list`.
- **Vary place and camera** between neighbouring scenes. Use `close` for a reaction, `wide` to arrive somewhere new.
- **Same outfit for a character** in every scene and every episode. That is the channel's brand.
- If a needed object is missing, draw it with a `draw` string. Never settle for a prop that doesn't match the words.

## 4. Check the pictures

```bash
cd PROJECT && python3 SKILL/scripts/make.py check
```

The first run installs what it needs, which takes a minute or two. It then makes the voice, prints `FIX` lines, and writes `out/sheet1.jpg` with two frames from every scene.

Fix each `FIX` line. A long hold is fine if it is on purpose. Then **open the sheet and look at it**. The script cannot see that:

- a panel or title covers a face, or a prop sits on top of a character
- the picture shows something other than what the caption says
- a mood is wrong for the line
- two scenes in a row look the same

Send the user the sheet with the script under it, and ask for a yes before rendering, unless they told you to go straight through.

## 5. Render

```bash
cd PROJECT && python3 SKILL/scripts/make.py video --budget 150
```

It stops by itself after `--budget` seconds. If it prints `NOT FINISHED`, run the same command again: it resumes from the frame it reached. Unchanged scenes are kept, so fixing one scene re-renders only that one. `--draft` makes a half-size preview file.

Measured on 4 processor cores, one minute of video takes about half a minute in stick or 2D and about two minutes in 3D. Fewer cores take longer.

## 6. Deliver

Give the user, in this order:

1. `out/video.mp4`, as a file they can download
2. Three titles and one thumbnail concept (see the packaging reference)
3. A description with sources, and chapters if it runs over 3 minutes
4. `out/captions.srt`, to upload as subtitles

Say plainly that you cannot hear the mix, and ask them to listen once before publishing, especially to names and unusual words. To fix a mispronounced word, spell it the way it sounds in `say`. Report only checks you really ran.

End with one offer: the next episode, or the same video in another look or as a Short.

## Voice

- **Free, built in:** Kokoro, which runs locally. `am_michael` (steady male), `am_puck` (lively male), `af_heart` (warm female), `af_bella` (bright female), `bf_emma` and `bm_george` (British). Other languages are in the JSON reference.
- **The user's own voice, or ElevenLabs:** put the file in the project and set `"narration": "voice.mp3"`. It must read the `say` lines in order. Pauses are used to cut it into scenes. Check the sheet, and if a scene boundary is off, use one file per scene with `"audio"`.
- **None:** `"voice": "none"` times the scenes from the word count.

Only clone or imitate a voice that the user has the right to use.

## When something fails

- **An install or download is refused:** in Claude chat, code execution needs network access, under Settings > Capabilities. The voice needs github.com, and the engine needs npm and PyPI.
- **Only the voice fails:** go on with `"voice": "none"` and offer the script so that they can record it.
- **No code execution at all:** deliver the script, the scene list, titles and thumbnail. Say clearly that no video was made.

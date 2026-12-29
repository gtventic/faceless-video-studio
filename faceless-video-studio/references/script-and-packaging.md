# Script and packaging

## Hooks (the first 3 seconds)

The viewer must see who, what is at stake and what is odd, even with the sound off. Write five, keep the best.

- **Cost:** "Leo's morning coffee will cost him three hundred thousand dollars."
- **Contradiction:** "The safest seat on the plane is the one nobody wants."
- **Moment:** "It's 3 a.m. and your brain just turned itself on."
- **Mistake:** "You've been charging your phone wrong, and it's not your fault."
- **Question with a cost:** "Why do smart people stay broke?"

Use one only if the video proves it. A hook that the video doesn't pay off loses the viewer and their trust. The first scene should already be moving, with a big prop or number on screen.

## Structures

**Short, 30 to 60 s:** hook, why it happens, a twist or number, what to do, last line that leads back into the first so that it loops. One idea only.

**Story:** a character wants something, tries, it gets worse, the turn, the cost or the lesson shown rather than told.

**Explainer, 3 to 8 min:** hook, a promise in one line, then 3 to 5 sections. Each section is a question, a picture and an answer, and ends by opening the next question. Place the strongest section second, so the viewer who stayed is rewarded early. Finish on one action.

**List:** count down to the best. Give each item its own place and prop, and its own shape: one a story, one a chart, one a joke.

Every 30 to 40 seconds of a long video, reset attention with a new place, a new question or a reversal. For videos over 3 minutes, write and render in parts of about 2 minutes, with the same cast and theme.

## Line edits

- Cut "in today's video", "did you know", "let's dive in", "it's important to note".
- Say "you" and use a named character in place of "people".
- Swap abstract words for things that can be drawn. If you can't picture the line, rewrite it.
- Read it aloud in your head. Any sentence over 18 words gets split.
- No call to subscribe before the video has given something.

## Titles

Give three, each with a different angle: the outcome, the curiosity, the plain search phrase. Aim for under 60 characters with the strongest words first. The title and the thumbnail should share the work, not repeat each other.

## Thumbnail

One character with one strong emotion, one large object, at most 4 words, high contrast, readable at the size of a stamp. Keep the bottom right corner empty, since the duration covers it.

You can make it with the engine. Write a one-scene project in a second folder with `"voice": "none"`, `"captions": false`, `"min": 2`, a `close` or `mid` camera, a `shocked` mood, one prop at size 2, and a `title`. Render it, then save a frame:
`ffmpeg -ss 1.2 -i out/video.mp4 -frames:v 1 out/thumbnail.png`

## Description

Two lines that restate the promise with the search phrase in them, then chapters (starting at 0:00) for long videos, then sources. For health, money or legal topics, add that it is general information and not advice.

## YouTube rules that matter for faceless channels

Checked in December 2026. They change, so look again if the user asks about monetization.

- **Being faceless or using AI isn't banned. Being mass-produced is.** YouTube's [monetization policies](https://support.google.com/youtube/answer/1311392) exclude repetitive or mass-produced "inauthentic content", including AI content made from generic templates. Recurring characters are fine when each video is clearly different. So vary the structure, places and jokes, and bring a real point of view, researched facts or an original story each time. If the user asks for dozens of near-identical videos, warn them.
- **Scary or upsetting content made only to chase views** can't be monetized either, according to [coverage of the July 2026 update](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/).
- **Disclosure:** the "altered or synthetic content" label is for realistic content. YouTube lists [clearly unrealistic animation and AI help with scripts](https://support.google.com/youtube/answer/14328491) as not needing it. It is needed if a real person appears to say or do something they didn't.
- **Children:** if a video is made for kids, it must be marked that way at upload. Cartoon looks can attract that audience, so raise it when the topic fits.
- Don't use other channels' characters, brand logos or music. Never promise views or income.

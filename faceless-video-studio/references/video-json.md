# video.json

## Top level

| Field | Values (default first) |
|---|---|
| `title` | text |
| `look` | `2d`, `stick`, `3d` |
| `format` | `wide` (1920x1080), `short` (1080x1920) |
| `theme` | `dusk` (warm purple), `mint`, `candy`, `noir` (dark), `sky` (bright blue). Or an object with your own colours: `sky` (two hex), `wall`, `floor`, `far`, `a`, `b`, `c`, `ink` |
| `voice` | `am_michael`, any Kokoro voice, or `none` |
| `speed` | 1.05 |
| `narration` | one audio file for the whole video, in place of `voice` |
| `music` | `calm`, `tense`, `upbeat`, `none`, or a file the user may use |
| `musicVolume` | 1 |
| `effects`, `captions` | true, false |
| `fps` | 24 |
| `cast` | `{"leo": {...}}` |
| `scenes` | list |

**Cast member:** `shirt`, `pants`, `skin`, `hairColor` and `shoes` in hex, `hair` (`short`, `long`, `bun`, `cap`, `spiky`, `none`), `size` (1; a child is 0.7). In the stick look, `shirt` colours the body line, so give each person a different one.

**Other languages:** the first letter of the voice picks the language. `e` Spanish (`ef_dora`, `em_alex`), `f` French (`ff_siwis`), `i` Italian (`if_sara`), `p` Brazilian Portuguese (`pf_dora`), `h` Hindi (`hf_alpha`). The bundled fonts cover Latin letters; other scripts use whatever font the computer has, so check the sheet.

## Scene

| Field | Meaning |
|---|---|
| `say` | The narration for this scene |
| `place` | `studio` (plain, good for graphics), `room`, `bedroom`, `office`, `shop`, `street`, `city`, `park`, `stage` |
| `night` | true darkens the place |
| `cam` | Size then move: `wide`, `mid`, `close` + `push`, `pull`, `left`, `right`, `orbit`, `still`. Example `"mid push"`. `orbit` shines in 3D |
| `on` | Who the camera follows. Use it with `mid` and `close` |
| `actors`, `props`, `show`, `sfx` | Lists, below |
| `speaker` | Who is talking on screen. Their mouth moves. Leave it out for a narrator |
| `voice` | Another voice for this scene |
| `audio` | An audio file for this scene alone |
| `pause` | Seconds of air after the line (0.2). Use 0.6 or more after a big reveal |
| `min` | Shortest length in seconds. For a scene with no `say` |
| `shake` | A moment (see `at`). Camera shake |
| `fade` | true fades in from black |

## `at`: when things happen

`"at": "phone"` means the moment that word is first spoken in this scene. `"at": 0.5` means halfway through. Leave it out for the start. Word timing is estimated from word lengths inside each sentence, so it is close, not exact to the frame.

## Space

x = 0 is the centre, y = 0 is the floor, and a person is about 1.8 tall. Visible x with a `wide` camera: about -2.8 to 2.8 in wide format, **-1.2 to 1.2 in a Short**. `mid` shows about three quarters of that and `close` about half. Keep people 0.75 apart. z is depth: negative is further away.

In wide format graphics sit on the right, so put the actors at x -2 to -0.5, or set `"side": "left"`. In a Short they sit at the top, above the head.

## Actors

```json
{"who": "leo", "x": -2.4, "to": -0.6, "pose": "walk", "mood": "happy", "holding": "coffee",
 "acts": [{"at": "thousand", "pose": "scared", "mood": "shocked"}]}
```

- `pose`: `stand talk point pointup think cheer shrug sad facepalm scared crossed hold wave push kneel sit type lie walk run`. `sit` and `type` bring a chair.
- `mood`: `neutral happy sad angry shocked worried smug tired scared`
- `face`: 1 looks right, -1 looks left. Two people talking should face each other.
- `to`: walks to that x. Use `"pose": "run"` to run, and `over` for seconds.
- `holding`: a prop id, or `null` to let go.
- `acts`: changes over time. Each one keeps whatever it doesn't mention. An act can have `to`.
- `y` lifts the actor, for example onto a box. `z` moves them back.

## Props

```json
{"id": "coin", "x": 1.2, "y": 1.1, "s": 1.5, "at": "money", "in": "drop"}
```

Ready-made: `house building tree car coin cash bag phone laptop chart clock bulb heart box gift book plant trophy desk chair sofa bed lamp door window board shelf picture lamppost cloud sun moon star rocket coffee lock warning check cross question up down fire magnifier speech`

- `s` size. Small things such as coins and phones need 1.3 to 2 to be readable.
- `in`: `pop`, `drop`, `slide`, `none`. `float`: true hovers. `spin`: degrees per second. `rot`: degrees.
- `to`: `[x, y]`, with `toAt` and `over`, moves it. `until`: when it disappears.
- Use `"z": -0.6` to put a prop behind the people.

### Draw your own

Give `draw` in place of `id`. One string, shapes separated by `;`, back to front, y up, base at 0. It works in all three looks, and in 3D it gets real thickness.

| Shape | Form |
|---|---|
| Rectangle | `r x y width height colour [corner]` (x y is bottom left) |
| Circle | `c x y radius colour` |
| Ball | `s x y radius colour` (round in 3D) |
| Polygon | `p colour x y x y x y ...` |
| Text | `t x y size colour words` |

Colours: hex, or `a b c ink wall floor far` from the theme. Example, a pizza slice:
`"draw": "p #e0a040 -.4 .8 .4 .8 0 0;p #ffd76a -.33 .72 .33 .72 0 .08;c -.1 .55 .08 #d64533;c .12 .6 .07 #d64533"`

For your own place, use an object: `"place": {"wall": -2.4, "floor": "#8a6f5a", "list": [{"id": "door", "x": 1.5, "z": -2.3}]}`. Leave out `wall` for outdoors.

## Graphics (`show`)

| Type | Fields |
|---|---|
| `title` | `text`, 5 words or fewer |
| `count` | `to`, `from`, `prefix`, `suffix`, `decimals`, `label`, `over` (seconds) |
| `bars` | `title`, `items`: `[["2010", 40], ["Now", 92, "a"]]`, `prefix`, `suffix` |
| `line` | `title`, `items`: numbers, `over` |
| `list` | `title`, `items`: up to 5 short texts, `times`: one spoken word for each |

All take `at`, `until`, and `side` (`right`, `left`, `center`; wide format only). One graphic at a time. Every number shown must match what is said.

## Sound effects

Props, titles, lists, counters and new places make their own sound. Add extras with `"sfx": [{"at": "boom", "id": "boom"}]`: `pop tick ding thud boom buzz whoosh`. They are all generated here, so there is nothing to license.

#!/usr/bin/env python3
"""make.py setup | check | video [--budget 150] [--draft]     run inside the project folder that holds video.json"""
# Looks, places, props and poses live in engine.html. This file does voice, timing, checks, sound and rendering.
import sys, os, re, json, glob, time, base64, shutil, hashlib, subprocess, importlib.util, urllib.request, wave
from concurrent.futures import ThreadPoolExecutor
HERE = os.getcwd(); C = os.path.join(HERE, "cache"); O = os.path.join(HERE, "out"); SR = 44100
KIT = os.path.expanduser("~/.cache/faceless-kit"); [os.makedirs(d, exist_ok=True) for d in (C, O, KIT)]
sh = lambda *a, **k: subprocess.run(list(map(str, a)), capture_output=True, **k)
def pip(mod, pkg=None):
    if importlib.util.find_spec(mod): return True
    for x in ([], ["--break-system-packages"], ["--user"]):
        if sh(sys.executable, "-m", "pip", "install", "-q", *x, pkg or mod).returncode == 0: importlib.invalidate_caches(); return True
    return False
def ff():
    if shutil.which("ffmpeg"): return "ffmpeg"
    pip("imageio_ffmpeg", "imageio-ffmpeg"); import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def browser(p):
    args = ["--allow-file-access-from-files", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
    found = [None] + [q for q in map(shutil.which, ("google-chrome", "chromium", "chromium-browser")) if q] + sorted(glob.glob("/opt/pw-browsers/chromium*/**/chrome", recursive=True)) + ["install"]
    for f in found:
        if f == "install": sh(sys.executable, "-m", "playwright", "install", "chromium"); f = None
        try: return p.chromium.launch(args=args, executable_path=f)
        except Exception as e: err = e
    sys.exit(f"No browser could start. Turn on network access for code execution, then retry.\n{str(err)[:300]}")
def setup():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "engine.html")
    if os.path.abspath(src) != os.path.join(HERE, "engine.html"): shutil.copy(src, HERE)
    for m, p in (("numpy", None), ("PIL", "pillow"), ("playwright", None)):
        if not pip(m, p): sys.exit(f"could not install {p or m}: network access may be off")
    if not os.path.exists("node_modules/three/build/three.module.js"):
        if not shutil.which("npm"): sys.exit("Node.js/npm is missing")
        r = sh("npm", "i", "--no-audit", "--no-fund", "--ignore-scripts", "--prefix", HERE, "three@0.188.0", "@fontsource/baloo-2@5", "@fontsource/patrick-hand@5")
        if r.returncode: sys.exit("npm install failed: " + r.stderr.decode()[-300:])
    ff()
# ---------- voice
def read_audio(path):
    import numpy as np
    r = sh(ff(), "-v", "error", "-i", path, "-f", "f32le", "-ac", 1, "-ar", SR, "-")
    if r.returncode: sys.exit(f"cannot read audio {path}: {r.stderr.decode()[-200:]}")
    return np.frombuffer(r.stdout, dtype=np.float32).copy()
def trim(a):
    import numpy as np
    i = np.flatnonzero(abs(a) > .012); return a[max(0, i[0] - 800):i[-1] + 2600] if len(i) else a
_k = None
def tts(text, voice, speed):
    global _k; import numpy as np
    f = os.path.join(C, "v_" + hashlib.md5(f"{text}|{voice}|{speed}".encode()).hexdigest()[:12] + ".npy")
    if os.path.exists(f): return np.load(f)
    if _k is None:
        if not pip("kokoro_onnx", "kokoro-onnx"): sys.exit("The free voice would not install. Set \"voice\":\"none\", or supply \"narration\":\"file.mp3\".")
        for n in ("kokoro-v1.0.int8.onnx", "voices-v1.0.bin"):
            q = os.path.join(KIT, n)
            if not os.path.exists(q):
                print("downloading voice file", n, flush=True)
                try: urllib.request.urlretrieve("https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/" + n, q + ".part"); os.replace(q + ".part", q)
                except Exception as e: sys.exit(f"The free voice could not download ({e}). Set \"voice\":\"none\", or supply \"narration\":\"file.mp3\".")
        from kokoro_onnx import Kokoro; _k = Kokoro(f"{KIT}/kokoro-v1.0.int8.onnx", f"{KIT}/voices-v1.0.bin")
    lang = {"a": "en-us", "b": "en-gb", "e": "es", "f": "fr-fr", "h": "hi", "i": "it", "p": "pt-br"}.get(voice[0], "en-us")
    a, r = _k.create(text, voice=voice, speed=speed, lang=lang); a = np.asarray(a, dtype=np.float32).ravel()
    a = trim(np.interp(np.arange(0, len(a), r / SR), np.arange(len(a)), a).astype(np.float32)); np.save(f, a); return a
weight = lambda w: len(re.sub(r"\W", "", w)) + 1.6 + (2.5 if w[-1] in ",;:" else 5 if w[-1] in ".!?" else 0) + 3 * sum(c.isdigit() for c in w)
def split_narration(path, scenes):  # one long recording -> one part per scene, cut in the nearest pause
    import numpy as np
    a = trim(read_audio(path)); h = SR // 50; e = np.array([np.sqrt((a[i:i + h] ** 2).mean()) for i in range(0, len(a) - h, h)])
    quiet = np.convolve(e, np.ones(9) / 9, "same"); w = [sum(map(weight, s["say"].split())) for s in scenes]; cuts = [0]; acc = 0
    for x in w[:-1]:
        acc += x; g = acc / sum(w) * len(e); i = np.arange(len(e)); cost = quiet / quiet.max() + ((i - g) / 110) ** 2; cost[:cuts[-1] + 10] = 9; cuts.append(int(cost.argmin()))
    cuts.append(len(e)); return [trim(a[p * h:q * h]) for p, q in zip(cuts, cuts[1:])]
# ---------- timeline
DEF = {"shirt": "#ff6b5e", "pants": "#33415c", "skin": "#f2c19c", "hair": "short", "hairColor": "#3b2417"}
def timeline(V, say=True):
    import numpy as np
    fps = V.get("fps", 24); size = [1080, 1920] if V.get("format") == "short" else [1920, 1080]; T = []; warn = []; now = 0; parts = None
    voice = V.get("voice", "am_michael")
    if V.get("narration"): parts = split_narration(V["narration"], [s for s in V["scenes"] if s.get("say")]); parts = iter(parts)
    for n, s in enumerate(V["scenes"], 1):
        text = s.get("say", "").strip(); chunks = []; au = np.zeros(int(.12 * SR), np.float32); W = lambda m: warn.append(f"scene {n}: {m}")
        sents = [x for x in re.split(r"(?<=[.!?])\s+(?=[^a-z])", text) if x] or []
        def words(ws, t0, t1):
            tot = sum(map(weight, ws)); o = []; t = t0
            for w in ws: d = weight(w) / tot * (t1 - t0); o.append({"w": w, "a": round(t, 3), "b": round(t + d, 3)}); t += d
            return o
        W_all = []; given = next(parts) if parts and text else read_audio(s["audio"]) if s.get("audio") else None
        for x in ([text] if given is not None else sents):
            v = s.get("voice", voice); a = given if given is not None else np.zeros(int(len(x.split()) / 2.6 * SR), np.float32) if v == "none" else tts(x, v, V.get("speed", 1.05))
            t0 = len(au) / SR; au = np.concatenate([au, a, np.zeros(int(.16 * SR), np.float32)]); W_all += [words(x.split(), t0, t0 + len(a) / SR)]
        flat = [w for q in W_all for w in q]; cap = 4 if size[0] < size[1] else 7
        for q in W_all:
            run = []
            for i, w in enumerate(q):
                run.append(w); rest = len(q) - i - 1
                if rest == 0 or (len(run) >= cap and rest > 1) or (w["w"][-1] in ",;:" and len(run) > 2 and rest > 1): chunks.append({"a": run[0]["a"], "b": run[-1]["b"], "w": run}); run = []
        dur = max(len(au) / SR + s.get("pause", .2), s.get("min", 1.5)); nf = round(dur * fps); dur = nf / fps
        def at(v, d=0):
            if v is None: return d
            if isinstance(v, (int, float)): return min(float(v), 1) * dur
            k = re.sub(r"[^\w']", "", v).lower(); m = [w["a"] for w in flat if re.sub(r"[^\w']", "", w["w"]).lower() == k]
            if not m: W(f'"at": "{v}" is not a spoken word in this scene'); return d
            return m[0]
        ev = [(0, "whoosh")] if n > 1 and s.get("place") != V["scenes"][n - 2].get("place") else []; xr = 2.6 if size[0] > size[1] else 1.15; A = []
        for a in s.get("actors", []):
            if a["who"] not in V["cast"]: sys.exit(f"scene {n}: '{a['who']}' is not in cast")
            keys = []; cur = {"pose": "stand", "mood": "neutral", "face": 1, "holding": None}
            for i, k in enumerate([a] + sorted(a.get("acts", []), key=lambda k: at(k.get("at")))):
                cur = {**cur, **{q: k[q] for q in ("pose", "mood", "face", "holding") if q in k}}; key = {**cur, "t": round(at(k.get("at")), 3) if i else 0}
                [key.__setitem__(q, k[q]) for q in ("x", "to", "over") if q in k]
                if "to" in k and "pose" not in k: key["pose"] = "walk"
                if "to" in k: cur["pose"] = "stand" if key["pose"] in ("walk", "run") else cur["pose"]
                for q in ("x", "to"):
                    if q in k and abs(k[q]) > xr and q == "to": W(f"{a['who']} ends off screen (x {k[q]}, limit {xr})")
                if key["pose"] not in VOC["poses"]: W(f"unknown pose {key['pose']}")
                if isinstance(key["holding"], str) and key["holding"] not in VOC["props"]: W(f"unknown prop {key['holding']}")
                keys.append(key)
            keys[0].setdefault("x", 0); A.append({"who": a["who"], "cast": {**DEF, **V["cast"][a["who"]]}, "y": a.get("y", 0), "z": a.get("z", 0), "keys": keys})
        rest = sorted((next((k[q] for k in reversed(a["keys"]) for q in ("to", "x") if q in k), 0), a["who"]) for a in A if a["z"] == 0)
        for (x0, p), (x1, q) in zip(rest, rest[1:]):
            if x1 - x0 < .75: W(f"{p} and {q} overlap (keep 0.75 apart)")
        P = []
        for p in s.get("props", []):
            if not p.get("draw") and p.get("id") not in VOC["props"]: W(f"unknown prop {p.get('id')}: add a \"draw\" string")
            hw = (3.2 if size[0] > size[1] else 1.55) * {"wide": 1, "mid": .74, "close": .49}.get((s.get("cam") or "wide").split()[0], 1) * (8 - p.get("z", .1)) / 8
            fx = next((a["keys"][-1].get("to", a["keys"][0]["x"]) for a in A if a["who"] == s.get("on")), 0) * (.25 if hw > 3 or "wide" in s.get("cam", "wide") else .7 if "mid" in s["cam"] else 1)
            mg = .2 + .4 * p.get("s", 1) if p.get("z", 0) > -1 and hw > 1 else .1
            if abs(p.get("x", 0) - fx) > hw - mg: W(f"prop {p.get('id')} may be cut off: keep x between {fx-hw+mg:.1f} and {fx+hw-mg:.1f}")
            q = {"id": "custom", "x": 0, "y": 0, "z": .1, **p, "t": round(at(p.get("at")), 3)}
            if "until" in p: q["end"] = at(p["until"], dur)
            if "to" in p: q["tt"] = at(p.get("toAt"), q["t"])
            if q["t"] > 0: ev.append((q["t"] + (.38 if p.get("in") == "drop" else 0), "thud" if p.get("in") == "drop" else "pop"))
            P.append(q)
        X = []
        for v in s.get("show", []):
            q = {**v, "t": round(at(v.get("at")), 3)}
            if v["type"] == "list": raw = v.get("times") or []; q["times"] = [at(raw[i]) if i < len(raw) else q["t"] + .35 + i * max(.4, (dur - q["t"] - .8) / len(v["items"])) for i in range(len(v["items"]))]; ev += [(y, "pop") for y in q["times"]]
            if v["type"] == "count": ev += [(q["t"] + i * .09, "tick") for i in range(int(v.get("over", 1.4) / .09))] + [(q["t"] + v.get("over", 1.4), "ding")]
            if v["type"] == "title": ev.append((q["t"], "pop"))
            if v["type"] == "title" and len(v["text"]) > 34: W("title is long: use 5 words or fewer")
            if "until" in v: q["end"] = at(v["until"], dur)
            X.append(q)
        ev += [(at(e.get("at")), e["id"]) for e in s.get("sfx", [])]
        if isinstance(s.get("place", "studio"), str) and s.get("place", "studio") not in VOC["places"]: W(f"unknown place {s['place']}")
        beats = sorted({0, dur} | {round(k["t"], 1) for a in A for k in a["keys"]} | {q["t"] for q in P + X}); gap = max(b - a for a, b in zip(beats, beats[1:]))
        if gap > 4.5: W(f"nothing changes for {gap:.1f}s: add an act, prop or graphic there")
        if n > 1 and s.get("place") == V["scenes"][n - 2].get("place") and s.get("cam") == V["scenes"][n - 2].get("cam"): W("same place and camera as the scene before")
        cam = (s.get("cam") or "wide push").split(); h = SR // fps; buf = np.concatenate([au, np.zeros(nf * h + SR)])
        amp = np.array([np.sqrt((buf[i * h:(i + 1) * h] ** 2).mean()) for i in range(nf)]); amp = amp / (np.percentile(amp, 95) or 1)
        if V.get("voice") == "none" and not V.get("narration") and s.get("speaker"): amp = np.array([abs(np.sin(i * 1.1)) * .8 if any(w["a"] <= i / fps < w["b"] for w in flat) else 0 for i in range(nf)])
        T.append({"dur": dur, "n": nf, "start": now, "place": s.get("place", "studio"), "night": bool(s.get("night")), "camv": [cam[0] if cam[0] in ("wide", "mid", "close") else "wide", cam[-1]], "on": s.get("on"), "speaker": s.get("speaker"),
                  "shake": at(s["shake"]) if "shake" in s else None, "fade": bool(s.get("fade")) or n == 1 and bool(V.get("fadeIn")), "actors": A, "props": P, "show": X, "chunks": chunks, "amp": [round(float(min(1, q)), 2) for q in amp], "_a": au, "_ev": ev}); now += dur
    return {"size": size, "fps": fps, "look": V.get("look", "2d"), "theme": V.get("theme", "dusk"), "captions": V.get("captions", True), "scenes": T, "dur": now}, warn
# ---------- sound (all made here, so nothing to license)
def fx(k):
    import numpy as np
    rng = np.random.default_rng(3); t = lambda d: np.arange(int(d * SR)) / SR
    if k == "pop": x = t(.12); return .30 * np.sin(2 * np.pi * (420 * x + 1900 * x * x)) * np.exp(-x * 38)
    if k == "tick": x = t(.03); return .07 * np.sin(2 * np.pi * 1900 * x) * np.exp(-x * 190)
    if k == "ding": x = t(1.1); return .15 * sum(np.sin(2 * np.pi * f * x) / (i + 1) for i, f in enumerate((1318, 2637, 3951))) * np.exp(-x * 5)
    if k == "thud": x = t(.35); return .55 * np.sin(2 * np.pi * (95 * x - 70 * x * x)) * np.exp(-x * 14)
    if k == "boom": x = t(1.4); return .7 * np.sin(2 * np.pi * (62 * x - 12 * x * x)) * np.exp(-x * 3.2)
    if k == "buzz": x = t(.4); return .12 * np.sign(np.sin(2 * np.pi * 118 * x)) * np.minimum(1, (.4 - x) * 20)
    x = t(.42); n = np.convolve(rng.standard_normal(len(x)), np.ones(22) / 22, "same"); return .5 * n * np.sin(np.pi * x / .42) ** 2
def bed(mood, n):
    import numpy as np
    bpm, ch = {"calm": (76, [[45, 52, 57, 60, 64], [41, 48, 57, 60, 65], [36, 48, 55, 60, 64], [43, 50, 55, 59, 62]]), "tense": (84, [[38, 45, 50, 53, 57], [38, 46, 50, 53, 58], [36, 43, 51, 55, 58], [33, 45, 49, 52, 57]]),
               "upbeat": (112, [[36, 48, 55, 60, 64], [43, 50, 55, 59, 62], [45, 52, 57, 60, 64], [41, 48, 53, 57, 60]])}[mood]
    b = 60 / bpm; L = int(16 * b * SR); o = np.zeros(L + SR * 4); f = lambda m: 440 * 2 ** ((m - 69) / 12)
    def add(at, x): i = int(at * SR); o[i:i + len(x)] += x
    for c, notes in enumerate(ch):
        x = np.arange(int(4.6 * b * SR)) / SR; env = np.minimum(1, x / .5) * np.minimum(1, (x[-1] - x) / .8)
        for m in notes: add(c * 4 * b, .035 * env * (np.sin(2 * np.pi * f(m) * x) + .4 * np.sin(2 * np.pi * f(m) * 1.004 * x) + .15 * np.sin(4 * np.pi * f(m) * x)))
        for i in range(8 if mood != "calm" else 4):
            st = b * (.5 if mood != "calm" else 1); y = np.arange(int(.9 * SR)) / SR; m = notes[2 + [0, 2, 1, 2, 0, 1, 2, 1][i] % 3] + (12 if mood != "tense" else 0); add(c * 4 * b + i * st, .05 * np.sin(2 * np.pi * f(m) * y) * np.exp(-y * 5) * np.minimum(1, y * 200))
        if mood == "upbeat":
            for i in range(4): y = np.arange(int(.2 * SR)) / SR; add((c * 4 + i) * b, .16 * np.sin(2 * np.pi * (105 * y - 160 * y * y)) * np.exp(-y * 18))
    loop = o[:L]; loop[:SR * 4] += o[L:L + SR * 4]; return np.tile(loop, n // L + 1)[:n]
def mix(V, tl, path):
    import numpy as np
    n = int((tl["dur"] + .1) * SR); vo = np.zeros(n + 9 * SR); fxs = vo.copy()
    for s in tl["scenes"]:
        i = int(s["start"] * SR); vo[i:i + len(s["_a"])] += s["_a"]
        if V.get("effects", True):
            for t, k in s["_ev"]: x = fx(k); j = i + int(t * SR); fxs[j:j + len(x)] += x[:len(fxs) - j]
    vo, fxs = vo[:n], fxs[:n]; pk = abs(vo).max() or 1; vo = vo / pk * .8; m = V.get("music", "calm"); mu = np.zeros(n)
    if m and m != "none":
        mu = bed(m, n) if m in ("calm", "tense", "upbeat") else np.resize(read_audio(m), n) * .3; k = SR // 5
        env = np.convolve(np.abs(vo[::100]) > .02, np.ones(k * 2 // 100) / (k * 2 // 100), "same"); env = np.repeat(env, 100)[:n]; mu = mu * V.get("musicVolume", 1) * (1 - .55 * np.clip(env * 1.6, 0, 1)); f = min(n, int(1.2 * SR)); mu[-f:] *= np.linspace(1, 0, f)
    x = np.clip(vo + .8 * fxs + .9 * mu, -1, 1); w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32000).astype("<i2").tobytes()); w.close()
# ---------- pictures
clean = lambda tl: {**tl, "scenes": [{k: v for k, v in s.items() if k[0] != "_"} for s in tl["scenes"]]}
def page(p, tl=None):
    b = browser(p); pg = b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("file://" + os.path.join(HERE, "engine.html")); pg.wait_for_function("window.vocab"); tl and pg.evaluate("t=>load(t)", clean(tl)); return b, pg, errs
shot = lambda pg, i, t: base64.b64decode(pg.evaluate("([i,t])=>frame(i,t)", [i, t]).split(",")[1])
def load():
    global VOC; from playwright.sync_api import sync_playwright
    try: V = json.load(open("video.json", encoding="utf8"))
    except json.JSONDecodeError as e: sys.exit(f"video.json is not valid JSON: {e}")
    with sync_playwright() as p: b, pg, _ = page(p); VOC = pg.evaluate("vocab()"); b.close()
    return V, *timeline(V)
def report(tl, warn):
    print(f"{len(tl['scenes'])} scenes, {tl['dur']:.1f}s, {tl['look']}, {tl['size'][0]}x{tl['size'][1]}"); [print("FIX", w) for w in warn]
def check():
    from playwright.sync_api import sync_playwright; from PIL import Image, ImageDraw; import io
    V, tl, warn = load(); S = tl["scenes"]; tall = tl["size"][0] < tl["size"][1]; w, h = (270, 480) if tall else (560, 315); per = 2; cols = 6 if tall else 4; ims = []
    with sync_playwright() as p:
        b, pg, errs = page(p, tl)
        for i, s in enumerate(S):
            for u in (.3, .88): im = Image.open(io.BytesIO(shot(pg, i, s["dur"] * u))).resize((w, h)); ImageDraw.Draw(im).text((8, 6), f"scene {i+1}  {s['dur']*u:.1f}s", fill="white", stroke_width=2, stroke_fill="black"); ims.append(im)
        b.close()
    size = 24; files = []
    for k in range(0, len(ims), size):
        part = ims[k:k + size]; sheet = Image.new("RGB", (w * min(cols, len(part)), h * -(-len(part) // cols)), "#222"); [sheet.paste(m, (w * (i % cols), h * (i // cols))) for i, m in enumerate(part)]; f = f"out/sheet{k//size+1}.jpg"; sheet.save(f, quality=88); files.append(f)
    report(tl, warn); [print("ERROR", e) for e in errs[:3]]; print("LOOK AT", *files)
def video(budget, draft):
    from playwright.sync_api import sync_playwright
    end = time.time() + budget; V, tl, warn = load(); report(tl, warn); eng = open("engine.html", encoding="utf8").read(); fps = tl["fps"]; scale = "scale=iw/2:-2," if draft else ""
    seg = [os.path.join(C, "s_" + hashlib.md5(json.dumps([eng, draft, {k: v for k, v in s.items() if k[0] != "_" and k != "start"}, tl["look"], tl["theme"], tl["size"], tl["captions"], fps], sort_keys=True).encode()).hexdigest()[:14] + ".mp4") for s in tl["scenes"]]
    todo = [i for i in range(len(seg)) if not os.path.exists(seg[i])]; n = min(4, max(1, os.cpu_count() or 1), len(todo) or 1); FF = ff()
    def work(j):
        with sync_playwright() as p:
            b = None
            while todo and time.time() < end:
                i = todo.pop(0)
                if b is None: b, pg, errs = page(p, tl)
                fr = seg[i][:-4] + "_f"; os.makedirs(fr, exist_ok=True); done = True
                for f in range(tl["scenes"][i]["n"]):
                    q = f"{fr}/{f:05d}.jpg"
                    if os.path.exists(q): continue
                    if time.time() > end: done = False; break
                    d = shot(pg, i, f / fps); open(q + ".t", "wb").write(d); os.replace(q + ".t", q)
                if done:
                    r = sh(FF, "-y", "-v", "error", "-framerate", fps, "-i", f"{fr}/%05d.jpg", "-vf", scale + "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", 19, "-preset", "veryfast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", seg[i] + ".t.mp4")
                    if r.returncode: raise RuntimeError(r.stderr.decode()[-300:])
                    os.replace(seg[i] + ".t.mp4", seg[i]); shutil.rmtree(fr); print(f"scene {i+1} done", flush=True)
            b and b.close()
    t0 = time.time()
    with ThreadPoolExecutor(n) as ex: list(ex.map(work, range(n)))
    left = [i + 1 for i in range(len(seg)) if not os.path.exists(seg[i])]
    if left: print(f"NOT FINISHED: {len(left)} of {len(seg)} scenes left. Run the same command again."); return
    mix(V, tl, "cache/mix.wav"); open("cache/list.txt", "w").write("".join(f"file '{s}'\n" for s in seg)); out = "out/draft.mp4" if draft else "out/video.mp4"
    r = sh(FF, "-y", "-v", "error", "-f", "concat", "-safe", 0, "-i", "cache/list.txt", "-i", "cache/mix.wav", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", 48000, "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out)
    if r.returncode: sys.exit(r.stderr.decode()[-400:])
    ts = lambda x: f"{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d},{int(x*1000)%1000:03d}"; k = 0
    with open("out/captions.srt", "w", encoding="utf8") as f:
        for s in tl["scenes"]:
            for c in s["chunks"]: k += 1; f.write(f"{k}\n{ts(s['start']+c['a'])} --> {ts(s['start']+c['b'])}\n{' '.join(w['w'] for w in c['w'])}\n\n")
    print(f"DONE {out} ({tl['dur']:.1f}s, {os.path.getsize(out)/1e6:.1f} MB) and out/captions.srt")
if __name__ == "__main__":
    a = sys.argv[1:]; cmd = a[0] if a else "check"; setup()
    if cmd == "check": check()
    elif cmd == "video": video(float(a[a.index("--budget") + 1]) if "--budget" in a else 150, "--draft" in a)
    print("ready") if cmd == "setup" else None

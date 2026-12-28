"""Story reel for WhatsEaze (1080x1920, 30fps): a hook in the first second, then a short story told with flat vector
characters who talk over WhatsApp (chat bubbles between them), a narrator voice (free Chatterbox stock voice),
word-by-word captions, sound effects and music. Ends with the trial / consultation call to action.
Usage: python3 story.py <spec.json> <out_dir>      STILLS=1.0,5.5 python3 story.py ...  renders only those seconds.
spec["story"] = {"cast": {id: {skin, hair, hair_col, top, apron, glasses}}, "lines": [line...], "cta": {"say", "title"}}
line = {"say": "...", "head": "headline with <em>one</em> highlight", "hook": true (first line only),
        "hold": extra seconds, "scene": {...}}
scene = {"set": "shop|home|clinic|salon|cafe|office|plain" or {"left": set, "right": set} for a split screen,
         "night": bool, "chars": [{"who", "at": left|right|center, "pose": idle|phone|wave, "moods": [[t, mood]...],
         "buzz": [[a, b]...]}], "chat": [{"from": them|me|auto, "text", "at", "label"}] (max 3),
         "days": [[t, "Day 3"]...], "notif": {"at", "title", "text"}, "stamp": {"at", "text", "color": red|green},
         "confetti": t, "walkers": [{"at", "x", "top", "hair", "skin"}], "type": "rewind" (with "text")}
All times are seconds from the start of that line."""
import json, sys, os, asyncio, subprocess, wave, re, html as H
import numpy as np
from playwright.async_api import async_playwright
KIT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, KIT)
from wz import *  # noqa
from chars import person, setting, CHAR_CSS, _vis

spec = json.load(open(sys.argv[1])); S = spec["story"]
OUT = os.path.abspath(sys.argv[2])
for d in ("frames", "vo"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
FPS = 30
PY = os.environ.get("TTS_PY", "/home/claude/tts/bin/python")
e = H.escape


def dur_of(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode().strip())


# ---------- 1. voice ----------
lines = S["lines"] + [{"say": S["cta"]["say"], "cta": True, "scene": {}}]
need = [i for i in range(len(lines)) if not os.path.exists(f"{OUT}/vo/{i:02d}.wav")]
if need:
    json.dump([{"text": lines[i]["say"], "out": f"{OUT}/vo/{i:02d}.wav"} for i in need], open(OUT + "/vo/jobs.json", "w"))
    env = dict(os.environ, EXAG=str(S.get("exag", .6)))
    subprocess.run([PY, KIT + "/tts.py", OUT + "/vo/jobs.json"], check=True, env=env)
GAP, LEAD = 0.3, 0.35
t = LEAD; segs = []
for i, l in enumerate(lines):
    vd = dur_of(f"{OUT}/vo/{i:02d}.wav"); d = vd + float(l.get("hold", 0.25)) + (1.2 if l.get("cta") else 0)
    segs.append({**l, "i": i, "t0": (0 if i == 0 else t), "v0": t, "d": d + (t if i == 0 else 0)}); t += d + GAP
segs[-1]["d"] += 0.6
TOTAL = segs[-1]["t0"] + segs[-1]["d"]
for k in range(len(segs) - 1): segs[k]["d"] = segs[k + 1]["t0"] - segs[k]["t0"]  # scenes run back to back

sr = 44100
def load(p):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"])
    return np.frombuffer(raw, np.float32)
voice = np.zeros(int(TOTAL * sr) + sr, np.float32)
for s in segs:
    a = load(f"{OUT}/vo/{s['i']:02d}.wav"); o = int(s["v0"] * sr); voice[o:o + len(a)] += a[:len(voice) - o]

# ---------- 2. captions ----------
wf = OUT + "/words.json"
if not os.path.exists(wf):
    with wave.open(OUT + "/voice.wav", "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(voice, -1, 1) * 30000).astype("<i2").tobytes())
    code = ("import json,sys,subprocess,numpy as np\nfrom faster_whisper import WhisperModel\nm=WhisperModel('small',device='cpu',compute_type='int8')\n"
            "pcm=subprocess.check_output(['ffmpeg','-v','error','-i',sys.argv[1],'-f','f32le','-ac','1','-ar','16000','-'])\n"
            "seg,_=m.transcribe(np.frombuffer(pcm,np.float32),language='en',word_timestamps=True,vad_filter=False)\n"
            "json.dump([{'w':w.word.strip(),'s':w.start,'e':w.end} for s in seg for w in s.words],open(sys.argv[2],'w'))")
    subprocess.run([PY, "-c", code, OUT + "/voice.wav", wf], check=True)
WORDS = json.load(open(wf))
CAPS = []  # chunks: (start, end, [(word, s, e)])
for s in segs:
    if s.get("cta"): continue
    ws = [w for w in WORDS if s["v0"] - .15 <= w["s"] < s["v0"] + s["d"]]; toks = s["say"].split()
    timed = []
    for k, tok in enumerate(toks):
        if ws: j = min(len(ws) - 1, int(k * len(ws) / len(toks))); timed.append((tok, ws[j]["s"], ws[j]["e"]))
        else: st = (s["d"] - .5) / len(toks); timed.append((tok, s["v0"] + k * st, s["v0"] + (k + 1) * st))
    chunk = []
    for k, w in enumerate(timed):
        chunk.append(w)
        if len(chunk) >= 4 or re.search(r"[.,?!:]$", w[0]) or k == len(timed) - 1:
            CAPS.append(chunk); chunk = []
cap_html = ""
for k, ch in enumerate(CAPS):
    a = ch[0][1]; b = CAPS[k + 1][0][1] if k + 1 < len(CAPS) and CAPS[k + 1][0][1] - ch[-1][2] < .6 else ch[-1][2] + .35
    words = "".join(f'<span class="cw"><span style="{_vis(w[1], max(w[2], w[1] + .12))}" class="hi">{e(w[0])}</span>{e(w[0])}</span> ' for w in ch)
    cap_html += f'<div class="cap" style="{_vis(a, b)}">{words}</div>'

# ---------- 3. scenes ----------
CAST = S["cast"]
def A(name, start, d, ease="cubic-bezier(.2,.8,.2,1)"):
    return f"animation:{name} {d}s {ease} {start:.2f}s both;"

SW, SH = 1000, 1040
sfx = []  # (time, kind)


def char_html(c, t0, t1, n, split=False):
    p = CAST[c["who"]]; sc = 1.45 if split else (1.75 if n == 1 else 1.5)
    moods = [(t0 + float(m[0]), m[1]) for m in c.get("moods", [[0, "neutral"]])]
    if moods[0][0] > t0: moods.insert(0, (t0, "neutral"))
    buzz = [(t0 + a, t0 + b) for a, b in c.get("buzz", [])]
    for a, _ in buzz: sfx.append((a, "buzz"))
    flip = c.get("flip", c.get("at") == "right")
    svg = person(f'{c["who"]}{t0}', moods, t1, skin=p.get("skin", "tan"), hair=p.get("hair", "short"), hair_col=p.get("hair_col", "#2B1D16"),
                 top=p.get("top", "#2F80ED"), pose=c.get("pose", "idle"), phone_buzz=buzz, scale=sc, flip=flip, apron=p.get("apron"),
                 glasses=p.get("glasses", False))
    w = int(300 * sc); h = int(460 * sc)
    at = c.get("at", "center")
    if split: x = (SW / 2 - w) / 2 + (SW / 2 if at == "right" else 0)
    else: x = {"left": 10, "right": SW - w - 10, "center": (SW - w) / 2}[at]
    return f'<div style="position:absolute;left:{x:.0f}px;top:{SH - h + 30}px;{A("rise", t0 + .05, .5)}">{svg}</div>'


def scene_html(s_):
    t0, t1, sc = s_["t0"], s_["t0"] + s_["d"], s_.get("scene", {})
    sfx.append((t0, "whoosh"))
    if sc.get("type") == "rewind":
        inner = (f'<div style="position:absolute;inset:0;background:#0E1A16"></div>'
                 f'<div style="position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(255,255,255,.05) 0 4px,transparent 4px 9px)"></div>'
                 f'<div style="position:absolute;left:0;right:0;top:300px;text-align:center;{A("pop", t0 + .1, .5)}">'
                 f'<svg width="260" height="160" viewBox="0 0 260 160" style="{A("rew", t0, 1.2, "linear")}animation-iteration-count:3"><path d="M130 0 L0 80 L130 160Z M260 0 L130 80 L260 160Z" fill="{SUN}"/></svg></div>'
                 f'<div style="position:absolute;left:60px;right:60px;top:560px;text-align:center;font:800 76px Bricolage;color:#fff;line-height:1.1;{A("up", t0 + .4, .6)}">{sc.get("text", "")}</div>')
        sfx.append((t0 + .1, "rewind"))
    else:
        st = sc.get("set", "plain"); night = sc.get("night", False); split = isinstance(st, dict)
        if split:
            bg = (f'<div style="position:absolute;left:0;top:0">{setting(st["left"], SW // 2, SH, night)}</div>'
                  f'<div style="position:absolute;left:{SW // 2}px;top:0">{setting(st["right"], SW // 2, SH, night)}</div>'
                  f'<div style="position:absolute;left:{SW // 2 - 5}px;top:0;width:10px;height:{SH}px;background:#fff"></div>')
        else:
            bg = setting(st, SW, SH, night)
        walk = ""
        for wk in sc.get("walkers", []):
            svg = person(f"w{t0}{wk['x']}", [(t0, wk.get("mood", "worried"))], t1, skin=wk.get("skin", "light"), hair=wk.get("hair", "short"),
                         hair_col=wk.get("hair_col", "#3B2A20"), top=wk.get("top", "#94A3B8"), scale=.95, pose=wk.get("pose", "idle"))
            walk += f'<div style="position:absolute;left:{wk["x"]}px;top:{SH - 437 + 40}px;opacity:.95;{A("walkin", t0 + float(wk.get("at", 0)), .9)}">{svg}</div>'
        chars = "".join(char_html(c, t0, t1, len(sc.get("chars", [])), split) for c in sc.get("chars", []))
        chat = ""
        for k, m in enumerate(sc.get("chat", [])[:3]):
            ta = t0 + float(m.get("at", .4 + k * 1.2)); mine = m.get("from", "them") != "them"; sfx.append((ta, "pop"))
            lab = f'<div style="font:800 26px Figtree;color:#0B7A55;margin-bottom:6px;text-align:right">{e(m["label"])}</div>' if m.get("label") else ""
            chat += (f'<div style="display:flex;justify-content:{"flex-end" if mine else "flex-start"};margin-bottom:18px;{A("pop", ta, .45)}">'
                     f'<div style="max-width:660px">{lab}<div style="background:{"#D9FDD3" if mine else "#fff"};border-radius:28px;border-{"top-right" if mine else "top-left"}-radius:6px;'
                     f'padding:22px 28px;font:600 38px/1.25 Figtree;color:#111B21;box-shadow:0 8px 24px rgba(0,0,0,.16)">{e(m["text"])}'
                     f'<div style="font:500 22px Figtree;color:#667781;text-align:right;margin-top:6px">{e(m.get("time", ""))}{" &#10003;&#10003;" if mine else ""}</div></div></div></div>')
        chat = f'<div style="position:absolute;left:40px;right:40px;top:40px">{chat}</div>' if chat else ""
        days = ""
        dl = sc.get("days", [])
        for k, (a, txt) in enumerate(dl):
            b = t0 + float(dl[k + 1][0]) if k + 1 < len(dl) else t1
            days += (f'<div style="position:absolute;left:0;right:0;top:{sc.get("days_y", 60)}px;text-align:center;{_vis(t0 + float(a), b)}">'
                     f'<span style="display:inline-block;background:#fff;border-radius:24px;padding:14px 40px;font:800 64px Bricolage;color:#0E1A16;'
                     f'box-shadow:0 10px 30px rgba(0,0,0,.2);border-top:22px solid #E5484D">{e(txt)}</span></div>')
            sfx.append((t0 + float(a), "tick"))
        notif = ""
        if sc.get("notif"):
            n = sc["notif"]; ta = t0 + float(n.get("at", .5)); sfx.append((ta, "ding"))
            notif = (f'<div style="position:absolute;left:40px;right:40px;top:30px;background:rgba(255,255,255,.97);border-radius:30px;padding:24px 28px;display:flex;gap:22px;'
                     f'align-items:center;box-shadow:0 14px 40px rgba(0,0,0,.25);{A("drop", ta, .5)}"><img src="{MARK}" style="width:76px;height:76px;border-radius:18px">'
                     f'<div><div style="font:800 32px Figtree;color:#111">{e(n.get("title", ""))}</div><div style="font:500 32px Figtree;color:#333">{e(n.get("text", ""))}</div></div></div>')
        stamp = ""
        if sc.get("stamp"):
            m = sc["stamp"]; ta = t0 + float(m.get("at", 1)); col = "#E5484D" if m.get("color", "red") == "red" else "#16A34A"; sfx.append((ta, "thud"))
            stamp = (f'<div style="position:absolute;left:0;right:0;top:{m.get("y", 430)}px;text-align:center;{A("stamp", ta, .35, "ease-out")}">'
                     f'<span style="display:inline-block;transform:rotate(-8deg);border:12px solid {col};color:{col};border-radius:24px;padding:10px 40px;'
                     f'font:800 96px Bricolage;background:rgba(255,255,255,.88);text-transform:uppercase">{e(m["text"])}</span></div>')
        conf = ""
        if sc.get("confetti") is not None:
            ta = t0 + float(sc["confetti"]); sfx.append((ta, "sparkle")); import random; random.seed(int(ta * 10))
            for k in range(46):
                x = random.randint(20, SW - 20); dl_ = ta + random.random() * .6; c = random.choice(["#FFD45C", "#22C55E", "#FF8FB1", "#7DD3FC", "#fff"])
                conf += f'<div style="position:absolute;left:{x}px;top:-40px;width:18px;height:28px;background:{c};border-radius:4px;{A("fall", dl_, 2.2 + random.random(), "linear")}"></div>'
        inner = f'<div style="position:absolute;inset:0;{A("cam", t0, max(t1 - t0, .5), "linear")}">{bg}{walk}{chars}{stamp}{days}</div>{chat}{notif}{conf}'
    head = s_.get("head")
    hook = s_.get("hook")
    hh = ""
    if head:
        fs = 96 if hook else 74
        an = A("punch", t0, .35, "ease-out") if hook else A("up", t0 + .05, .45)
        hh = f'<div class="head" style="font-size:{fs}px;{an}"><div>{head}</div></div>'
    return (f'<div style="position:absolute;inset:0;{_vis(t0, t1)}">{hh}'
            f'<div class="stage" style="{"" if hook else A("slide", t0, .4)}">{inner}</div></div>')


def cta_html(s_):
    t0 = s_["t0"]; c = S["cta"]; sfx.append((t0, "whoosh"))
    return f"""<div style="position:absolute;inset:0;{_vis(t0, TOTAL + 1)}">
<div style="position:absolute;left:80px;right:80px;top:470px">
 <img src="{MARK}" style="width:150px;height:150px;border-radius:36px;margin-bottom:44px;{A('pop', t0 + .2, .7)}">
 <div style="font:800 104px/1.05 Bricolage;color:#fff;{A('up', t0 + .4, .7)}">{c['title']}</div>
 <div style="margin-top:60px;display:flex;flex-direction:column;align-items:flex-start;gap:26px">
  <div style="background:{SUN};color:#0E1A16;font:800 52px Figtree;padding:30px 54px;border-radius:999px;{A('pop', t0 + 1.0, .6)}">Start your free 7-day trial &#8594;</div>
  <div style="border:4px solid rgba(255,255,255,.75);color:#fff;font:700 44px Figtree;padding:24px 48px;border-radius:999px;{A('pop', t0 + 1.5, .6)}">Or book a free consultation</div>
 </div>
 <div style="margin-top:60px;font:800 46px Figtree;color:{SUN};{A('up', t0 + 2.1, .6)}">Comment TRIAL and we will send you the link</div>
 <div style="margin-top:22px;font:800 46px Figtree;color:#fff;{A('show', t0 + 2.5, .6)}">whatseaze.com</div>
</div></div>"""


BODY = "".join(cta_html(s) if s.get("cta") else scene_html(s) for s in segs)
CSS = FONTS + CHAR_CSS + f"""
*{{margin:0;box-sizing:border-box}} body{{width:1080px;height:1920px;overflow:hidden;background:radial-gradient(120% 70% at 20% 0%,#15664A 0%,#0B3B2C 45%,#06231A 100%);font-family:Figtree}}
.head{{transform-origin:0 50%;position:absolute;left:64px;right:64px;top:150px;height:300px;display:flex;align-items:center;font-family:Bricolage;font-weight:800;color:#fff;line-height:1.04;letter-spacing:-1px}}
em{{font-style:normal;color:{SUN}}}
.stage{{position:absolute;left:40px;top:470px;width:{SW}px;height:{SH}px;border-radius:44px;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.45)}}
.cap{{position:absolute;left:40px;right:40px;top:1560px;text-align:center;font:800 62px/1.15 Figtree;color:#fff;text-shadow:0 4px 0 #06231A,0 0 18px rgba(0,0,0,.6)}}
.cw{{position:relative;display:inline-block}} .hi{{position:absolute;left:0;top:0;color:{SUN};white-space:nowrap}}
@keyframes show{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes up{{from{{opacity:0;transform:translateY(40px)}}to{{opacity:1;transform:none}}}}
@keyframes pop{{0%{{opacity:0;transform:scale(.6)}}70%{{opacity:1;transform:scale(1.05)}}100%{{opacity:1;transform:none}}}}
@keyframes punch{{0%{{transform:scale(1.07)}}100%{{transform:none}}}}
@keyframes slide{{from{{opacity:0;transform:translateX(80px)}}to{{opacity:1;transform:none}}}}
@keyframes rise{{from{{transform:translateY(120px)}}to{{transform:none}}}}
@keyframes walkin{{from{{transform:translateX(700px)}}to{{transform:none}}}}
@keyframes drop{{from{{opacity:0;transform:translateY(-160px)}}to{{opacity:1;transform:none}}}}
@keyframes stamp{{0%{{opacity:0;transform:scale(2.4)}}100%{{opacity:1;transform:none}}}}
@keyframes fall{{from{{transform:translateY(0) rotate(0)}}to{{transform:translateY(1150px) rotate(540deg)}}}}
@keyframes cam{{from{{transform:scale(1)}}to{{transform:scale(1.06)}}}}
@keyframes rew{{from{{transform:translateX(30px)}}to{{transform:translateX(-30px)}}}}
"""
TOP = f'<img src="{LOGO_DARK}" style="position:absolute;left:64px;top:62px;height:58px">'
open(OUT + "/story.html", "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{TOP}{BODY}{cap_html}</body></html>")


async def frames(only=None):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto("file://" + OUT + "/story.html"); await pg.wait_for_timeout(1200)
        await pg.evaluate("document.getAnimations().forEach(a=>a.pause())")
        idx = only if only is not None else range(int(TOTAL * FPS))
        for i in idx:
            await pg.evaluate(f"document.getAnimations().forEach(a=>a.currentTime={i * 1000 / FPS})")
            await pg.screenshot(path=f"{OUT}/frames/f{i:05d}.jpg", type="jpeg", quality=90)
        await b.close()


if os.environ.get("STILLS"):
    ts = [float(x) for x in os.environ["STILLS"].split(",")] if os.environ["STILLS"] != "1" else [s["t0"] + min(2.0, s["d"] * .7) for s in segs]
    asyncio.run(frames([int(x * FPS) for x in ts]))
    print("stills", [f"{OUT}/frames/f{int(x * FPS):05d}.jpg" for x in ts], "total", round(TOTAL, 1)); sys.exit(0)

asyncio.run(frames())

# ---------- 4. sound: music bed + effects + voice ----------
N = len(voice); tt = np.arange(N) / sr; rng = np.random.default_rng(3)
beat = 60 / 104
chords = [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]
ci = (tt / (beat * 8)).astype(int) % 4
pad = sum(np.sin(2 * np.pi * np.array([c[k] for c in chords])[ci] * tt) for k in range(3)) * .035
ph = tt % beat; kick = np.sin(2 * np.pi * (50 + 80 * np.exp(-ph * 30)) * ph) * np.exp(-ph * 9) * .26
hp = (tt + beat / 2) % beat; hat = rng.uniform(-1, 1, N) * np.exp(-hp * 60) * .035
pluck_f = np.array([523.25, 659.25, 783.99, 659.25]); q = beat / 2; pq = tt % q
pl = np.sin(2 * np.pi * pluck_f[(tt / q).astype(int) % 4] * pq) * np.exp(-pq * 14) * .03
env = np.clip(np.minimum(tt / .8, (TOTAL - tt) / 1.5), 0, 1)
music = (pad + kick + hat + pl) * env
fx = np.zeros(N)
def add(t0, sig):
    o = int(t0 * sr); n = min(len(sig), N - o)
    if n > 0 and o >= 0: fx[o:o + n] += sig[:n]
for t0, k in sfx:
    x = np.arange(int(.6 * sr)) / sr
    if k == "pop": add(t0, np.sin(2 * np.pi * (700 + 900 * x) * x) * np.exp(-x * 35) * .35)
    elif k == "ding": add(t0, (np.sin(2 * np.pi * 1318.5 * x) + .5 * np.sin(2 * np.pi * 1975.5 * x)) * np.exp(-x * 6) * .22)
    elif k == "thud": add(t0, np.sin(2 * np.pi * (90 - 40 * x) * x) * np.exp(-x * 10) * .6 + rng.uniform(-1, 1, len(x)) * np.exp(-x * 30) * .2)
    elif k == "whoosh": add(t0 - .15, rng.uniform(-1, 1, len(x)) * np.sin(np.pi * np.clip(x / .5, 0, 1)) * .07)
    elif k == "tick": add(t0, rng.uniform(-1, 1, len(x)) * np.exp(-x * 80) * .3)
    elif k == "buzz": add(t0, np.sign(np.sin(2 * np.pi * 150 * x)) * (np.sin(2 * np.pi * 12 * x) > 0) * np.exp(-x * 2) * .05)
    elif k == "sparkle": add(t0, sum(np.sin(2 * np.pi * f * x) * np.exp(-(x - d) * 8) * (x > d) for f, d in [(1568, 0), (2093, .08), (2637, .16)]) * .12)
    elif k == "rewind": add(t0, np.sin(2 * np.pi * (300 + 1600 * x * x) * x) * .08 * (x < .5))
mix = voice + music * .55 + fx
with wave.open(OUT + "/mix.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(mix, -1, 1) * 30000).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", OUT + "/frames/f%05d.jpg", "-i", OUT + "/mix.wav",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-af", "loudnorm=I=-14:TP=-1.5", "-shortest", "-movflags", "+faststart", OUT + "/story.mp4"], check=True)
print("story", OUT + "/story.mp4", round(TOTAL, 1), "s")

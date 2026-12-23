"""Voiceover reel for WhatsEaze (1080x1920, 30fps): a short real-life story told in the owner's voice, with motion
graphics that follow the script and word-by-word captions.
Usage: python3 reel.py <spec.json> <out_dir>
spec["reel"] = {"title": "...", "lines": [{"say": "...", "scene": {...}}, ...]}
Scene types: hook, unread, chat, points, board, compare, cta (see examples/).
Voice: VOICE_CMD env runs a TTS for each line (default: kit/tts.py with the free Chatterbox model and the reference
recording kit/voice/ref.wav). Then faster-whisper gives word timings for captions."""
import json, sys, os, asyncio, subprocess, math, wave, struct, random, re, shutil
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wz import *  # noqa

spec = json.load(open(sys.argv[1]))
OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT + "/frames", exist_ok=True); os.makedirs(OUT + "/vo", exist_ok=True)
FPS = 30
R = spec["reel"]
PY = os.environ.get("TTS_PY", "/home/claude/tts/bin/python")

# ---------- 1. voice, one clip per line ----------
def dur_of(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode().strip())

need = [i for i, l in enumerate(R["lines"]) if not os.path.exists(f"{OUT}/vo/{i:02d}.wav")]
if need:
    jobs = [{"text": R["lines"][i]["say"], "out": f"{OUT}/vo/{i:02d}.wav"} for i in need]
    json.dump(jobs, open(OUT + "/vo/jobs.json", "w"))
    subprocess.run([PY, os.path.dirname(os.path.abspath(__file__)) + "/tts.py", OUT + "/vo/jobs.json"], check=True)

GAP = 0.28
t, segs = 0.6, []
for i, l in enumerate(R["lines"]):
    d = dur_of(f"{OUT}/vo/{i:02d}.wav")
    segs.append({"i": i, "t0": t, "d": d, "scene": l["scene"], "say": l["say"]})
    t += d + GAP
TOTAL = t + 2.4  # hold the call to action

# one voice track with the gaps
sr = 24000
def read_wav(p):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr), p + ".r.wav"], check=True)
    with wave.open(p + ".r.wav") as w:
        return struct.unpack("<%dh" % w.getnframes(), w.readframes(w.getnframes()))
voice = [0] * int(TOTAL * sr)
for s in segs:
    a = read_wav(f"{OUT}/vo/{s['i']:02d}.wav"); o = int(s["t0"] * sr)
    for k, v in enumerate(a):
        if o + k < len(voice): voice[o + k] = v
with wave.open(OUT + "/voice.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(struct.pack("<%dh" % len(voice), *voice))

# ---------- 2. word timings for captions ----------
words_file = OUT + "/words.json"
if not os.path.exists(words_file):
    code = ("import json,sys,subprocess,numpy as np\nfrom faster_whisper import WhisperModel\nm=WhisperModel('small',device='cpu',compute_type='int8')\n"
            "pcm=subprocess.check_output(['ffmpeg','-v','error','-i',sys.argv[1],'-f','f32le','-ac','1','-ar','16000','-'])\n"
            "seg,_=m.transcribe(np.frombuffer(pcm,np.float32),language='en',word_timestamps=True,vad_filter=False)\n"
            "json.dump([{'w':w.word.strip(),'s':w.start,'e':w.end} for s in seg for w in s.words],open(sys.argv[2],'w'))")
    subprocess.run([PY, "-c", code, OUT + "/voice.wav", words_file], check=True)
WORDS = json.load(open(words_file))
# Use the script's own spelling: map whisper words onto script words line by line by time.
def script_words():
    out = []
    for s in segs:
        ws = [w for w in WORDS if s["t0"] - .15 <= w["s"] < s["t0"] + s["d"] + .1]
        toks = s["say"].split()
        if ws and abs(len(ws) - len(toks)) <= max(2, len(toks) // 4):
            # spread script tokens over whisper timings proportionally
            for k, tok in enumerate(toks):
                j = min(len(ws) - 1, int(k * len(ws) / len(toks)))
                out.append({"w": tok, "s": ws[j]["s"], "e": ws[j]["e"], "line": s["i"]})
        else:
            step = s["d"] / max(1, len(toks))
            for k, tok in enumerate(toks):
                out.append({"w": tok, "s": s["t0"] + k * step, "e": s["t0"] + (k + 1) * step, "line": s["i"]})
    return out
CAP = script_words()

def A(name, start, d, ease="cubic-bezier(.2,.8,.2,1)"):
    return f"animation:{name} {d}s {ease} {start:.2f}s both;"

CSS = f"""{FONTS}{CHAT_CSS}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;background:{PINE};overflow:hidden;font-family:Figtree;color:#fff}}
.sc{{position:absolute;inset:0;overflow:hidden;opacity:0}}
h1{{font-family:Bricolage;font-weight:800;line-height:.98;letter-spacing:-.025em}} h1 em{{font-style:normal;color:{SUN}}}
.kick{{font:800 32px Figtree;letter-spacing:.04em;color:{SUN}}}
.glow{{position:absolute;border-radius:50%}}
.cap{{position:absolute;left:70px;right:70px;top:1500px;text-align:center;font:800 58px/1.18 Figtree;color:#fff;text-shadow:0 4px 18px rgba(0,0,0,.55)}}
.cap span{{opacity:0}} .cap span.k{{color:{SUN}}}
.pt{{display:flex;gap:24px;align-items:center;font:700 46px/1.25 Figtree;margin:0 0 34px;background:rgba(217,253,211,.08);border:2px solid rgba(217,253,211,.18);border-radius:30px;padding:28px 34px}}
.pt b{{flex:none;width:62px;height:62px;border-radius:50%;background:{SUN};color:{PINE};display:flex;align-items:center;justify-content:center;font:800 32px Figtree}}
.card{{background:#fff;color:#111b21;border-radius:28px;padding:22px 26px;box-shadow:0 20px 50px rgba(0,0,0,.35)}}
.row{{display:flex;align-items:center;gap:18px;padding:20px 24px;border-bottom:1px solid #e9edef;background:#fff}}
.row .av{{width:70px;height:70px;font-size:30px}}
.row .nm{{font:700 32px Figtree;color:#111b21}} .row .ms{{font:500 26px Figtree;color:#667781;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:560px}}
.row .bd{{margin-left:auto;min-width:46px;height:46px;border-radius:23px;background:#25D366;color:#fff;font:800 24px/46px Figtree;text-align:center;padding:0 12px}}
.col{{flex:1;background:rgba(255,255,255,.07);border-radius:26px;padding:20px;min-height:520px}}
.col h3{{font:800 30px Figtree;margin-bottom:16px;display:flex;justify-content:space-between}}
.lc{{background:#fff;color:#111b21;border-radius:18px;padding:16px 18px;margin-bottom:14px;font:700 26px Figtree}}
.lc small{{display:block;font:600 20px Figtree;color:{LEAF};margin-top:4px}}
.btn{{display:inline-flex;align-items:center;gap:18px;background:{SUN};color:{PINE};border-radius:999px;padding:32px 54px;font:800 46px Figtree}}
.btn2{{display:inline-flex;align-items:center;border:3px solid rgba(217,253,211,.55);color:{MINT};border-radius:999px;padding:24px 42px;font:700 40px Figtree}}
@keyframes show{{0%{{opacity:0}}100%{{opacity:1}}}}
@keyframes hide{{0%{{opacity:1}}100%{{opacity:0}}}}
@keyframes up{{0%{{opacity:0;transform:translateY(70px)}}100%{{opacity:1;transform:none}}}}
@keyframes left{{0%{{opacity:0;transform:translateX(-100px)}}100%{{opacity:1;transform:none}}}}
@keyframes right{{0%{{opacity:0;transform:translateX(100px)}}100%{{opacity:1;transform:none}}}}
@keyframes pop{{0%{{opacity:0;transform:scale(.5)}}70%{{opacity:1;transform:scale(1.06)}}100%{{opacity:1;transform:scale(1)}}}}
@keyframes bub{{0%{{opacity:0;transform:translateY(30px) scale(.9)}}100%{{opacity:1;transform:none}}}}
@keyframes rise{{0%{{opacity:0;transform:translateY(300px)}}100%{{opacity:1;transform:none}}}}
@keyframes kb{{0%{{transform:scale(1)}}100%{{transform:scale(1.08)}}}}
@keyframes fadeout{{0%{{opacity:1}}100%{{opacity:.25;filter:grayscale(1)}}}}
@keyframes strike{{0%{{width:0}}100%{{width:100%}}}}
@keyframes drift{{0%{{transform:translate(0,0)}}100%{{transform:translate(-140px,90px)}}}}
@keyframes on{{0%{{opacity:0}}100%{{opacity:1}}}}
"""

def wrap(t0, d, inner):
    return (f'<div class="sc" style="animation:show .3s linear {t0:.2f}s both, hide .3s linear {t0 + d - .3:.2f}s forwards">'
            f'<div class="glow" style="width:1100px;height:1100px;right:-420px;top:-300px;background:radial-gradient(circle,rgba(11,122,85,.55),rgba(14,42,34,0) 70%);{A("drift", t0, d, "linear")}"></div>'
            f'<div class="glow" style="width:900px;height:900px;left:-380px;bottom:-320px;background:radial-gradient(circle,rgba(255,212,92,.12),rgba(14,42,34,0) 70%)"></div>{inner}</div>')

def title_html(sc, t0, top=230, size=86):
    if not sc.get("title"): return ""
    k = f'<div class="kick" style="margin-bottom:20px;{A("left", t0 + .1, .5)}">{e(sc["kicker"])}</div>' if sc.get("kicker") else ""
    return f'<div style="position:absolute;left:80px;right:80px;top:{top}px">{k}<h1 style="font-size:{sc.get("size", size)}px;{A("up", t0 + .2, .6)}">{sc["title"]}</h1></div>'

def s_hook(sc, t0, d):
    big = f'<div style="position:absolute;left:80px;right:80px;top:520px;text-align:center;font:800 {sc.get("bigsize", 230)}px/1 Bricolage;color:{SUN};{A("pop", t0 + .3, .7)}">{e(sc.get("big", ""))}</div>' if sc.get("big") else ""
    sub = f'<div style="position:absolute;left:80px;right:80px;top:{820 if sc.get("big") else 760}px;text-align:center;font:700 52px/1.25 Figtree;color:rgba(255,255,255,.9);{A("up", t0 + .8, .6)}">{e(sc.get("sub", ""))}</div>' if sc.get("sub") else ""
    return title_html(sc, t0, 260, 96) + big + sub

def s_unread(sc, t0, d):
    rows = ""
    for k, r in enumerate(sc["rows"]):
        rows += (f'<div class="row" style="{A("right", t0 + .4 + .28 * k, .45)}"><div class="av">{e(r["n"][:1])}</div><div style="min-width:0"><div class="nm">{e(r["n"])}</div>'
                 f'<div class="ms">{e(r["m"])}</div></div><div class="bd">{e(str(r.get("u", 1)))}</div></div>')
    lost = ""
    if sc.get("lose"):
        lost = f'<div style="position:absolute;left:0;right:0;top:0;bottom:0;{A("fadeout", t0 + d * .55, .8)}"></div>'
    return title_html(sc, t0, 230, 78) + f"""<div style="position:absolute;left:90px;right:90px;top:{sc.get('top', 560)}px;border-radius:34px;overflow:hidden;box-shadow:0 30px 70px rgba(0,0,0,.4);{A('rise', t0 + .2, .7)}">
<div style="background:{LEAF2};padding:26px 28px;font:800 34px Figtree;display:flex;justify-content:space-between">WhatsApp<span style="{A('pop', t0 + .9, .5)}background:#25D366;border-radius:24px;padding:4px 18px">{e(sc.get('badge', ''))}</span></div>{rows}</div>"""

def s_chat(sc, t0, d):
    n = len(sc["chat"]["messages"]); gap = max(.55, min(1.2, (d - 1.2) / max(1, n)))
    return title_html(sc, t0, 210, 74) + f'<div style="position:absolute;inset:0;{A("rise", t0 + .2, .7)}">{phone(sc["chat"], 225, sc.get("top", 470), 1.45, msg_style=lambda i: A("bub", t0 + .7 + gap * i, .4), h=sc.get("h", 640))}</div>'

def s_points(sc, t0, d):
    n = len(sc["points"]); gap = max(.5, (d - .8) / max(1, n))
    pts = "".join(f'<div class="pt" style="{A("left", t0 + .5 + gap * k, .5)}"><b>{k + 1}</b><span>{e(p)}</span></div>' for k, p in enumerate(sc["points"]))
    return title_html(sc, t0, 260, 84) + f'<div style="position:absolute;left:80px;right:80px;top:{sc.get("top", 640)}px">{pts}</div>'

def s_board(sc, t0, d):
    cols = ""
    for k, c in enumerate(sc["cols"]):
        cards = "".join(f'<div class="lc" style="{A("pop", t0 + .6 + .25 * k + .2 * j, .45)}">{e(x["n"])}<small>{e(x["s"])}</small></div>' for j, x in enumerate(c["cards"]))
        cols += f'<div class="col" style="{A("up", t0 + .3 + .2 * k, .5)}"><h3><span>{e(c["t"])}</span><span style="color:{SUN}">{len(c["cards"])}</span></h3>{cards}</div>'
    return title_html(sc, t0, 260, 80) + f'<div style="position:absolute;left:60px;right:60px;top:{sc.get("top", 640)}px;display:flex;gap:18px">{cols}</div>'

def s_compare(sc, t0, d):
    L, Rr = sc["before"], sc["after"]
    li = lambda items, c, st: "".join(f'<div style="font:700 38px/1.25 Figtree;margin:0 0 26px;color:{c};{A("left", st + .3 * k, .45)}">{e(x)}</div>' for k, x in enumerate(items))
    return title_html(sc, t0, 230, 80) + f"""<div style="position:absolute;left:70px;right:70px;top:{sc.get('top', 560)}px;display:flex;gap:24px">
<div style="flex:1;background:rgba(255,255,255,.06);border-radius:32px;padding:36px 30px;{A('up', t0 + .3, .5)}"><div class="kick" style="color:rgba(255,255,255,.6);margin-bottom:26px">{e(L['t'])}</div>{li(L['items'], 'rgba(255,255,255,.7)', t0 + .6)}</div>
<div style="flex:1;background:{MINT};color:{PINE};border-radius:32px;padding:36px 30px;{A('up', t0 + d * .45, .5)}"><div class="kick" style="color:{LEAF};margin-bottom:26px">{e(Rr['t'])}</div>{li(Rr['items'], PINE, t0 + d * .45 + .3)}</div></div>"""

def s_cta(sc, t0, d):
    return f"""<img src="{MARK}" style="position:absolute;left:80px;top:300px;width:150px;height:150px;border-radius:36px;{A('pop', t0 + .1, .6)}">
<div style="position:absolute;left:80px;right:80px;top:500px">
 <h1 style="font-size:{sc.get('size', 100)}px;{A('up', t0 + .3, .7)}">{sc.get('title', 'Try WhatsEaze free for <em>7 days</em>')}</h1>
 <div style="margin-top:50px;display:flex;flex-direction:column;align-items:flex-start;gap:26px">
  <div class="btn" style="{A('pop', t0 + .9, .6)}">Start your free 7-day trial &#8594;</div>
  <div class="btn2" style="{A('pop', t0 + 1.3, .6)}">Or book a free consultation</div>
 </div>
 <div style="margin-top:54px;font:800 42px Figtree;color:{SUN};{A('up', t0 + 1.8, .6)}">Comment TRIAL and we will send you the link</div>
 <div style="margin-top:20px;font:700 40px Figtree;color:{MINT};{A('on', t0 + 2.1, .5)}">whatseaze.com</div>
</div>"""

K = {"hook": s_hook, "unread": s_unread, "chat": s_chat, "points": s_points, "board": s_board, "compare": s_compare, "cta": s_cta}

# a scene can span several lines: consecutive lines with "same": true keep the previous scene on screen
scenes = []
for s in segs:
    if s["scene"].get("same") and scenes:
        scenes[-1]["d"] = s["t0"] + s["d"] - scenes[-1]["t0"]
    else:
        scenes.append({"t0": s["t0"] if not scenes else s["t0"] - GAP / 2, "d": s["d"] + GAP, "scene": s["scene"]})
scenes[0]["d"] += scenes[0]["t0"]; scenes[0]["t0"] = 0
for k in range(len(scenes) - 1):
    scenes[k]["d"] = scenes[k + 1]["t0"] - scenes[k]["t0"] + .3
scenes[-1]["d"] = TOTAL - scenes[-1]["t0"]

BODY = "".join(wrap(sc["t0"], sc["d"], K[sc["scene"]["type"]](sc["scene"], sc["t0"], sc["d"])) for sc in scenes)
logo = f'<img src="{LOGO_DARK}" style="position:absolute;left:80px;top:100px;height:62px;z-index:9">'

# captions: lines of up to ~5 words, each word lights up when spoken; hidden on the CTA scene (it has its own text)
cta_t = next((sc["t0"] for sc in scenes if sc["scene"]["type"] == "cta"), TOTAL)
caps, chunk = "", []
def flush(ch):
    if not ch: return ""
    a, b = ch[0]["s"], ch[-1]["e"] + .25
    if a >= cta_t - .1: return ""
    sp = "".join(f'<span style="animation:on .08s linear {w["s"]:.2f}s both">{e(w["w"])} </span>' for w in ch)
    return f'<div class="cap" style="opacity:0;animation:show .1s linear {a:.2f}s both, hide .1s linear {min(b, cta_t):.2f}s forwards">{sp}</div>'
for w in CAP:
    chunk.append(w)
    if len(chunk) >= 5 or re.search(r"[.,?!:]$", w["w"]):
        caps += flush(chunk); chunk = []
caps += flush(chunk)

open(OUT + "/reel.html", "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{BODY}{logo}{caps}</body></html>")

async def frames(only=None):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto("file://" + OUT + "/reel.html"); await pg.wait_for_timeout(900)
        await pg.evaluate("document.getAnimations().forEach(a=>a.pause())")
        for i in (only if only is not None else range(int(TOTAL * FPS))):
            await pg.evaluate(f"document.getAnimations().forEach(a=>a.currentTime={i * 1000 / FPS})")
            await pg.screenshot(path=f"{OUT}/frames/f{i:05d}.jpg", type="jpeg", quality=90)
        await b.close()

if os.environ.get("STILLS"):
    ts = [float(x) for x in os.environ["STILLS"].split(",")] if os.environ["STILLS"] != "auto" else [sc["t0"] + min(sc["d"] * .7, sc["d"] - .4) for sc in scenes]
    asyncio.run(frames([int(x * FPS) for x in ts]))
    print("stills", [f"{OUT}/frames/f{int(x * FPS):05d}.jpg" for x in ts], "total", round(TOTAL, 1)); sys.exit(0)

asyncio.run(frames())

# quiet music bed under the voice
msr = 44100; N = int(TOTAL * msr); random.seed(11)
chords = [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]
beat = 60 / 96; out = []
for i in range(N):
    tt = i / msr; c = chords[int(tt / (beat * 8)) % 4]
    pad = sum(math.sin(2 * math.pi * f * tt) + .35 * math.sin(2 * math.pi * f * 2 * tt) for f in c) * .035
    ph = tt % beat; kick = math.sin(2 * math.pi * (52 + 80 * math.exp(-ph * 30)) * ph) * math.exp(-ph * 10) * .22
    env = min(1, tt / 1.2, (TOTAL - tt) / 1.5)
    out.append(max(-1, min(1, (pad + kick) * env)))
with wave.open(OUT + "/music.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(msr); w.writeframes(b"".join(struct.pack("<h", int(v * 30000)) for v in out))

subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", OUT + "/frames/f%05d.jpg", "-i", OUT + "/voice.wav", "-i", OUT + "/music.wav",
                "-filter_complex", "[1:a]aresample=44100,highpass=f=70,acompressor=threshold=-20dB:ratio=3,volume=1.0,asplit[v1][v2];[2:a]volume=0.16[m];[m][v1]sidechaincompress=threshold=0.04:ratio=6:release=400[md];[v2][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", OUT + "/reel.mp4"], check=True)
print("reel", OUT + "/reel.mp4", round(TOTAL, 1), "s")

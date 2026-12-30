"""App-demo reel (1080x1920): the real WhatsEaze app, filmed while it is being used, inside a phone, with a
voiceover, a headline per line, tap ripples and word-by-word captions.
Needs the local demo app running (kit/demoapp/start.sh) on http://localhost:5800.
Usage: python3 demo.py <spec.json> <out_dir>
spec["demo"] = {"user": "owner" | "fresh", "start": "<hash path>", "lines": [{"say": "...", "head": "...", "do": [actions]}],
                "cta": {...}}
Actions (run at the start of their line, in order): ["goto", "#/b/{B}/leads"], ["tap", "text=Show QR code"],
["tapsel", "css selector"], ["type", "css selector", "text"], ["wait", seconds], ["scroll", pixels], ["swipe", pixels]"""
import json, sys, os, asyncio, subprocess, math, wave, struct, random, re, time, glob
from playwright.async_api import async_playwright
KIT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, KIT)
from wz import *  # noqa

spec = json.load(open(sys.argv[1])); D = spec["demo"]
OUT = os.path.abspath(sys.argv[2])
for d in ("frames", "vo", "rec", "shots"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
FPS = 30
PY = os.environ.get("TTS_PY", "/home/claude/tts/bin/python")
APP = os.environ.get("DEMO_APP", "http://localhost:5800")
USERS = json.load(open(KIT + "/demoapp/users.json"))  # {"owner": {"token_file":..., "biz":...}, "fresh": {...}}
U = USERS[D.get("user", "owner")]
TOKEN = open(U["token_file"]).read().strip(); BIZ = U["biz"]

def dur_of(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode().strip())

# ---------- 1. voice ----------
lines = D["lines"] + [{"say": D["cta"]["say"], "head": None, "do": [], "cta": True}]
need = [i for i in range(len(lines)) if not os.path.exists(f"{OUT}/vo/{i:02d}.wav")]
if need:
    json.dump([{"text": lines[i]["say"], "out": f"{OUT}/vo/{i:02d}.wav"} for i in need], open(OUT + "/vo/jobs.json", "w"))
    subprocess.run([PY, KIT + "/tts.py", OUT + "/vo/jobs.json"], check=True)
GAP, LEAD = 0.25, 0.5
t = LEAD; segs = []
for i, l in enumerate(lines):
    d = dur_of(f"{OUT}/vo/{i:02d}.wav") + float(l.get("hold", 0))
    segs.append({"i": i, "t0": t, "d": d, **l}); t += d + GAP
TOTAL = t + 2.2

sr = 24000
def read_wav(p):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr), p + ".r.wav"], check=True)
    with wave.open(p + ".r.wav") as w: return struct.unpack("<%dh" % w.getnframes(), w.readframes(w.getnframes()))
voice = [0] * int(TOTAL * sr)
for s in segs:
    a = read_wav(f"{OUT}/vo/{s['i']:02d}.wav"); o = int(s["t0"] * sr)
    for k, v in enumerate(a):
        if o + k < len(voice): voice[o + k] = v
with wave.open(OUT + "/voice.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(struct.pack("<%dh" % len(voice), *voice))

# ---------- 2. captions (word timings) ----------
wf = OUT + "/words.json"
if not os.path.exists(wf):
    code = ("import json,sys,subprocess,numpy as np\nfrom faster_whisper import WhisperModel\nm=WhisperModel('small',device='cpu',compute_type='int8')\n"
            "pcm=subprocess.check_output(['ffmpeg','-v','error','-i',sys.argv[1],'-f','f32le','-ac','1','-ar','16000','-'])\n"
            "seg,_=m.transcribe(np.frombuffer(pcm,np.float32),language='en',word_timestamps=True,vad_filter=False)\n"
            "json.dump([{'w':w.word.strip(),'s':w.start,'e':w.end} for s in seg for w in s.words],open(sys.argv[2],'w'))")
    subprocess.run([PY, "-c", code, OUT + "/voice.wav", wf], check=True)
WORDS = json.load(open(wf))
CAP = []
for s in segs:
    if s.get("cta"): continue
    ws = [w for w in WORDS if s["t0"] - .15 <= w["s"] < s["t0"] + s["d"] + .1]; toks = s["say"].split()
    for k, tok in enumerate(toks):
        if ws: j = min(len(ws) - 1, int(k * len(ws) / len(toks))); CAP.append({"w": tok, "s": ws[j]["s"], "e": ws[j]["e"]})
        else: st = s["d"] / len(toks); CAP.append({"w": tok, "s": s["t0"] + k * st, "e": s["t0"] + (k + 1) * st})

# ---------- 3. film the real app, actions timed to the voice ----------
TAP_JS = """
window.__tap=(x,y)=>{const d=document.createElement('div');d.style.cssText=`position:fixed;left:${x-28}px;top:${y-28}px;width:56px;height:56px;border-radius:50%;background:rgba(11,122,85,.35);border:3px solid rgba(11,122,85,.9);z-index:2147483647;pointer-events:none;transform:scale(.4);opacity:1;transition:transform .45s ease-out,opacity .6s ease-out .15s`;document.body.appendChild(d);requestAnimationFrame(()=>{d.style.transform='scale(1.5)';d.style.opacity='0'});setTimeout(()=>d.remove(),900)};
"""
VW, VH = 430, 880

async def film():
    import base64
    if U.get("reset"): subprocess.run(U["reset"], shell=True)
    shots = []  # (time, path)
    HIDE_PHONES_JS = r"""(()=>{const re=/\s*(·\s*)?(\+\d[\d\s-]{7,}\d|\d{10,})/g;const fix=(r)=>{const w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode())){if(re.test(n.nodeValue)){re.lastIndex=0;n.nodeValue=n.nodeValue.replace(re,'')}re.lastIndex=0}};
const go=()=>{fix(document.body);new MutationObserver(ms=>ms.forEach(m=>{if(m.type==='characterData')fix(m.target.parentNode||document.body);else m.addedNodes.forEach(x=>fix(x.nodeType===3?x.parentNode:x))})).observe(document.body,{subtree:true,childList:true,characterData:true})};
if(document.body)go();else document.addEventListener('DOMContentLoaded',go)})()"""
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"))
        ctx = await b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=2, is_mobile=True, has_touch=True)
        await ctx.add_cookies([{"name": "wz", "value": TOKEN, "domain": "localhost", "path": "/"}])
        await ctx.add_init_script(TAP_JS)
        await ctx.add_init_script(HIDE_PHONES_JS)  # never show any phone number on screen, even fake demo ones
        pg = await ctx.new_page()
        await pg.goto(APP + "/app" + D.get("start", "#/b/{B}").replace("{B}", BIZ)); await pg.wait_for_timeout(2500)
        cdp = await ctx.new_cdp_session(pg)
        T = {"t0": None}
        async def on_frame(ev):
            try:
                if T["t0"] is not None:
                    tt = time.time() - T["t0"]; path = f"{OUT}/rec/c{len(shots):05d}.jpg"
                    open(path, "wb").write(base64.b64decode(ev["data"])); shots.append((tt, path))
                await cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
            except Exception: pass
        cdp.on("Page.screencastFrame", lambda ev: asyncio.ensure_future(on_frame(ev)))
        T["t0"] = time.time(); t0 = T["t0"]
        await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 88, "maxWidth": VW * 2, "maxHeight": VH * 2, "everyNthFrame": 1})
        await pg.evaluate("window.scrollBy(0,1);window.scrollBy(0,-1)")
        async def tap(loc):
            await loc.scroll_into_view_if_needed(timeout=5000)
            bb = await loc.bounding_box(); x, y = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
            await pg.evaluate(f"window.__tap({x},{y})"); await pg.wait_for_timeout(260); await loc.click(timeout=5000)
        for s in segs:
            now = time.time() - t0
            if s["t0"] > now: await pg.wait_for_timeout(int((s["t0"] - now) * 1000))
            for a in s.get("do", []):
                k = a[0]
                try:
                    if k == "goto": await pg.goto(APP + "/app" + a[1].replace("{B}", BIZ)); await pg.wait_for_timeout(700)
                    elif k == "tap": await tap(pg.locator(a[1]).first)
                    elif k == "type":
                        loc = pg.locator(a[1]).first; await tap(loc)
                        for ch in a[2]: await pg.keyboard.type(ch); await pg.wait_for_timeout(55)
                    elif k == "wait": await pg.wait_for_timeout(int(a[1] * 1000))
                    elif k == "scroll": await pg.mouse.wheel(0, a[1]); await pg.wait_for_timeout(400)
                    elif k == "eval": await pg.evaluate(a[1])
                except Exception as ex:
                    print("action failed", a, str(ex)[:160])
        rest = TOTAL - (time.time() - t0)
        if rest > 0: await pg.wait_for_timeout(int(rest * 1000))
        await cdp.send("Page.stopScreencast")
        await ctx.close(); await b.close()
    # one picture per video frame: the newest screencast frame at that time
    from shutil import copyfile
    j = 0
    for i in range(int(TOTAL * FPS) + 1):
        tt = i / FPS
        while j + 1 < len(shots) and shots[j + 1][0] <= tt: j += 1
        if shots: copyfile(shots[j][1], f"{OUT}/shots/s{i + 1:05d}.jpg")

if not glob.glob(OUT + "/shots/*.jpg"):
    asyncio.run(film())

# ---------- 4. compose: phone with the recording, headline per line, captions, CTA ----------
def A(name, start, d, ease="cubic-bezier(.2,.8,.2,1)"):
    return f"animation:{name} {d}s {ease} {start:.2f}s both;"
PH_W = 640; PH_H = int(PH_W * VH / VW)  # screen size inside the phone
CSS = f"""{FONTS}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;background:{PINE};overflow:hidden;font-family:Figtree;color:#fff}}
.glow{{position:absolute;border-radius:50%}}
.head{{position:absolute;left:70px;right:70px;top:190px;height:300px;display:flex;align-items:center}}
.head h1{{font-family:Bricolage;font-weight:800;font-size:76px;line-height:1.02;letter-spacing:-.02em;opacity:0}}
.head h1 em{{font-style:normal;color:{SUN}}}
.phone{{position:absolute;left:{(1080 - PH_W - 36) // 2}px;top:520px;width:{PH_W + 36}px;height:{PH_H + 36}px;border-radius:72px;background:#0b1512;padding:18px;
  box-shadow:0 50px 120px rgba(0,0,0,.55),0 0 0 2px rgba(255,255,255,.1) inset}}
.scr{{width:{PH_W}px;height:{PH_H}px;border-radius:56px;overflow:hidden;background:#fff}}
.scr img{{width:100%;height:100%;display:block}}
.zw{{width:100%;height:100%;transform-origin:0 0}}
.scan{{position:absolute;width:300px;height:560px;border-radius:44px;background:#0b1512;padding:12px;box-shadow:0 30px 70px rgba(0,0,0,.5);opacity:0}}
.scan .in{{width:100%;height:100%;border-radius:34px;background:#111;overflow:hidden;position:relative}}
.scan .vf{{position:absolute;left:40px;right:40px;top:150px;height:196px;border:4px solid #fff;border-radius:18px}}
.scan .ln{{position:absolute;left:44px;right:44px;height:4px;background:#25D366;box-shadow:0 0 18px #25D366;top:160px}}
.scan .tx{{position:absolute;left:0;right:0;top:40px;text-align:center;font:700 22px Figtree;color:#fff}}
.scan .tx2{{position:absolute;left:20px;right:20px;bottom:40px;text-align:center;font:600 18px Figtree;color:rgba(255,255,255,.7)}}
.tick{{position:absolute;width:220px;height:220px;border-radius:50%;background:#25D366;display:flex;align-items:center;justify-content:center;opacity:0;box-shadow:0 20px 60px rgba(37,211,102,.5)}}
.tick svg{{width:120px;height:120px}}
.cap{{position:absolute;left:60px;right:60px;bottom:110px;text-align:center;font:800 52px/1.2 Figtree;opacity:0}}
.cap b{{display:inline-block;background:rgba(14,42,34,.88);padding:10px 22px;border-radius:18px;font-weight:800}}
.cap span{{opacity:.35}}
.ctaw{{position:absolute;inset:0;background:rgba(14,42,34,.94);opacity:0}}
.btn{{display:inline-flex;align-items:center;gap:18px;background:{SUN};color:{PINE};border-radius:999px;padding:32px 54px;font:800 46px Figtree}}
.btn2{{display:inline-flex;align-items:center;border:3px solid rgba(217,253,211,.55);color:{MINT};border-radius:999px;padding:24px 42px;font:700 40px Figtree}}
@keyframes show{{0%{{opacity:0}}100%{{opacity:1}}}}
@keyframes hide{{0%{{opacity:1}}100%{{opacity:0}}}}
@keyframes up{{0%{{opacity:0;transform:translateY(50px)}}100%{{opacity:1;transform:none}}}}
@keyframes pop{{0%{{opacity:0;transform:scale(.5)}}70%{{opacity:1;transform:scale(1.06)}}100%{{opacity:1;transform:scale(1)}}}}
@keyframes on{{0%{{opacity:.35}}100%{{opacity:1}}}}
@keyframes rise{{0%{{transform:translateY(1400px)}}100%{{transform:none}}}}
@keyframes sweep{{0%{{top:160px}}50%{{top:336px}}100%{{top:160px}}}}
@keyframes slidein{{0%{{opacity:0;transform:translateX(260px) rotate(8deg)}}100%{{opacity:1;transform:rotate(-6deg)}}}}
@keyframes drift{{0%{{transform:translate(0,0)}}100%{{transform:translate(-140px,90px)}}}}
"""
heads = ""
for s in segs:
    if s.get("head"):
        heads += f'<div class="head"><h1 style="animation:up .55s cubic-bezier(.2,.8,.2,1) {s["t0"]:.2f}s both, hide .25s linear {s["t0"] + s["d"] + GAP - .2:.2f}s forwards">{s["head"]}</h1></div>'
caps, chunk = "", []
cta_t = next(s["t0"] for s in segs if s.get("cta"))
def flush(ch):
    if not ch: return ""
    a, b = ch[0]["s"], min(ch[-1]["e"] + .25, cta_t)
    sp = "".join(f'<span style="animation:on .08s linear {w["s"]:.2f}s both">{e(w["w"])} </span>' for w in ch)
    return f'<div class="cap" style="animation:show .1s linear {a:.2f}s both, hide .1s linear {b:.2f}s forwards"><b>{sp}</b></div>'
groups = []
for w in CAP:
    chunk.append(w)
    if len(chunk) >= 4 or re.search(r"[.,?!:]$", w["w"]): groups.append(chunk); chunk = []
if chunk: groups.append(chunk)
for gi, g in enumerate(groups):
    if gi + 1 < len(groups): g[-1]["e"] = min(g[-1]["e"], groups[gi + 1][0]["s"] - .26)
    caps += flush(g)
C = D["cta"]
cta = f"""<div class="ctaw" style="{A('show', cta_t, .5)}">
 <img src="{MARK}" style="position:absolute;left:80px;top:420px;width:150px;height:150px;border-radius:36px;{A('pop', cta_t + .2, .6)}">
 <div style="position:absolute;left:80px;right:80px;top:620px">
  <h1 style="font-family:Bricolage;font-weight:800;font-size:{C.get('size', 98)}px;line-height:1;letter-spacing:-.02em;{A('up', cta_t + .35, .6)}">{C.get('title', 'Try WhatsEaze free for <em style="font-style:normal;color:#FFD45C">7 days</em>')}</h1>
  <div style="margin-top:56px;display:flex;flex-direction:column;align-items:flex-start;gap:26px">
   <div class="btn" style="{A('pop', cta_t + .9, .5)}">Start your free 7-day trial &#8594;</div>
   <div class="btn2" style="{A('pop', cta_t + 1.3, .5)}">Or book a free consultation</div></div>
  <div style="margin-top:56px;font:800 42px Figtree;color:{SUN};{A('up', cta_t + 1.8, .5)}">Comment TRIAL and we will send you the link</div>
  <div style="margin-top:20px;font:700 40px Figtree;color:{MINT};{A('show', cta_t + 2.1, .5)}">whatseaze.com</div>
 </div></div>"""
# camera: per line "zoom": [cx, cy, scale] (fractions of the screen), eased in over .7 s at the line start
PX, PY = PH_W, PH_H
states = [(0.0, 1.0, .5, .5)]
for s_ in segs:
    z = s_.get("zoom")
    if z is not None: states.append((s_["t0"] + float(s_.get("zoom_at", 0)), float(z[2]), float(z[0]), float(z[1])))
    elif s_.get("cta") or s_.get("unzoom"): states.append((s_["t0"], 1.0, .5, .5))
def tf(sc, cx, cy):
    tx = -(cx * PX * sc - PX / 2); ty = -(cy * PY * sc - PY / 2)
    tx = min(0, max(PX - PX * sc, tx)); ty = min(0, max(PY - PY * sc, ty))
    return f"translate({tx:.1f}px,{ty:.1f}px) scale({sc})"
kf = []
for k, (tt, sc, cx, cy) in enumerate(states):
    prev = states[k - 1] if k else (0, 1.0, .5, .5)
    kf.append((tt, tf(*prev[1:]))); kf.append((min(TOTAL, tt + .7), tf(sc, cx, cy)))
kf.append((TOTAL, kf[-1][1]))
zoomkf = "@keyframes zoomtl{" + "".join(f"{100 * t_ / TOTAL:.3f}%{{transform:{v}}}" for t_, v in kf) + "}"
CSS += zoomkf
over = ""
for s_ in segs:
    o = s_.get("overlay")
    if o == "scan":
        over += (f'<div class="scan" style="right:40px;top:980px;animation:slidein .7s cubic-bezier(.2,.8,.2,1) {s_["t0"] + .3:.2f}s both, hide .4s linear {s_["t0"] + s_["d"]:.2f}s forwards">'
                 f'<div class="in"><div class="tx">Link a device</div><div class="vf"></div><div class="ln" style="animation:sweep 1.6s ease-in-out {s_["t0"] + .6:.2f}s infinite"></div><div class="tx2">Settings &#8250; Linked devices</div></div></div>')
    if o == "tick":
        over += (f'<div class="tick" style="left:430px;top:1000px;animation:pop .6s cubic-bezier(.2,.8,.2,1) {s_["t0"] + .1:.2f}s both, hide .4s linear {s_["t0"] + 1.8:.2f}s forwards">'
                 '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></div>')
html = f"""<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>
<div class="glow" style="width:1100px;height:1100px;right:-420px;top:-300px;background:radial-gradient(circle,rgba(11,122,85,.55),rgba(14,42,34,0) 70%);{A('drift', 0, TOTAL, 'linear')}"></div>
<div class="glow" style="width:900px;height:900px;left:-380px;bottom:-320px;background:radial-gradient(circle,rgba(255,212,92,.12),rgba(14,42,34,0) 70%)"></div>
<img src="{LOGO_DARK}" style="position:absolute;left:70px;top:90px;height:58px">
{heads}
<div class="phone" style="{A('rise', 0, .9)}"><div class="scr"><div class="zw" style="animation:zoomtl {TOTAL:.2f}s linear 0s both"><img id="scr" src="file://{OUT}/shots/s00001.jpg"></div></div></div>
{over}{caps}{cta}</body></html>"""
open(OUT + "/demo.html", "w").write(html)
NSHOT = len(glob.glob(OUT + "/shots/*.jpg"))

async def frames(only=None):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto("file://" + OUT + "/demo.html"); await pg.wait_for_timeout(900)
        await pg.evaluate("document.getAnimations().forEach(a=>a.pause())")
        for i in (only if only is not None else range(int(TOTAL * FPS))):
            n = min(NSHOT, i + 1)
            await pg.evaluate(f"""(async()=>{{const im=document.getElementById('scr');const src='file://{OUT}/shots/s{n:05d}.jpg';if(!im.src.endsWith(src.slice(7))){{im.src=src;await im.decode().catch(()=>{{}})}}document.getAnimations().forEach(a=>a.currentTime={i * 1000 / FPS})}})()""")
            await pg.screenshot(path=f"{OUT}/frames/f{i:05d}.jpg", type="jpeg", quality=90)
        await b.close()

if os.environ.get("STILLS"):
    ts = [s["t0"] + s["d"] * .8 for s in segs]
    asyncio.run(frames([int(x * FPS) for x in ts]))
    print("stills", [f"{OUT}/frames/f{int(x * FPS):05d}.jpg" for x in ts], "total", round(TOTAL, 1)); sys.exit(0)
asyncio.run(frames())

msr = 44100; N = int(TOTAL * msr); random.seed(5)
chords = [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]
beat = 60 / 100; out = []
for i in range(N):
    tt = i / msr; c = chords[int(tt / (beat * 8)) % 4]
    pad = sum(math.sin(2 * math.pi * f * tt) + .35 * math.sin(2 * math.pi * f * 2 * tt) for f in c) * .035
    ph = tt % beat; kick = math.sin(2 * math.pi * (52 + 80 * math.exp(-ph * 30)) * ph) * math.exp(-ph * 10) * .22
    hp = (tt + beat / 2) % beat; hat = (random.random() * 2 - 1) * math.exp(-hp * 60) * .035
    env = min(1, tt / 1.2, (TOTAL - tt) / 1.5); out.append(max(-1, min(1, (pad + kick + hat) * env)))
with wave.open(OUT + "/music.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(msr); w.writeframes(b"".join(struct.pack("<h", int(v * 30000)) for v in out))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", OUT + "/frames/f%05d.jpg", "-i", OUT + "/voice.wav", "-i", OUT + "/music.wav",
                "-filter_complex", "[1:a]aresample=44100,highpass=f=70,acompressor=threshold=-20dB:ratio=3,asplit[v1][v2];[2:a]volume=0.16[m];[m][v1]sidechaincompress=threshold=0.04:ratio=6:release=400[md];[v2][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", OUT + "/demo.mp4"], check=True)
print("demo", OUT + "/demo.mp4", round(TOTAL, 1), "s")

"""Render a 9:16 WhatsEaze motion video (1080x1920, 30fps) from the same spec as the carousel.
Usage: python3 video.py <spec.json> <out_dir>
Chats type themselves out bubble by bubble; frames are captured by seeking CSS animations, then encoded with
ffmpeg and a generated music bed. Ends with the trial / consultation call to action."""
import json, sys, os, asyncio, subprocess, math, wave, struct, random
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wz import *  # noqa

spec = json.load(open(sys.argv[1]))
OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT + "/frames", exist_ok=True)
FPS = 30


def dur(s):
    if s["kind"] == "chat": return 3.2 + 1.1 * len(s["chat"]["messages"])
    if s["kind"] == "steps": return 2.6 + 1.6 * len(s["steps"])
    if s["kind"] == "cta": return 6.0
    return 4.2


scenes, t = [], 0.0
for s in spec["slides"]:
    d = dur(s); scenes.append((t, d, s)); t += d
TOTAL = t


def A(name, start, d, ease="cubic-bezier(.2,.8,.2,1)"):
    return f"animation:{name} {d}s {ease} {start:.2f}s both;"


CSS = f"""{FONTS}{CHAT_CSS}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;background:{PINE};overflow:hidden;font-family:Figtree;color:#fff}}
.sc{{position:absolute;inset:0;overflow:hidden;opacity:0}}
h1{{font-family:Bricolage;font-weight:800;line-height:.98;letter-spacing:-.025em}} h1 em{{font-style:normal;color:{SUN}}}
.kick{{font:800 30px Figtree;letter-spacing:.04em;color:{SUN}}}
.sub{{font:500 42px/1.3 Figtree;color:rgba(255,255,255,.82)}}
.pt{{display:flex;gap:22px;align-items:flex-start;font:600 40px/1.28 Figtree;margin-top:26px}}
.pt b{{flex:none;width:50px;height:50px;border-radius:50%;background:{LEAF};color:{MINT};display:flex;align-items:center;justify-content:center;font:800 27px Figtree}}
.step{{display:grid;grid-template-columns:120px 1fr;gap:28px;align-items:start;padding:36px 0;border-top:2px solid rgba(217,253,211,.16)}}
.step .n{{font:800 80px/1 Bricolage;color:{SUN}}} .step .t{{font:800 48px/1.1 Bricolage;margin-bottom:10px}} .step .d{{font:500 36px/1.32 Figtree;color:rgba(255,255,255,.78)}}
.btn{{display:inline-flex;align-items:center;gap:18px;background:{SUN};color:{PINE};border-radius:999px;padding:32px 54px;font:800 44px Figtree}}
.btn2{{display:inline-flex;align-items:center;border:3px solid rgba(217,253,211,.55);color:{MINT};border-radius:999px;padding:24px 42px;font:700 38px Figtree}}
.prog{{position:absolute;left:0;top:0;height:8px;background:{SUN}}}
.glow{{position:absolute;border-radius:50%}}
@keyframes show{{0%{{opacity:0}}100%{{opacity:1}}}}
@keyframes hide{{0%{{opacity:1}}100%{{opacity:0}}}}
@keyframes up{{0%{{opacity:0;transform:translateY(70px)}}100%{{opacity:1;transform:none}}}}
@keyframes left{{0%{{opacity:0;transform:translateX(-90px)}}100%{{opacity:1;transform:none}}}}
@keyframes pop{{0%{{opacity:0;transform:scale(.55)}}70%{{opacity:1;transform:scale(1.05)}}100%{{opacity:1;transform:scale(1)}}}}
@keyframes bub{{0%{{opacity:0;transform:translateY(30px) scale(.9)}}100%{{opacity:1;transform:none}}}}
@keyframes rise{{0%{{opacity:0;transform:translateY(260px) rotate(-6deg)}}100%{{opacity:1;transform:none}}}}
@keyframes grow{{0%{{width:0}}100%{{width:1080px}}}}
@keyframes zoom{{0%{{transform:scale(1)}}100%{{transform:scale(1.12)}}}}
@keyframes pulse{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.05)}}}}
@keyframes blink{{0%,100%{{opacity:.3}}50%{{opacity:1}}}}
@keyframes gone{{0%{{opacity:1}}100%{{opacity:0;height:0;padding:0;margin:0}}}}
@keyframes drift{{0%{{transform:translate(0,0)}}100%{{transform:translate(-120px,80px)}}}}
"""


def wrap(t0, d, inner):
    return (f'<div class="sc" style="animation:show .35s linear {t0}s both, hide .35s linear {t0 + d - .35:.2f}s forwards">'
            f'<div class="glow" style="width:1000px;height:1000px;right:-380px;top:-260px;background:radial-gradient(circle,rgba(11,122,85,.55),rgba(14,42,34,0) 70%);{A("drift", t0, d, "linear")}"></div>'
            f'<div class="glow" style="width:800px;height:800px;left:-340px;bottom:-300px;background:radial-gradient(circle,rgba(255,212,92,.13),rgba(14,42,34,0) 70%)"></div>'
            f'{inner}<div class="prog" style="{A("grow", t0, d, "linear")}"></div></div>')


def head(t0):
    return f'<img src="{LOGO_DARK}" style="position:absolute;left:80px;top:96px;height:60px;{A("show", t0 + .1, .5)}">'


def chat_anim(t0, first=1.4, gap=1.1):
    def f(i):
        return A("bub", t0 + first + gap * i, .45)
    return f


def cover(t0, d, s):
    art = ""
    if s.get("img"):
        art = (f'<div style="position:absolute;left:0;top:0;width:1080px;height:1180px;overflow:hidden"><div style="position:absolute;inset:0;background:url(\'{s["img"]}\') center/cover;{A("zoom", t0, d, "linear")}"></div></div>'
               f'<div style="position:absolute;left:0;top:0;width:1080px;height:1180px;background:linear-gradient(180deg,rgba(14,42,34,.7),rgba(14,42,34,0) 25%,rgba(14,42,34,0) 55%,{PINE})"></div>')
    ph = ""
    if s.get("chat") and not s.get("img"):
        ph = f'<div style="position:absolute;inset:0;{A("rise", t0 + .9, .9)}">{phone(s["chat"], 380, 1000, 1.3, msg_style=chat_anim(t0, 1.6, .7), rot=5, h=640)}</div>'
    y = 1100 if s.get("img") else 250
    return wrap(t0, d, f"""{art}{ph}{head(t0)}
<div style="position:absolute;left:80px;right:80px;top:{y}px">
 <div class="kick" style="margin-bottom:28px;{A('left', t0 + .3, .6)}">{e(s.get('kicker', ''))}</div>
 <h1 style="font-size:{int(s.get('size', 100) * 1.12)}px;{A('up', t0 + .5, .8)}">{s['title']}</h1>
 <div class="sub" style="margin-top:32px;max-width:{920 if s.get('img') else 900}px;{A('up', t0 + 1.1, .8)}">{e(s.get('sub', ''))}</div>
</div>""")


def chat(t0, d, s):
    pts = "".join(f'<div class="pt" style="{A("left", t0 + 1.6 + 1.1 * len(s["chat"]["messages"]) * (k + 1) / (len(s.get("points", [])) + 1), .55)}"><b>{k + 1}</b><span>{e(x)}</span></div>' for k, x in enumerate(s.get("points", [])))
    n = len(s["chat"]["messages"])
    return wrap(t0, d, f"""{head(t0)}
<div style="position:absolute;left:80px;right:80px;top:210px">
 <div class="kick" style="margin-bottom:22px;{A('left', t0 + .2, .5)}">{e(s.get('kicker', ''))}</div>
 <h1 style="font-size:{int(s.get('size', 66) * 1.15)}px;{A('up', t0 + .35, .7)}">{s['title']}</h1>
</div>
<div style="position:absolute;inset:0;{A('rise', t0 + .6, .8)}">{phone(s['chat'], 225, 470, 1.45, msg_style=chat_anim(t0, 1.5, 1.1), h=700)}</div>
<div style="position:absolute;left:80px;right:80px;top:1500px">{pts}</div>""")


def steps(t0, d, s):
    rows = "".join(f'<div class="step" style="{A("left", t0 + 1.0 + 1.5 * k, .6)}"><div class="n">{k + 1:02d}</div><div><div class="t">{e(x["t"])}</div><div class="d">{e(x["d"])}</div></div></div>' for k, x in enumerate(s["steps"]))
    return wrap(t0, d, f"""{head(t0)}
<div style="position:absolute;left:80px;right:80px;top:470px">
 <div class="kick" style="margin-bottom:22px;{A('left', t0 + .2, .5)}">{e(s.get('kicker', ''))}</div>
 <h1 style="font-size:{int(s.get('size', 70) * 1.15)}px;margin-bottom:34px;{A('up', t0 + .35, .7)}">{s['title']}</h1>{rows}
</div>""")


def cta(t0, d, s):
    return wrap(t0, d, f"""{head(t0)}
<div style="position:absolute;left:80px;right:80px;top:500px">
 <img src="{MARK}" style="width:150px;height:150px;border-radius:36px;margin-bottom:44px;{A('pop', t0 + .2, .7)}">
 <h1 style="font-size:{int(s.get('size', 88) * 1.18)}px;{A('up', t0 + .5, .8)}">{s['title']}</h1>
 <div class="sub" style="margin-top:32px;{A('up', t0 + 1.1, .7)}">{e(s.get('sub', ''))}</div>
 <div style="margin-top:56px;display:flex;flex-direction:column;align-items:flex-start;gap:24px">
  <div class="btn" style="{A('pop', t0 + 1.7, .6)}"><span style="display:inline-flex;gap:18px;{A('pulse', t0 + 2.4, 1.2, 'ease-in-out')}animation-iteration-count:3">{e(s.get('button', 'Start your free 7-day trial'))} &#8594;</span></div>
  <div class="btn2" style="{A('pop', t0 + 2.2, .6)}">{e(s.get('button2', 'Or book a free consultation'))}</div>
 </div>
 <div style="margin-top:56px;font:800 40px Figtree;color:{SUN};{A('up', t0 + 2.8, .6)}">{e(s.get('comment', 'Comment TRIAL and we will send you the link'))}</div>
 <div style="margin-top:22px;font:700 38px Figtree;color:{MINT};{A('show', t0 + 3.2, .6)}">whatseaze.com</div>
</div>""")


K = {"cover": cover, "chat": chat, "steps": steps, "cta": cta}
BODY = "".join(K[s["kind"]](t0, d, s) for t0, d, s in scenes)
open(OUT + "/video.html", "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{BODY}</body></html>")


async def frames(only=None):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto("file://" + OUT + "/video.html"); await pg.wait_for_timeout(900)
        await pg.evaluate("document.getAnimations().forEach(a=>a.pause())")
        idx = only if only is not None else range(int(TOTAL * FPS))
        for i in idx:
            await pg.evaluate(f"document.getAnimations().forEach(a=>a.currentTime={i * 1000 / FPS})")
            await pg.screenshot(path=f"{OUT}/frames/f{i:05d}.jpg", type="jpeg", quality=90)
        await b.close()


if os.environ.get("STILLS"):  # quick check: a few frames only
    ts = [float(x) for x in os.environ["STILLS"].split(",")]
    asyncio.run(frames([int(x * FPS) for x in ts]))
    print("stills", [f"{OUT}/frames/f{int(x * FPS):05d}.jpg" for x in ts], "total", round(TOTAL, 1)); sys.exit(0)

asyncio.run(frames())

# Generated music bed: warm pad chords, soft kick and shaker, 100 bpm, with a gentle "pop" on each new chat bubble.
sr = 44100; N = int(TOTAL * sr); random.seed(7)
chords = [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]
beat = 60 / 100
pops = []
for t0, d, s in scenes:
    if s["kind"] == "chat":
        pops += [t0 + 1.5 + 1.1 * i for i in range(len(s["chat"]["messages"]))]
    if s["kind"] == "cover" and s.get("chat") and not s.get("img"):
        pops += [t0 + 1.6 + .7 * i for i in range(len(s["chat"]["messages"]))]
out = []
for i in range(N):
    tt = i / sr; c = chords[int(tt / (beat * 8)) % 4]
    pad = sum(math.sin(2 * math.pi * f * tt) + .4 * math.sin(2 * math.pi * f * 2 * tt) for f in c) * .04
    ph = tt % beat; kick = math.sin(2 * math.pi * (52 + 85 * math.exp(-ph * 30)) * ph) * math.exp(-ph * 9) * .32
    hp = (tt + beat / 2) % beat; hat = (random.random() * 2 - 1) * math.exp(-hp * 55) * .045
    pp = 0.0
    for p0 in pops:
        dt = tt - p0
        if 0 <= dt < .12: pp += math.sin(2 * math.pi * (880 + 600 * dt) * dt) * math.exp(-dt * 40) * .22
    env = min(1, tt / 1.0, (TOTAL - tt) / 1.5)
    out.append(max(-1, min(1, (pad + kick + hat) * env + pp)))
with wave.open(OUT + "/music.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(b"".join(struct.pack("<h", int(v * 30000)) for v in out))

subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", OUT + "/frames/f%05d.jpg", "-i", OUT + "/music.wav",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                "-af", "loudnorm=I=-16:TP=-1.5", "-shortest", "-movflags", "+faststart", OUT + "/video.mp4"], check=True)
print("video", OUT + "/video.mp4", round(TOTAL, 1), "s")

"""Render a 9:16 STRATTIQ motion video (1080x1920, 30fps) from the same carousel spec.
Usage: python3 video.py <spec.json> <out_dir>
Frames are captured by seeking CSS animations, then encoded with ffmpeg and a generated music bed."""
import json, sys, os, asyncio, html, subprocess, math, wave, struct, random
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
F = ROOT + "/fonts"
spec = json.load(open(sys.argv[1]))
OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT + "/frames", exist_ok=True)
FPS = 30
e = html.escape
INK, TEAL, LIGHT = "#0F1416", "#2EC4B6", "#F2F5F5"
LOGO = f"file://{ROOT}/img/strattiq-logo-reversed.png"
MARK = f"file://{ROOT}/img/strattiq-mark-reversed.png"

def font(fam, w, path):
    return f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('file://{path}') format('woff2');}}"
FONTS = "".join([font("Archivo", w, f"{F}/fontsource-archivo-5.3.1/files/archivo-latin-{w}-normal.woff2") for w in (400, 600, 700, 800)]
                + [font("Orbitron", w, f"{F}/fontsource-orbitron-5.3.1/files/orbitron-latin-{w}-normal.woff2") for w in (500, 600, 700)])

slides = spec["slides"]
DUR = {"cover": 4.2, "news": 6.0, "cta": 5.0}
scenes, t = [], 0.0
for s in slides:
    d = DUR[s["kind"]]; scenes.append((t, d, s)); t += d
TOTAL = t

def anim(name, start, dur, ease="cubic-bezier(.2,.8,.2,1)"):
    return f"animation:{name} {dur}s {ease} {start}s both;"

CSS = f"""{FONTS}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;background:{INK};overflow:hidden;font-family:Archivo;color:{LIGHT}}}
.sc{{position:absolute;inset:0;overflow:hidden;opacity:0}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(242,245,245,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(242,245,245,.05) 1px,transparent 1px);background-size:90px 90px}}
.ph{{position:absolute;background-size:cover;background-position:center}}
.label{{font-family:Orbitron;font-weight:600;letter-spacing:.22em;font-size:26px;color:{TEAL};text-transform:uppercase}}
h1{{font-weight:800;line-height:1.02;letter-spacing:-.02em}}
.fact{{display:flex;gap:24px;align-items:flex-start;padding:26px 0;border-top:1px solid rgba(242,245,245,.16)}}
.fact b{{font-family:Orbitron;font-weight:600;color:{TEAL};font-size:26px;min-width:50px;padding-top:8px}}
.fact span{{font-size:40px;line-height:1.28;font-weight:500}}
.why{{background:{TEAL};color:{INK};padding:34px 40px}}
.why .k{{font-family:Orbitron;font-weight:700;letter-spacing:.18em;font-size:22px;margin-bottom:12px}}
.why .t{{font-size:42px;font-weight:700;line-height:1.22}}
.bar{{position:absolute;left:0;top:0;height:6px;background:{TEAL}}}
@keyframes show{{0%{{opacity:0}}100%{{opacity:1}}}}
@keyframes hide{{0%{{opacity:1}}100%{{opacity:0}}}}
@keyframes up{{0%{{opacity:0;transform:translateY(60px)}}100%{{opacity:1;transform:none}}}}
@keyframes left{{0%{{opacity:0;transform:translateX(-80px)}}100%{{opacity:1;transform:none}}}}
@keyframes zoom{{0%{{transform:scale(1.0)}}100%{{transform:scale(1.12)}}}}
@keyframes wipe{{0%{{clip-path:inset(0 100% 0 0)}}100%{{clip-path:inset(0 0 0 0)}}}}
@keyframes grow{{0%{{width:0}}100%{{width:1080px}}}}
@keyframes pop{{0%{{opacity:0;transform:scale(.6)}}70%{{opacity:1;transform:scale(1.06)}}100%{{transform:scale(1)}}}}
"""

def wrap(t0, d, inner):
    # scene fades in over .35s and out over .35s
    return f'<div class="sc" style="animation:show .35s linear {t0}s both, hide .35s linear {t0 + d - .35}s forwards">{inner}<div class="bar" style="{anim("grow", t0, d, "linear")}"></div></div>'

def head(t0):
    return f'<img src="{LOGO}" style="position:absolute;left:80px;top:90px;height:54px;{anim("show", t0 + .2, .6)}"><div class="label" style="position:absolute;right:80px;top:104px;{anim("show", t0 + .3, .6)}">AI Brief</div>'

def cover(t0, d, s):
    return wrap(t0, d, f"""
<div class="ph" style="left:0;top:0;width:1080px;height:1300px;background-image:url('{s['img']}');{anim('zoom', t0, d, 'linear')}"></div>
<div style="position:absolute;left:0;top:0;width:1080px;height:1300px;background:linear-gradient(180deg,rgba(15,20,22,.7) 0%,rgba(15,20,22,0) 20%,rgba(15,20,22,0) 55%,{INK} 100%)"></div>
<div class="grid" style="top:1150px"></div>{head(t0)}
<div style="position:absolute;left:80px;right:80px;top:1130px">
 <div class="label" style="margin-bottom:30px;{anim('left', t0 + .4, .7)}">{e(s['kicker'])}</div>
 <h1 style="font-size:112px;{anim('up', t0 + .6, .8)}">{s['title']}</h1>
 <div style="margin-top:34px;font-size:40px;line-height:1.3;color:rgba(242,245,245,.8);{anim('up', t0 + 1.3, .8)}">{e(s['sub'])}</div>
</div>""")

def news(t0, d, s):
    if s.get('img'):
        top = f"""<div style="position:absolute;left:80px;right:80px;top:220px;height:640px;overflow:hidden;{anim('wipe', t0 + .2, .9)}">
<div class="ph" style="inset:0;background-image:url('{s['img']}');background-position:{s.get('pos', 'center')};{anim('zoom', t0, d, 'linear')}"></div>
<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(15,20,22,.55),rgba(15,20,22,0) 55%)"></div>
<div style="position:absolute;left:36px;bottom:30px;font-family:Orbitron;font-weight:700;font-size:64px">{e(s['num'])}</div></div>"""
    else:
        top = f"""<div style="position:absolute;left:80px;right:80px;top:220px;height:640px;border:2px solid rgba(46,196,182,.55);background:radial-gradient(ellipse at 30% 45%,rgba(46,196,182,.22),rgba(15,20,22,0) 70%);{anim('wipe', t0 + .2, .9)}">
<div style="position:absolute;left:60px;top:90px;font-family:Orbitron;font-weight:700;font-size:260px;color:{TEAL};line-height:1;{anim('pop', t0 + .7, .8)}">{e(s['stat'])}</div>
<div style="position:absolute;left:64px;right:60px;top:400px;font-size:46px;line-height:1.25;font-weight:600;{anim('up', t0 + 1.0, .7)}">{e(s['statlabel'])}</div>
<div style="position:absolute;left:60px;bottom:30px;font-family:Orbitron;font-weight:700;font-size:64px">{e(s['num'])}</div></div>"""
    facts = "".join(f'<div class="fact" style="{anim("left", t0 + 1.4 + k * .45, .6)}"><b>{k + 1:02d}</b><span>{e(x)}</span></div>' for k, x in enumerate(s['facts']))
    return wrap(t0, d, f"""<div class="grid"></div>{head(t0)}{top}
<div style="position:absolute;left:80px;right:80px;top:920px">
 <h1 style="font-size:74px;margin-bottom:26px;{anim('up', t0 + .9, .7)}">{e(s['title'])}</h1>{facts}</div>
<div class="why" style="position:absolute;left:80px;right:80px;bottom:150px;{anim('up', t0 + 3.0, .7)}"><div class="k">WHAT IT MEANS FOR YOU</div><div class="t">{e(s['why'])}</div></div>""")

def cta(t0, d, s):
    return wrap(t0, d, f"""
<div class="ph" style="inset:0;background-image:url('{s['img']}');{anim('zoom', t0, d, 'linear')}"></div>
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,20,22,.55) 0%,rgba(15,20,22,.35) 28%,rgba(15,20,22,.92) 55%,{INK} 75%)"></div>{head(t0)}
<div style="position:absolute;left:80px;right:80px;top:1010px">
 <img src="{MARK}" style="width:120px;height:120px;margin-bottom:36px;{anim('pop', t0 + .3, .7)}">
 <h1 style="font-size:100px;{anim('up', t0 + .6, .8)}">{s['title']}</h1>
 <div style="margin-top:30px;font-size:42px;line-height:1.32;color:rgba(242,245,245,.85);{anim('up', t0 + 1.2, .8)}">{e(s['sub'])}</div>
 <div style="margin-top:46px;display:inline-flex;gap:20px;background:{TEAL};color:{INK};padding:30px 46px;font-weight:800;font-size:42px;{anim('pop', t0 + 1.9, .7)}">{e(s['button'])} <span>&#8594;</span></div>
 <div style="margin-top:40px;font-family:Orbitron;font-weight:600;letter-spacing:.18em;font-size:28px;color:rgba(242,245,245,.7);{anim('show', t0 + 2.4, .6)}">STRATTIQ.COM</div>
</div>""")

K = {"cover": cover, "news": news, "cta": cta}
BODY = "".join(K[s["kind"]](t0, d, s) for t0, d, s in scenes)
PAGE = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{BODY}</body></html>"
open(OUT + "/video.html", "w").write(PAGE)

async def frames():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto("file://" + OUT + "/video.html"); await pg.wait_for_timeout(800)
        await pg.evaluate("document.getAnimations().forEach(a=>a.pause())")
        n = int(TOTAL * FPS)
        for i in range(n):
            await pg.evaluate(f"document.getAnimations().forEach(a=>a.currentTime={i * 1000 / FPS})")
            await pg.screenshot(path=f"{OUT}/frames/f{i:05d}.jpg", type="jpeg", quality=90)
        await b.close()
        return n
n = asyncio.run(frames())

# simple generated music bed: soft pad chords + gentle pulse, 92 bpm
sr = 44100; N = int(TOTAL * sr); random.seed(3)
chords = [[220.0, 277.18, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [196.0, 246.94, 329.63]]
beat = 60 / 92; out = []
for i in range(N):
    tt = i / sr; c = chords[int(tt / (beat * 8)) % 4]
    pad = sum(math.sin(2 * math.pi * f * tt) + .5 * math.sin(2 * math.pi * f * 2 * tt) for f in c) * .045
    ph = tt % beat; kick = math.sin(2 * math.pi * (55 + 90 * math.exp(-ph * 30)) * ph) * math.exp(-ph * 9) * .35
    hp = (tt + beat / 2) % beat; hat = (random.random() * 2 - 1) * math.exp(-hp * 60) * .05
    env = min(1, tt / 1.0, (TOTAL - tt) / 1.5)
    out.append(max(-1, min(1, (pad + kick + hat) * env)))
with wave.open(OUT + "/music.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(b"".join(struct.pack("<h", int(v * 30000)) for v in out))

subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", OUT + "/frames/f%05d.jpg", "-i", OUT + "/music.wav",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                "-af", "loudnorm=I=-16:TP=-1.5", "-shortest", "-movflags", "+faststart", OUT + "/video.mp4"], check=True)
print("video", OUT + "/video.mp4", round(TOTAL, 1), "s", n, "frames")

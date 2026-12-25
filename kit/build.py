"""Render a 5-slide WhatsEaze carousel (1080x1350) from a JSON spec with headless Chrome.
Usage: python3 build.py <spec.json> <out_dir>
Slide kinds: cover, chat, steps, cta (see examples/)."""
import json, sys, os, asyncio
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wz import *  # noqa

spec = json.load(open(sys.argv[1]))
OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
N = len(spec["slides"])

BASE = f"""{FONTS}{CHAT_CSS}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
.s{{position:relative;width:1080px;height:1350px;background:{PINE};color:#fff;font-family:Figtree;overflow:hidden}}
.glow{{position:absolute;border-radius:50%;filter:blur(10px)}}
.top{{position:absolute;left:72px;right:72px;top:62px;display:flex;justify-content:space-between;align-items:center;z-index:5}}
.logo{{height:50px}}
.chip{{font:700 22px Figtree;color:{MINT};border:1.5px solid rgba(217,253,211,.35);border-radius:999px;padding:8px 18px}}
.foot{{position:absolute;left:72px;right:72px;bottom:54px;display:flex;justify-content:space-between;align-items:center;z-index:5;font:600 22px Figtree;color:rgba(255,255,255,.62)}}
.dots{{display:flex;gap:9px}} .dots i{{display:block;width:12px;height:12px;border-radius:50%;background:rgba(255,255,255,.2)}} .dots i.on{{background:{SUN};width:34px;border-radius:6px}}
h1{{font-family:Bricolage;font-weight:800;line-height:.98;letter-spacing:-.025em}}
h1 em{{font-style:normal;color:{SUN}}}
.kick{{font:800 24px Figtree;letter-spacing:.04em;color:{SUN}}}
.sub{{font:500 34px/1.32 Figtree;color:rgba(255,255,255,.8)}}
.pt{{display:flex;gap:18px;align-items:flex-start;font:600 31px/1.28 Figtree;margin-top:22px}}
.pt b{{flex:none;width:40px;height:40px;border-radius:50%;background:{LEAF};color:{MINT};display:flex;align-items:center;justify-content:center;font:800 22px Figtree;margin-top:-1px}}
.photo{{position:absolute;background-size:cover;background-position:center}}
.step{{display:grid;grid-template-columns:110px 1fr;gap:26px;align-items:start;padding:44px 0;border-top:1.5px solid rgba(217,253,211,.16)}}
.step .n{{font:800 76px/1 Bricolage;color:{SUN}}}
.step .t{{font:800 46px/1.12 Bricolage;margin-bottom:8px}}
.step .d{{font:500 32px/1.36 Figtree;color:rgba(255,255,255,.78)}}
.btn{{display:inline-flex;align-items:center;gap:16px;background:{SUN};color:{PINE};border-radius:999px;padding:26px 44px;font:800 36px Figtree}}
.btn2{{display:inline-flex;align-items:center;gap:12px;border:2px solid rgba(217,253,211,.5);color:{MINT};border-radius:999px;padding:20px 34px;font:700 30px Figtree}}
"""


def dots(i):
    return '<div class="dots">' + "".join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(N)) + "</div>"


def top(s):
    return f'<div class="top"><img class="logo" src="{LOGO_DARK}"><div class="chip">{e(s.get("chip", spec.get("series", "WhatsEaze")))}</div></div>'


def foot(i, right="Swipe"):
    return f'<div class="foot"><span>whatseaze.com</span>{dots(i)}<span>{e(right)}</span></div>'


def glow():
    return (f'<div class="glow" style="width:760px;height:760px;right:-260px;top:-200px;background:radial-gradient(circle,rgba(11,122,85,.55),rgba(14,42,34,0) 70%)"></div>'
            f'<div class="glow" style="width:620px;height:620px;left:-260px;bottom:-240px;background:radial-gradient(circle,rgba(255,212,92,.14),rgba(14,42,34,0) 70%)"></div>')


def cover(s, i):
    if s.get("img"):
        art = (f'<div class="photo" style="left:0;top:0;width:1080px;height:820px;background-image:url(\'{s["img"]}\');background-position:{s.get("pos", "center")}"></div>'
               f'<div style="position:absolute;left:0;top:0;width:1080px;height:820px;background:linear-gradient(180deg,rgba(14,42,34,.75) 0%,rgba(14,42,34,0) 24%,rgba(14,42,34,0) 52%,{PINE} 100%)"></div>')
        ty = 700
        ph = phone(s["chat"], 640, 330, .78, rot=4) if s.get("chat") else ""
    else:
        art = glow(); ty = 190
        ph = phone(s["chat"], 600, 610, .9, rot=5, h=720) if s.get("chat") else ""
    return f"""<div class="s">{art}{ph}{top(s)}
<div style="position:absolute;left:72px;right:{72 if s.get('img') else 72}px;top:{ty}px;z-index:3">
 <div class="kick" style="margin-bottom:24px">{e(s.get('kicker', ''))}</div>
 <h1 style="font-size:{s.get('size', 100)}px">{s['title']}</h1>
 <div class="sub" style="margin-top:28px;max-width:{860 if s.get('img') else 500}px">{e(s.get('sub', ''))}</div>
</div>{foot(i, 'Swipe')}</div>"""


def chat(s, i):
    pts = "".join(f'<div class="pt"><b>{k + 1}</b><span>{e(t)}</span></div>' for k, t in enumerate(s.get("points", [])))
    return f"""<div class="s">{glow()}{top(s)}
<div style="position:absolute;left:72px;width:450px;top:180px;z-index:3">
 <div class="kick" style="margin-bottom:20px">{e(s.get('kicker', ''))}</div>
 <h1 style="font-size:{s.get('size', 66)}px">{s['title']}</h1>
 <div style="margin-top:14px">{pts}</div>
</div>
{phone(s['chat'], 560, 170, 1.08, h=(800 if s.get('note') else 920))}
{f'<div style="position:absolute;left:72px;right:72px;bottom:118px;background:{MINT};color:{PINE};border-radius:28px;padding:26px 32px;font:700 31px/1.3 Figtree;z-index:4">{e(s["note"])}</div>' if s.get('note') else ''}
{foot(i)}</div>"""


def steps(s, i):
    rows = "".join(f'<div class="step"><div class="n">{x.get("n", f"{k + 1:02d}")}</div><div><div class="t">{e(x["t"])}</div><div class="d">{e(x["d"])}</div></div></div>' for k, x in enumerate(s["steps"]))
    photo = ""
    if s.get("img"):
        photo = (f'<div class="photo" style="left:72px;right:72px;top:150px;height:330px;border-radius:30px;background-image:url(\'{s["img"]}\');background-position:{s.get("pos", "center")}"></div>')
    y = 520 if s.get("img") else 230
    return f"""<div class="s">{glow()}{top(s)}{photo}
<div style="position:absolute;left:72px;right:72px;top:{y}px;z-index:3">
 <div class="kick" style="margin-bottom:18px">{e(s.get('kicker', ''))}</div>
 <h1 style="font-size:{s.get('size', 70)}px;margin-bottom:24px">{s['title']}</h1>{rows}
</div>{foot(i)}</div>"""


def cta(s, i):
    art = ""
    if s.get("img"):
        art = (f'<div class="photo" style="inset:0;background-image:url(\'{s["img"]}\');background-position:{s.get("pos", "center")}"></div>'
               f'<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,42,34,.6) 0%,rgba(14,42,34,.3) 28%,rgba(14,42,34,.93) 52%,{PINE} 72%)"></div>')
    else:
        art = glow()
    y = 600 if s.get("img") else 250
    return f"""<div class="s">{art}{top(s)}
<div style="position:absolute;left:72px;right:72px;top:{y}px;z-index:3">
 <img src="{MARK}" style="width:104px;height:104px;border-radius:26px;margin-bottom:30px">
 <h1 style="font-size:{s.get('size', 88)}px">{s['title']}</h1>
 <div class="sub" style="margin-top:24px;max-width:900px">{e(s.get('sub', ''))}</div>
 <div style="margin-top:38px;display:flex;flex-direction:column;align-items:flex-start;gap:18px">
  <div class="btn">{e(s.get('button', 'Start your free 3-day trial'))} <span>&#8594;</span></div>
  <div class="btn2">{e(s.get('button2', 'Or book a free consultation'))}</div>
 </div>
 <div style="margin-top:34px;font:700 28px Figtree;color:{MINT}">{e(s.get('comment', 'Comment TRIAL and we will send you the link'))}</div>
</div>{foot(i, 'Save and share')}</div>"""


KIND = {"cover": cover, "chat": chat, "steps": steps, "cta": cta}


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(spec["slides"]):
            path = f"{OUT}/slide{i + 1}.html"
            open(path, "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{BASE}</style></head><body>{KIND[s['kind']](s, i)}</body></html>")
            await pg.goto("file://" + path); await pg.wait_for_timeout(500)
            await pg.screenshot(path=f"{OUT}/slide{i + 1}.png")
            print("rendered", i + 1)
        await b.close()

asyncio.run(main())

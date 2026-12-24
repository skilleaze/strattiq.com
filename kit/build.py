"""Render a 5-slide STRATTIQ carousel (1080x1350) from a JSON spec using headless Chrome."""
import json, sys, os, asyncio, html
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
F = ROOT + "/fonts"
spec = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

def font(fam, w, path):
    return f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('file://{path}') format('woff2');}}"

FONTS = "".join(
    [font("Archivo", w, f"{F}/fontsource-archivo-5.3.1/files/archivo-latin-{w}-normal.woff2") for w in (400, 600, 700, 800)]
    + [font("Orbitron", w, f"{F}/fontsource-orbitron-5.3.1/files/orbitron-latin-{w}-normal.woff2") for w in (500, 600, 700)]
)
INK, TEAL, LIGHT = "#0F1416", "#2EC4B6", "#F2F5F5"
LOGO = f"file://{ROOT}/img/strattiq-logo-reversed.png"
MARK = f"file://{ROOT}/img/strattiq-mark-reversed.png"
e = html.escape

BASE = f"""
{FONTS}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;background:{INK};overflow:hidden}}
.s{{position:relative;width:1080px;height:1350px;background:{INK};color:{LIGHT};font-family:Archivo;overflow:hidden}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(242,245,245,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(242,245,245,.045) 1px,transparent 1px);background-size:90px 90px}}
.label{{font-family:Orbitron;font-weight:600;letter-spacing:.22em;font-size:22px;color:{TEAL};text-transform:uppercase}}
.top{{position:absolute;left:72px;right:72px;top:64px;display:flex;justify-content:space-between;align-items:center;z-index:5}}
.logo{{height:46px}}
.foot{{position:absolute;left:72px;right:72px;bottom:56px;display:flex;justify-content:space-between;align-items:center;z-index:5;font-size:22px;color:rgba(242,245,245,.6);letter-spacing:.04em}}
.dots{{display:flex;gap:10px}} .dots i{{display:block;width:34px;height:4px;background:rgba(242,245,245,.18)}} .dots i.on{{background:{TEAL}}}
h1{{font-weight:800;line-height:1.0;letter-spacing:-.02em}}
.photo{{position:absolute;background-size:cover;background-position:center}}
.fact{{display:flex;gap:22px;align-items:flex-start;padding:22px 0;border-top:1px solid rgba(242,245,245,.14)}}
.fact b{{font-family:Orbitron;font-weight:600;color:{TEAL};font-size:22px;min-width:44px;padding-top:6px}}
.fact span{{font-size:33px;line-height:1.28;font-weight:500}}
.why{{background:{TEAL};color:{INK};padding:30px 34px}}
.why .k{{font-family:Orbitron;font-weight:700;letter-spacing:.18em;font-size:18px;margin-bottom:10px}}
.why .t{{font-size:34px;font-weight:700;line-height:1.22}}
.corner{{position:absolute;width:56px;height:56px;border-color:{TEAL};border-style:solid}}
"""

def dots(i, n):
    return '<div class="dots">' + "".join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(n)) + "</div>"

def top(i, n, label):
    return f'<div class="top"><img class="logo" src="{LOGO}"><div class="label">{e(label)}</div></div>'

def foot(i, n, right="Swipe"):
    return f'<div class="foot"><span>strattiq.com</span>{dots(i, n)}<span>{e(right)}</span></div>'

def cover(d, i, n):
    return f"""<div class="s">
<div class="photo" style="left:0;top:0;width:1080px;height:860px;background-image:url('{d['img']}')"></div>
<div style="position:absolute;left:0;top:0;width:1080px;height:860px;background:linear-gradient(180deg,rgba(15,20,22,.75) 0%,rgba(15,20,22,0) 22%,rgba(15,20,22,0) 55%,{INK} 100%)"></div>
<div class="grid" style="top:700px"></div>
{top(i, n, d['label'])}
<div style="position:absolute;left:72px;right:72px;top:720px">
  <div class="label" style="margin-bottom:26px">{e(d['kicker'])}</div>
  <h1 style="font-size:96px">{d['title']}</h1>
  <div style="margin-top:30px;font-size:34px;line-height:1.3;color:rgba(242,245,245,.78);max-width:860px">{e(d['sub'])}</div>
</div>
{foot(i, n, 'Swipe to read')}
</div>"""

def news(d, i, n):
    facts = "".join(f'<div class="fact"><b>{k+1:02d}</b><span>{e(t)}</span></div>' for k, t in enumerate(d['facts']))
    photo = ""
    if d.get('img'):
        photo = f"""<div class="photo" style="right:72px;top:150px;width:936px;height:420px;background-image:url('{d['img']}');background-position:{d.get('pos','center')}"></div>
<div style="position:absolute;right:72px;top:150px;width:936px;height:420px;background:linear-gradient(90deg,rgba(15,20,22,.55),rgba(15,20,22,0) 55%)"></div>
<div class="corner" style="left:60px;top:138px;border-width:4px 0 0 4px"></div>
<div style="position:absolute;left:104px;top:500px;font-family:Orbitron;font-weight:700;font-size:44px;color:{LIGHT}">{e(d['num'])}</div>"""
        ytitle = 610
    else:
        ytitle = 170
    stat = ""
    if d.get('stat'):
        stat = f"""<div style="position:absolute;left:72px;right:72px;top:150px;height:420px;border:1px solid rgba(46,196,182,.5);display:flex;align-items:center;padding:0 56px;gap:48px;background:radial-gradient(ellipse at 20% 50%,rgba(46,196,182,.18),rgba(15,20,22,0) 70%)">
<div style="font-family:Orbitron;font-weight:700;font-size:{200 if len(d['stat'])<=3 else (150 if len(d['stat'])<=5 else 118)}px;color:{TEAL};line-height:1;flex-shrink:0;white-space:nowrap">{e(d['stat'])}</div>
<div style="font-size:38px;line-height:1.25;font-weight:600;flex:1;min-width:0">{e(d['statlabel'])}</div>
<div style="position:absolute;left:56px;bottom:36px;font-family:Orbitron;font-weight:700;font-size:44px">{e(d['num'])}</div></div>"""
        ytitle = 610
    return f"""<div class="s"><div class="grid"></div>
{top(i, n, d['label'])}
{photo}{stat}
<div style="position:absolute;left:72px;right:72px;top:{ytitle}px">
  <h1 style="font-size:62px;margin-bottom:22px">{e(d['title'])}</h1>
  {facts}
</div>
<div class="why" style="position:absolute;left:72px;right:72px;bottom:122px"><div class="k">WHAT IT MEANS FOR YOU</div><div class="t">{e(d['why'])}</div></div>
{foot(i, n)}
</div>"""

def cta(d, i, n):
    return f"""<div class="s">
<div class="photo" style="left:0;top:0;width:1080px;height:1350px;background-image:url('{d['img']}')"></div>
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,20,22,.55) 0%,rgba(15,20,22,.35) 30%,rgba(15,20,22,.92) 58%,{INK} 78%)"></div>
{top(i, n, d['label'])}
<div style="position:absolute;left:72px;right:72px;top:640px">
  <img src="{MARK}" style="width:96px;height:96px;margin-bottom:30px">
  <h1 style="font-size:84px">{d['title']}</h1>
  <div style="margin-top:26px;font-size:34px;line-height:1.32;color:rgba(242,245,245,.82);max-width:900px">{e(d['sub'])}</div>
  <div style="margin-top:40px;display:inline-flex;align-items:center;gap:18px;background:{TEAL};color:{INK};padding:26px 40px;font-weight:800;font-size:34px">{e(d['button'])} <span style="font-size:38px">&#8594;</span></div>
</div>
{foot(i, n, 'Save and share')}
</div>"""

KIND = {"cover": cover, "news": news, "cta": cta}
sys.path.insert(0, ROOT)
from themes import THEMES
LG = {"logo": LOGO, "mark": MARK, "logo_dark": f"file://{ROOT}/img/strattiq-logo-black.png"}
DESIGN = spec.get("design", "noir")
def render(s, i, n):
    if DESIGN in THEMES: return THEMES[DESIGN][s["kind"]](s, i, n, LG)
    return KIND[s["kind"]](s, i, n)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        n = len(spec["slides"])
        for i, s in enumerate(spec["slides"]):
            body = render(s, i, n)
            path = f"{OUT}/slide{i+1}.html"
            open(path, "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{BASE}</style></head><body>{body}</body></html>")
            await pg.goto("file://" + path)
            await pg.wait_for_timeout(400)
            await pg.screenshot(path=f"{OUT}/slide{i+1}.png")
            print("rendered", i + 1)
        await b.close()

asyncio.run(main())

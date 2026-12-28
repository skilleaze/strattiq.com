"""Relatable carousel for WhatsEaze (1080x1350 slides): everyday WhatsApp moments every business owner knows, drawn
with the same flat vector characters as the story reels, each with "the fix".
Usage: python3 relate.py <spec.json> <out_dir>
spec["relate"] = {"cast": {...as story...}, "slides": [
  {"kind": "cover", "chip", "title", "sub", "scene"},
  {"kind": "moment", "chip", "kicker", "title", "scene", "fix"},
  {"kind": "cta", "chip", "title", "sub"}]}
scene = {"set", "night", "chars": [{"who", "at", "pose", "mood"}], "chat": [{"from", "text", "time", "label"}], "badge": "11:52 pm"}"""
import json, sys, os, asyncio, html as H
from playwright.async_api import async_playwright
KIT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, KIT)
from wz import *  # noqa
from chars import person, setting, CHAR_CSS

spec = json.load(open(sys.argv[1])); R = spec["relate"]; CAST = R["cast"]
OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
e = H.escape
N = len(R["slides"])


def stage(sc, w=1000, h=640):
    st = sc.get("set", "plain"); night = sc.get("night", False)
    if isinstance(st, dict):
        bg = (f'<div style="position:absolute;left:0;top:0">{setting(st["left"], w // 2, h, night)}</div>'
              f'<div style="position:absolute;left:{w // 2}px;top:0">{setting(st["right"], w // 2, h, night)}</div>'
              f'<div style="position:absolute;left:{w // 2 - 5}px;top:0;width:10px;height:{h}px;background:#fff"></div>')
    else:
        bg = setting(st, w, h, night)
    chars = sc.get("chars", []); split = isinstance(st, dict); out = ""
    for c in chars:
        p = CAST[c["who"]]; s = 1.0 if split else (1.15 if len(chars) == 1 else 1.0)
        svg = person(c["who"], [(0, c.get("mood", "neutral"))], 99999, skin=p.get("skin", "tan"), hair=p.get("hair", "short"),
                     hair_col=p.get("hair_col", "#2B1D16"), top=p.get("top", "#2F80ED"), pose=c.get("pose", "idle"),
                     phone_buzz=[(0, 99999)] if c.get("buzz") else None, scale=s, flip=c.get("at") == "right", apron=p.get("apron"),
                     glasses=p.get("glasses", False))
        cw, ch = int(300 * s), int(460 * s); at = c.get("at", "center")
        x = ((w / 2 - cw) / 2 + (w / 2 if at == "right" else 0)) if split else {"left": 20, "right": w - cw - 20, "center": (w - cw) / 2}[at]
        out += f'<div style="position:absolute;left:{x:.0f}px;top:{h - ch + 24}px">{svg}</div>'
    chat = ""
    for m in sc.get("chat", [])[:2]:
        mine = m.get("from", "them") != "them"
        lab = f'<div style="font:800 22px Figtree;color:#0B7A55;margin-bottom:4px;text-align:right">{e(m["label"])}</div>' if m.get("label") else ""
        chat += (f'<div style="display:flex;justify-content:{"flex-end" if mine else "flex-start"};margin-bottom:14px"><div style="max-width:560px">{lab}'
                 f'<div style="background:{"#D9FDD3" if mine else "#fff"};border-radius:24px;border-{"top-right" if mine else "top-left"}-radius:6px;padding:16px 22px;'
                 f'font:600 32px/1.25 Figtree;color:#111B21;box-shadow:0 6px 18px rgba(0,0,0,.16)">{e(m["text"])}'
                 f'<div style="font:500 19px Figtree;color:#667781;text-align:right;margin-top:4px">{e(m.get("time", ""))}</div></div></div></div>')
    if chat: chat = f'<div style="position:absolute;left:28px;right:28px;top:26px">{chat}</div>'
    badge = ""
    if sc.get("badge"):
        badge = (f'<div style="position:absolute;right:26px;bottom:26px;background:#0E1A16;color:{SUN};font:800 40px Bricolage;padding:12px 26px;'
                 f'border-radius:18px">{e(sc["badge"])}</div>')
    return f'<div class="stage" style="width:{w}px;height:{h}px">{bg}{out}{chat}{badge}</div>'


def frame(i, s, inner):
    dots = "".join(f'<span style="display:inline-block;width:{34 if k == i else 12}px;height:12px;border-radius:6px;margin:0 4px;background:{SUN if k == i else "rgba(255,255,255,.35)"}"></span>' for k in range(N))
    return f"""<div class="page"><img src="{LOGO_DARK}" style="position:absolute;left:64px;top:56px;height:54px">
<div style="position:absolute;right:64px;top:56px;border:2px solid rgba(255,255,255,.4);border-radius:999px;padding:8px 22px;font:700 26px Figtree;color:#fff">{e(s.get("chip", ""))}</div>
{inner}
<div style="position:absolute;left:64px;right:64px;bottom:44px;display:flex;justify-content:space-between;align-items:center;font:600 26px Figtree;color:rgba(255,255,255,.7)">
<span>whatseaze.com</span><span>{dots}</span><span>{"Swipe" if i < N - 1 else "Save and share"}</span></div></div>"""


def cover(i, s):
    return frame(i, s, f"""<div style="position:absolute;left:64px;right:64px;top:150px">
<div class="kick">{e(s.get("kicker", "WhatsEaze explained"))}</div>
<div class="t" style="font-size:{s.get('size', 84)}px">{s['title']}</div>
<div class="sub" style="margin-top:20px">{e(s.get('sub', ''))}</div></div>
<div style="position:absolute;left:40px;top:{s.get('stage_y', 560)}px">{stage(s['scene'], 1000, 660)}</div>""")


def moment(i, s):
    return frame(i, s, f"""<div style="position:absolute;left:64px;right:64px;top:148px">
<div class="kick">{e(s.get("kicker", ""))}</div>
<div class="t" style="font-size:{s.get('size', 70)}px">{s['title']}</div></div>
<div style="position:absolute;left:40px;top:{s.get('stage_y', 400)}px">{stage(s['scene'], 1000, 620)}</div>
<div style="position:absolute;left:40px;right:40px;bottom:110px;background:{MINT};border-radius:30px;padding:26px 34px;display:flex;gap:22px;align-items:center">
<div style="flex:none;background:#0B7A55;color:#fff;font:800 26px Figtree;padding:10px 18px;border-radius:14px">THE FIX</div>
<div style="font:700 34px/1.25 Figtree;color:#0E2A22">{e(s['fix'])}</div></div>""")


def cta(i, s):
    return frame(i, s, f"""<div style="position:absolute;left:80px;right:80px;top:230px">
<img src="{MARK}" style="width:130px;height:130px;border-radius:32px;margin-bottom:46px">
<div class="t" style="font-size:{s.get('size', 84)}px">{s['title']}</div>
<div class="sub" style="margin-top:28px">{e(s.get('sub', ''))}</div>
<div style="margin-top:54px;display:flex;flex-direction:column;align-items:flex-start;gap:24px">
<div style="background:{SUN};color:#0E1A16;font:800 44px Figtree;padding:26px 46px;border-radius:999px">Start your free 7-day trial &#8594;</div>
<div style="border:3px solid rgba(255,255,255,.75);color:#fff;font:700 38px Figtree;padding:20px 40px;border-radius:999px">Or book a free consultation</div></div>
<div style="margin-top:50px;font:800 38px Figtree;color:{SUN}">Comment TRIAL and we will send you the link</div></div>""")


CSS = FONTS + CHAR_CSS + f"""*{{margin:0;box-sizing:border-box}} body{{margin:0}}
.page{{position:relative;width:1080px;height:1350px;overflow:hidden;background:radial-gradient(120% 70% at 20% 0%,#15664A 0%,#0B3B2C 45%,#06231A 100%);font-family:Figtree}}
.kick{{font:800 30px Figtree;color:{SUN};margin-bottom:16px}} .t{{font-family:Bricolage;font-weight:800;color:#fff;line-height:1.04;letter-spacing:-1px}}
.sub{{font:500 36px/1.35 Figtree;color:rgba(255,255,255,.85)}} em{{font-style:normal;color:{SUN}}}
.stage{{position:relative;border-radius:40px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.4)}}"""
K = {"cover": cover, "moment": moment, "cta": cta}


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(R["slides"]):
            f = f"{OUT}/slide{i + 1}.html"
            open(f, "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{K[s['kind']](i, s)}</body></html>")
            await pg.goto("file://" + f); await pg.wait_for_timeout(700)
            await pg.evaluate("document.getAnimations().forEach(a=>{a.pause();a.currentTime=1})")
            await pg.screenshot(path=f"{OUT}/slide{i + 1}.png"); print("rendered", i + 1)
        await b.close()

asyncio.run(main())

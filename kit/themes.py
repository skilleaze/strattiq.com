"""Extra STRATTIQ carousel designs. Each theme gives cover/news/cta. Pick with spec["design"]."""
import html
e = html.escape
INK, TEAL, LIGHT, AMBER = "#0F1416", "#2EC4B6", "#F2F5F5", "#E8A33D"

def _dots(i, n, on=TEAL, off="rgba(242,245,245,.18)"):
    return '<div style="display:flex;gap:10px">' + "".join(f'<i style="display:block;width:34px;height:4px;background:{on if k==i else off}"></i>' for k in range(n)) + "</div>"

# ---------- IVORY: light magazine ----------
def iv_top(L, label):
    return f'<div style="position:absolute;left:72px;right:72px;top:64px;display:flex;justify-content:space-between;align-items:center;z-index:5"><img src="{L["logo_dark"]}" style="height:46px"><div class="label" style="color:{INK}">{e(label)}</div></div>'
def iv_foot(i, n, right="Swipe"):
    return f'<div style="position:absolute;left:72px;right:72px;bottom:56px;display:flex;justify-content:space-between;align-items:center;font-size:22px;color:rgba(15,20,22,.6)"><span>strattiq.com</span>{_dots(i,n,INK,"rgba(15,20,22,.15)")}<span>{e(right)}</span></div>'
def iv_cover(d, i, n, L):
    img = d.get('img')
    pic = f'<div style="position:absolute;right:72px;top:170px;width:470px;height:600px;background:url(\'{img}\') center/cover"></div><div style="position:absolute;right:52px;top:150px;width:470px;height:600px;border:3px solid {TEAL};z-index:-0"></div>' if img else ''
    return f"""<div class="s" style="background:{LIGHT};color:{INK}">
{iv_top(L, d['label'])}
<div style="position:absolute;left:72px;top:170px;font-family:Orbitron;font-weight:700;font-size:300px;line-height:.8;color:{TEAL}">{e(d.get('issue','AI'))}</div>
<div style="position:absolute;left:72px;top:460px;width:{460 if img else 900}px;font-size:30px;font-weight:700;letter-spacing:.18em;text-transform:uppercase">{e(d['kicker'])}</div>
{pic}
<div style="position:absolute;left:72px;right:72px;top:820px;border-top:6px solid {INK};padding-top:36px"><h1 style="font-size:92px">{d['title']}</h1>
<div style="margin-top:26px;font-size:32px;line-height:1.32;color:rgba(15,20,22,.72)">{e(d['sub'])}</div></div>
{iv_foot(i, n, 'Swipe to read')}</div>"""
def iv_news(d, i, n, L):
    facts = "".join(f'<div style="display:flex;gap:24px;padding:20px 0;border-top:2px solid rgba(15,20,22,.12)"><b style="font-family:Orbitron;color:{TEAL};font-size:24px;min-width:44px;padding-top:6px">{k+1:02d}</b><span style="font-size:33px;line-height:1.28;font-weight:600">{e(t)}</span></div>' for k, t in enumerate(d['facts']))
    return f"""<div class="s" style="background:{LIGHT};color:{INK}">
{iv_top(L, d['label'])}
<div style="position:absolute;left:72px;top:150px;font-family:Orbitron;font-weight:700;font-size:200px;line-height:1;color:transparent;-webkit-text-stroke:3px {INK}">{e(d['num'])}</div>
<div style="position:absolute;right:72px;top:170px;width:520px;text-align:right"><div style="font-family:Orbitron;font-weight:700;font-size:{120 if len(d.get('stat',''))<=5 else 92}px;color:{TEAL};line-height:1">{e(d.get('stat',''))}</div><div style="font-size:30px;font-weight:600;margin-top:14px;line-height:1.25">{e(d.get('statlabel',''))}</div></div>
<div style="position:absolute;left:72px;right:72px;top:470px"><h1 style="font-size:66px;margin-bottom:20px">{e(d['title'])}</h1>{facts}</div>
<div style="position:absolute;left:72px;right:72px;bottom:122px;background:{INK};color:{LIGHT};padding:30px 34px;border-left:12px solid {TEAL}"><div style="font-family:Orbitron;font-weight:700;letter-spacing:.18em;font-size:18px;color:{TEAL};margin-bottom:10px">WHAT IT MEANS FOR YOU</div><div style="font-size:34px;font-weight:700;line-height:1.22">{e(d['why'])}</div></div>
{iv_foot(i, n)}</div>"""
def iv_cta(d, i, n, L):
    return f"""<div class="s" style="background:{TEAL};color:{INK}">
{iv_top(L, d['label'])}
<div style="position:absolute;left:72px;right:72px;top:300px"><h1 style="font-size:110px">{d['title'].replace(TEAL, LIGHT).replace('#2EC4B6', LIGHT)}</h1>
<div style="margin-top:34px;font-size:36px;line-height:1.32;font-weight:600;max-width:880px">{e(d['sub'])}</div>
<div style="margin-top:60px;display:inline-flex;gap:18px;background:{INK};color:{LIGHT};padding:28px 42px;font-weight:800;font-size:36px">{e(d['button'])} &#8594;</div></div>
{iv_foot(i, n, 'Save and share')}</div>"""

# ---------- POSTER: giant typography, no photos needed ----------
def po_top(L, label):
    return f'<div class="top"><img class="logo" src="{L["logo"]}"><div class="label">{e(label)}</div></div>'
def po_foot(i, n, r="Swipe"):
    return f'<div class="foot"><span>strattiq.com</span>{_dots(i,n)}<span>{e(r)}</span></div>'
def po_cover(d, i, n, L):
    words = d.get('poster', ['AI', 'BRIEF'])[:3]
    d.setdefault('poster_size', min(250, int(936 / (max(len(w) for w in words) * 0.86)), int(640 / len(words) / 0.92)))
    big = "".join(f'<div style="font-family:Orbitron;font-weight:700;font-size:{d.get("poster_size",250)}px;line-height:.92;{"color:"+TEAL if k%2 else "color:transparent;-webkit-text-stroke:4px "+LIGHT}">{e(w)}</div>' for k, w in enumerate(words))
    return f"""<div class="s"><div class="grid"></div>
<div style="position:absolute;left:-120px;top:600px;width:1400px;height:120px;background:rgba(46,196,182,.22);transform:rotate(-8deg)"></div>
{po_top(L, d['label'])}
<div style="position:absolute;left:72px;top:170px">{big}</div>
<div style="position:absolute;left:72px;right:72px;top:860px"><div class="label" style="margin-bottom:20px">{e(d['kicker'])}</div><h1 style="font-size:78px">{d['title']}</h1>
<div style="margin-top:22px;font-size:31px;line-height:1.3;color:rgba(242,245,245,.75)">{e(d['sub'])}</div></div>
{po_foot(i, n, 'Swipe to read')}</div>"""
def po_news(d, i, n, L):
    facts = "".join(f'<div style="background:#162024;border-left:8px solid {TEAL};padding:22px 26px;margin-bottom:16px;font-size:32px;font-weight:600;line-height:1.25">{e(t)}</div>' for t in d['facts'])
    return f"""<div class="s"><div class="grid"></div>
<div style="position:absolute;right:-40px;top:90px;font-family:Orbitron;font-weight:700;font-size:520px;line-height:1;color:rgba(46,196,182,.12)">{e(d['num'])}</div>
{po_top(L, d['label'])}
<div style="position:absolute;left:72px;right:72px;top:170px"><div style="font-family:Orbitron;font-weight:700;font-size:{170 if len(d.get('stat',''))<=5 else 130}px;color:{TEAL};line-height:1">{e(d.get('stat',''))}</div>
<div style="font-size:34px;font-weight:600;margin-top:12px;max-width:820px">{e(d.get('statlabel',''))}</div>
<h1 style="font-size:64px;margin:44px 0 26px">{e(d['title'])}</h1>{facts}</div>
<div style="position:absolute;left:72px;right:72px;bottom:122px;border:3px solid {TEAL};padding:26px 32px"><div style="font-family:Orbitron;font-weight:700;letter-spacing:.18em;font-size:18px;color:{TEAL};margin-bottom:10px">WHAT IT MEANS FOR YOU</div><div style="font-size:33px;font-weight:700;line-height:1.22">{e(d['why'])}</div></div>
{po_foot(i, n)}</div>"""
def po_cta(d, i, n, L):
    return f"""<div class="s"><div class="grid"></div>
{po_top(L, d['label'])}
<div style="position:absolute;left:72px;top:190px;font-family:Orbitron;font-weight:700;font-size:210px;line-height:.9;color:transparent;-webkit-text-stroke:4px {TEAL}">YOUR<br>MOVE</div>
<div style="position:absolute;left:72px;right:72px;top:640px"><h1 style="font-size:82px">{d['title']}</h1>
<div style="margin-top:24px;font-size:33px;line-height:1.32;color:rgba(242,245,245,.8)">{e(d['sub'])}</div>
<div style="margin-top:44px;display:inline-flex;gap:18px;background:{TEAL};color:{INK};padding:26px 40px;font-weight:800;font-size:34px">{e(d['button'])} &#8594;</div></div>
{po_foot(i, n, 'Save and share')}</div>"""

# ---------- BENTO: grid of tiles ----------
def be_cover(d, i, n, L):
    tiles = d.get('tiles', [])
    t = "".join(f'<div style="background:{[TEAL,"#162024","#162024"][k%3]};color:{[INK,LIGHT,LIGHT][k%3]};padding:26px;display:flex;flex-direction:column;justify-content:space-between"><div style="font-family:Orbitron;font-weight:700;font-size:20px;letter-spacing:.14em">0{k+1}</div><div style="font-size:34px;font-weight:800;line-height:1.1">{e(x)}</div></div>' for k, x in enumerate(tiles[:3]))
    img = d.get('img')
    pic = f'<div style="grid-column:span 2;background:url(\'{img}\') center/cover"></div>' if img else f'<div style="grid-column:span 2;background:#162024;display:flex;align-items:center;justify-content:center;font-family:Orbitron;font-weight:700;font-size:150px;color:{TEAL}">{e(d.get("issue","AI"))}</div>'
    return f"""<div class="s">
{po_top(L, d['label'])}
<div style="position:absolute;left:72px;right:72px;top:150px;height:620px;display:grid;grid-template-columns:1fr 1fr 1fr;grid-template-rows:1fr 1fr;gap:16px">{pic}{t}</div>
<div style="position:absolute;left:72px;right:72px;top:810px"><div class="label" style="margin-bottom:20px">{e(d['kicker'])}</div><h1 style="font-size:84px">{d['title']}</h1>
<div style="margin-top:22px;font-size:31px;line-height:1.3;color:rgba(242,245,245,.75)">{e(d['sub'])}</div></div>
{po_foot(i, n, 'Swipe to read')}</div>"""
def be_news(d, i, n, L):
    f = d['facts']
    return f"""<div class="s">
{po_top(L, d['label'])}
<div style="position:absolute;left:72px;right:72px;top:150px;bottom:122px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:300px 1fr 1fr 220px;gap:16px">
 <div style="grid-column:span 2;background:#162024;padding:30px 34px;display:flex;align-items:center;gap:36px"><div style="font-family:Orbitron;font-weight:700;font-size:{140 if len(d.get('stat',''))<=5 else 104}px;color:{TEAL};white-space:nowrap">{e(d.get('stat',''))}</div><div style="font-size:32px;font-weight:600;line-height:1.25">{e(d.get('statlabel',''))}</div></div>
 <div style="grid-column:span 2;background:{LIGHT};color:{INK};padding:30px 34px;display:flex;flex-direction:column;justify-content:center"><div style="font-family:Orbitron;font-weight:700;font-size:22px;color:#0F8F84">{e(d['num'])}</div><h1 style="font-size:60px;margin-top:8px">{e(d['title'])}</h1></div>
 {''.join(f'<div style="background:#162024;padding:26px;font-size:30px;font-weight:600;line-height:1.25;{"grid-column:span 2;" if k==2 else ""}border-top:6px solid {TEAL}">{e(x)}</div>' for k,x in enumerate(f[:3]))}
 <div style="grid-column:span 2;background:{TEAL};color:{INK};padding:26px 32px"><div style="font-family:Orbitron;font-weight:700;letter-spacing:.18em;font-size:18px;margin-bottom:8px">WHAT IT MEANS FOR YOU</div><div style="font-size:32px;font-weight:700;line-height:1.22">{e(d['why'])}</div></div>
</div>{po_foot(i, n)}</div>"""
def be_cta(d, i, n, L):
    img = d.get('img')
    return f"""<div class="s">
{po_top(L, d['label'])}
<div style="position:absolute;left:72px;right:72px;top:150px;height:540px;display:grid;grid-template-columns:2fr 1fr;gap:16px">
 <div style="background:{('url(' + chr(39) + img + chr(39) + ') center/cover') if img else '#162024'}"></div>
 <div style="display:grid;grid-template-rows:1fr 1fr;gap:16px"><div style="background:{TEAL};display:flex;align-items:center;justify-content:center"><img src="{L['mark']}" style="width:110px;filter:brightness(0)"></div><div style="background:#162024;display:flex;align-items:center;justify-content:center;font-family:Orbitron;font-weight:700;font-size:44px;color:{TEAL}">DUBAI</div></div></div>
<div style="position:absolute;left:72px;right:72px;top:730px"><h1 style="font-size:80px">{d['title']}</h1>
<div style="margin-top:22px;font-size:32px;line-height:1.32;color:rgba(242,245,245,.8)">{e(d['sub'])}</div>
<div style="margin-top:40px;display:inline-flex;gap:18px;background:{TEAL};color:{INK};padding:26px 40px;font-weight:800;font-size:34px">{e(d['button'])} &#8594;</div></div>
{po_foot(i, n, 'Save and share')}</div>"""

# ---------- SPLIT: teal column + dark column ----------
def sp_cover(d, i, n, L):
    img = d.get('img')
    return f"""<div class="s">
<div style="position:absolute;left:0;top:0;width:400px;height:1350px;background:{TEAL}"></div>
<div style="position:absolute;left:80px;top:1250px;transform-origin:left top;transform:rotate(-90deg);font-family:Orbitron;font-weight:700;font-size:150px;color:{INK};white-space:nowrap">{e(d.get('side', 'AI BRIEF'))}</div>
{f'<div style="position:absolute;left:250px;top:170px;width:760px;height:560px;background:url({chr(39)}{img}{chr(39)}) center/cover"></div>' if img else ''}
<div style="position:absolute;left:470px;right:72px;top:64px;display:flex;justify-content:flex-end"><img src="{L['logo']}" style="height:46px"></div>
<div style="position:absolute;left:470px;right:72px;top:{780 if img else 300}px"><div class="label" style="margin-bottom:20px">{e(d['kicker'])}</div><h1 style="font-size:{76 if img else 96}px">{d['title']}</h1>
<div style="margin-top:22px;font-size:30px;line-height:1.3;color:rgba(242,245,245,.75)">{e(d['sub'])}</div></div>
<div style="position:absolute;left:470px;right:72px;bottom:56px;display:flex;justify-content:space-between;font-size:22px;color:rgba(242,245,245,.6)"><span>strattiq.com</span>{_dots(i,n)}</div></div>"""
def sp_news(d, i, n, L):
    facts = "".join(f'<div style="padding:20px 0;border-top:2px solid rgba(242,245,245,.12);font-size:31px;line-height:1.28;font-weight:500">{e(t)}</div>' for t in d['facts'])
    return f"""<div class="s">
<div style="position:absolute;left:0;top:0;width:400px;height:1350px;background:{TEAL};color:{INK};padding:170px 40px 0 56px">
 <div style="font-family:Orbitron;font-weight:700;font-size:150px;line-height:1">{e(d['num'])}</div>
 <div style="font-family:Orbitron;font-weight:700;font-size:{96 if len(d.get('stat',''))<=4 else 70}px;margin-top:120px;line-height:1">{e(d.get('stat',''))}</div>
 <div style="font-size:30px;font-weight:700;margin-top:18px;line-height:1.25">{e(d.get('statlabel',''))}</div></div>
<div style="position:absolute;left:440px;right:72px;top:64px;display:flex;justify-content:flex-end"><img src="{L['logo']}" style="height:42px"></div>
<div style="position:absolute;left:450px;right:64px;top:170px"><h1 style="font-size:60px;margin-bottom:22px">{e(d['title'])}</h1>{facts}</div>
<div style="position:absolute;left:450px;right:64px;bottom:122px;background:#162024;padding:26px 30px;border-top:6px solid {TEAL}"><div style="font-family:Orbitron;font-weight:700;letter-spacing:.18em;font-size:16px;color:{TEAL};margin-bottom:10px">WHAT IT MEANS FOR YOU</div><div style="font-size:30px;font-weight:700;line-height:1.22">{e(d['why'])}</div></div>
<div style="position:absolute;left:450px;right:64px;bottom:56px;display:flex;justify-content:space-between;font-size:22px;color:rgba(242,245,245,.6)"><span>strattiq.com</span>{_dots(i,n)}</div></div>"""
def sp_cta(d, i, n, L):
    return f"""<div class="s">
<div style="position:absolute;left:0;top:0;width:1080px;height:560px;background:{TEAL}"></div>
<div style="position:absolute;left:72px;top:64px"><img src="{L['logo']}" style="height:46px;filter:brightness(0)"></div>
<div style="position:absolute;left:72px;right:72px;top:200px;font-family:Orbitron;font-weight:700;font-size:150px;line-height:.95;color:{INK}">LET'S<br>TALK</div>
<div style="position:absolute;left:72px;right:72px;top:640px"><h1 style="font-size:80px">{d['title']}</h1>
<div style="margin-top:22px;font-size:32px;line-height:1.32;color:rgba(242,245,245,.8)">{e(d['sub'])}</div>
<div style="margin-top:40px;display:inline-flex;gap:18px;background:{TEAL};color:{INK};padding:26px 40px;font-weight:800;font-size:34px">{e(d['button'])} &#8594;</div></div>
<div style="position:absolute;left:72px;right:72px;bottom:56px;display:flex;justify-content:space-between;font-size:22px;color:rgba(242,245,245,.6)"><span>strattiq.com</span>{_dots(i,n)}<span>Save and share</span></div></div>"""

THEMES = {
 "ivory": {"cover": iv_cover, "news": iv_news, "cta": iv_cta},
 "poster": {"cover": po_cover, "news": po_news, "cta": po_cta},
 "bento": {"cover": be_cover, "news": be_news, "cta": be_cta},
 "split": {"cover": sp_cover, "news": sp_news, "cta": sp_cta},
}

# ---------- WIRE: news wire front page, amber ticker, index rows, no photos (added 26 Dec 2026) ----------
def _ticker(text, bg=AMBER, fg=INK, top=0):
    item = f'<span style="padding:0 26px">{e(text)}</span><span style="color:{fg};opacity:.5">&#9632;</span>'
    return f'<div style="position:absolute;left:0;right:0;top:{top}px;height:58px;background:{bg};color:{fg};font-family:Orbitron;font-weight:700;font-size:20px;letter-spacing:.2em;display:flex;align-items:center;white-space:nowrap;overflow:hidden">{item*8}</div>'
def wi_head(L, label):
    return f'<div style="position:absolute;left:72px;right:72px;top:96px;display:flex;justify-content:space-between;align-items:center;z-index:5"><img src="{L["logo"]}" style="height:42px"><div class="label" style="color:{AMBER}">{e(label)}</div></div>'
def wi_foot(i, n, r="Swipe"):
    return f'<div class="foot"><span>strattiq.com</span>{_dots(i,n,AMBER)}<span>{e(r)}</span></div>'
def wi_cover(d, i, n, L):
    rows = "".join(f'<div style="display:flex;align-items:center;gap:28px;padding:24px 0;border-top:2px solid rgba(242,245,245,.14)"><div style="font-family:Orbitron;font-weight:700;font-size:54px;color:{AMBER};width:96px">{k+1:02d}</div><div style="flex:1;font-size:36px;font-weight:700;line-height:1.15">{e(x[0])}</div><div style="font-family:Orbitron;font-weight:600;font-size:17px;letter-spacing:.16em;border:2px solid {TEAL};color:{TEAL};padding:8px 14px;white-space:nowrap">{e(x[1])}</div></div>' for k, x in enumerate(d.get('index', [])))
    return f"""<div class="s"><div class="grid"></div>
{_ticker(d.get('ticker', 'AI BRIEF'))}
{wi_head(L, d['label'])}
<div style="position:absolute;left:72px;right:72px;top:190px"><div class="label" style="margin-bottom:22px;color:{TEAL}">{e(d['kicker'])}</div>
<h1 style="font-size:{d.get('title_size',100)}px">{d['title']}</h1>
<div style="margin-top:26px;font-size:31px;line-height:1.3;color:rgba(242,245,245,.75);max-width:900px">{e(d['sub'])}</div></div>
<div style="position:absolute;left:72px;right:72px;top:{d.get('index_top',790)}px"><div style="font-family:Orbitron;font-weight:700;font-size:18px;letter-spacing:.22em;color:rgba(242,245,245,.55);margin-bottom:10px">IN THIS ISSUE</div>{rows}</div>
{wi_foot(i, n, 'Swipe to read')}</div>"""
def wi_news(d, i, n, L):
    facts = "".join(f'<div style="display:flex;gap:22px;padding:26px 0;border-top:2px dashed rgba(242,245,245,.16)"><span style="font-family:Orbitron;font-weight:700;color:{AMBER};font-size:20px;padding-top:8px;min-width:30px">&#9656;</span><span style="font-size:32px;line-height:1.27;font-weight:600">{e(t)}</span></div>' for t in d['facts'])
    pct = max(4, min(100, int(d.get('meter', 70))))
    return f"""<div class="s"><div class="grid"></div>
{_ticker(d.get('ticker', 'AI BRIEF'), INK, AMBER)}
<div style="position:absolute;left:0;right:0;top:58px;height:3px;background:{AMBER}"></div>
{wi_head(L, d['label'])}
<div style="position:absolute;left:72px;right:72px;top:180px;display:flex;align-items:flex-end;gap:30px">
 <div style="font-family:Orbitron;font-weight:700;font-size:150px;line-height:.8;color:transparent;-webkit-text-stroke:3px {AMBER}">{e(d['num'])}</div>
 <div style="flex:1;padding-bottom:4px"><div style="font-family:Orbitron;font-weight:600;font-size:17px;letter-spacing:.2em;color:{TEAL};margin-bottom:10px">{e(d.get('source',''))}</div><h1 style="font-size:{d.get('title_size',58)}px">{e(d['title'])}</h1></div></div>
<div style="position:absolute;left:72px;right:72px;top:400px;background:#162024;padding:28px 32px">
 <div style="display:flex;align-items:baseline;gap:26px"><div style="font-family:Orbitron;font-weight:700;font-size:{96 if len(d.get('stat',''))<=6 else 74}px;color:{AMBER};white-space:nowrap;line-height:1">{e(d.get('stat',''))}</div><div style="font-size:29px;font-weight:600;line-height:1.25">{e(d.get('statlabel',''))}</div></div>
 <div style="margin-top:22px;height:14px;background:rgba(242,245,245,.1)"><div style="width:{pct}%;height:14px;background:{TEAL}"></div></div></div>
<div style="position:absolute;left:72px;right:72px;top:{d.get('facts_top',660)}px">{facts}</div>
<div style="position:absolute;left:72px;right:72px;bottom:122px;background:{AMBER};color:{INK};padding:26px 32px"><div style="font-family:Orbitron;font-weight:700;letter-spacing:.18em;font-size:18px;margin-bottom:8px">WHAT IT MEANS FOR YOU</div><div style="font-size:32px;font-weight:800;line-height:1.22">{e(d['why'])}</div></div>
{wi_foot(i, n)}</div>"""
def wi_cta(d, i, n, L):
    return f"""<div class="s" style="background:{AMBER};color:{INK}">
<div style="position:absolute;inset:0;background-image:linear-gradient(rgba(15,20,22,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(15,20,22,.07) 1px,transparent 1px);background-size:90px 90px"></div>
{_ticker(d.get('ticker', 'YOUR MOVE'), INK, AMBER)}
<div style="position:absolute;left:72px;right:72px;top:96px;display:flex;justify-content:space-between;align-items:center"><img src="{L['logo_dark']}" style="height:42px"><div class="label" style="color:{INK}">{e(d['label'])}</div></div>
<div style="position:absolute;left:72px;top:210px;font-family:Orbitron;font-weight:700;font-size:250px;line-height:.85;color:transparent;-webkit-text-stroke:4px {INK}">{e(d.get('big','?'))}</div>
<div style="position:absolute;left:72px;right:72px;top:500px;border-top:8px solid {INK};padding-top:40px"><h1 style="font-size:84px">{d['title']}</h1>
<div style="margin-top:26px;font-size:33px;line-height:1.32;font-weight:600;max-width:900px">{e(d['sub'])}</div>
<div style="margin-top:48px;display:inline-flex;gap:18px;background:{INK};color:{LIGHT};padding:28px 42px;font-weight:800;font-size:35px">{e(d['button'])} &#8594;</div></div>
<div style="position:absolute;left:72px;right:72px;bottom:130px;display:flex;gap:16px">{''.join(f'<div style="flex:1;border:3px solid {INK};padding:18px 20px;font-family:Orbitron;font-weight:700;font-size:20px;letter-spacing:.14em">{k+1:02d} {e(c)}</div>' for k,c in enumerate(d.get('chips',[])))}</div>
<div style="position:absolute;left:72px;right:72px;bottom:56px;display:flex;justify-content:space-between;align-items:center;font-size:22px;color:rgba(15,20,22,.7)"><span>strattiq.com</span>{_dots(i,n,INK,"rgba(15,20,22,.18)")}<span>Save and share</span></div></div>"""
THEMES["wire"] = {"cover": wi_cover, "news": wi_news, "cta": wi_cta}

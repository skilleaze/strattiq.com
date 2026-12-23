"""Shared WhatsEaze brand pieces for the daily carousel (build.py) and motion video (video.py)."""
import os, html

ROOT = os.path.dirname(os.path.abspath(__file__))
F = ROOT + "/fonts"
e = html.escape

PINE, PINE2, LEAF, LEAF2, MINT, SUN, PAPER, MIST, INK2 = "#0E2A22", "#163A2F", "#0B7A55", "#0A6948", "#D9FDD3", "#FFD45C", "#FFFFFF", "#F2F6F3", "#4B5E55"
LOGO_DARK = f"file://{ROOT}/img/whatseaze-logo-on-dark.png"
LOGO = f"file://{ROOT}/img/whatseaze-logo.png"
MARK = f"file://{ROOT}/img/whatseaze-mark-512.png"


def _font(fam, w, path):
    return f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('file://{path}') format('woff2');}}"


FONTS = "".join(
    [_font("Bricolage", w, f"{F}/fontsource-bricolage-grotesque-5.3.2/files/bricolage-grotesque-latin-{w}-normal.woff2") for w in (500, 600, 700, 800)]
    + [_font("Figtree", w, f"{F}/fontsource-figtree-5.3.1/files/figtree-latin-{w}-normal.woff2") for w in (400, 500, 600, 700, 800)]
)

# Phone and chat styles (WhatsApp look, WhatsEaze colours). Sizes scale with --u (1 = carousel, 1.18 = video).
CHAT_CSS = f"""
.phone{{position:absolute;width:calc(430px*var(--u));height:calc(var(--h,860px)*var(--u));border-radius:calc(58px*var(--u));background:#0b1512;padding:calc(14px*var(--u));
  box-shadow:0 40px 90px rgba(0,0,0,.45),0 0 0 2px rgba(255,255,255,.08) inset}}
.scr{{position:relative;width:100%;height:100%;border-radius:calc(46px*var(--u));overflow:hidden;background:#EFEAE2;display:flex;flex-direction:column}}
.scr::before{{content:'';position:absolute;inset:0;opacity:.5;background-image:radial-gradient(rgba(11,122,85,.08) 1.5px,transparent 1.6px);background-size:calc(22px*var(--u)) calc(22px*var(--u))}}
.bar{{position:relative;z-index:2;background:{LEAF2};color:#fff;display:flex;align-items:center;gap:calc(12px*var(--u));padding:calc(46px*var(--u)) calc(18px*var(--u)) calc(14px*var(--u))}}
.av{{width:calc(42px*var(--u));height:calc(42px*var(--u));border-radius:50%;background:{MINT};color:{LEAF2};display:flex;align-items:center;justify-content:center;font:700 calc(19px*var(--u)) Figtree;flex:none}}
.bn{{font:700 calc(19px*var(--u)) Figtree;line-height:1.1}} .bs{{font:500 calc(14px*var(--u)) Figtree;opacity:.85}}
.msgs{{position:relative;z-index:1;flex:1;display:flex;flex-direction:column;justify-content:flex-end;gap:calc(9px*var(--u));padding:calc(16px*var(--u)) calc(14px*var(--u)) calc(18px*var(--u))}}
.b{{max-width:82%;padding:calc(10px*var(--u)) calc(13px*var(--u)) calc(7px*var(--u));border-radius:calc(16px*var(--u));font:500 calc(21px*var(--u))/1.32 Figtree;color:#111b21;box-shadow:0 1px 1px rgba(0,0,0,.08);position:relative}}
.b.them{{align-self:flex-start;background:#fff;border-top-left-radius:calc(4px*var(--u))}}
.b.me,.b.ai{{align-self:flex-end;background:{MINT};border-top-right-radius:calc(4px*var(--u))}}
.b .tm{{display:block;text-align:right;font:500 calc(12px*var(--u)) Figtree;color:#667781;margin-top:calc(3px*var(--u))}}
.b .tag{{display:inline-block;font:800 calc(11px*var(--u)) Figtree;letter-spacing:.06em;color:#fff;background:{LEAF};border-radius:calc(6px*var(--u));padding:calc(2px*var(--u)) calc(6px*var(--u));margin-right:calc(6px*var(--u))}}
.vn{{display:flex;align-items:center;gap:calc(10px*var(--u));min-width:calc(220px*var(--u))}}
.vn .pl{{width:0;height:0;border-left:calc(14px*var(--u)) solid {LEAF};border-top:calc(9px*var(--u)) solid transparent;border-bottom:calc(9px*var(--u)) solid transparent}}
.vn .wv{{flex:1;height:calc(26px*var(--u));background:repeating-linear-gradient(90deg,{LEAF} 0 calc(3px*var(--u)),transparent calc(3px*var(--u)) calc(6px*var(--u)));-webkit-mask:linear-gradient(0deg,#000 20%,transparent 21%,transparent 79%,#000 80%),radial-gradient(#000,#000);opacity:.75;clip-path:polygon(0 40%,5% 20%,10% 50%,15% 10%,20% 45%,25% 25%,30% 60%,35% 15%,40% 40%,45% 5%,50% 50%,55% 20%,60% 45%,65% 30%,70% 55%,75% 10%,80% 40%,85% 25%,90% 50%,95% 30%,100% 45%,100% 100%,0 100%)}}
.vn .d{{font:600 calc(13px*var(--u)) Figtree;color:#667781}}
.typing{{align-self:flex-start;background:#fff;border-radius:calc(16px*var(--u));padding:calc(12px*var(--u)) calc(16px*var(--u));display:flex;gap:calc(6px*var(--u))}}
.typing i{{width:calc(8px*var(--u));height:calc(8px*var(--u));border-radius:50%;background:#9aa7a1;display:block}}
.inp{{position:relative;z-index:2;display:flex;gap:calc(8px*var(--u));padding:calc(8px*var(--u)) calc(10px*var(--u)) calc(20px*var(--u))}}
.inp .f{{flex:1;background:#fff;border-radius:999px;height:calc(44px*var(--u));font:500 calc(16px*var(--u))/calc(44px*var(--u)) Figtree;color:#8696a0;padding-left:calc(16px*var(--u))}}
.inp .s{{width:calc(44px*var(--u));height:calc(44px*var(--u));border-radius:50%;background:{LEAF}}}
.pill{{display:inline-flex;align-items:center;gap:10px;border-radius:999px;font:700 22px Figtree;padding:10px 20px}}
"""


def bubble(m, extra_style=""):
    kind = m.get("from", "them")
    tag = '<span class="tag">AI</span>' if kind == "ai" else ""
    if m.get("voice"):
        body = f'<span class="vn"><span class="pl"></span><span class="wv"></span><span class="d">{e(m.get("voice"))}</span></span>'
    else:
        body = tag + e(m.get("text", ""))
    tm = f'<span class="tm">{e(m.get("time", ""))}{" ✓✓" if kind != "them" else ""}</span>' if m.get("time") else ""
    return f'<div class="b {kind}" style="{extra_style}">{body}{tm}</div>'


def phone(chat, x, y, u=1.0, msg_style=None, typing_style=None, rot=0, h=860):
    """chat = {"name": "...", "status": "online", "messages": [...]}. msg_style(i) -> extra CSS per bubble (video animations)."""
    name = chat.get("name", "Customer")
    msgs = "".join(bubble(m, msg_style(i) if msg_style else "") for i, m in enumerate(chat.get("messages", [])))
    typing = f'<div class="typing" style="{typing_style}"><i></i><i></i><i></i></div>' if typing_style else ""
    return f"""<div class="phone" style="--u:{u};--h:{h}px;left:{x}px;top:{y}px;transform:rotate({rot}deg)"><div class="scr">
<div class="bar"><div class="av">{e(name[:1])}</div><div><div class="bn">{e(name)}</div><div class="bs">{e(chat.get('status', 'online'))}</div></div></div>
<div class="msgs">{typing}{msgs}</div>
<div class="inp"><div class="f">Message</div><div class="s"></div></div></div></div>"""

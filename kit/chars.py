"""Flat vector characters and sets for WhatsEaze story reels and carousels (pure SVG, no paid tools).
person(...) returns an SVG <svg> of a waist-up person (viewBox 0 0 300 460) whose mood can change over time.
Moods: happy, neutral, sad, shock, worried, smug. Hair: short, long, bun, hijab, curly, bald, beard (combine: "short+beard").
Moods over time are given as [(t, mood), ...] in seconds of the whole video, plus the visible interval end."""

SKINS = {"light": "#F6D2B8", "tan": "#E2AE84", "brown": "#B9784F", "deep": "#7E4E33"}


def _vis(a, b):
    """CSS for an element visible only between a and b seconds (base opacity 0)."""
    if b <= a: return "opacity:0;"
    return f"opacity:0;animation:vis {b - a:.3f}s linear {a:.3f}s 1 none;"


def _face(mood, ink="#2B2522"):
    m = {
        "happy": f'<path d="M122 200 Q150 228 178 200" stroke="{ink}" stroke-width="7" fill="#fff" stroke-linecap="round"/>'
                 f'<path d="M112 140 q14 -10 28 0 M160 140 q14 -10 28 0" stroke="{ink}" stroke-width="6" fill="none" stroke-linecap="round"/>',
        "neutral": f'<path d="M130 206 L170 206" stroke="{ink}" stroke-width="7" stroke-linecap="round"/>'
                   f'<path d="M112 138 L140 136 M160 136 L188 138" stroke="{ink}" stroke-width="6" stroke-linecap="round"/>',
        "sad": f'<path d="M128 214 Q150 196 172 214" stroke="{ink}" stroke-width="7" fill="none" stroke-linecap="round"/>'
               f'<path d="M112 132 L140 140 M160 140 L188 132" stroke="{ink}" stroke-width="6" stroke-linecap="round"/>',
        "worried": f'<path d="M130 210 q10 -8 20 0 q10 8 20 0" stroke="{ink}" stroke-width="6" fill="none" stroke-linecap="round"/>'
                   f'<path d="M112 136 L140 128 M160 128 L188 136" stroke="{ink}" stroke-width="6" stroke-linecap="round"/>',
        "shock": f'<ellipse cx="150" cy="208" rx="14" ry="18" fill="{ink}"/>'
                 f'<path d="M112 126 q14 -12 28 -2 M160 124 q14 -10 28 2" stroke="{ink}" stroke-width="6" fill="none" stroke-linecap="round"/>',
        "smug": f'<path d="M128 204 Q156 220 176 198" stroke="{ink}" stroke-width="7" fill="none" stroke-linecap="round"/>'
                f'<path d="M112 138 L140 138 M160 132 L188 128" stroke="{ink}" stroke-width="6" stroke-linecap="round"/>',
    }
    return m.get(mood, m["neutral"])


def _hair(style, col, skin):
    back, front, extra = "", "", ""
    for s in style.split("+"):
        if s == "short":
            front += f'<path d="M78 160 Q70 82 150 78 Q232 82 222 160 Q214 116 150 110 Q96 112 78 160Z" fill="{col}"/>'
        elif s == "long":
            back += f'<path d="M70 150 Q66 70 150 66 Q234 70 230 150 L240 330 Q150 350 60 330Z" fill="{col}"/>'
            front += f'<path d="M80 150 Q84 86 150 84 Q218 86 220 150 Q196 112 150 108 Q104 112 80 150Z" fill="{col}"/>'
        elif s == "bun":
            back += f'<circle cx="150" cy="70" r="34" fill="{col}"/>'
            front += f'<path d="M80 154 Q80 86 150 84 Q220 86 220 154 Q200 112 150 110 Q100 112 80 154Z" fill="{col}"/>'
        elif s == "curly":
            front += "".join(f'<circle cx="{x}" cy="{y}" r="26" fill="{col}"/>' for x, y in
                             [(92, 130), (110, 100), (140, 86), (172, 88), (200, 104), (212, 134), (96, 160), (206, 160)])
        elif s == "hijab":
            back += f'<path d="M62 170 Q60 62 150 58 Q240 62 238 170 L258 360 Q150 392 42 360Z" fill="{col}"/>'
            extra += f'<path d="M84 150 Q86 96 150 94 Q214 96 216 150" stroke="{col}" stroke-width="16" fill="none"/>'
        elif s == "beard":
            extra += f'<path d="M86 180 Q92 262 150 266 Q208 262 214 180 Q200 236 150 238 Q100 236 86 180Z" fill="{col}"/>'
        elif s == "bald":
            pass
    return back, front, extra


def person(pid, t_moods, t_end, skin="tan", hair="short", hair_col="#2B1D16", top="#2F80ED", pose="idle",
           phone_buzz=None, scale=1.0, flip=False, apron=None, glasses=False):
    """pid: unique id. t_moods: [(t, mood)], sorted. t_end: end of visibility (moods last until then).
    pose: idle | phone (holds a phone up) | wave. phone_buzz: [(a, b)] intervals when the phone vibrates."""
    sk = SKINS.get(skin, skin)
    back, front, extra = _hair(hair, hair_col, sk)
    moods = ""
    for i, (t, m) in enumerate(t_moods):
        b = t_moods[i + 1][0] if i + 1 < len(t_moods) else t_end
        moods += f'<g style="{_vis(t, b)}">{_face(m)}</g>'
    eyes = ('<g class="blink" style="transform-origin:150px 168px">'
            '<ellipse cx="126" cy="168" rx="9" ry="12" fill="#2B2522"/><ellipse cx="174" cy="168" rx="9" ry="12" fill="#2B2522"/>'
            '<circle cx="129" cy="164" r="3" fill="#fff"/><circle cx="177" cy="164" r="3" fill="#fff"/></g>')
    if glasses:
        eyes += '<g stroke="#2B2522" stroke-width="5" fill="none"><circle cx="126" cy="168" r="22"/><circle cx="174" cy="168" r="22"/><path d="M148 166 L152 166"/></g>'
    arm_phone = ""
    if pose == "phone":
        buzz = ""
        if phone_buzz:
            buzz = "".join(f'<g style="{_vis(a, b)}"><path d="M196 236 l-14 -10 M196 300 l-14 10 M276 236 l14 -10 M276 300 l14 10" stroke="#FFD45C" stroke-width="6" stroke-linecap="round"/></g>' for a, b in phone_buzz)
        arm_phone = (f'<path d="M232 330 Q262 300 246 262" stroke="{top}" stroke-width="46" fill="none" stroke-linecap="round"/>'
                     f'<g class="{"buzz" if phone_buzz else ""}"><rect x="208" y="218" width="58" height="104" rx="12" fill="#1E2B26"/>'
                     f'<rect x="214" y="228" width="46" height="80" rx="6" fill="#7DF0C2"/>'
                     f'<rect x="220" y="240" width="30" height="8" rx="4" fill="#fff"/><rect x="220" y="256" width="22" height="8" rx="4" fill="#fff"/></g>'
                     f'<circle cx="240" cy="300" r="22" fill="{sk}"/>{buzz}')
    elif pose == "wave":
        arm_phone = (f'<g class="wave" style="transform-origin:240px 330px"><path d="M236 330 Q286 270 262 200" stroke="{top}" stroke-width="44" fill="none" stroke-linecap="round"/>'
                     f'<circle cx="262" cy="190" r="24" fill="{sk}"/></g>')
    ap = f'<path d="M112 330 L188 330 L196 460 L104 460Z" fill="{apron}"/><path d="M118 330 L100 300 M182 330 L200 300" stroke="{apron}" stroke-width="8"/>' if apron else ""
    tr = f"scale(-1,1) translate(-300,0)" if flip else ""
    return f'''<svg viewBox="0 0 300 460" width="{int(300 * scale)}" height="{int(460 * scale)}" style="overflow:visible">
<g transform="{tr}"><g class="breathe" style="transform-origin:150px 460px">
{back}
<path d="M40 460 Q40 318 150 312 Q260 318 260 460Z" fill="{top}"/>{ap}
<rect x="128" y="240" width="44" height="80" rx="20" fill="{sk}"/>
<g class="bob" style="transform-origin:150px 260px">
<ellipse cx="150" cy="170" rx="72" ry="84" fill="{sk}"/>
<ellipse cx="78" cy="176" rx="12" ry="18" fill="{sk}"/><ellipse cx="222" cy="176" rx="12" ry="18" fill="{sk}"/>
{front}{eyes}
<circle cx="106" cy="196" r="12" fill="#F08A7E" opacity=".35"/><circle cx="194" cy="196" r="12" fill="#F08A7E" opacity=".35"/>
{extra}{moods}
</g>{arm_phone}</g></g></svg>'''


def setting(kind, w, h, night=False):
    """Background set as an SVG of size w x h. kind: shop, home, clinic, salon, cafe, office, plain."""
    sky = "#1B2A4A" if night else "#CFEFFF"
    wall = {"shop": "#FFE9D6", "home": "#E9E4FF" if not night else "#3A3463", "clinic": "#E3F6F1", "salon": "#FFE3EE",
            "cafe": "#F6E6D2", "office": "#E8EEF6", "plain": "#E9F7F1"}.get(kind, "#E9F7F1")
    floor = {"home": "#C9B79C" if not night else "#5B4E46"}.get(kind, "#D9C2A3")
    s = f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{wall}"/>'
    s += f'<rect y="{h * .78:.0f}" width="{w}" height="{h * .22:.0f}" fill="{floor}"/>'
    wx = w * .58
    s += (f'<rect x="{wx:.0f}" y="{h * .1:.0f}" width="{w * .32:.0f}" height="{h * .3:.0f}" rx="14" fill="{sky}" stroke="#fff" stroke-width="12"/>'
          f'<path d="M{wx + w * .16:.0f} {h * .1:.0f} V{h * .4:.0f}" stroke="#fff" stroke-width="8"/>')
    if night:
        s += f'<circle cx="{wx + w * .25:.0f}" cy="{h * .18:.0f}" r="22" fill="#FFF4C2"/>' + "".join(
            f'<circle cx="{wx + w * x:.0f}" cy="{h * y:.0f}" r="3" fill="#fff"/>' for x, y in [(.05, .15), (.1, .3), (.2, .33), (.28, .3)])
    if kind == "shop":
        for i in range(3):
            y = h * (.14 + i * .11)
            s += f'<rect x="{w * .06:.0f}" y="{y:.0f}" width="{w * .4:.0f}" height="10" fill="#B58863"/>'
            for j in range(4):
                c = ["#FF8FB1", "#FFD45C", "#7DD3FC", "#A3E635"][(i + j) % 4]
                s += f'<rect x="{w * .08 + j * w * .09:.0f}" y="{y - 44:.0f}" width="{w * .06:.0f}" height="44" rx="8" fill="{c}"/>'
        s += f'<rect x="0" y="{h * .62:.0f}" width="{w}" height="{h * .2:.0f}" fill="#C98F5E"/><rect x="0" y="{h * .62:.0f}" width="{w}" height="16" fill="#A86E40"/>'
    elif kind == "home":
        s += (f'<rect x="{w * .04:.0f}" y="{h * .5:.0f}" width="{w * .62:.0f}" height="{h * .24:.0f}" rx="40" fill="#6C8CF5"/>'
              f'<rect x="{w * .02:.0f}" y="{h * .58:.0f}" width="{w * .66:.0f}" height="{h * .2:.0f}" rx="30" fill="#5876E0"/>'
              f'<path d="M{w * .8:.0f} {h * .78:.0f} V{h * .5:.0f}" stroke="#444" stroke-width="8"/>'
              f'<path d="M{w * .74:.0f} {h * .5:.0f} L{w * .86:.0f} {h * .5:.0f} L{w * .83:.0f} {h * .42:.0f} L{w * .77:.0f} {h * .42:.0f}Z" fill="#FFD45C"/>')
    elif kind in ("clinic", "office"):
        s += f'<rect x="0" y="{h * .64:.0f}" width="{w}" height="{h * .18:.0f}" fill="#FFFFFF"/><rect x="0" y="{h * .64:.0f}" width="{w}" height="14" fill="#B8C7D9"/>'
        if kind == "clinic":
            s += f'<g transform="translate({w * .2:.0f},{h * .2:.0f})"><rect x="-20" y="-60" width="40" height="120" fill="#22C55E"/><rect x="-60" y="-20" width="120" height="40" fill="#22C55E"/></g>'
        else:
            s += f'<rect x="{w * .08:.0f}" y="{h * .12:.0f}" width="{w * .34:.0f}" height="{h * .22:.0f}" rx="12" fill="#fff"/>' + "".join(
                f'<rect x="{w * .11 + i * w * .07:.0f}" y="{h * (.3 - .03 * i):.0f}" width="{w * .045:.0f}" height="{h * (.02 + .03 * i):.0f}" fill="#0B7A55"/>' for i in range(4))
    elif kind == "salon":
        s += (f'<ellipse cx="{w * .25:.0f}" cy="{h * .28:.0f}" rx="{w * .14:.0f}" ry="{h * .16:.0f}" fill="#fff" stroke="#E8B4C8" stroke-width="14"/>'
              f'<rect x="0" y="{h * .64:.0f}" width="{w}" height="{h * .18:.0f}" fill="#F3B6CC"/>')
    elif kind == "cafe":
        s += (f'<rect x="{w * .06:.0f}" y="{h * .12:.0f}" width="{w * .4:.0f}" height="{h * .2:.0f}" rx="10" fill="#2E2A27"/>'
              + "".join(f'<rect x="{w * .09:.0f}" y="{h * (.15 + i * .045):.0f}" width="{w * (.3 - i * .05):.0f}" height="12" rx="6" fill="#F6E6D2"/>' for i in range(3))
              + f'<rect x="0" y="{h * .64:.0f}" width="{w}" height="{h * .18:.0f}" fill="#8B5E3C"/>')
    return s + "</svg>"


CHAR_CSS = """
@keyframes vis{0%,100%{opacity:1}}
@keyframes blink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}
@keyframes breathe{0%,100%{transform:scale(1,1)}50%{transform:scale(1.012,1.02)}}
@keyframes bob{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}
@keyframes buzz{0%,100%{transform:translate(0,0)}25%{transform:translate(-4px,2px)}75%{transform:translate(4px,-2px)}}
@keyframes wave{0%,100%{transform:rotate(0)}50%{transform:rotate(-16deg)}}
.blink{animation:blink 3.4s linear infinite}
.breathe{animation:breathe 2.6s ease-in-out infinite}
.bob{animation:bob 3.2s ease-in-out infinite}
.buzz{animation:buzz .12s linear infinite}
.wave{animation:wave .7s ease-in-out infinite}
"""

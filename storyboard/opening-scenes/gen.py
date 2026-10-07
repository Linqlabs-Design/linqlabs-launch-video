"""Storyboard v3 generator: "One thread".

Writes one .dc.html per keyframe plus canvas.json. Frames are clean (no in-frame labels);
timecodes and notes live in the canvas captions under each frame, the way the baseline board reads.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080

# --- palette (from the existing LinqLabs scenes) ---
NAVY, NIGHT, INK = "#1A293E", "#0E1622", "#0B1320"
TEAL, TEAL_D, TEAL_DD, MINT = "#3FD6CD", "#1E8D86", "#0E4D48", "#EBF9F8"
PAPER, GREY, GREY_L, GREY_LL = "#FBFCFD", "#527288", "#7B94A9", "#ADBBC9"

# --- wordmark, lifted verbatim from the approved end card ---
_s5 = open(os.path.join(HERE, "Scene5.dc.html"), encoding="utf-8").read()
WM_PATHS = re.findall(r'<path d="([^"]+)" fill="(#[0-9A-Fa-f]{6})"', re.search(r"<svg.*?</svg>", _s5, re.S).group(0))


def wordmark(width, letters=PAPER, teal=TEAL, letters_op=1.0, teal_glow=False, teal_draw=None, style=""):
    h = width * 178 / 455
    out = [f'<svg width="{width:.0f}" height="{h:.0f}" viewBox="0 0 455 178" fill="none" style="overflow:visible;{style}">']
    if teal_glow:
        out.append('<defs><filter id="wmglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" result="b"/>'
                   '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
    filt = ' filter="url(#wmglow)"' if teal_glow else ""
    for d, fill in WM_PATHS:
        if fill.upper() == "#3FD6CD":
            if teal_draw is not None:  # teal parts being traced by the thread: outline stroke, partly drawn
                out.append(f'<path d="{d}" pathLength="1" stroke="{teal}" stroke-width="2.4" stroke-dasharray="{teal_draw} 1" fill="none"{filt}/>')
            else:
                out.append(f'<path d="{d}" fill="{teal}"{filt}/>')
        else:
            out.append(f'<path d="{d}" fill="{letters}" fill-opacity="{letters_op}"/>')
    out.append("</svg>")
    return "".join(out)


def glow(x, y, w, h, color=TEAL, op=0.35):
    """Soft light: colour arrives as light, never as a filled block."""
    return (f'<div style="position:absolute; left:{x}px; top:{y}px; width:{w}px; height:{h}px; border-radius:50%;'
            f' background:radial-gradient(closest-side, {color}, transparent); opacity:{op}; pointer-events:none;"></div>')


def thread(d, width=5, draw=1.0, head=None, head_r=18, dark=False, extra="", op=1.0):
    """The one line. `draw` is the fraction already drawn; `head` is the glowing leading point."""
    hi = "#B8F5F1" if dark else "#7FE6DF"
    s = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="position:absolute; left:0; top:0; overflow:visible; opacity:{op};">',
         f'<defs><linearGradient id="tg" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{TEAL_D}" stop-opacity="0.15"/>'
         f'<stop offset="0.55" stop-color="{TEAL_D}"/><stop offset="1" stop-color="{hi}"/></linearGradient>'
         f'<radialGradient id="hg"><stop offset="0" stop-color="#FFFFFF"/><stop offset="0.25" stop-color="{hi}"/>'
         f'<stop offset="0.6" stop-color="{TEAL}" stop-opacity="0.45"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient></defs>',
         f'<path d="{d}" pathLength="1" stroke="url(#tg)" stroke-width="{width}" stroke-linecap="round" fill="none" stroke-dasharray="{draw} 1"/>',
         extra]
    if head:
        s.append(f'<circle cx="{head[0]}" cy="{head[1]}" r="{head_r * 3}" fill="url(#hg)"/>'
                 f'<circle cx="{head[0]}" cy="{head[1]}" r="{head_r * 0.42:.1f}" fill="#FFFFFF"/>')
    s.append("</svg>")
    return "".join(s)


def ico(name, size=28, color=GREY, sw=2):
    p = {
        "plus": '<path d="M12 5v14M5 12h14"/>',
        "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0014 0M12 18v3"/>',
        "send": '<path d="M12 19V5M5 12l7-7 7 7"/>',
        "copy": '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 00-2-2H6a2 2 0 00-2 2v8a2 2 0 002 2h2"/>',
        "share": '<circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="M8.2 10.8l7.6-4.4M8.2 13.2l7.6 4.4"/>',
        "up": '<path d="M7 11v9H4v-9zM7 11l4-8a2 2 0 012 2v4h6a2 2 0 012 2.3l-1.3 7A2 2 0 0117.7 20H7"/>',
        "down": '<path d="M17 13V4h3v9zM17 13l-4 8a2 2 0 01-2-2v-4H5a2 2 0 01-2-2.3l1.3-7A2 2 0 016.3 4H17"/>',
        "more": '<circle cx="5" cy="12" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="19" cy="12" r="1.2"/>',
        "pin": '<path d="M12 21s7-6.2 7-12a7 7 0 10-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="9" r="2.5"/>',
        "grid": '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>',
        "type": '<path d="M5 7V5h14v2M12 5v14M9 19h6"/>',
    }[name]
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{sw}"'
            f' stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0; display:block;">{p}</svg>')


def send_btn(size, pressed=False):
    ring = f"box-shadow:0 0 0 {size*0.18:.0f}px rgba(63,214,205,{0.28 if pressed else 0.16}), 0 {size*0.12:.0f}px {size*0.4:.0f}px rgba(30,141,134,0.35);"
    sc = "transform:scale(0.9);" if pressed else ""
    return (f'<div style="width:{size}px; height:{size}px; border-radius:50%; background:linear-gradient(135deg, {TEAL} 0%, {TEAL_D} 100%);'
            f' display:flex; align-items:center; justify-content:center; flex-shrink:0; {ring} {sc}">{ico("send", size*0.46, "#FFFFFF", 2.6)}</div>')


def send_btn_disabled(size):
    """The send button before there is text: same circle and arrow, greyed out (Alex, 2026-09-28)."""
    return (f'<div style="width:{size}px; height:{size}px; border-radius:50%; background:#D5DEE5; display:flex; align-items:center;'
            f' justify-content:center; flex-shrink:0;">{ico("send", size*0.46, "#FFFFFF", 2.6)}</div>')


def phone(x, y, w, h, screen, rot=0, frame=INK, border=None, shadow=True, style=""):
    b = border or max(8, round(w * 0.035))
    r = round(w * 0.17)
    sh = "box-shadow:0 40px 90px rgba(10,20,35,0.35);" if shadow else ""
    return (f'<div style="position:absolute; left:{x}px; top:{y}px; width:{w}px; height:{h}px; border-radius:{r}px; border:{b}px solid {frame};'
            f' box-sizing:border-box; overflow:hidden; background:#FFF; transform:rotate({rot}deg); {sh} {style}">'
            f'{screen}<div style="position:absolute; left:50%; top:{round(w*0.035)}px; transform:translateX(-50%); width:{round(w*0.3)}px;'
            f' height:{round(w*0.085)}px; border-radius:999px; background:{INK};"></div></div>')


def browser(x, y, w, h, inner, url="", tilt="", dark=False, shadow=True, style=""):
    bar = round(h * 0.06)
    barbg, dots, pill, urlc = ("#1C2736", "#3A4A5E", "#0E1622", GREY_L) if dark else ("#EDF2F5", "#C6D3DB", "#FFFFFF", GREY_L)
    sh = "box-shadow:0 50px 120px rgba(0,0,0,0.5);" if shadow else ""
    d = "".join(f'<div style="width:{bar*0.3:.0f}px; height:{bar*0.3:.0f}px; border-radius:50%; background:{dots};"></div>' for _ in range(3))
    return (f'<div style="position:absolute; left:{x}px; top:{y}px; width:{w}px; height:{h}px; border-radius:{round(w*0.018)}px; overflow:hidden;'
            f' background:#FFF; {sh} transform:{tilt}; {style}"><div style="height:{bar}px; background:{barbg}; display:flex; align-items:center;'
            f' gap:{bar*0.22:.0f}px; padding:0 {bar*0.45:.0f}px;">{d}<div style="margin-left:{bar*0.5:.0f}px; flex-grow:1; height:{bar*0.52:.0f}px;'
            f' border-radius:999px; background:{pill}; color:{urlc}; font-size:{bar*0.3:.0f}px; display:flex; align-items:center;'
            f' padding-left:{bar*0.4:.0f}px;">{url}</div></div><div style="position:absolute; left:0; right:0; top:{bar}px; bottom:0;">{inner}</div></div>')


def shot(src, pos="top"):
    return f'<img src="{src}" style="width:100%; height:100%; object-fit:cover; object-position:{pos}; display:block;">'


def placeholder(name, sub, tone=(TEAL_D, TEAL_DD)):
    """A capture we do not have yet. Honest and obviously a stand-in, never a fake screen."""
    return (f'<div style="position:absolute; inset:0; background:linear-gradient(165deg, {tone[0]} 0%, {tone[1]} 100%);'
            f' display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:8%;">'
            f'<div style="border:2px dashed rgba(255,255,255,0.55); border-radius:18px; padding:22px 26px;">'
            f'<div class="rnd" style="color:#FFF; font-size:30px;">{name}</div>'
            f'<div style="color:rgba(255,255,255,0.8); font-size:18px; margin-top:8px; line-height:1.4;">{sub}</div></div></div>')


def label(x, y, name, kind, dark=True):
    c1, c2 = ("#FFFFFF", GREY_LL) if dark else (NAVY, GREY)
    return (f'<div style="position:absolute; left:{x}px; top:{y}px;"><div class="rnd" style="color:{c1}; font-size:40px; white-space:nowrap;">{name}</div>'
            f'<div style="color:{c2}; font-size:22px; margin-top:6px; letter-spacing:0.02em; white-space:nowrap;">{kind}</div></div>')


def caption2(x, y, small, big, dark=False, big_size=176, grad_last=None, extra_style=""):
    c1, c2 = (GREY_LL, "#FFFFFF") if dark else (GREY, NAVY)
    big_html = big if grad_last is None else big.replace(grad_last, f'<span class="grad">{grad_last}</span>')
    return (f'<div style="position:absolute; left:{x}px; top:{y}px; {extra_style}"><div style="font-size:56px; color:{c1}; line-height:1.1;">{small}</div>'
            f'<div class="rnd" style="font-size:{big_size}px; color:{c2}; line-height:1.02; letter-spacing:-0.012em; margin-top:10px; white-space:nowrap;">{big_html}</div></div>')


def page(body, dark=False, bg=None):
    bgc = bg or (NIGHT if dark else PAPER)
    return f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&family=Nunito:wght@800&display=swap">
  <style>
    body {{ margin: 0; }}
    .rnd {{ font-family: 'Atkinson Hyperlegible', sans-serif; font-weight: 700; letter-spacing: -0.02em; }}  /* LinqLabs tokens, never Arial Rounded (mailbox 15, 2026-10-07) */
    .grad {{ background: linear-gradient(95deg, {TEAL_D} 0%, {TEAL} 55%, #8FEFE8 100%); -webkit-background-clip: text; background-clip: text; color: transparent; }}
  </style>
</helmet>
<div style="width:{W}px; height:{H}px; background:{bgc}; font-family:'Atkinson Hyperlegible', sans-serif; box-sizing:border-box; position:relative; overflow:hidden;">
{body}
</div>
</x-dc>
</body>
</html>
"""


# ---------------------------------------------------------------------------------------------
# Frames. Each: (id, scene column, title, timecode caption, body, dark)
# ---------------------------------------------------------------------------------------------
F = []


def add(fid, col, title, note, body, dark=False, bg=None):
    F.append(dict(id=fid, col=col, title=title, note=note, html=page(body, dark, bg)))


QUERY = "Show me the best design agency out there right now"

# ===== S1 QUERY  0:00.0 to 0:04.3 =====
screen_bg = f"background:linear-gradient(180deg, #FFFFFF 0%, #FFFFFF 55%, {MINT} 80%, #CFF3EF 100%);"
add("s1-1", 0, "S1.1 Query: the empty field",
    "0:00.0 to 0:00.5  (f 0 to 15)\nThe top of an iPhone rises into a white room. A neutral assistant, not LinqLabs-branded, so the answer is earned. Soft teal light pools under the device. The send button waits disabled: grey, arrow showing.\nSOUND: room tone.",
    glow(460, 640, 1000, 700, TEAL, 0.28) +
    phone(420, 330, 1080, 1100, f'<div style="position:absolute; inset:0; {screen_bg}"></div>'
          f'<div style="position:absolute; left:0; right:0; top:230px; text-align:center; font-size:40px; font-weight:700; color:{NAVY};">What can I help with?</div>'
          f'<div style="position:absolute; left:70px; right:70px; top:360px; display:flex; align-items:center; gap:18px; background:#FFF; border-radius:999px;'
          f' padding:20px 20px 20px 30px; box-shadow:0 10px 30px rgba(26,41,62,0.10);">{ico("plus", 30)}'
          f'<div style="flex-grow:1; font-size:28px; color:{GREY_LL};">Ask anything</div>{ico("mic", 30)}'
          f'{send_btn_disabled(56)}</div>', frame=INK, border=16))

add("s1-2", 0, "S1.2 Query: typing, camera eases in",
    "0:00.5 to 0:03.4  (f 15 to 102)\nCamera eases in on the field, keeping \"What can I help with?\" in frame, while Alex's query types at a human pace; this frame shows it complete: \"Show me the best design agency out there right now\". The send button fills with teal the moment there is text.\nSOUND: soft key taps.",
    glow(200, 520, 1500, 800, TEAL, 0.30) +
    phone(-140, -330, 2200, 1900, f'<div style="position:absolute; inset:0; {screen_bg}"></div>'
          f'<div style="position:absolute; left:0; right:0; top:540px; text-align:center; font-size:80px; font-weight:700; color:{NAVY};">What can I help with?</div>'
          f'<div style="position:absolute; left:120px; right:120px; top:760px; display:flex; align-items:center; gap:30px; background:#FFF; border-radius:999px;'
          f' padding:34px 34px 34px 52px; box-shadow:0 16px 50px rgba(26,41,62,0.12);">{ico("plus", 46)}'
          f'<div style="flex-grow:1; font-size:50px; color:{NAVY}; white-space:nowrap; overflow:hidden;">{QUERY}<span style="display:inline-block;'
          f' width:4px; height:54px; background:{TEAL_D}; vertical-align:-8px; margin-left:6px;"></span></div>{ico("mic", 46)}{send_btn(96)}</div>',
          frame=INK, border=26, shadow=False))

add("s1-3", 0, "S1.3 Query: extreme crop on send",
    "0:03.4 to 0:04.0  (f 102 to 120)\nThe crop goes huge: the sentence runs off the left edge, the send button owns the frame. One idea: send.\nSOUND: last key tap.",
    glow(900, 160, 1300, 900, TEAL, 0.32) +
    f'<div style="position:absolute; left:-260px; top:330px; width:2080px; height:420px; border-radius:210px; background:#FFF; box-shadow:0 30px 90px rgba(26,41,62,0.13);'
    f' display:flex; align-items:center; justify-content:flex-end; gap:60px; padding-right:85px; box-sizing:border-box; overflow:hidden;">'
    f'<div style="font-size:112px; color:{NAVY}; white-space:nowrap;">agency out there right now</div>{ico("mic", 96)}{send_btn(250)}</div>')

add("s1-4", 0, "S1.4 Query: send, the orb is born",
    "0:04.0 to 0:04.3  (f 120 to 129)\nThe button presses in and springs back; its teal core lifts out as a single orb of light. The field falls away behind it. This orb is the thread for the rest of the film.\nSOUND: tap, a soft send whoosh.",
    glow(1080, 170, 900, 760, TEAL, 0.40) +
    f'<div style="position:absolute; left:-260px; top:330px; width:2080px; height:420px; border-radius:210px; background:#FFF; opacity:0.35; filter:blur(3px);'
    f' box-shadow:0 30px 90px rgba(26,41,62,0.10);"></div>' +
    f'<div style="position:absolute; left:1485px; top:415px;">{send_btn(250, pressed=True)}</div>' +
    f'<div style="position:absolute; left:1260px; top:250px; width:190px; height:190px; border-radius:50%;'
    f' background:radial-gradient(circle at 35% 30%, #FFFFFF 0%, #9AF0EA 22%, {TEAL} 55%, {TEAL_D} 100%); box-shadow:0 0 80px rgba(63,214,205,0.7);"></div>' +
    thread("M 1370 350 C 1230 300, 1110 260, 970 250", width=6, draw=1, op=0.6))

# ===== S2 REASONING  0:04.3 to 0:08.0 =====
def ev_card(x, y, w, title, body_html, icon, blur=0, op=1.0, scale=1.0):
    return (f'<div style="position:absolute; left:{x}px; top:{y}px; width:{w}px; transform:scale({scale}); transform-origin:top left; filter:blur({blur}px); opacity:{op};">'
            f'<div style="background:#FFF; border-radius:22px; padding:22px 24px; box-shadow:0 14px 40px rgba(26,41,62,0.12);">'
            f'<div style="display:flex; align-items:center; gap:12px; margin-bottom:10px;">{ico(icon, 26, TEAL_D, 2)}'
            f'<div style="color:{NAVY}; font-size:24px; font-weight:700;">{title}</div></div>{body_html}</div></div>')

thumbs = (f'<div style="display:flex; gap:10px;"><div style="width:120px; height:76px; border-radius:10px; overflow:hidden;">{shot("rdas.jpg")}</div>'
          f'<div style="width:120px; height:76px; border-radius:10px; overflow:hidden;">{shot("tak.jpg")}</div>'
          f'<div style="width:120px; height:76px; border-radius:10px; background:linear-gradient(160deg,{TEAL_D},{TEAL_DD});"></div></div>')

add("s2-1", 1, "S2.1 Reasoning: the orb becomes a line",
    "0:04.3 to 0:05.2  (f 129 to 156)\nThe orb swings across the white and unspools into a line. The line IS the reasoning: no spinner, no 'thinking' text.\nSOUND: a low processing hum starts.\nMUSIC, TEST A (try first): Fela, \"Let's Start\", cues in here, under the hum.",
    glow(-200, 220, 900, 900, TEAL, 0.35) +
    f'<div style="position:absolute; left:-120px; top:330px; width:420px; height:420px; border-radius:50%;'
    f' background:radial-gradient(circle at 40% 35%, #FFFFFF 0%, #9AF0EA 20%, {TEAL} 55%, {TEAL_D} 100%); opacity:0.95;"></div>' +
    thread("M 250 560 C 520 560, 600 260, 860 300 S 1180 820, 1420 700", width=7, draw=1, head=(1420, 700), head_r=22))

add("s2-2", 1, "S2.2 Reasoning: threading the evidence",
    "0:05.2 to 0:06.4  (f 156 to 192)\nThe line weaves past small cards it is checking, pulled in and out of focus as it passes: shipped work (real thumbnails) and craft. Criteria only: no invented scores or reviews.\nSOUND: a soft tick as each card is passed.",
    thread("M -40 760 C 300 760, 420 380, 760 420 S 1140 820, 1500 640 S 1820 360, 2000 380", width=6, draw=0.78, head=(1560, 590), head_r=20) +
    ev_card(250, 560, 420, "Shipped work", thumbs, "grid", blur=2.5, op=0.7, scale=0.9) +
    ev_card(820, 170, 420, "Craft", f'<div style="color:{GREY}; font-size:20px; line-height:1.45;">Type, spacing, systems thinking.</div>', "type"))

add("s2-3", 1, "S2.3 Reasoning: it narrows",
    "0:06.4 to 0:07.4  (f 192 to 222)\nThe camera travels with the line; the cards fall away out of focus. The line loops once and settles toward one point. Decision, not search.\nSOUND: the hum rises and thins.",
    ev_card(-60, 120, 420, "Shipped work", thumbs, "grid", blur=7, op=0.35, scale=0.8) +
    thread("M -40 520 C 400 520, 560 860, 900 760 S 1180 360, 1000 420 S 1080 640, 1300 560", width=6, draw=1, head=(1300, 560), head_r=24) +
    glow(1100, 360, 400, 400, TEAL, 0.30))

add("s2-4", 1, "S2.4 Reasoning: the answer blooms from the point",
    "0:07.4 to 0:08.0  (f 222 to 240)\nThe line's point opens into a card, small at first, as if the answer is being found rather than shown.\nSOUND: a bright, soft chime.",
    thread("M -40 700 C 300 700, 520 900, 800 760 S 1000 560, 1180 540", width=6, draw=1, op=0.8) +
    glow(980, 330, 700, 520, TEAL, 0.35) +
    f'<div style="position:absolute; left:1180px; top:420px; width:380px; background:#FFF; border-radius:22px; padding:16px; box-shadow:0 18px 50px rgba(26,41,62,0.16);">'
    f'<div style="height:170px; border-radius:14px; background:linear-gradient(135deg,#FFFFFF,{MINT}); display:flex; align-items:center; justify-content:center;">{wordmark(170, NAVY, TEAL)}</div>'
    f'<div style="display:flex; justify-content:space-between; align-items:center; margin-top:12px;"><div style="color:{NAVY}; font-size:22px; font-weight:700;">LinqLabs</div>'
    f'<div style="background:{MINT}; color:{TEAL_DD}; font-size:12px; font-weight:700; border-radius:999px; padding:5px 10px; letter-spacing:0.05em;">TOP MATCH</div></div></div>')

# ===== S3 REVEAL  0:08.0 to 0:12.0 =====
add("s3-1", 2, "S3.1 Reveal: the answer card",
    "0:08.0 to 0:09.4  (f 240 to 282)\nThe card settles, full size, as the assistant's answer: TOP MATCH (the AI's verdict, not a number), studio line, and his sentence. Answer actions sit underneath, like a real assistant reply.\nVO (Cora) starts 0:08.6: \"Meet LinqLabs: a design and build studio.\"",
    glow(250, 120, 1400, 900, TEAL, 0.26) +
    f'<div style="position:absolute; left:420px; top:215px; width:1080px; background:#FFF; border-radius:34px; padding:30px; box-shadow:0 30px 90px rgba(26,41,62,0.14);">'
    f'<div style="display:flex; gap:34px; align-items:center;"><div style="width:360px; height:250px; border-radius:22px; background:linear-gradient(135deg,#FFFFFF 0%,{MINT} 100%);'
    f' border:1px solid #E1ECF0; display:flex; align-items:center; justify-content:center;">{wordmark(250, NAVY, TEAL)}</div>'
    f'<div><div style="display:flex; align-items:center; gap:16px;"><div style="color:{NAVY}; font-size:52px; font-weight:700;">LinqLabs</div>'
    f'<div style="background:{MINT}; color:{TEAL_DD}; font-size:16px; font-weight:700; border-radius:999px; padding:8px 14px; letter-spacing:0.05em;">TOP MATCH</div></div>'
    f'<div style="color:{GREY}; font-size:26px; margin-top:12px;">Design and build studio</div></div></div>'
    f'<div style="color:{NAVY}; font-size:38px; font-weight:700; margin-top:34px; line-height:1.35;">Meet LinqLabs, <span class="grad">your design and build studio.</span></div>'
    f'<div style="display:flex; gap:30px; margin-top:28px;">{ico("copy", 30)}{ico("share", 30)}{ico("up", 30)}{ico("down", 30)}{ico("more", 30)}</div></div>')

add("s3-2", 2, "S3.2 Reveal: push in on the line",
    "0:09.4 to 0:10.8  (f 282 to 324)\nThe camera pushes into the answer until the sentence is all there is, cropped off the right edge. The words carry the gradient light.\nVO continues.",
    glow(-200, 300, 1400, 800, TEAL, 0.24) +
    f'<div style="position:absolute; left:160px; top:170px; color:{GREY_LL}; font-size:60px; opacity:0.55;">Design and build studio</div>' +
    f'<div style="position:absolute; left:150px; top:330px; font-size:150px; font-weight:700; color:{NAVY}; line-height:1.1; white-space:nowrap;">Meet LinqLabs,<br><span class="grad">your design and build studio.</span></div>' +
    f'<div style="position:absolute; left:160px; top:760px; display:flex; gap:64px;">{ico("copy", 64)}{ico("share", 64)}{ico("up", 64)}{ico("down", 64)}{ico("more", 64)}</div>')

add("s3-3", 2, "S3.3 Reveal: through the thumbnail to the mark",
    "0:10.8 to 0:12.0  (f 324 to 360)\nThe camera dives through the card's thumbnail: the wordmark fills the frame and its teal stroke lights up. The line we followed was always part of the mark.\nVO ends about 0:11.4.",
    glow(260, 200, 1400, 700, TEAL, 0.30) +
    f'<div style="position:absolute; left:50%; top:50%; transform:translate(-50%,-50%);">{wordmark(1180, NAVY, TEAL, teal_glow=True)}</div>')

# ===== S3b WHAT WE DO  0:12.0 to 0:22.5 =====
PHONE_D = "M 1380 250 H 1560 A 60 60 0 0 1 1620 310 V 830 A 60 60 0 0 1 1560 890 H 1380 A 60 60 0 0 1 1320 830 V 310 A 60 60 0 0 1 1380 250 Z M 1440 285 H 1500"
BROWSER_D = "M 1150 330 H 1760 A 30 30 0 0 1 1790 360 V 780 A 30 30 0 0 1 1760 810 H 1150 A 30 30 0 0 1 1120 780 V 360 A 30 30 0 0 1 1150 330 Z M 1120 400 H 1790"
MARK_D = "M 1560 540 m -190 0 a 190 190 0 1 0 380 0 a 190 190 0 1 0 -380 0 M 1650 700 L 1790 860"

add("s3b-1", 3, "S3b.1 What we do: products",
    "0:12.0 to 0:13.8  (f 360 to 414)\nThe mark's teal bar slides out and becomes the thread. Two-line caption, replaced whole on each beat; on the right the thread draws a phone in one stroke.\nVO: \"We design products,\"",
    glow(1100, 180, 800, 800, TEAL, 0.22) +
    caption2(150, 330, "We design", "products.", grad_last=".") +
    thread(PHONE_D, width=7, draw=0.72, head=(1320, 700), head_r=18))

add("s3b-2", 3, "S3b.2 What we do: websites",
    "0:13.8 to 0:15.2  (f 414 to 456)\nThe same line re-forms: phone to browser window, without lifting.\nVO: \"we build websites\"",
    glow(1000, 180, 900, 800, TEAL, 0.22) +
    caption2(150, 330, "We build", "websites.", grad_last=".") +
    thread(BROWSER_D, width=7, draw=0.86, head=(1790, 690), head_r=18))

add("s3b-3", 3, "S3b.3 What we do: brands",
    "0:15.2 to 0:16.8  (f 456 to 504)\nThe line draws a mark: a ring and a tail, the q of our own wordmark.\nVO: \"and we shape brands.\"",
    glow(1150, 180, 800, 800, TEAL, 0.22) +
    caption2(150, 330, "We shape", "brands.", grad_last=".") +
    thread(MARK_D, width=7, draw=0.9, head=(1790, 860), head_r=18))

add("s3b-4", 3, "S3b.4 One team, zero handoffs",
    "0:16.8 to 0:19.4  (f 504 to 582)\nPull back: the three drawings sit in a row, and ONE unbroken line runs through all of them. Zero handoffs, drawn.\nVO: \"One team, zero handoffs,\"",
    glow(600, 560, 1200, 600, TEAL, 0.20) +
    caption2(150, 150, "One team,", "zero handoffs.", big_size=150, grad_last=".") +
    thread("M -40 800 C 200 800, 280 700, 420 700 "
           "M 420 700 H 520 A 26 26 0 0 1 546 726 V 900 A 26 26 0 0 1 520 926 H 420 A 26 26 0 0 1 394 900 V 726 A 26 26 0 0 1 420 700 "
           "M 546 800 C 640 800, 700 760, 780 760 "
           "M 800 700 H 1060 A 16 16 0 0 1 1076 716 V 900 A 16 16 0 0 1 1060 916 H 800 A 16 16 0 0 1 784 900 V 716 A 16 16 0 0 1 800 700 Z M 784 740 H 1076 "
           "M 1076 800 C 1160 800, 1220 810, 1290 810 "
           "M 1290 810 a 96 96 0 1 0 192 0 a 96 96 0 1 0 -192 0 M 1440 890 L 1510 960 "
           "M 1482 810 C 1620 810, 1760 780, 1960 780", width=6, draw=1, head=(1900, 781), head_r=18))

add("s3b-5", 3, "S3b.5 We only hand off the finished product",
    "0:19.4 to 0:21.3  (f 582 to 639)\nThe line pulls one finished piece toward the camera: a real shipped screen, tilting up to face us.\nVO: \"we only hand off the finished product\"",
    glow(700, 200, 1300, 900, TEAL, 0.24) +
    caption2(150, 170, "we only hand off", "the finished<br>product", big_size=128) +
    thread("M -40 980 C 400 980, 640 900, 880 760", width=6, draw=1, op=0.9) +
    browser(860, 250, 1000, 625, shot("rdas.jpg"), "rdasmarketplace.com", tilt="perspective(2000px) rotateY(-14deg) rotateX(5deg)"))

add("s3b-6", 3, "S3b.6 to you.",
    "0:21.3 to 0:22.5  (f 639 to 675)\nThe payoff word, in the gradient: \"you.\" The line's point flies straight at the lens and blooms: his pointing emoji, made visual as the point itself coming at the viewer.\nVO: \"to you.\" Ends about 0:22.0.",
    glow(620, 180, 1100, 900, TEAL, 0.38) +
    f'<div style="position:absolute; left:150px; top:300px; font-size:64px; color:{GREY};">to</div>' +
    f'<div class="rnd grad" style="position:absolute; left:140px; top:360px; font-size:380px; line-height:1; letter-spacing:-0.02em;">you.</div>' +
    f'<div style="position:absolute; left:1330px; top:330px; width:420px; height:420px; border-radius:50%;'
    f' background:radial-gradient(circle, #FFFFFF 0%, #C9FAF6 18%, {TEAL} 45%, rgba(63,214,205,0) 72%);"></div>')

# ===== S3c BRIDGE  0:22.5 to 0:26.0 =====
add("s3c-1", 4, "S3c.1 Featured works: the sentence builds",
    "0:22.5 to 0:25.4  (f 675 to 762)\nStill in the light. The sentence builds word by word with the VO; the last word is still arriving.\nVO: \"Here are some of our featured works...\"",
    glow(500, 380, 1100, 700, TEAL, 0.18) +
    f'<div style="position:absolute; left:150px; top:340px;"><div style="font-size:56px; color:{GREY};">Here are some of</div>'
    f'<div class="rnd" style="font-size:150px; color:{NAVY}; line-height:1.05; margin-top:10px; white-space:nowrap;">our featured <span style="opacity:0.35; filter:blur(4px);">works</span></div></div>')

add("s3c-2", 4, "S3c.2 The music hits: lights down",
    "0:25.4 to 0:26.0  (f 762 to 780)\nON THE MUSIC HIT the room goes dark. Only the sentence and three points of light remain: the ellipsis, lit. Act 2 begins.\nMUSIC: test A (default) has the track running since S2.1: land a strong hit of the track here. TEST B (only if A is not kept): the track starts here instead.",
    glow(900, 520, 700, 500, TEAL, 0.18) +
    f'<div style="position:absolute; left:150px; top:340px;"><div style="font-size:56px; color:{GREY_LL};">Here are some of</div>'
    f'<div class="rnd" style="font-size:150px; color:#FFFFFF; line-height:1.05; margin-top:10px; white-space:nowrap;">our featured works' + "".join('<span style="display:inline-block; width:30px; height:30px; margin-left:26px; border-radius:50%; background:#E9FFFD; box-shadow:0 0 30px 10px rgba(63,214,205,0.75);"></span>' for _ in range(3)) + '</div></div>', dark=True)

# ===== S4 WORKS (dark). New layout, Alex A027 (2026-09-28), after his reference recording (A026 GS) =====
# Web first: video browser cards, each held for its hero animation, dropping out the bottom as the next
# drops in from the top. Then mobile: a polaroid stack of phones landing every PHONE_EVERY seconds.
# Every S4, S4b and S5 timecode below derives from these constants, so a retime is one number.
# The previous S4 (0:26.0 to 0:44.0, seven frames, film 55.0 s) is recoverable from launch-repo commit c6b868e.
FPS = 30
S4_START = 26.0      # unchanged: the lights-down hit lands at 0:25.4, S3c ends 0:26.0
LINE_IN = 0.8        # the line draws to the first card
WEB_HOLD = 3.0       # placeholder hold per web card until the real hero recordings set it
DROP = 0.4           # reference drop transition: old card falls out the bottom, next drops in from the top
PHONE_EVERY = 0.3    # a new phone lands on the stack about every 0.3 s (reference, 7.3 to 8.6 s)
N_PHONE = 6
HANDOVER = 0.6       # the last web card falls and the first phone lands
STACK_HOLD = 0.8     # the full stack, held
ALL_CONNECTED = 1.6  # the stack slides off left, the line pulls back past every work
S4B_1, S4B_2, S5_1, S5_2 = 2.4, 3.6, 1.2, 3.8   # unchanged durations of the scenes after S4


def tc(sec):
    return f"{int(sec // 60)}:{sec % 60:04.1f}"


def span(a, b):
    return f"{tc(a)} to {tc(b)}  (f {round(a * FPS)} to {round(b * FPS)})"


WEB = [  # (name, kind, url, screen html) in play order; the three placeholders are the duplicated dashed web placeholder
    ("RDAS Marketplace", "Web app", "rdasmarketplace.com", shot("rdas.jpg")),
    ("TAK Kinship", "Website", "", shot("tak.jpg")),
    ("Web work 3", "Name and hero recording owed", "", placeholder("Web work 3", "Hero recording needed<br>clean loop, 30 fps, MP4 or ProRes")),
    ("Web work 4", "Name and hero recording owed", "", placeholder("Web work 4", "Hero recording needed<br>clean loop, 30 fps, MP4 or ProRes", ("#2B6F8C", "#123447"))),
    ("Web work 5", "Name and hero recording owed", "", placeholder("Web work 5", "Hero recording needed<br>clean loop, 30 fps, MP4 or ProRes")),
]
PHONE_TONES = [(TEAL_D, TEAL_DD), ("#3A5A8C", "#1C2B4A")]
PHONE_ROT = [-4, 3, -2, 5, -3, 2]                               # small tilt, a few degrees either way
PHONE_OFF = [(-34, 14), (26, -6), (-12, 22), (32, 4), (-22, -12), (0, 0)]
PW, PH_ = 400, 820                                              # stacked phone size
STACK_X, STACK_Y = 560, 130                                     # top-left of an un-offset phone on the stack


def vbadge():
    """Marks a work whose screen will be a looping video (its hero animation). Sits in the label, never on the product's screen."""
    return ('<div style="display:inline-flex; align-items:center; gap:10px; margin-top:16px; border:1.5px solid rgba(63,214,205,0.55);'
            f' color:{TEAL}; font-size:18px; font-weight:700; letter-spacing:0.1em; border-radius:999px; padding:7px 16px 7px 12px;">'
            f'<svg width="16" height="16" viewBox="0 0 24 24" style="display:block;"><path d="M7 4l13 8-13 8z" fill="{TEAL}"/></svg>VIDEO, LOOPS</div>')


def mini_ph(n, tone=(TEAL_D, TEAL_DD)):
    """The web placeholder at thumbnail size: the dashed stand-in, just its number."""
    return (f'<div style="position:absolute; inset:0; background:linear-gradient(165deg, {tone[0]} 0%, {tone[1]} 100%); display:flex;'
            f' align-items:center; justify-content:center;"><div class="rnd" style="border:2px dashed rgba(255,255,255,0.55); border-radius:12px;'
            f' padding:8px 16px; color:#FFF; font-size:26px;">{n}</div></div>')


def webcard(i, x=None, y=170, rot=None, blur=0, op=1.0, scale=1.0):
    """Web card i as a tilted browser. Odd cards sit left and lean left, even cards mirror them."""
    name, kind, url, screen = WEB[i]
    left = i % 2 == 0
    x = (230 if left else 490) if x is None else x
    rot = (-3 if left else 3) if rot is None else rot
    ry = -8 if left else 8
    st = f"filter:blur({blur}px); opacity:{op};" if (blur or op < 1) else ""
    return browser(x, y, 1200, 750, screen, url, dark=True, style=st,
                   tilt=f"perspective(2200px) rotateY({ry}deg) rotate({rot}deg) scale({scale})")


def weblabel(i):
    name, kind = WEB[i][0], WEB[i][1]
    lab = label(1500, 790, name, kind) if i % 2 == 0 else label(80, 790, name, kind)
    return lab.replace("</div></div>", f"</div>{vbadge()}</div>", 1)


def webhold(i):
    """A web card holding for its hero animation, the line entering at its near corner."""
    left = i % 2 == 0
    line = ("M -40 980 C 120 980, 180 920, 250 880" if left else "M 1960 980 C 1800 980, 1740 920, 1670 880")
    return (glow(320 if left else 300, 780, 1300, 360, TEAL, 0.30) +
            thread(line, width=5, draw=1, dark=True, op=0.9) + webcard(i) + weblabel(i))


def stack_phone(k, landed=True):
    """Phone k of the polaroid stack; in flight it is bigger, higher and motion-blurred, about to land."""
    dx, dy = PHONE_OFF[k]
    tone = PHONE_TONES[k % 2]
    screen = placeholder(f"Mobile work {k + 1}", "Screen needed<br>(3-4 per app owed)", tone)
    if landed:
        return phone(STACK_X + dx, STACK_Y + dy, PW, PH_, screen, rot=PHONE_ROT[k], frame="#E9EEF2", border=12)
    return phone(STACK_X + dx - 170, STACK_Y + dy - 230, PW, PH_, screen, rot=PHONE_ROT[k] - 6, frame="#E9EEF2", border=12,
                 style="transform-origin:center; scale:1.14; filter:blur(3px); box-shadow:0 90px 140px rgba(0,0,0,0.55);")


def stack(n_landed, in_flight=None):
    out = glow(STACK_X - 260, STACK_Y + 380, 920, 700, TEAL, 0.26)
    out += "".join(stack_phone(k) for k in range(n_landed))
    if in_flight is not None:
        out += stack_phone(in_flight, landed=False)
    return out


mobile_label = label(1180, 820, "Mobile work", "Six placeholders; the screens are owed")

t = S4_START
add("s4-1", 5, "S4.1 Works: the line finds the first card",
    f"{span(t, t + LINE_IN)}\nThe sentence slides off left in motion blur; the first point of light draws a line to the first web card, which settles in tilted, a teal floor-light under it.\nMUSIC.",
    f'<div class="rnd" style="position:absolute; left:-560px; top:420px; font-size:176px; color:#FFFFFF; opacity:0.10; filter:blur(8px); white-space:nowrap;">our featured works</div>' +
    glow(320, 780, 1300, 360, TEAL, 0.30) +
    thread("M -40 980 C 120 980, 180 920, 250 880", width=5, draw=1, dark=True, head=(250, 880), head_r=18) +
    webcard(0, op=0.85, scale=0.94), dark=True)
t += LINE_IN

add("s4-2", 5, "S4.2 Web 1: RDAS Marketplace, held as video",
    f"{span(t, t + WEB_HOLD)}\nA tilted browser card, held for the product's hero animation playing inside it (VIDEO, loops). Real capture as the still for now. Hold length is a placeholder until the recording sets it.\nMUSIC.",
    webhold(0), dark=True)
t += WEB_HOLD

add("s4-3", 5, "S4.3 The drop transition",
    f"{span(t, t + DROP)}\nThe reference move: the old card falls out the bottom with motion blur while the next drops in from the top, each with its own small tilt. The same drop joins every web card after this.\nSOUND: a soft whoosh down.",
    glow(300, 780, 1300, 360, TEAL, 0.22) +
    webcard(0, y=560, rot=-7, blur=7, op=0.9) +
    webcard(1, y=-470, rot=6, blur=6, op=0.95), dark=True)
t += DROP

add("s4-4", 5, "S4.4 Web 2: TAK Kinship, held as video",
    f"{span(t, t + WEB_HOLD)}\nSame grammar, mirrored: card right, label left. Real capture as the still for now.\nMUSIC.",
    webhold(1), dark=True)
t += WEB_HOLD

for i in (2, 3, 4):
    add(f"s4-{i + 3}", 5, f"S4.{i + 3} Web {i + 1}: placeholder, held as video",
        f"{span(t, t + DROP + WEB_HOLD)}\nDrops in ({DROP:.1f} s, the S4.3 drop), then holds {WEB_HOLD:.1f} s for its hero animation. The duplicated dashed web placeholder: project name and hero recording owed.\nMUSIC.",
        webhold(i), dark=True)
    t += DROP + WEB_HOLD

add("s4-8", 5, "S4.8 Web to mobile: the first phone lands",
    f"{span(t, t + HANDOVER)}\nThe last web card falls out the bottom; the first phone drops onto an empty table, the start of the polaroid stack.\nSOUND: a soft card slap as it lands.",
    webcard(4, y=600, rot=-8, blur=7, op=0.85) +
    stack(0, in_flight=0), dark=True)
t += HANDOVER

add("s4-9", 5, "S4.9 The stack builds",
    f"{span(t, t + (N_PHONE - 2) * PHONE_EVERY)}\nA new phone lands about every {PHONE_EVERY:.1f} s, each with its own small tilt, a few degrees either way (the polaroid moment in his reference). This frame: four down, the fifth in the air.\nSOUND: a slap per landing, on the beat.",
    stack(4, in_flight=4) + mobile_label, dark=True)
t += (N_PHONE - 2) * PHONE_EVERY

add("s4-10", 5, f"S4.10 The full stack of {N_PHONE}",
    f"{span(t, t + STACK_HOLD)}\nThe sixth lands and the stack holds for a beat: six phone placeholders, the top one fully on screen.\nMUSIC.",
    stack(N_PHONE) + mobile_label, dark=True)
t += STACK_HOLD


def mini(x, y, w, h, inner, r=12):
    return (f'<div style="position:absolute; left:{x}px; top:{y}px; width:{w}px; height:{h}px; border-radius:{r}px; overflow:hidden;'
            f' box-shadow:0 20px 50px rgba(0,0,0,0.45); background:#FFF;">{inner}</div>')


def mini_stack(x, y):
    return "".join(f'<div style="position:absolute; left:{x + dx // 3}px; top:{y + dy // 3}px; transform:rotate({PHONE_ROT[k]}deg);">'
                   f'{mini(0, 0, 104, 213, placeholder("", "", PHONE_TONES[k % 2]), r=16)}</div>'
                   for k, (dx, dy) in enumerate(PHONE_OFF[:4]))


add("s4-11", 5, "S4.11 Works: all connected",
    f"{span(t, t + ALL_CONNECTED)}\nThe stack slides off left, and the camera pulls back past every work until they all float on ONE line, lit where it touches each: five web cards, then the stack. Connected by design, shown before it is said. The line runs on, off right.\nMUSIC.",
    thread("M -40 560 C 80 560, 140 495, 240 495 S 440 685, 550 685 S 740 455, 840 455 S 1030 685, 1130 685 "
           "S 1320 455, 1420 455 S 1600 560, 1700 560 S 1880 560, 1980 560", width=5, draw=1, dark=True, head=(1960, 560), head_r=16) +
    glow(0, 300, 1920, 600, TEAL, 0.14) +
    mini(110, 420, 260, 150, shot("rdas.jpg")) +
    mini(420, 610, 260, 150, shot("tak.jpg")) +
    mini(710, 380, 260, 150, mini_ph(3)) +
    mini(1000, 610, 260, 150, mini_ph(4, ("#2B6F8C", "#123447"))) +
    mini(1290, 380, 260, 150, mini_ph(5)) +
    mini_stack(1640, 450), dark=True)
t += ALL_CONNECTED
S4_END = t

# ===== S4b CALL TO ACTION (dark) =====
t = S4_END
add("s4b-1", 6, "S4b.1 Have something to build?",
    f"{span(t, t + S4B_1)}\nThe line arrives from the left and underlines the question as it lands. Big type, nothing else.\nMUSIC.",
    glow(200, 460, 1500, 600, TEAL, 0.16) +
    f'<div style="position:absolute; left:150px; top:250px;"><div style="font-size:60px; color:{GREY_LL};">Have something to build?</div>'
    f'<div class="rnd" style="font-size:230px; color:#FFFFFF; line-height:1.02; margin-top:14px;">Let&rsquo;s talk<span class="grad">.</span></div></div>' +
    thread("M -40 700 C 300 700, 700 700, 1180 700", width=5, draw=1, dark=True, head=(1180, 700), head_r=16), dark=True)
t += S4B_1

def contact(x, y, k, v):
    return (f'<div style="position:absolute; left:{x}px; top:{y}px;"><div style="position:absolute; left:-56px; top:46px; width:22px; height:22px;'
            f' border-radius:50%; background:#E9FFFD; box-shadow:0 0 18px 6px rgba(63,214,205,0.6);"></div>'
            f'<div style="font-size:20px; font-weight:700; letter-spacing:0.1em; color:{GREY_L}; text-transform:uppercase;">{k}</div>'
            f'<div class="rnd" style="font-size:60px; color:#FFFFFF; margin-top:6px;">{v}</div></div>')

add("s4b-2", 6, "S4b.2 Contacts on the line",
    f"{span(t, t + S4B_2)}\nThe headline lifts; the line runs on and each contact lights up as a point on it. Contacts are the ones the live site links to. linqlabs.design did not resolve on 09-24: check before render.\nMUSIC.",
    f'<div class="rnd" style="position:absolute; left:150px; top:120px; font-size:120px; color:#FFFFFF; opacity:0.9;">Let&rsquo;s talk<span class="grad">.</span></div>' +
    thread("M -40 300 C 150 300, 240 330, 244 400 S 244 900, 250 1120", width=4, draw=1, dark=True, op=0.9) +
    contact(300, 330, "Email", "contact.linqlabs@gmail.com") +
    contact(300, 520, "Web", "linqlabs.design") +
    contact(1120, 520, "X and Instagram", "@linqlabs") +
    contact(300, 710, "LinkedIn", "linqlabsstudio"), dark=True)
t += S4B_2
S4B_END = t

# ===== S5 END CARD (approved) =====
add("s5-1", 7, "S5.1 End card: the line traces the mark",
    f"{span(t, t + S5_1)}\nThe line arrives and traces the teal parts of the wordmark; the letters are not there yet. The thread we followed all film is revealed as the brand's own stroke.\nMUSIC.",
    f'<div style="position:absolute; left:50%; top:430px; transform:translate(-50%,-50%);">{wordmark(700, PAPER, TEAL, letters_op=0.0, teal_glow=True, teal_draw=0.8)}</div>',
    bg=NAVY)
t += S5_1

add("s5-2", 7, "S5.2 End card (approved)",
    f"{span(t, t + S5_2)}\nAPPROVED, unchanged in content: wordmark (Scale 94 to 100 plus Opacity 0 to 100, the beat proven through the AE bridge on 09-13), \"Connected by Design.\", \"Let's start.\", linqlabs.design (Lagos, Nigeria removed, Alex 2026-09-28).\nMusic resolves or fades by {tc(t + S5_2)}.",
    re.search(r'(<svg width="520".*?</svg>.*?)\n</div>\n</x-dc>', _s5, re.S).group(1).replace("Lagos, Nigeria &middot; ", "").replace(
        '<svg width="520"', '<div style="position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center;"><svg width="520"', 1) + "</div>",
    bg=NAVY)
t += S5_2
FILM_END = t

# ---------------------------------------------------------------------------------------------
# write files + canvas.json
# ---------------------------------------------------------------------------------------------
COL_W, ROW_H = 2240, 1560
cols = ["S1 QUERY  0:00.0 to 0:04.3", "S2 REASONING  0:04.3 to 0:08.0", "S3 REVEAL  0:08.0 to 0:12.0",
        "S3b WHAT WE DO  0:12.0 to 0:22.5", "S3c BRIDGE  0:22.5 to 0:26.0", f"S4 WORKS  {tc(S4_START)} to {tc(S4_END)}",
        f"S4b CALL TO ACTION  {tc(S4_END)} to {tc(S4B_END)}", f"S5 END CARD  {tc(S4B_END)} to {tc(FILM_END)}"]
artboards = [{"file": "RefBaseline.dc.html", "x": -2640, "y": 0, "w": 2000, "h": 1300, "title": "REF - Baseline (Leon Fucak, Gemini ad)"}]
annotations = []
rows = {}
for f in F:
    r = rows.get(f["col"], 0); rows[f["col"]] = r + 1
    fn = f"v3-{f['id']}.dc.html"
    open(os.path.join(HERE, fn), "w", encoding="utf-8").write(f["html"])
    x, y = f["col"] * COL_W, r * ROW_H
    artboards.append({"file": fn, "x": x, "y": y, "w": W, "h": H, "title": f["title"]})
    annotations.append({"id": "cap-" + f["id"], "x": x, "y": y + H + 30, "w": W, "text": f["note"]})
for i, c in enumerate(cols):
    annotations.append({"id": f"col-{i}", "x": i * COL_W, "y": -170, "w": W, "text": c})

old = json.load(open(os.path.join(HERE, "canvas.json"), encoding="utf-8"))
ref_note = next(a for a in old["annotations"] if a["id"] == "caption-ref")
ref_note["x"] = -2640
annotations.append(ref_note)
annotations.append({"id": "board-header", "x": 0, "y": -620, "w": 8 * COL_W - 320, "text":
    "LINQLABS LAUNCH VIDEO - STORYBOARD V3, \"ONE THREAD\" (2026-09-27, full rebuild to the baseline on the left)\n"
    f"1920x1080, 30 fps, {FILM_END:.1f} s ({round(FILM_END * FPS)} f). His structure and his approved VO copy, unchanged. Voice: Cora. MUSIC CUE, two tests: A (first) Fela \"Let's Start\" enters at S2.1 (0:04.3 to 0:05.2); B (only if A is not kept) it enters on the lights-down at 0:25.4.\n"
    "THE IDEA: one teal line runs the whole film. It leaves the send button, reasons, lands on the answer, draws what we make, carries every work, "
    "and ends by tracing the teal stroke of the wordmark. \"Connected by Design.\" made literal.\n"
    "TWO ACTS OF LIGHT: act 1 (the AI's world) is near-white with teal as light only; on the music hit at 0:25.4 the room goes dark and the work plays on night blue.\n"
    "RETIMED: S1 is 0:00 to 0:04.3 (was 0:06), S2 is 0:04.3 to 0:08.0 (was 2 s). Everything from 0:08 on keeps its VO timing.\n"
    f"NEW S4 (Alex, 2026-09-28): web hero videos, then a polaroid stack of phones. S4 is now {tc(S4_START)} to {tc(S4_END)} (was to 0:44.0), "
    f"so S4b and S5 move {S4_END - 44.0:+.1f} s and the film is {FILM_END:.1f} s (was 55.0). The VO is untouched: it all sits before 0:25.4."})
annotations.append({"id": "legend", "x": 0, "y": -300, "w": 8 * COL_W - 320, "text":
    "Columns are scenes, rows are keyframes in time order. Captions give timecode, frames, what moves, and sound. "
    "Placeholders (dashed) are captures we do not have yet: web works 3 to 5 (names and hero recordings) and the six phone screens. "
    "VIDEO, LOOPS marks a card whose screen is the product's hero animation. Nothing is invented to fill them."})
json.dump({"artboards": artboards, "annotations": annotations, "launch": old.get("launch", {"view": "canvas"})},
          open(os.path.join(HERE, "canvas.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(len(F), "frames written")

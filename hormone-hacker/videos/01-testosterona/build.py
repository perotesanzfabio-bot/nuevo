#!/usr/bin/env python3
"""Genera las escenas y los subtítulos del Short "Testosterona baja vs alta".

Los tiempos salen de assets/transcript.json (Whisper sobre assets/voz.wav, la voz de
ElevenLabs a 1,2x). Ejecuta `python3 build.py` y luego revisa con HyperFrames.
"""
import json, os, re

import ilustraciones as IL

HERE = os.path.dirname(os.path.abspath(__file__))
COMP = os.path.join(HERE, "compositions")
DUR = 36.0

# Escenas: (id, inicio, fin) en segundos del vídeo
SCENES = [
    ("hook", 0.0, 4.3),
    ("manana", 4.3, 11.95),
    ("dato", 11.95, 16.8),
    ("desayuno", 16.8, 20.15),
    ("tarde", 20.15, 24.05),
    ("noche", 24.05, 28.4),
    ("cierre", 28.4, DUR),
]

# ---------------------------------------------------------------- iconos (SVG)
def svg(body, vb="0 0 120 120"):
    return f'<svg viewBox="{vb}" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="currentColor" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">{body}</svg>'

ICON = {
    "movil": svg('<rect x="36" y="10" width="48" height="100" rx="10"/>'
                 '<rect x="45" y="24" width="30" height="66" rx="3" fill="currentColor" stroke="none" opacity=".35"/>'
                 '<circle cx="86" cy="16" r="10" fill="#E6E8EC" stroke="none"/>'
                 '<path d="M18 40 l-8 -6 M16 60 h-10 M18 80 l-8 6 M102 40 l8 -6 M104 60 h10 M102 80 l8 6" stroke-width="5"/>'),
    "sol": svg('<circle cx="60" cy="60" r="20" fill="currentColor"/>'
               + "".join(
                   f'<line x1="{60+31*c:.1f}" y1="{60+31*s:.1f}" x2="{60+46*c:.1f}" y2="{60+46*s:.1f}"/>'
                   for c, s in [(1,0),(0.707,0.707),(0,1),(-0.707,0.707),(-1,0),(-0.707,-0.707),(0,-1),(0.707,-0.707)])),
    "luna": svg('<path d="M70 16 A44 44 0 1 0 104 82 A36 36 0 1 1 70 16 Z" fill="currentColor" stroke="none"/>'
                '<path d="M92 22 v12 M86 28 h12 M104 46 v8 M100 50 h8" stroke-width="4"/>'),
    "abajo": svg('<path d="M60 14 V96 M28 66 L60 100 L92 66" stroke-width="12"/>'),
    "arriba": svg('<path d="M60 106 V24 M28 54 L60 20 L92 54" stroke-width="12"/>'),
    "bollo": svg('<path d="M10 58 C18 22 102 22 110 58 C98 50 88 52 82 60 C76 46 44 46 38 60 C32 52 22 50 10 58 Z" fill="currentColor" stroke="none"/>'
                 '<path d="M48 32 C54 40 54 48 50 54 M72 32 C66 40 66 48 70 54" stroke="#0A0A0A" stroke-width="4"/>'
                 + "".join(f'<path d="M{x} 76 h20 v22 a6 6 0 0 1 -6 6 h-8 a6 6 0 0 1 -6 -6 Z" fill="currentColor" stroke="none"/>'
                           f'<path d="M{x+20} 82 a6 6 0 0 1 0 12" stroke-width="4"/>' for x in (12, 48, 84))),
    "huevos": svg('<circle cx="52" cy="62" r="42"/><path d="M94 62 H116" stroke-width="10"/>'
                  '<path d="M26 52 c0 -14 22 -16 26 -6 c8 -6 18 2 14 12 c6 10 -6 20 -16 14 c-8 8 -24 2 -22 -8 c-8 -2 -8 -12 -2 -12 z" fill="#F2F2F2" stroke="none"/>'
                  '<circle cx="44" cy="58" r="9" fill="#FF7A1A" stroke="none"/>'
                  '<path d="M52 78 c0 -10 16 -12 20 -4 c8 0 10 10 4 14 c0 8 -12 10 -16 4 c-8 2 -14 -8 -8 -14 z" fill="#F2F2F2" stroke="none"/>'
                  '<circle cx="64" cy="82" r="7" fill="#FF7A1A" stroke="none"/>'),
    "silla": svg('<rect x="34" y="12" width="44" height="46" rx="10"/><path d="M26 70 H86" stroke-width="10"/>'
                 '<path d="M56 70 V96 M34 106 L56 96 L78 106 M40 70 V58 M72 70 V58"/>'
                 '<circle cx="34" cy="108" r="4" fill="currentColor"/><circle cx="78" cy="108" r="4" fill="currentColor"/>'),
    "pesas": svg('<path d="M8 60 H112" stroke-width="8"/><rect x="18" y="32" width="12" height="56" rx="3" fill="currentColor"/>'
                 '<rect x="32" y="40" width="9" height="40" rx="3" fill="currentColor"/>'
                 '<rect x="90" y="32" width="12" height="56" rx="3" fill="currentColor"/>'
                 '<rect x="79" y="40" width="9" height="40" rx="3" fill="currentColor"/>'),
    "latas": svg(''.join(f'<rect x="{x}" y="28" width="30" height="72" rx="6" fill="currentColor" stroke="none"/>'
                         f'<path d="M{x+4} 22 h22" stroke-width="5"/><path d="M{x+6} 48 h18 M{x+6} 76 h18" stroke="#0A0A0A" stroke-width="4"/>'
                         for x in (22, 66))),
    "bote": svg('<rect x="34" y="12" width="52" height="18" rx="5" fill="currentColor"/>'
                '<rect x="28" y="34" width="64" height="76" rx="12"/>'
                '<rect x="38" y="54" width="44" height="34" rx="4" fill="currentColor" stroke="none" opacity=".5"/>'),
}

# ---------------------------------------------------------------- piezas comunes
FONT = ('@font-face { font-family: "HHMont"; src: url("assets/fonts/Montserrat-latin.woff2") format("woff2"); '
        'font-weight: 100 900; }')

# Tarjetas de 840×400 dentro de la zona segura de Shorts (x 48–888, y 288–1248).
# La ilustración y el fondo pueden salir de la zona segura; el texto y los rótulos, no (x ≤ 888, y ≥ 288).
CARD_X, CARD_W, CARD_H = 30, 1020, 464
CARD_Y = {"top": 192, "bot": 698}
TX_X, TX_W = 468, 372          # columna de texto dentro de la tarjeta
DIV_Y = 677                     # centro de la franja entre tarjetas


def fit(lines, mx=118, k=0.76):
    n = max(len(l) for l in lines)
    return int(min(mx, TX_W / (k * n)))


def card(cid, side, ills, texts, dim=False):
    """Tarjeta ilustrada. ills: lista de SVG (el primero visible). texts: lista de (líneas, sub, small)."""
    layers = "".join(f'<div class="ill" id="{cid}-i{i}">{svg}</div>' for i, svg in enumerate(ills))
    tx = []
    for i, (lines, sub, small) in enumerate(texts):
        fs = fit(lines)
        sm = f'<div class="small" data-layout-ignore>{small}</div>' if small else ""
        tx.append(f'<div class="tx" id="{cid}-t{i}"><div class="big" id="{cid}-t{i}b" style="font-size:{fs}px">'
                  f'{"<br>".join(lines)}</div><div class="sub">{sub}</div>{sm}</div>')
    return (f'<div class="card {side}" id="{cid}"><div class="cam" id="{cid}-cam"><div class="kb" id="{cid}-kb">{layers}</div></div>'
            f'<div class="shade"></div><div class="dim" id="{cid}-dim"></div>{"".join(tx)}<div class="frame"></div></div>')


def badge(bid, text):
    return f'<div class="badge" id="{bid}"><span>{text}</span></div>'


SCENE_CSS = f"""
#root {{ position: absolute; inset: 0; font-family: "HHMont", sans-serif; }}
.card {{ position: absolute; left: {CARD_X}px; width: {CARD_W}px; height: {CARD_H}px; border-radius: 28px; overflow: hidden; background: #0D0F13; }}
.card.top {{ top: {CARD_Y["top"]}px; }} .card.bot {{ top: {CARD_Y["bot"]}px; }}
.cam, .kb, .ill {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px; }}
.cam {{ transform-origin: 30% 60%; }} .kb {{ transform-origin: 26% 55%; }}
.ill svg {{ display: block; width: {CARD_W}px; height: {CARD_H}px; }}
.shade {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px;
  background: linear-gradient(90deg, rgba(0,0,0,0) 38%, rgba(6,7,9,.7) 52%, rgba(6,7,9,.86) 100%); }}
.bot .shade {{ background: linear-gradient(90deg, rgba(0,0,0,0) 38%, rgba(14,7,2,.68) 52%, rgba(14,7,2,.86) 100%); }}
.dim {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px; background: #050506; opacity: 0; }}
.frame {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px; border-radius: 28px; box-sizing: border-box; }}
.top .frame {{ border: 3px solid rgba(110,118,128,.55); }}
.bot .frame {{ border: 3px solid rgba(255,122,26,.75); box-shadow: inset 0 0 40px rgba(255,122,26,.18); }}
.tx {{ position: absolute; left: {TX_X}px; top: 178px; width: {TX_W}px; height: 260px; display: flex; flex-direction: column;
  justify-content: center; gap: 10px; opacity: 0; }}
.big {{ font-weight: 900; line-height: .95; letter-spacing: -0.02em; text-transform: uppercase; white-space: nowrap;
  transform-origin: 0 50%; text-shadow: 0 6px 24px rgba(0,0,0,.6); }}
.top .big {{ color: #E6E9ED; }} .bot .big {{ color: #FF7A1A; }}
.sub {{ font-weight: 800; font-size: 31px; line-height: 1.12; letter-spacing: 0.03em; text-transform: uppercase; }}
.top .sub {{ color: #9AA1AB; }} .bot .sub {{ color: #F2F2F2; }}
.small {{ font-weight: 600; font-size: 19px; line-height: 1.25; color: #7E858E; margin-top: 4px; }}
.badge {{ position: absolute; left: {CARD_X}px; width: {CARD_W}px; top: {DIV_Y - 30}px; height: 60px; display: flex; justify-content: center; opacity: 0; }}
.badge span {{ display: block; background: #F2F2F2; color: #0A0A0A; font-weight: 900; font-size: 34px; letter-spacing: 0.08em;
  line-height: 60px; padding: 0 30px; border-radius: 30px; white-space: nowrap; box-shadow: 0 8px 30px rgba(0,0,0,.6); }}
"""


_SEEN = set()


def rot(sel, a, t, dur, ease="sine.inOut", a0=0, repeat=0, yoyo=False):
    """Gira una articulación (grupo SVG con transform="rotate(0)")."""
    extra = f", repeat: {repeat}, yoyo: {str(yoyo).lower()}" if repeat else ""
    if sel in _SEEN:  # ya animado: seguir desde donde esté (fromTo repetidos rompen el estado al saltar)
        return (f'tl.to("#{sel}", {{attr: {{transform: "rotate({a})"}}, duration: {dur:.2f}, ease: "{ease}"{extra}}}, {t:.2f});')
    _SEEN.add(sel)
    return (f'tl.fromTo("#{sel}", {{attr: {{transform: "rotate({a0})"}}}}, '
            f'{{attr: {{transform: "rotate({a})"}}, duration: {dur:.2f}, ease: "{ease}"{extra}}}, {t:.2f});')


def anim_card_in(cid, t0, dur, punch=True):
    """Entrada con golpe de cámara y deriva lenta (Ken Burns) durante toda la escena."""
    js = []
    if punch:
        js.append(f'tl.fromTo("#{cid}-cam", {{scale: 1.1}}, {{scale: 1, duration: 0.55, ease: "power3.out"}}, {t0:.2f});')
    js.append(f'tl.fromTo("#{cid}-kb", {{scale: 1}}, {{scale: 1.05, duration: {dur:.2f}, ease: "none"}}, {t0:.2f});')
    return js


def anim_text(cid, i, t_in, t_out=None, punch=1.18):
    js = [f'tl.fromTo("#{cid}-t{i}", {{opacity: 0, x: 30}}, {{opacity: 1, x: 0, duration: 0.3, ease: "power3.out"}}, {t_in:.2f});',
          f'tl.fromTo("#{cid}-t{i}b", {{scale: {punch}}}, {{scale: 1, duration: 0.45, ease: "power4.out"}}, {t_in:.2f});']
    if t_out is not None:
        js.append(f'tl.to("#{cid}-t{i}", {{opacity: 0, x: -20, duration: 0.15, ease: "power2.in"}}, {t_out - 0.15:.2f});')
    return js


def anim_dim(cid, t_on=None, t_off=None, level=0.62):
    """Atenúa la tarjeta que no está hablando."""
    js = []
    if t_on is not None:
        js.append(f'tl.fromTo("#{cid}-dim", {{opacity: 0}}, {{opacity: {level}, duration: 0.25}}, {t_on:.2f});')
    if t_off is not None:
        if t_on is not None:
            js.append(f'tl.to("#{cid}-dim", {{opacity: 0, duration: 0.25}}, {t_off:.2f});')
        else:
            js.append(f'tl.fromTo("#{cid}-dim", {{opacity: {level}}}, {{opacity: 0, duration: 0.25}}, {t_off:.2f});')
    return js


def swap_ill(cid, i_from, i_to, t):
    return [f'tl.fromTo("#{cid}-i{i_to}", {{opacity: 0, scale: 1.08}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "power3.out"}}, {t:.2f});',
            f'tl.to("#{cid}-i{i_from}", {{opacity: 0, duration: 0.25}}, {t + 0.15:.2f});']


def anim_badge(bid, t_in, t_out=None):
    js = [f'tl.fromTo("#{bid}", {{opacity: 0, scale: 0.7}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)"}}, {t_in:.2f});']
    if t_out is not None:
        js.append(f'tl.to("#{bid}", {{opacity: 0, scale: 0.9, duration: 0.15}}, {t_out - 0.15:.2f});')
    return js


def scene_file(sid, start, end, html, js, extra_css=""):
    dur = end - start
    body = f"""<template>
  <style>
    {FONT}
    {SCENE_CSS}
    {extra_css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-duration="{dur:.2f}">
    {html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + l for l in js).strip()}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""
    with open(os.path.join(COMP, f"{sid}.html"), "w") as f:
        f.write(body)


def L(t, sid):
    """Tiempo del vídeo -> tiempo local de la escena."""
    return t - dict((s, a) for s, a, _ in SCENES)[sid]


def dur(sid):
    return dict((s, e - a) for s, a, e in SCENES)[sid]


# ---------------------------------------------------------------- gestos del personaje
def g_sorbo(h, t, u=-22, f=-48, hold=0.5, head=-6):
    """Lleva la mano (taza, lata, tenedor) a la boca y vuelve."""
    return [rot(f"{h}-armN-u", u, t, 0.45, "power2.inOut"), rot(f"{h}-armN-f", f, t, 0.45, "power2.inOut"),
            rot(f"{h}-head", head, t + 0.15, 0.35, "power2.inOut"),
            rot(f"{h}-armN-u", 0, t + 0.45 + hold, 0.45, "power2.inOut", a0=u),
            rot(f"{h}-armN-f", 0, t + 0.45 + hold, 0.45, "power2.inOut", a0=f),
            rot(f"{h}-head", 0, t + 0.5 + hold, 0.4, "power2.inOut", a0=head)]


def g_cabezada(h, t, a=10, n=1, per=1.4):
    """Cabezada de sueño: la cabeza cae y se recupera de golpe."""
    js = []
    for i in range(n):
        ti = t + i * per
        js += [rot(f"{h}-head", a, ti, 0.7, "power1.in"), rot(f"{h}-head", 0, ti + 0.75, 0.18, "back.out(3)", a0=a)]
    return js


def g_respira(h, t, d, a=2.5):
    n = max(1, int(d / 1.6))
    return [rot(f"{h}-head", a, t, 0.8, "sine.inOut", repeat=2 * n - 1, yoyo=True)]


def g_glow(sel, t, d):
    n = max(1, int(d / 0.5))
    return [f'tl.fromTo("#{sel}", {{opacity: 0.95}}, {{opacity: 0.55, duration: 0.25, ease: "steps(2)", repeat: {2 * n - 1}, yoyo: true}}, {t:.2f});']


def g_zz(p, t, d):
    n = max(1, int(d / 1.2))
    return [f'tl.fromTo("#{p}-zz", {{opacity: 0, attr: {{transform: "translate(0,10)"}}}}, '
            f'{{opacity: 1, attr: {{transform: "translate(8,-12)"}}, duration: 1.2, ease: "sine.out", repeat: {n - 1}}}, {t:.2f});']


# ---------------------------------------------------------------- escenas
def build_scenes():
    # 1. Gancho: los dos retratos, el de arriba se viene abajo
    s = "hook"; d = dur(s)
    html = [card("hk-a", "top", [IL.retrato("baja", "hk-pb")], [(["Por los", "suelos"], "", "")]),
            card("hk-b", "bot", [IL.retrato("alta", "hk-pa")], []),
            badge("hk-q1", "DOS HOMBRES"), badge("hk-q2", "MISMA EDAD")]
    js = ['tl.set("#hk-q1", {opacity: 1}, 0);']
    js += anim_card_in("hk-a", 0, d, punch=False) + anim_card_in("hk-b", 0, d, punch=False)
    js += [f'tl.to("#hk-q1", {{opacity: 0, duration: 0.12}}, {L(1.13, s) - 0.12:.2f});']
    js += anim_badge("hk-q2", L(1.13, s))
    js += anim_dim("hk-b", L(2.5, s))
    js += anim_text("hk-a", 0, L(2.69, s))
    js += g_respira("hk-pb-h", 0, 2.4)
    js += [rot("hk-pb-h-head", 14, L(2.69, s), 0.6, "power2.out"), rot("hk-pb-h-armN-u", 6, L(2.69, s), 0.6, "power2.out")]
    js += [rot("hk-pa-h-armN-u", -12, L(0.4, s), 0.35, "sine.inOut", repeat=3, yoyo=True)]
    js += [f'tl.fromTo("#hk-a-cam", {{x: -8}}, {{x: 0, duration: 0.4, ease: "elastic.out(1, 0.3)"}}, {L(2.69, s):.2f});']
    scene_file(s, 0, d, "\n    ".join(html), js)

    # 2. Mañana
    s = "manana"; d = dur(s)
    html = [card("mn-a", "top", [IL.ESCENAS["cama_movil"]("mn-cm")],
                 [(["5 h"], "de sueño", ""), (["Móvil"], "nada más<br>despertar", "")]),
            card("mn-b", "bot", [IL.ESCENAS["durmiendo"]("mn-du"), IL.ESCENAS["ventana_sol"]("mn-vs")],
                 [(["8 h"], "de sueño", ""), (["Luz"], "natural al<br>despertar", "")]),
            badge("mn-hora", "7:00")]
    js = anim_card_in("mn-a", 0, d) + anim_card_in("mn-b", 0, d)
    js += anim_badge("mn-hora", L(4.42, s))
    js += anim_text("mn-a", 0, L(6.00, s), L(7.41, s)) + anim_text("mn-a", 1, L(7.41, s))
    js += anim_dim("mn-b", 0.05, L(9.68, s)) + anim_dim("mn-a", L(9.6, s))
    js += anim_text("mn-b", 0, L(9.68, s), L(10.67, s)) + anim_text("mn-b", 1, L(10.67, s))
    js += swap_ill("mn-b", 0, 1, L(10.6, s))
    js += g_glow("mn-cm-h-armN-glowm", 0.2, d - 0.4)
    js += [rot("mn-cm-h-armN-f", -14, L(7.41, s), 0.3, "back.out(2)")]
    js += g_zz("mn-du", 0.3, L(10.6, s) - 0.4)
    js += [rot("mn-vs-h-armN-u", -28, L(10.75, s), 0.7, "power2.out"), rot("mn-vs-h-armF-u", -24, L(10.8, s), 0.7, "power2.out"),
           rot("mn-vs-h-head", -8, L(10.8, s), 0.7, "power2.out"),
           f'tl.fromTo("#mn-vs-halo", {{opacity: 0.5}}, {{opacity: 0.95, duration: 0.8, ease: "sine.out"}}, {L(10.7, s):.2f});']
    scene_file(s, 4.3, 11.95, "\n    ".join(html), js)

    # 3. El dato
    s = "dato"; d = dur(s)
    html = [card("dt-a", "top", [IL.ESCENAS["cama_movil"]("dt-cm")],
                 [(["−10 a", "−15 %"], "de testosterona", "Leproult y Van Cauter,<br>JAMA 2011")]),
            card("dt-b", "bot", [IL.ESCENAS["durmiendo"]("dt-du")], [(["8 h"], "duerme lo<br>suficiente", "")]),
            badge("dt-badge", "1 SEMANA · 5 H")]
    css = "#dt-a .shade { background: linear-gradient(90deg, rgba(0,0,0,.25) 30%, rgba(6,7,9,.8) 48%, rgba(6,7,9,.9) 100%); }"
    js = anim_card_in("dt-a", 0, d) + anim_card_in("dt-b", 0, d)
    js += anim_badge("dt-badge", L(12.12, s))
    js += anim_dim("dt-b", 0.05, L(15.17, s))
    js += anim_text("dt-a", 0, L(13.55, s), punch=1.35)
    js += [f'tl.fromTo("#dt-a-cam", {{x: -10}}, {{x: 0, duration: 0.45, ease: "elastic.out(1, 0.3)"}}, {L(13.55, s):.2f});']
    js += anim_text("dt-b", 0, L(15.17, s))
    js += g_glow("dt-cm-h-armN-glowm", 0.2, d - 0.4)
    js += g_zz("dt-du", 0.2, d - 0.4)
    scene_file(s, 11.95, 16.8, "\n    ".join(html), js, css)

    # 4. Desayuno
    s = "desayuno"; d = dur(s)
    html = [card("ds-a", "top", [IL.ESCENAS["bollo"]("ds-bo")], [(["Bollo"], "+ 3 cafés", "")]),
            card("ds-b", "bot", [IL.ESCENAS["huevos"]("ds-hu")], [(["Huevos"], "+ proteína", "")]),
            badge("ds-badge", "DESAYUNO")]
    js = anim_card_in("ds-a", 0, d) + anim_card_in("ds-b", 0, d)
    js += anim_badge("ds-badge", L(16.96, s))
    js += anim_text("ds-a", 0, L(17.52, s)) + anim_dim("ds-a", L(18.8, s))
    js += anim_dim("ds-b", 0.05, L(18.87, s)) + anim_text("ds-b", 0, L(18.87, s))
    js += g_sorbo("ds-bo-h", L(17.2, s), u=-24, f=-46, hold=0.35, head=-8)
    js += g_sorbo("ds-hu-h", L(19.0, s), u=-14, f=-18, hold=0.25, head=-4)
    scene_file(s, 16.8, 20.15, "\n    ".join(html), js)

    # 5. Tarde
    s = "tarde"; d = dur(s)
    html = [card("tr-a", "top", [IL.ESCENAS["oficina"]("tr-of")], [(["9 h"], "sentado", "")]),
            card("tr-b", "bot", [IL.ESCENAS["gimnasio"]("tr-gy")], [(["Pesas"], "3 veces<br>por semana", "")]),
            badge("tr-badge", "TARDE")]
    js = anim_card_in("tr-a", 0, d) + anim_card_in("tr-b", 0, d)
    js += anim_badge("tr-badge", L(20.59, s))
    js += anim_text("tr-a", 0, L(21.15, s)) + anim_dim("tr-a", L(22.3, s))
    js += anim_dim("tr-b", 0.05, L(22.40, s)) + anim_text("tr-b", 0, L(22.40, s))
    js += g_cabezada("tr-of-h", L(20.5, s), 9, 1)
    js += [f'tl.fromTo("#tr-of-pantalla", {{opacity: 0.85}}, {{opacity: 0.6, duration: 0.3, ease: "steps(2)", repeat: 5, yoyo: true}}, 0.1);']
    # curl con las dos mancuernas, alternando
    t = L(22.45, s)
    js += [rot("tr-gy-h-armN-f", -118, t, 0.36, "power2.inOut", repeat=3, yoyo=True),
           rot("tr-gy-h-armF-f", -112, t + 0.36, 0.36, "power2.inOut", repeat=2, yoyo=True)]
    scene_file(s, 20.15, 24.05, "\n    ".join(html), js)

    # 6. Noche
    s = "noche"; d = dur(s)
    html = [card("nc-a", "top", [IL.ESCENAS["sofa"]("nc-so")], [(["2:00"], "cervezas<br>+ pantalla", "")]),
            card("nc-b", "bot", [IL.ESCENAS["durmiendo"]("nc-du")], [(["23:00"], "cena y<br>a dormir", "")]),
            badge("nc-badge", "NOCHE")]
    js = anim_card_in("nc-a", 0, d) + anim_card_in("nc-b", 0, d)
    js += anim_badge("nc-badge", L(24.38, s))
    js += anim_text("nc-a", 0, L(24.98, s)) + anim_dim("nc-a", L(27.0, s))
    js += anim_dim("nc-b", 0.05, L(27.07, s)) + anim_text("nc-b", 0, L(27.07, s))
    js += g_sorbo("nc-so-h", L(25.3, s), u=-34, f=-22, hold=0.5, head=-10)
    js += [f'tl.fromTo("#nc-so-tvs", {{opacity: 1}}, {{opacity: 0.7, duration: 0.2, ease: "steps(2)", repeat: 13, yoyo: true}}, 0.1);',
           f'tl.fromTo("#nc-so-luz", {{opacity: 1}}, {{opacity: 0.75, duration: 0.2, ease: "steps(2)", repeat: 13, yoyo: true}}, 0.1);']
    js += g_zz("nc-du", L(27.1, s), d - L(27.1, s) - 0.1)
    scene_file(s, 24.05, 28.4, "\n    ".join(html), js)

    # 7. Cierre
    s = "cierre"; a, e = 28.4, DUR
    mini = "".join(f'<div class="mini" id="cr-m{i}">{ICON[k]}</div>' for i, k in enumerate(["luna", "huevos", "pesas", "sol"]))
    html = [
        card("cr-a", "top", [IL.retrato("baja", "cr-pb")], [(["¿Este?"], "5 h · móvil · bollo<br>· sofá", "")]),
        card("cr-b", "bot", [IL.retrato("alta", "cr-pa")], [(["¿O este?"], "8 h · luz · huevos<br>· pesas", "")]),
        '<div id="cr-bg"></div>',
        '<div class="cr-block" id="cr-sup">'
        f'<div id="cr-bote">{ICON["bote"]}</div>'
        '<svg id="cr-x" viewBox="0 0 120 120" fill="none" stroke="#FF7A1A" stroke-width="12" stroke-linecap="round">'
        '<path id="cr-x1" d="M18 18 L102 102" pathLength="1"/><path id="cr-x2" d="M102 18 L18 102" pathLength="1"/></svg>'
        '<div class="cr-small">No está en un</div><div class="cr-big">suplemento</div></div>',
        '<div class="cr-block" id="cr-dia"><div class="cr-small">Está en lo que haces</div>'
        f'<div class="cr-big naranja" id="cr-cada">cada día</div><div id="cr-minis">{mini}</div></div>',
        badge("cr-q", "¿CUÁL ERES TÚ?"),
        '<div id="cr-cta"><span>SÍGUEME PARA HACKEAR TUS HORMONAS</span></div>',
    ]
    css = """
#cr-bg { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: radial-gradient(ellipse at 44% 40%, #1A120C 0%, #0A0A0A 60%); opacity: 0; }
.cr-block { position: absolute; left: 48px; width: 840px; top: 330px; height: 800px; display: flex; flex-direction: column;
  align-items: center; justify-content: center; text-align: center; opacity: 0; }
#cr-bote { width: 300px; height: 300px; color: #8C939D; }
#cr-bote svg, #cr-x { width: 100%; height: 100%; display: block; }
#cr-x { position: absolute; width: 300px; height: 300px; left: 270px; top: 120px; }
#cr-x path { stroke-dasharray: 1; stroke-dashoffset: 1; }
.cr-small { font-weight: 800; font-size: 46px; color: #C8CDD4; text-transform: uppercase; letter-spacing: 0.04em; margin-top: 26px; }
.cr-big { font-weight: 900; font-size: 100px; line-height: 1; color: #F2F2F2; text-transform: uppercase; letter-spacing: -0.02em; }
.cr-big.naranja { color: #FF7A1A; }
#cr-minis { display: flex; gap: 40px; margin-top: 60px; }
.mini { width: 130px; height: 130px; color: #FF7A1A; opacity: 0; }
.mini svg { width: 100%; height: 100%; display: block; }
#cr-q span { background: #FF7A1A; color: #0A0A0A; font-size: 38px; }
#cr-cta { position: absolute; left: 48px; width: 904px; top: 637px; height: 80px; display: flex; justify-content: center; opacity: 0; }
#cr-cta span { display: block; background: #F2F2F2; color: #0A0A0A; font-weight: 900; font-size: 30px; letter-spacing: 0.01em;
  line-height: 80px; padding: 0 28px; border-radius: 40px; white-space: nowrap; box-shadow: 0 10px 34px rgba(0,0,0,.7); }
"""
    js = [
        f'tl.fromTo("#cr-bg", {{opacity: 0}}, {{opacity: 1, duration: 0.25}}, {L(28.45, s):.2f});',
        f'tl.fromTo("#cr-sup", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.35, ease: "power3.out"}}, {L(28.54, s):.2f});',
        f'tl.to("#cr-x1", {{strokeDashoffset: 0, duration: 0.18, ease: "power2.out"}}, {L(30.10, s):.2f});',
        f'tl.to("#cr-x2", {{strokeDashoffset: 0, duration: 0.18, ease: "power2.out"}}, {L(30.22, s):.2f});',
        f'tl.to("#cr-sup", {{opacity: 0, duration: 0.15}}, {L(30.62, s) - 0.15:.2f});',
        f'tl.fromTo("#cr-dia", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}}, {L(30.67, s):.2f});',
        f'tl.fromTo("#cr-cada", {{opacity: 0, scale: 0.8}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)"}}, {L(31.67, s):.2f});',
    ]
    for i in range(4):
        js.append(f'tl.fromTo("#cr-m{i}", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.25, ease: "back.out(2)"}}, {L(31.0 + i * 0.22, s):.2f});')
    t = L(32.30, s)
    js += [
        f'tl.to("#cr-dia", {{opacity: 0, duration: 0.15}}, {t - 0.15:.2f});',
        f'tl.to("#cr-bg", {{opacity: 0, duration: 0.3}}, {t:.2f});',
    ]
    js += anim_card_in("cr-a", t, e - a - t) + anim_card_in("cr-b", t, e - a - t)
    js += anim_text("cr-a", 0, t + 0.1) + anim_text("cr-b", 0, t + 0.45)
    js += anim_badge("cr-q", t + 0.05, L(33.7, s))
    js += [f'tl.fromTo("#cr-cta", {{opacity: 0, scale: 0.8}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.2)"}}, {L(33.7, s):.2f});']
    js += g_respira("cr-pb-h", t, e - a - t - 0.2)
    js += [rot("cr-pa-h-armN-u", -12, t + 0.5, 0.35, "sine.inOut", repeat=5, yoyo=True)]
    scene_file(s, a, e, "\n    ".join(html), js, css)


# ---------------------------------------------------------------- marco y rótulos fijos
def build_frame():
    """marco: fondo (debajo de las escenas). hud: rótulo y medidor de cada tarjeta (encima)."""
    marco = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; background: #0A0A0A; }}
    #mc-glow-t {{ position: absolute; left: 0; top: 0; width: 1080px; height: 760px;
      background: radial-gradient(ellipse at 44% 62%, #1A1E24 0%, rgba(10,10,10,0) 62%); }}
    #mc-glow-b {{ position: absolute; left: 0; top: 640px; width: 1080px; height: 760px;
      background: radial-gradient(ellipse at 44% 40%, #3A1E0C 0%, rgba(10,10,10,0) 62%); }}
  </style>
  <div id="root" data-composition-id="marco" data-width="1080" data-height="1920" data-duration="{DUR:.0f}">
    <div id="mc-glow-t"></div>
    <div id="mc-glow-b"></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#mc-glow-b", {{opacity: 0.7}}, {{opacity: 1, duration: 28, ease: "none"}}, 0);
    window.__timelines["marco"] = tl;
  </script>
</template>
"""
    open(os.path.join(COMP, "marco.html"), "w").write(marco)

    ax, w = CARD_X + TX_X - 20, TX_W + 20
    arrow = {"down": '<svg viewBox="0 0 20 20"><path d="M10 3 V16 M4 10 L10 16 L16 10" stroke="currentColor" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
             "up": '<svg viewBox="0 0 20 20"><path d="M10 17 V4 M4 10 L10 4 L16 10" stroke="currentColor" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'}
    hud = f"""<template>
  <style>
    {FONT}
    #root {{ position: absolute; inset: 0; font-family: "HHMont", sans-serif; }}
    .hd {{ position: absolute; left: {ax}px; width: {w}px; height: 76px; }}
    #hd-top {{ top: {CARD_Y["top"] + 98}px; }} #hd-bot {{ top: {CARD_Y["bot"] + 98}px; }}
    .row {{ display: flex; justify-content: space-between; gap: 14px; align-items: center; height: 40px; }}
    .lab {{ font-weight: 800; font-size: 28px; letter-spacing: 0.03em; text-transform: uppercase; }}
    #hd-top .lab {{ color: #9AA1AB; }} #hd-bot .lab {{ color: #F2F2F2; }}
    .tag {{ display: flex; align-items: center; gap: 4px; font-weight: 900; font-size: 28px; letter-spacing: 0.04em; padding: 2px 10px 2px 12px; border-radius: 8px; }}
    .tag svg {{ width: 24px; height: 24px; display: block; }}
    #hd-top .tag {{ background: #2A2E34; color: #C8CDD4; }}
    #hd-bot .tag {{ background: #FF7A1A; color: #0A0A0A; }}
    .track {{ margin-top: 14px; width: {w}px; height: 16px; border-radius: 8px; background: rgba(255,255,255,.12); overflow: hidden; }}
    #hd-bot .track {{ background: rgba(255,122,26,.18); }}
    .fill {{ width: {w}px; height: 16px; border-radius: 8px; transform-origin: 0 50%; }}
    #hd-fill-top {{ background: linear-gradient(90deg, #5E646D, #A3AAB4); }}
    #hd-fill-bot {{ background: linear-gradient(90deg, #B8500D, #FF7A1A 70%, #FFB066); box-shadow: 0 0 18px rgba(255,122,26,.7); }}
  </style>
  <div id="root" data-composition-id="hud" data-width="1080" data-height="1920" data-duration="{DUR:.0f}">
    <div class="hd" id="hd-top"><div class="row"><span class="lab">Testosterona</span><span class="tag">BAJA {arrow["down"]}</span></div>
      <div class="track"><div class="fill" id="hd-fill-top"></div></div></div>
    <div class="hd" id="hd-bot"><div class="row"><span class="lab">Testosterona</span><span class="tag">ALTA {arrow["up"]}</span></div>
      <div class="track"><div class="fill" id="hd-fill-bot"></div></div></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    // Niveles ilustrativos (no son datos): la barra de arriba baja, la de abajo sube.
    tl.fromTo("#hd-fill-top", {{ scaleX: 0.5 }}, {{ scaleX: 0.5, duration: 0.01 }}, 0);
    tl.fromTo("#hd-fill-bot", {{ scaleX: 0.5 }}, {{ scaleX: 0.5, duration: 0.01 }}, 0);
    const top = [[2.75, 0.22], [6.6, 0.19], [9.1, 0.15], [13.6, 0.1], [17.6, 0.08], [21.2, 0.06], [25.0, 0.04]];
    const bot = [[1.2, 0.56], [10.45, 0.64], [11.7, 0.7], [19.5, 0.8], [22.8, 0.88], [27.1, 0.95]];
    top.forEach(([t, v]) => tl.to("#hd-fill-top", {{ scaleX: v, duration: 0.6, ease: "power3.out" }}, t));
    bot.forEach(([t, v]) => tl.to("#hd-fill-bot", {{ scaleX: v, duration: 0.6, ease: "power3.out" }}, t));
    // en el cierre se apaga y vuelve con los retratos
    tl.to(".hd", {{ opacity: 0, duration: 0.2 }}, 28.4);
    tl.to(".hd", {{ opacity: 1, duration: 0.3 }}, 32.45);
    window.__timelines["hud"] = tl;
  </script>
</template>
"""
    open(os.path.join(COMP, "hud.html"), "w").write(hud)


# ---------------------------------------------------------------- subtítulos
HIGHLIGHT = {"testosterona", "suelos", "cinco", "ocho", "diez", "quince", "tres", "nueve", "dos", "móvil", "luz",
             "proteína", "pesas", "suplemento", "día"}


def load_words():
    data = json.load(open(os.path.join(HERE, "assets", "transcript.json")))
    words = data if isinstance(data, list) else data["words"]
    out = []
    for w in words:
        t = w["text"].strip()
        if t == "día.¿Cuál":  # Whisper juntó dos palabras
            mid = (w["start"] + w["end"]) / 2
            out += [{"text": "día.", "start": w["start"], "end": mid}, {"text": "¿Cuál", "start": mid, "end": w["end"]}]
        else:
            out.append({"text": t, "start": w["start"], "end": w["end"]})
    return out


FUNC = {"la", "las", "el", "los", "de", "y", "a", "en", "un", "una", "tu", "por", "que", "es", "lo", "o", "su", "no"}


def groups(words):
    """Grupos de 1–3 palabras, cortando en la puntuación y sin acabar en "la", "de", "y"…"""
    ws = []
    for w in words:
        if w["text"].startswith("¿Cuál"):  # la pregunta final ya está en pantalla
            break
        ws.append(w)
    gs, cur = [], []
    for i, w in enumerate(ws):
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        cur.append(w)
        txt = " ".join(x["text"] for x in cur)
        punct = re.search(r"[.,:?!]$", w["text"]) is not None
        full = nxt is None or len(cur) >= 3 or len(txt + " " + nxt["text"]) > 18
        if punct or full:
            if not punct and nxt is not None and len(cur) > 1 and re.sub(r"\W", "", cur[-1]["text"]).lower() in FUNC:
                carry = cur.pop()
                gs.append(cur); cur = [carry]
            else:
                gs.append(cur); cur = []
    if cur:
        gs.append(cur)
    return gs


def build_captions():
    words = load_words()
    gs = groups(words)
    html, js = [], []
    for gi, g in enumerate(gs):
        start = max(0.1, g[0]["start"] - 0.05)
        nxt_start = gs[gi + 1][0]["start"] - 0.05 if gi + 1 < len(gs) else g[-1]["end"] + 0.4
        end = min(max(g[-1]["end"] + 0.15, start + 0.4), nxt_start)
        spans = []
        for wi, w in enumerate(g):
            clean = re.sub(r"[.,:?!¿]", "", w["text"]).lower()
            cls = "w hi" if clean in HIGHLIGHT else "w"
            spans.append(f'<span class="{cls}" id="cg{gi}w{wi}">{re.sub(r"[.,:]$", "", w["text"])}</span>')
        html.append(f'<div class="cg" id="cg{gi}" data-layout-allow-safe-zone>{" ".join(spans)}</div>')
        js.append(f'tl.fromTo("#cg{gi}", {{opacity: 0, y: 6}}, {{opacity: 1, y: 0, duration: 0.12, ease: "power2.out"}}, {start:.2f});')
        for wi, w in enumerate(g):
            js.append(f'tl.fromTo("#cg{gi}w{wi}", {{scale: 1.06}}, {{scale: 1, duration: 0.2, ease: "power2.out"}}, {w["start"]:.2f});')
        js.append(f'tl.to("#cg{gi}", {{opacity: 0, duration: 0.1, ease: "power2.in"}}, {end - 0.1:.2f});')
        js.append(f'tl.set("#cg{gi}", {{opacity: 0, visibility: "hidden"}}, {end:.2f});')
    css = """
#root { position: absolute; inset: 0; font-family: "HHMont", sans-serif; }
.cg { position: absolute; left: 48px; width: 840px; bottom: 640px; text-align: center; opacity: 0;
  font-weight: 900; font-size: 60px; line-height: 1; white-space: nowrap; text-transform: uppercase; color: #F2F2F2; overflow: visible; }
.w { display: inline-block; margin: 0 0.13em; text-shadow: 0 4px 18px rgba(0,0,0,.85); }
.w.hi { color: #FF7A1A; }
"""
    body = f"""<template>
  <style>
    {FONT}
    {css}
  </style>
  <div id="root" data-composition-id="subtitulos" data-width="1080" data-height="1920" data-duration="{DUR:.2f}">
    {chr(10).join('    ' + h for h in html).strip()}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + l for l in js).strip()}
    window.__timelines["subtitulos"] = tl;
  </script>
</template>
"""
    with open(os.path.join(COMP, "subtitulos.html"), "w") as f:
        f.write(body)
    return gs


if __name__ == "__main__":
    os.makedirs(COMP, exist_ok=True)
    build_frame()
    build_scenes()
    gs = build_captions()
    for g in gs:
        print(f'{g[0]["start"]:6.2f}  ' + " ".join(w["text"] for w in g))

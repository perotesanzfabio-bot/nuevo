#!/usr/bin/env python3
"""Genera las escenas y los subtítulos del Short "Testosterona baja vs alta".

Los tiempos salen de assets/transcript.json (Whisper sobre assets/voz.wav, la voz de
ElevenLabs a 1,2x). Ejecuta `python3 build.py` y luego revisa con HyperFrames.
"""
import json, os, re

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

# Cajas de contenido (zona segura de Shorts: x 48–888, y 288–1248)
BOX = {"top": 404, "bot": 832}   # y de arriba del contenido de cada panel (alto 300)


def card(cid, side, icon=None, big="", sub="", small=""):
    """Tarjeta de un panel: icono a la izquierda y texto a la derecha (o texto centrado)."""
    cls = f"card {side}" + ("" if icon else " solo")
    ic = f'<div class="ic" id="{cid}-ic">{ICON[icon]}</div>' if icon else ""
    sm = f'<div class="small">{small}</div>' if small else ""
    return (f'<div class="{cls}" id="{cid}">{ic}<div class="tx" id="{cid}-tx">'
            f'<div class="big">{big}</div><div class="sub">{sub}</div>{sm}</div></div>')


def badge(bid, text):
    return f'<div class="badge" id="{bid}"><span>{text}</span></div>'


SCENE_CSS = """
#root { position: absolute; inset: 0; font-family: "HHMont", sans-serif; }
.card { position: absolute; left: 120px; width: 768px; height: 300px; display: flex; align-items: center; gap: 34px; opacity: 0; }
.card.top { top: 404px; } .card.bot { top: 832px; }
.card.solo { justify-content: center; text-align: center; }
.card.top { height: 280px; }
.ic { width: 250px; height: 250px; flex: none; }
.ic svg { width: 100%; height: 100%; display: block; }
.top .ic { color: #8C939D; } .bot .ic { color: #FF7A1A; }
.tx { display: flex; flex-direction: column; gap: 6px; }
.big { font-weight: 900; font-size: 104px; line-height: 1; letter-spacing: -0.02em; text-transform: uppercase; }
.top .big { color: #D5D9DF; } .bot .big { color: #FF7A1A; }
.sub { font-weight: 800; font-size: 36px; line-height: 1.15; letter-spacing: 0.04em; text-transform: uppercase; }
.top .sub { color: #8C939D; } .bot .sub { color: #F2F2F2; }
.small { font-weight: 600; font-size: 28px; color: #6E747C; margin-top: 10px; }
.badge { position: absolute; left: 0; width: 1008px; top: 690px; height: 56px; display: flex; justify-content: center; opacity: 0; }
.badge span { display: block; background: #F2F2F2; color: #0A0A0A; font-weight: 900; font-size: 36px; letter-spacing: 0.08em;
  line-height: 56px; padding: 0 30px; border-radius: 28px; }
"""


def anim_card(cid, t_in, t_out=None, has_icon=True):
    js = [f'tl.fromTo("#{cid}", {{opacity: 0}}, {{opacity: 1, duration: 0.18, ease: "power2.out"}}, {t_in:.2f});']
    if has_icon:
        js.append(f'tl.fromTo("#{cid}-ic", {{scale: 0.6, rotation: -8}}, {{scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2.2)"}}, {t_in:.2f});')
    js.append(f'tl.fromTo("#{cid}-tx", {{y: 34}}, {{y: 0, duration: 0.4, ease: "power3.out"}}, {t_in + 0.05:.2f});')
    if t_out is not None:
        js.append(f'tl.to("#{cid}", {{opacity: 0, duration: 0.15, ease: "power2.in"}}, {t_out - 0.15:.2f});')
    return js


def anim_badge(bid, t_in, t_out=None):
    js = [f'tl.fromTo("#{bid}", {{opacity: 0, scale: 0.7}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)"}}, {t_in:.2f});']
    if t_out is not None:
        js.append(f'tl.to("#{bid}", {{opacity: 0, duration: 0.15}}, {t_out - 0.15:.2f});')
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


# ---------------------------------------------------------------- escenas
def build_scenes():
    # 1. Gancho
    s = "hook"; e = 4.3
    html = [card("hk-dos", "top", None, "Dos<br>hombres", ""),
            card("hk-misma", "bot", None, "Misma edad", ""),
            card("hk-suelos", "top", "abajo", "Por los<br>suelos", ""),
            badge("hk-q", "¿CUÁL ERES TÚ?")]
    js = []
    # frame 0 = miniatura: el titular ya está en pantalla
    js += ['tl.set("#hk-dos", {opacity: 1}, 0);', 'tl.set("#hk-q", {opacity: 1}, 0);',
           'tl.fromTo("#hk-dos-tx", {scale: 1.08}, {scale: 1, duration: 0.6, ease: "power3.out"}, 0);']
    js += [f'tl.to("#hk-dos", {{opacity: 0, duration: 0.15}}, {L(2.69, s) - 0.15:.2f});']
    js += anim_card("hk-misma", L(1.13, s), None, False)
    js += anim_card("hk-suelos", L(2.69, s), None, True)
    scene_file(s, 0, e, "\n    ".join(html), js)

    # 2. Mañana
    s = "manana"; a, e = 4.3, 11.95
    html = [badge("mn-hora", "7:00"),
            card("mn-5h", "top", "luna", "5 h", "de sueño"),
            card("mn-movil", "top", "movil", "Móvil", "nada más<br>despertar"),
            card("mn-8h", "bot", "luna", "8 h", "de sueño"),
            card("mn-luz", "bot", "sol", "Luz", "natural al<br>despertar")]
    js = anim_badge("mn-hora", L(4.42, s))
    js += anim_card("mn-5h", L(6.00, s), L(7.41, s))
    js += anim_card("mn-movil", L(7.41, s))
    js += anim_card("mn-8h", L(9.68, s), L(10.67, s))
    js += anim_card("mn-luz", L(10.67, s))
    scene_file(s, a, e, "\n    ".join(html), js)

    # 3. El dato
    s = "dato"; a, e = 11.95, 16.8
    html = [badge("dt-badge", "1 SEMANA"),
            card("dt-num", "top", None, '<span id="dt-n1">−10</span> a <span id="dt-n2">−15</span> %',
                 "testosterona durmiendo 5 h", "Leproult y Van Cauter, JAMA 2011"),
            card("dt-8h", "bot", "luna", "8 h", "duerme lo<br>suficiente")]
    js = anim_badge("dt-badge", L(12.12, s))
    js += anim_card("dt-num", L(13.55, s), None, False)
    js += [f'tl.fromTo("#dt-num .big", {{scale: 1.25}}, {{scale: 1, duration: 0.5, ease: "power4.out"}}, {L(13.55, s):.2f});',
           f'tl.fromTo("#dt-n2", {{opacity: 0.25}}, {{opacity: 1, duration: 0.2}}, {L(15.38, s):.2f});']
    js += anim_card("dt-8h", L(12.4, s))
    css = ".card.top.solo .big { font-size: 112px; color: #F2F2F2; } #dt-num .tx { align-items: center; }"
    scene_file(s, a, e, "\n    ".join(html), js, css)

    # 4. Desayuno
    s = "desayuno"; a, e = 16.8, 20.15
    html = [badge("ds-badge", "DESAYUNO"),
            card("ds-bollo", "top", "bollo", "Bollo", "+ 3 cafés"),
            card("ds-huevos", "bot", "huevos", "Huevos", "+ proteína")]
    js = anim_badge("ds-badge", L(16.96, s))
    js += anim_card("ds-bollo", L(17.52, s))
    js += anim_card("ds-huevos", L(18.87, s))
    scene_file(s, a, e, "\n    ".join(html), js)

    # 5. Tarde
    s = "tarde"; a, e = 20.15, 24.05
    html = [badge("tr-badge", "TARDE"),
            card("tr-silla", "top", "silla", "9 h", "sentado"),
            card("tr-pesas", "bot", "pesas", "Pesas", "3 veces<br>por semana")]
    js = anim_badge("tr-badge", L(20.59, s))
    js += anim_card("tr-silla", L(21.15, s))
    js += anim_card("tr-pesas", L(22.40, s))
    scene_file(s, a, e, "\n    ".join(html), js)

    # 6. Noche
    s = "noche"; a, e = 24.05, 28.4
    html = [badge("nc-badge", "NOCHE"),
            card("nc-latas", "top", "latas", "2:00", "cervezas<br>+ pantalla"),
            card("nc-cama", "bot", "luna", "23:00", "cena y<br>a dormir")]
    js = anim_badge("nc-badge", L(24.38, s))
    js += anim_card("nc-latas", L(24.98, s))
    js += anim_card("nc-cama", L(27.07, s))
    scene_file(s, a, e, "\n    ".join(html), js)

    # 7. Cierre
    s = "cierre"; a, e = 28.4, DUR
    mini = "".join(f'<div class="mini" id="cr-m{i}">{ICON[k]}</div>' for i, k in enumerate(["luna", "huevos", "pesas", "sol"]))
    html = [
        '<div id="cr-bg"></div>',
        '<div class="cr-block" id="cr-sup">'
        f'<div id="cr-bote">{ICON["bote"]}</div>'
        '<svg id="cr-x" viewBox="0 0 120 120" fill="none" stroke="#FF7A1A" stroke-width="12" stroke-linecap="round">'
        '<path id="cr-x1" d="M18 18 L102 102" pathLength="1"/><path id="cr-x2" d="M102 18 L18 102" pathLength="1"/></svg>'
        '<div class="cr-small">No está en un</div><div class="cr-big">suplemento</div></div>',
        '<div class="cr-block" id="cr-dia"><div class="cr-small">Está en lo que haces</div>'
        f'<div class="cr-big naranja" id="cr-cada">cada día</div><div id="cr-minis">{mini}</div></div>',
        '<div id="cr-q"><div class="q1">¿Cuál de los dos</div><div class="q2">eres tú?</div></div>',
        '<div id="cr-cta"><span>SÍGUEME PARA HACKEAR TUS HORMONAS</span></div>',
    ]
    css = """
#cr-bg { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: #0A0A0A; opacity: 0; }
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
#cr-q { position: absolute; left: 120px; width: 768px; top: 420px; height: 260px; background: #0A0A0A; border: 5px solid #FF7A1A;
  border-radius: 32px; display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0; }
#cr-q .q1 { font-weight: 800; font-size: 56px; color: #F2F2F2; text-transform: uppercase; }
#cr-q .q2 { font-weight: 900; font-size: 112px; line-height: 1; color: #FF7A1A; text-transform: uppercase; }
#cr-cta { position: absolute; left: 120px; width: 768px; top: 900px; height: 80px; display: flex; justify-content: center; opacity: 0; }
#cr-cta span { display: block; background: #FF7A1A; color: #0A0A0A; font-weight: 900; font-size: 30px; letter-spacing: 0.01em;
  line-height: 80px; padding: 0 24px; border-radius: 40px; white-space: nowrap; }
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
    js += [
        f'tl.to("#cr-dia", {{opacity: 0, duration: 0.15}}, {L(32.30, s) - 0.15:.2f});',
        f'tl.to("#cr-bg", {{opacity: 0, duration: 0.3}}, {L(32.30, s):.2f});',
        f'tl.fromTo("#cr-q", {{opacity: 0, scale: 0.85}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)"}}, {L(32.35, s):.2f});',
        f'tl.fromTo("#cr-cta", {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: 0.35, ease: "power3.out"}}, {L(33.7, s):.2f});',
    ]
    scene_file(s, a, e, "\n    ".join(html), js, css)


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
        html.append(f'<div class="cg" id="cg{gi}">{" ".join(spans)}</div>')
        js.append(f'tl.fromTo("#cg{gi}", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: 0.12, ease: "power2.out"}}, {start:.2f});')
        for wi, w in enumerate(g):
            js.append(f'tl.fromTo("#cg{gi}w{wi}", {{scale: 1.12}}, {{scale: 1, duration: 0.2, ease: "power2.out"}}, {w["start"]:.2f});')
        js.append(f'tl.to("#cg{gi}", {{opacity: 0, duration: 0.1, ease: "power2.in"}}, {end - 0.1:.2f});')
        js.append(f'tl.set("#cg{gi}", {{opacity: 0, visibility: "hidden"}}, {end:.2f});')
    css = """
#root { position: absolute; inset: 0; font-family: "HHMont", sans-serif; }
.cg { position: absolute; left: 48px; width: 840px; bottom: 704px; text-align: center; opacity: 0;
  font-weight: 900; font-size: 60px; line-height: 1.05; white-space: nowrap; text-transform: uppercase; color: #F2F2F2; overflow: visible; }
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
    build_scenes()
    gs = build_captions()
    for g in gs:
        print(f'{g[0]["start"]:6.2f}  ' + " ".join(w["text"] for w in g))

#!/usr/bin/env python3
"""Genera el Short 02 "5 señales de cortisol alto" (HyperFrames).

- La voz es assets/voz.wav (ElevenLabs a 1,2x). Los tiempos de cada palabra salen de Whisper
  (assets/transcript.json) corregidos con los silencios reales del audio (ffmpeg silencedetect):
  Whisper se iba hasta 0,4 s en algunas palabras.
- Todos los cortes y animaciones se anclan a palabras, no a segundos fijos.
- Escribe compositions/*.html e index.html. Luego: hyperframes check / snapshot / render.
"""
import json, math, os, re, subprocess

import escenas as ES

HERE = os.path.dirname(os.path.abspath(__file__))
COMP = os.path.join(HERE, "compositions")
VOZ = os.path.join(HERE, "assets", "voz.wav")
FONT = ('@font-face { font-family: "HHMont"; src: url("assets/fonts/Montserrat-latin.woff2") format("woff2"); '
        'font-weight: 100 900; }')
FUNC = {"la", "las", "el", "los", "de", "y", "a", "en", "un", "una", "tu", "por", "que", "es", "lo", "o", "su", "no", "te", "se", "sin",
        "con", "para", "ya"}
RED, ORANGE, GOLD, WHITE, GRAY = "#FF3B30", "#FF7A1A", "#E9B949", "#F2F2F2", "#9AA1AB"
CARD_X, CARD_Y, CARD_W, CARD_H = 30, 322, 1020, 800
U = CARD_W / ES.W  # px por unidad de ilustración


# ================================================================ tiempos de la voz
def norm(t):
    return re.sub(r"[^\wáéíóúñü]", "", t.lower())


def audio_dur():
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VOZ],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def silencios():
    err = subprocess.run(["ffmpeg", "-v", "info", "-i", VOZ, "-af", "silencedetect=noise=-38dB:d=0.1", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    s0 = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    s1 = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    total = audio_dur()
    while len(s1) < len(s0):
        s1.append(total)
    return list(zip(s0, s1)), total


def palabras():
    data = json.load(open(os.path.join(HERE, "assets", "transcript.json")))
    raw = data if isinstance(data, list) else data["words"]
    sil, total = silencios()
    ws = []
    for w in raw:
        t, a, b = w["text"].strip(), w["start"], w["end"]
        if t == "Yel":  # Whisper juntó "Y el"
            ws += [dict(text="Y", start=a, end=(a + b) / 2), dict(text="el", start=(a + b) / 2, end=b)]
            continue
        m = re.match(r"^(.+?[.?!])(¿.+)$", t)  # "testosterona.¿Cómo"
        if m:
            cut = next(((x0, x1) for x0, x1 in sil if a < x0 < b), ((a + b) / 2, (a + b) / 2))
            ws += [dict(text=m.group(1), start=a, end=cut[0]), dict(text=m.group(2), start=cut[1], end=b)]
            continue
        ws.append(dict(text=t.replace("%", " %"), start=a, end=b))

    # pausas internas → fronteras entre palabras (la más cercana; las que acaban en puntuación pesan doble)
    inner = [(x0, x1) for x0, x1 in sil if x0 > 0.05 and x1 < total - 0.05]
    lead = next((x1 for x0, x1 in sil if x0 <= 0.05), 0.0)
    tail = next((x0 for x0, x1 in sil if x1 >= total - 0.05), total)
    bounds, prev = [], -1
    for x0, x1 in inner:
        mid, best, bs = (x0 + x1) / 2, None, 1e9
        for b in range(prev + 1, len(ws) - 1):
            bm = (ws[b]["end"] + ws[b + 1]["start"]) / 2
            sc = abs(bm - mid) * (0.5 if re.search(r"[.,?!:]$", ws[b]["text"]) else 1.0)
            if norm(ws[b]["text"]) in FUNC:  # casi nunca se para justo después de "la", "de", "sin"…
                sc *= 3
            if sc < bs:
                best, bs = b, sc
        bounds.append(best)
        prev = best
    starts = [lead] + [x1 for _, x1 in inner]
    ends = [x0 for x0, _ in inner] + [tail]
    idx = [-1] + bounds + [len(ws) - 1]
    for k in range(len(idx) - 1):
        grp = ws[idx[k] + 1: idx[k + 1] + 1]
        if not grp:
            continue
        grp[-1]["pausa"] = True  # tras esta palabra hay un silencio real
        a, b = grp[0]["start"], grp[-1]["end"]
        ss, se = starts[k], ends[k]
        for i, w in enumerate(grp):
            if b - a < 0.05:
                w["start"] = ss + (se - ss) * i / len(grp)
                w["end"] = ss + (se - ss) * (i + 1) / len(grp)
            else:
                w["start"] = ss + (w["start"] - a) * (se - ss) / (b - a)
                w["end"] = ss + (w["end"] - a) * (se - ss) / (b - a)
    return ws, total


WORDS, AUDIO = palabras()


def w(word, n=0, end=False):
    hits = [x for x in WORDS if norm(x["text"]) == norm(word)]
    return round(hits[n]["end" if end else "start"], 3)


# ---------------------------------------------------------------- anclas
T = dict(
    duermes=w("duermes?"), mira=w("mira"), cinco1=w("cinco", 0), senales=w("señales"), cortisol1=w("cortisol", 0),
    nubes=w("nubes"), una=w("una", 0), despiertas2=w("despiertas", 1), cabeza=w("cabeza"), mil=w("mil"),
    cuerpo=w("tu", 1), alerta=w("alerta"),
    dos=w("dos"), manana1=w("por", 1), muerto=w("muerto"), noche1=w("y", 1), acelerado=w("acelerado"),
    tres=w("tres", 1), estres=w("estrés"), pide=w("pide"), dulce=w("dulce"),
    cuatro=w("cuatro", 0), pillas=w("pillas"), resfriados=w("resfriados"),
    cinco2=w("cinco", 1), cero=w("cero"), ganas=w("ganas"),
    mucho=w("mucho"), cortisol2=w("cortisol", 1), frenar=w("frenar"), testosterona=w("testosterona"),
    como=w("¿cómo"), duerme=w("duerme"), una2=w("una", 1), cuatro2=w("cuatro", 1), horas=w("horas"),
    sube=w("sube"), tarde=w("tarde"), un37=w("un", 0), p37=w("37 %"), p37e=w("37 %", end=True),
    veinte=w("20"), parque=w("parque"), sin=w("sin"), movil=w("móvil"), bajan=w("bajan"),
    cafe=w("café"), solo=w("solo"), manana3=w("mañana", 2),
    cuantas=w("¿cuántas"), tienes=w("tienes"), guardalo=w("guárdalo"), fin=round(AUDIO, 3),
)
DUR = round(AUDIO + 1.1, 2)
LEAD = 0.08  # el corte llega un pelo antes de la palabra

SCENES = [  # (id, inicio, fin)
    ("hook", 0.0, T["cinco1"] - LEAD),
    ("titulo", T["cinco1"] - LEAD, T["una"] - LEAD),
    ("alerta", T["una"] - LEAD, T["dos"] - LEAD),
    ("ritmo", T["dos"] - LEAD, T["tres"] - LEAD),
    ("dulce", T["tres"] - LEAD, T["cuatro"] - LEAD),
    ("resfriado", T["cuatro"] - LEAD, T["cinco2"] - LEAD),
    ("ganas", T["cinco2"] - LEAD, T["mucho"] - LEAD),
    ("testo", T["mucho"] - LEAD, T["como"] - LEAD),
    ("como", T["como"] - LEAD, T["duerme"] - LEAD),
    ("duerme", T["duerme"] - LEAD, T["veinte"] - LEAD),
    ("parque", T["veinte"] - LEAD, T["cafe"] - 0.2),
    ("cafe", T["cafe"] - 0.2, T["cuantas"] - LEAD),
    ("cierre", T["cuantas"] - LEAD, DUR),
]
SC = {k: (a, b) for k, a, b in SCENES}


# ================================================================ utilidades JS
class TL:
    """Acumula líneas de GSAP con tiempos locales de la escena."""

    def __init__(self, t0=0.0, D=None):
        self.t0, self.D, self.lines, self.seen = t0, D, [], set()

    def rep(self, start, dur, want, yoyo=True):
        """Repeticiones que caben antes del final de la escena (y que acaban en reposo si es yoyo)."""
        if self.D is None:
            return want
        n = int((self.D - 0.03 - start) / dur) - 1
        if yoyo and n % 2 == 0:
            n -= 1
        return max(0, min(want, n))

    def L(self, t):  # tiempo global → local
        return max(0.0, t - self.t0)

    def add(self, s):
        self.lines.append(s)

    def set(self, sel, props, t=0.0):
        self.add(f'tl.set("{sel}", {props}, {t:.3f});')

    def to(self, sel, props, t, local=True):
        tt = t if local else self.L(t)
        self.add(f'tl.to("{sel}", {props}, {tt:.3f});')

    def fromto(self, sel, a, b, t, local=True):
        tt = t if local else self.L(t)
        if sel in self.seen:  # un segundo fromTo sobre el mismo objetivo rompe el estado al saltar: usar to
            self.add(f'tl.to("{sel}", {b}, {tt:.3f});')
            return
        self.seen.add(sel)
        self.add(f'tl.fromTo("{sel}", {a}, {b}, {tt:.3f});')

    def rot(self, sel, a, t, dur, ease="sine.inOut", repeat=0, yoyo=False, local=True):
        tt = t if local else self.L(t)
        extra = f", repeat: {repeat}, yoyo: {str(yoyo).lower()}" if repeat else ""
        self.add(f'tl.to("#{sel}", {{attr: {{transform: "rotate({a})"}}, duration: {dur:.2f}, ease: "{ease}"{extra}}}, {tt:.3f});')

    def js(self):
        return "\n    ".join(self.lines)


def framing(fx, fy, s, cx=CARD_W / 2, cy=CARD_H / 2):
    """x, y, scale para que el punto (fx, fy) de la tarjeta quede en (cx, cy), sin destapar bordes."""
    x = min(0.0, max(CARD_W - CARD_W * s, cx - fx * s))
    y = min(0.0, max(CARD_H - CARD_H * s, cy - fy * s))
    return f"{{x: {x:.1f}, y: {y:.1f}, scale: {s:.3f}"


def cam_set(tl, cid, fx, fy, s):
    tl.set(f"#{cid}-cam", framing(fx, fy, s) + "}")


def cam_to(tl, cid, fx, fy, s, t, dur, ease="power2.inOut"):
    tl.to(f"#{cid}-cam", framing(fx, fy, s) + f', duration: {dur:.2f}, ease: "{ease}"}}', t)


def u(x, y):
    """Coordenadas de ilustración → px de tarjeta."""
    return x * U, y * U


# ================================================================ piezas de tarjeta
CARD_CSS = f"""
#root {{ position: absolute; inset: 0; font-family: "HHMont", sans-serif; }}
.card {{ position: absolute; left: {CARD_X}px; top: {CARD_Y}px; width: {CARD_W}px; height: {CARD_H}px; border-radius: 34px;
  overflow: hidden; background: #0D0F13; box-shadow: 0 30px 80px rgba(0,0,0,.6); }}
.shk, .cam, .kb, .ill {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px; }}
.cam {{ transform-origin: 0 0; }}
.ill svg {{ display: block; width: {CARD_W}px; height: {CARD_H}px; }}
.tshade {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: 300px;
  background: linear-gradient(180deg, rgba(4,5,7,.78) 0%, rgba(4,5,7,.45) 55%, rgba(4,5,7,0) 100%); }}
.bshade {{ position: absolute; left: 0; bottom: 0; width: {CARD_W}px; height: 300px;
  background: linear-gradient(0deg, rgba(4,5,7,.82) 0%, rgba(4,5,7,.4) 60%, rgba(4,5,7,0) 100%); }}
.badge {{ position: absolute; left: 90px; top: 44px; width: 118px; height: 118px; border-radius: 26px; display: flex;
  align-items: center; justify-content: center; font-weight: 900; font-size: 92px; line-height: 1; color: #FFFFFF;
  box-shadow: 0 10px 40px rgba(0,0,0,.5); }}
.badge.sig {{ background: {RED}; box-shadow: 0 0 46px rgba(255,59,48,.55), 0 10px 40px rgba(0,0,0,.5); }}
.badge.sol {{ background: {ORANGE}; color: #0A0A0A; box-shadow: 0 0 46px rgba(255,122,26,.55), 0 10px 40px rgba(0,0,0,.5); }}
.ttl {{ position: absolute; left: 236px; top: 44px; width: 640px; height: 118px; display: flex; flex-direction: column;
  justify-content: center; }}
.ttl .l {{ display: block; font-weight: 900; font-size: 56px; line-height: 1.02; letter-spacing: -0.01em; text-transform: uppercase;
  color: {WHITE}; white-space: nowrap; text-shadow: 0 4px 22px rgba(0,0,0,.7); }}
.ttl .l.hi {{ color: {ORANGE}; }}
.flash {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px; background: #FFFFFF; opacity: 0; }}
.frame {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px; border-radius: 34px; box-sizing: border-box; }}
.frame.sig {{ border: 3px solid rgba(255,59,48,.55); box-shadow: inset 0 0 60px rgba(255,59,48,.16); }}
.frame.sol {{ border: 3px solid rgba(255,122,26,.7); box-shadow: inset 0 0 60px rgba(255,122,26,.16); }}
.frame.neu {{ border: 3px solid rgba(255,255,255,.12); }}
"""


def card(cid, kind, ills, badge=None, title=None, overlays="", hi_line=None):
    layers = "".join(f'<div class="ill" id="{cid}-i{i}">{svg}</div>' for i, svg in enumerate(ills))
    b = f'<div class="badge {kind}" id="{cid}-badge">{badge}</div>' if badge else ""
    tt = ""
    if title:
        tt = (f'<div class="ttl" id="{cid}-ttl">'
              + "".join(f'<span class="l{" hi" if i == hi_line else ""}" id="{cid}-l{i}">{l}</span>' for i, l in enumerate(title))
              + "</div>")
    shade = '<div class="tshade"></div>' if (badge or title) else ""
    return (f'<div class="card" id="{cid}"><div class="shk" id="{cid}-shk"><div class="cam" id="{cid}-cam">'
            f'<div class="kb" id="{cid}-kb">{layers}</div></div></div>{shade}{overlays}{b}{tt}'
            f'<div class="flash" id="{cid}-fl"></div><div class="frame {kind}"></div></div>')


def card_in(tl, cid, fx, fy, s, title_n=2, badge=True):
    """Entrada común: empujón de cámara, destello, número que salta y título que sube."""
    tl.set(f"#{cid}-cam", framing(fx, fy, s * 1.1) + "}")
    cam_to(tl, cid, fx, fy, s, 0, 0.6, "expo.out")
    tl.fromto(f"#{cid}-fl", "{opacity: 0.28}", '{opacity: 0, duration: 0.22, ease: "power2.out"}', 0)
    if badge:
        tl.fromto(f"#{cid}-badge", "{scale: 0.2, rotation: -16, opacity: 0}",
                  '{scale: 1, rotation: 0, opacity: 1, duration: 0.45, ease: "back.out(2.2)"}', 0.04)
    for i in range(title_n):
        tl.fromto(f"#{cid}-l{i}", "{y: 28, opacity: 0}", '{y: 0, opacity: 1, duration: 0.4, ease: "power3.out"}', 0.12 + 0.07 * i)


def shake(tl, sel, t, dur=0.7, intensity=0.4, freq=5.0, profile="handheld-normal-strong"):
    """Golpe de cámara con el componente camera-shake del registro (con envolvente: sube rápido y se apaga)."""
    k = math.log(50) / max(0.1, dur - 0.04)
    tl.add(f'if (window.cameraShake) window.cameraShake(tl, "{sel}", {{profile: "{profile}", intensity: {intensity}, '
           f'frequency: {freq}, duration: {dur}, at: {t:.3f}, envelope: function (t) {{ return t >= {dur} ? 0 : '
           f'(t < 0.04 ? t / 0.04 : Math.exp(-(t - 0.04) * {k:.3f})); }} }});')


def write_comp(cid, dur, css, html, js):
    body = f"""<template>
  <style>
    {FONT}
    {css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-duration="{dur:.3f}">
    {html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {js}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""
    open(os.path.join(COMP, f"{cid}.html"), "w").write(body)


# ================================================================ iconos
def ico(body, vb="0 0 120 120", cls="ico"):
    return f'<svg class="{cls}" viewBox="{vb}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


CHECK = '<path d="M22 62 L50 88 L98 32" fill="none" stroke="currentColor" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" pathLength="1"/>'
CROSS = ('<path d="M30 30 L90 90" fill="none" stroke="currentColor" stroke-width="16" stroke-linecap="round" pathLength="1"/>'
         '<path d="M90 30 L30 90" fill="none" stroke="currentColor" stroke-width="16" stroke-linecap="round" pathLength="1"/>')
TAZA = ('<path d="M22 46 H86 V84 a22 22 0 0 1 -22 22 H44 a22 22 0 0 1 -22 -22 Z" fill="#F2EDE6"/>'
        '<path d="M86 56 h6 a14 14 0 0 1 0 28 h-8" fill="none" stroke="#F2EDE6" stroke-width="8"/>'
        '<ellipse cx="54" cy="48" rx="30" ry="7" fill="#6B4A33"/>'
        '<path class="vapor" d="M42 34 q8 -10 0 -20 M56 34 q8 -10 0 -20 M70 34 q8 -10 0 -20" fill="none" stroke="#F2EDE6" stroke-width="5" stroke-linecap="round" opacity=".7"/>')
SOL = ('<circle cx="60" cy="60" r="22" fill="#FFD27A"/>'
       + "".join(f'<line x1="{60 + 32 * math.cos(a):.1f}" y1="{60 + 32 * math.sin(a):.1f}" x2="{60 + 46 * math.cos(a):.1f}" '
                 f'y2="{60 + 46 * math.sin(a):.1f}" stroke="#FFD27A" stroke-width="7" stroke-linecap="round"/>'
                 for a in [i * math.pi / 4 for i in range(8)]))
LUNA = '<path d="M74 18 A44 44 0 1 0 104 84 A36 36 0 1 1 74 18 Z" fill="#DDE3EA"/>'
RELOJ = ('<circle cx="60" cy="60" r="46" fill="none" stroke="currentColor" stroke-width="10"/>'
         '<path d="M60 30 V60 L80 72" fill="none" stroke="currentColor" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>')
MOVIL_OFF = ('<rect x="36" y="10" width="48" height="100" rx="10" fill="none" stroke="#F2F2F2" stroke-width="8"/>'
             '<path d="M16 104 L104 16" stroke="#FF3B30" stroke-width="12" stroke-linecap="round" pathLength="1"/>')
GUARDAR = '<path d="M30 12 H90 a6 6 0 0 1 6 6 V108 L60 84 L24 108 V18 a6 6 0 0 1 6 -6 Z" fill="currentColor"/>'
FLECHA_ABAJO = '<path d="M60 12 V100 M24 66 L60 104 L96 66" fill="none" stroke="currentColor" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>'
CORAZON = '<path d="M60 104 C20 76 8 54 14 36 C20 18 46 14 60 34 C74 14 100 18 106 36 C112 54 100 76 60 104 Z" fill="currentColor"/>'


# ================================================================ escenas
def sc_hook():
    cid, (a, b) = "hk", SC["hook"]
    tl = TL(a, b - a)
    svg = ES.esc_hook("il-hk")
    hx, hy = u(226, 300)          # cara
    clk = u(70, 288)              # despertador
    big = (f'<div id="hk-big"><span id="hk-h">3</span><span id="hk-c">:</span><span id="hk-m">00</span></div>')
    css = CARD_CSS + f"""
#hk-big {{ position: absolute; left: 0; top: 46px; width: {CARD_W}px; text-align: center; font-weight: 900; font-size: 250px;
  line-height: 1; letter-spacing: -0.02em; color: {RED}; text-shadow: 0 0 40px rgba(255,59,48,.75), 0 0 120px rgba(255,59,48,.45); }}
#hk-big span {{ display: inline-block; }}
"""
    html = card(cid, "sig", [svg], overlays=big)
    # Fotograma 0 = miniatura: 3:00 enorme y él mirando al techo.
    cam_set(tl, cid, (hx + clk[0]) / 2 + 40, hy - 40, 1.32)
    cam_to(tl, cid, (hx + clk[0]) / 2 + 60, hy - 20, 1.42, 0.05, tl.L(T["mira"]) - 0.08, "sine.inOut")
    # gira la cabeza hacia el reloj
    tl.rot("il-hk-h-head", -22, tl.L(T["duermes"]) - 0.6, 0.5, "power2.inOut")
    # dos puntos que parpadean cada segundo
    for i in range(4):
        if 1.05 + i < b - a:
            tl.to("#hk-c", '{opacity: 0.15, duration: 0.05}', 0.5 + i)
            tl.to("#hk-c", '{opacity: 1, duration: 0.05}', 1.0 + i)
    # "Mira esto": empujón hasta la cara, el 3:00 se aparta
    m = tl.L(T["mira"])
    cam_to(tl, cid, hx, hy, 2.15, m, 0.5, "expo.out")
    tl.to("#hk-big", '{y: -40, scale: 0.86, opacity: 0.35, duration: 0.45, ease: "power3.out"}', m)
    tl.fromto(f"#{cid}-fl", "{opacity: 0}", '{opacity: 0.22, duration: 0.06, yoyo: true, repeat: 1}', m)
    tl.rot("il-hk-h-head", -4, m + 0.05, 0.35, "power3.out")
    write_comp("hook", b - a, css, html, tl.js())


def sc_titulo():
    cid, (a, b) = "ti", SC["titulo"]
    tl = TL(a, b - a)
    css = f"""
#root {{ position: absolute; inset: 0; font-family: "HHMont", sans-serif; }}
#ti-shk {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
#ti-row {{ position: absolute; left: 0; top: 352px; width: 1080px; height: 300px; display: flex; align-items: flex-end;
  justify-content: center; gap: 26px; }}
#ti-5 {{ font-weight: 900; font-size: 300px; line-height: .8; color: {RED};
  text-shadow: 0 0 50px rgba(255,59,48,.7), 0 0 140px rgba(255,59,48,.35); }}
#ti-sen {{ font-weight: 900; font-size: 92px; line-height: 1; color: {WHITE}; letter-spacing: -0.01em; padding-bottom: 8px; }}
#ti-sen small {{ display: block; font-size: 34px; letter-spacing: .14em; color: {GRAY}; margin-bottom: 10px; }}
.glitch {{ position: absolute; left: 0; top: 690px; width: 1080px; height: 130px; text-align: center; }}
.glitch span, .glitch strong {{ position: absolute; left: 0; top: 0; width: 1080px; font-weight: 900; font-size: 116px; line-height: 1;
  letter-spacing: 0.02em; }}
.glitch span:first-child {{ color: #FF2A2A; transform: translateX(var(--gr, 0px)); opacity: .9; }}
.glitch span:nth-child(2) {{ color: #22D3EE; transform: translateX(var(--gb, 0px)); opacity: .9; }}
.glitch strong {{ color: {WHITE}; text-shadow: 0 0 30px rgba(255,59,48,.5); }}
#ti-flash {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: {RED}; opacity: 0; }}
"""
    html = ('<div id="ti-flash"></div><div id="ti-shk">'
            '<div id="ti-row"><div id="ti-5">5</div><div id="ti-sen">SEÑALES</div></div>'
            '<div class="glitch" id="ti-gl"><span data-layout-ignore>CORTISOL</span><span data-layout-ignore>CORTISOL</span><strong>CORTISOL</strong></div>'
            '</div>')
    c = tl.L(T["cinco1"])
    tl.fromto("#ti-5", "{scale: 2.2, opacity: 0}", '{scale: 1, opacity: 1, duration: 0.42, ease: "expo.out"}', c)
    tl.fromto("#ti-sen", "{x: 60, opacity: 0}", '{x: 0, opacity: 1, duration: 0.4, ease: "power3.out"}', tl.L(T["senales"]) - 0.05)
    g = tl.L(T["cortisol1"]) - 0.04
    tl.fromto("#ti-gl", "{opacity: 0, scale: 1.12}", '{opacity: 1, scale: 1, duration: 0.25, ease: "power3.out"}', g)
    tl.to("#ti-gl", "{'--gr': '-14px', '--gb': '14px', duration: 0.05, repeat: 7, yoyo: true, ease: 'steps(1)'}", g)
    n = tl.L(T["nubes"])
    tl.to("#ti-gl", "{'--gr': '-22px', '--gb': '22px', duration: 0.04, repeat: 9, yoyo: true, ease: 'steps(1)'}", n - 0.02)
    tl.to("#ti-gl", "{'--gr': '0px', '--gb': '0px', duration: 0.01}", n + 0.4)
    tl.fromto("#ti-flash", "{opacity: 0}", '{opacity: 0.32, duration: 0.05, ease: "none"}', n - 0.02)
    tl.to("#ti-flash", '{opacity: 0, duration: 0.5, ease: "power2.out"}', n + 0.05)
    tl.fromto("#ti-5", "{scale: 1}", '{scale: 1.12, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out"}', n)
    shake(tl, "#ti-shk", n - 0.02, 0.75, 0.55, 5.5)
    # salida: todo sube y se va mientras el medidor vuela a su sitio
    tl.to("#ti-shk", '{y: -70, opacity: 0, duration: 0.3, ease: "power2.in"}', (b - a) - 0.3)
    write_comp("titulo", b - a, css, html, tl.js())


ECG = ("M0 0 H250 l16 -10 l12 18 l16 -110 l20 170 l14 -84 l12 8 H520 l16 -10 l12 18 l16 -110 l20 170 l14 -84 l12 8 H1020")


def sc_alerta():
    cid, (a, b) = "al", SC["alerta"]
    tl = TL(a, b - a)
    svg = ES.esc_alerta("il-al")
    hx, hy = u(200, 200)
    ecg = (f'<svg id="al-ecg" viewBox="0 0 1020 220" style="position:absolute;left:0;top:560px;width:1020px;height:220px">'
           f'<path d="{ECG}" transform="translate(0,120)" fill="none" stroke="{RED}" stroke-width="7" stroke-linejoin="round" '
           f'stroke-linecap="butt" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" id="al-ecg-p" '
           f'style="filter: drop-shadow(0 0 10px rgba(255,59,48,.9))"/></svg>'
           f'<div id="al-heart" style="position:absolute;left:{CARD_W - 190}px;top:470px;width:96px;height:96px;color:{RED};opacity:0">'
           f'{ico(CORAZON)}</div>')
    css = CARD_CSS + "#al-heart svg { width: 96px; height: 96px; display: block; filter: drop-shadow(0 0 16px rgba(255,59,48,.9)); }"
    html = card(cid, "sig", [svg], "1", ["Despierto", "de madrugada"], overlays=ecg)
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0)
    cam_to(tl, cid, hx, hy + 60, 1.18, 0.7, tl.L(T["cuerpo"]) - 0.7, "sine.inOut")
    # ruido en la cabeza
    cz = tl.L(T["cabeza"]) - 0.1
    tl.fromto("#il-al-ruido", "{scale: 0, transformOrigin: '50% 50%', opacity: 0}",
              '{scale: 1, opacity: 1, duration: 0.4, ease: "back.out(2)"}', cz)
    tl.rot("il-al-ruido-a", 7, cz, 0.11, "sine.inOut", repeat=tl.rep(cz, 0.11, 99), yoyo=True)
    tl.rot("il-al-ruido-b", -9, cz, 0.13, "sine.inOut", repeat=tl.rep(cz, 0.13, 99), yoyo=True)
    tl.rot("il-al-h-head", 4, cz, 0.09, "sine.inOut", repeat=13, yoyo=True)
    # "Tu cuerpo sigue en alerta": pulso rojo, electro y corazón
    cu = tl.L(T["cuerpo"])
    cam_to(tl, cid, CARD_W / 2, CARD_H / 2 + 40, 1.04, cu, 0.5, "power3.out")
    tl.to("#il-al-pulso", '{attr: {opacity: 0.9}, duration: 0.25, yoyo: true, repeat: 5, ease: "sine.inOut"}', cu)
    tl.to("#al-ecg-p", '{attr: {"stroke-dashoffset": 0}, duration: 1.0, ease: "none"}', cu + 0.05)
    tl.fromto("#al-heart", "{opacity: 0, scale: 0.4}", '{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.5)"}', tl.L(T["alerta"]) - 0.1)
    hb = tl.L(T["alerta"]) + 0.2
    tl.to("#al-heart", f'{{scale: 1.18, duration: 0.14, yoyo: true, repeat: {tl.rep(hb, 0.14, 5)}, ease: "power2.out"}}', hb)
    write_comp("alerta", b - a, css, html, tl.js())


def sc_ritmo():
    cid, (a, b) = "rt", SC["ritmo"]
    tl = TL(a, b - a)
    left = ES.esc_manana("il-mn")
    right = ES.esc_noche("il-nc")
    halves = (f'<div class="half" id="rt-L" style="left:0">{left}<div class="hdim" id="rt-dL"></div></div>'
              f'<div class="half" id="rt-R" style="left:510px">{right}<div class="hdim" id="rt-dR"></div></div>'
              f'<div id="rt-div"></div><div class="bshade"></div>'
              f'<div class="hl" id="rt-tL" style="left:90px"><small>{ico(SOL, cls="mi")}Por la mañana</small><b>Muerto</b></div>'
              f'<div class="hl" id="rt-tR" style="left:560px"><small>{ico(LUNA, cls="mi")}Por la noche</small><b class="r">Acelerado</b></div>')
    css = CARD_CSS + f"""
.half {{ position: absolute; top: 0; width: 510px; height: {CARD_H}px; overflow: hidden; }}
.half svg {{ display: block; width: 510px; height: {CARD_H}px; }}
.hdim {{ position: absolute; left: 0; top: 0; width: 510px; height: {CARD_H}px; background: #050608; opacity: .72; }}
#rt-div {{ position: absolute; left: 508px; top: 0; width: 4px; height: {CARD_H}px; background: rgba(255,255,255,.22); }}
.hl {{ position: absolute; bottom: 44px; width: 420px; opacity: 0; }}
.hl small {{ display: flex; align-items: center; gap: 10px; font-weight: 800; font-size: 28px; letter-spacing: .06em;
  text-transform: uppercase; color: #C8CDD4; margin-bottom: 6px; }}
.hl .mi {{ width: 34px; height: 34px; display: block; }}
.hl b {{ display: block; font-weight: 900; font-size: 44px; line-height: 1; text-transform: uppercase; color: {WHITE}; }}
.hl b.r {{ color: {RED}; text-shadow: 0 0 24px rgba(255,59,48,.6); }}
"""
    html = card(cid, "sig", [], "2", ["Al revés"]).replace('<div class="kb" id="rt-kb"></div>', f'<div class="kb" id="rt-kb">{halves}</div>')
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0, title_n=1)
    m = tl.L(T["manana1"])
    tl.to("#rt-dL", '{opacity: 0, duration: 0.35, ease: "power2.out"}', m - 0.05)
    tl.fromto("#rt-tL", "{y: 24, opacity: 0}", '{y: 0, opacity: 1, duration: 0.35, ease: "power3.out"}', tl.L(T["muerto"]) - 0.15)
    tl.rot("il-mn-h-head", -10, m, 0.9, "sine.inOut")          # bostezo: cabeza hacia atrás
    tl.rot("il-mn-h-torso", -4, m, 0.9, "sine.inOut")
    tl.to("#il-mn-bat", '{opacity: 0.25, duration: 0.18, yoyo: true, repeat: 7, ease: "steps(1)"}', m)
    n = tl.L(T["noche1"])
    tl.to("#rt-dL", '{opacity: 0.5, duration: 0.3}', n)
    tl.to("#rt-dR", '{opacity: 0, duration: 0.3, ease: "power2.out"}', n - 0.05)
    tl.fromto("#rt-tR", "{y: 24, opacity: 0}", '{y: 0, opacity: 1, duration: 0.35, ease: "power3.out"}', tl.L(T["acelerado"]) - 0.15)
    tl.to("#il-nc-h-armN-glowm", '{attr: {opacity: 0.4}, duration: 0.16, yoyo: true, repeat: 9, ease: "sine.inOut"}', n)
    tl.fromto("#il-nc-bat2", "{scale: 0.9, transformOrigin: '50% 50%'}", '{scale: 1.04, duration: 0.18, yoyo: true, repeat: 5}', tl.L(T["acelerado"]))
    write_comp("ritmo", b - a, css, html, tl.js())


def sc_dulce():
    cid, (a, b) = "dl", SC["dulce"]
    tl = TL(a, b - a)
    html = card(cid, "sig", [ES.esc_dulce("il-dl")], "3", ["Antojo", "de dulce"])
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0)
    dx, dy = u(392, 312)
    cam_to(tl, cid, dx - 120, dy - 40, 1.16, 0.6, (b - a) - 0.7, "sine.inOut")
    # la mano empieza recogida y sale disparada al donut
    tl.set("#il-dl-h-armN-u", '{attr: {transform: "rotate(36)"}}')
    tl.set("#il-dl-h-armN-f", '{attr: {transform: "rotate(-70)"}}')
    p = tl.L(T["pide"]) - 0.1
    tl.rot("il-dl-h-armN-u", 0, p, 0.32, "power3.out")
    tl.rot("il-dl-h-armN-f", 0, p, 0.32, "power3.out")
    tl.rot("il-dl-h-torso", 6, p, 0.32, "power3.out")
    tl.to("#il-dl-brillo", '{attr: {opacity: 0.85}, duration: 0.22, yoyo: true, repeat: 5, ease: "sine.inOut"}', tl.L(T["estres"]))
    tl.fromto("#il-dl-donut", "{scale: 1.25}", '{scale: 1.4, duration: 0.2, yoyo: true, repeat: 3, ease: "sine.inOut"}', tl.L(T["dulce"]) - 0.1)
    write_comp("dulce", b - a, CARD_CSS, html, tl.js())


def sc_resfriado():
    cid, (a, b) = "rs", SC["resfriado"]
    tl = TL(a, b - a)
    html = card(cid, "sig", [ES.esc_resfriado("il-rs")], "4", ["Siempre", "resfriado"])
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0)
    cam_to(tl, cid, *u(220, 240), 1.12, 0.6, (b - a) - 0.7, "sine.inOut")
    for i, (dx, dy, dur) in enumerate([(26, -18, 0.6), (-30, 14, 0.7), (-20, -24, 0.55), (22, 20, 0.65)]):
        tl.to(f"#il-rs-v{i + 1}", f'{{x: {dx}, y: {dy}, rotation: {30 if i % 2 else -30}, transformOrigin: "50% 50%", duration: {dur}, '
                                  f'yoyo: true, repeat: {tl.rep(0, dur, 9)}, ease: "sine.inOut"}}', 0)
    s = tl.L(T["resfriados"]) - 0.25
    tl.rot("il-rs-h-armN-u", -56, s - 0.2, 0.3, "power2.out")   # el pañuelo va a la nariz
    tl.rot("il-rs-h-armN-f", -28, s - 0.2, 0.3, "power2.out")
    tl.rot("il-rs-h-head", -12, s, 0.18, "power2.out")          # aaa…
    tl.rot("il-rs-h-head", 16, s + 0.2, 0.12, "power4.in")      # …chís
    tl.rot("il-rs-h-head", 6, s + 0.34, 0.3, "power2.out")
    tl.fromto(f"#{cid}-shk", "{x: 0}", '{x: 10, duration: 0.05, yoyo: true, repeat: 3, ease: "none"}', s + 0.3)
    write_comp("resfriado", b - a, CARD_CSS, html, tl.js())


def sc_ganas():
    cid, (a, b) = "gn", SC["ganas"]
    tl = TL(a, b - a)
    html = card(cid, "sig", [ES.esc_ganas("il-gn")], "5", ["Cero", "ganas"])
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0)
    cam_to(tl, cid, *u(300, 250), 1.1, 0.6, (b - a) - 0.7, "sine.inOut")
    c = tl.L(T["cero"])
    tl.fromto("#il-gn-bat-fill", "{scaleX: 6, transformOrigin: '0% 50%'}", '{scaleX: 1, duration: 0.9, ease: "power2.inOut"}', 0.2)
    tl.to("#il-gn-bat", f'{{opacity: 0.2, duration: 0.16, yoyo: true, repeat: {tl.rep(c, 0.16, 7)}, ease: "steps(1)"}}', c)
    tl.rot("il-gn-h-torso", -6, c, 0.9, "power2.inOut")
    tl.rot("il-gn-h-head", 8, c, 0.9, "power2.inOut")
    write_comp("ganas", b - a, CARD_CSS, html, tl.js())


def sc_testo():
    cid, (a, b) = "ts", SC["testo"]
    tl = TL(a, b - a)
    bars = f"""
<div id="ts-grid"></div>
<div class="col" style="left:210px"><div class="trk"><div class="fil" id="ts-f1" style="background:linear-gradient(0deg,#B3221B,{RED})"></div>
  <div class="arr" id="ts-a1" style="color:{RED}">{ico('<path d="M60 106 V24 M26 56 L60 20 L94 56" fill="none" stroke="currentColor" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>')}</div></div>
  <div class="lab" style="color:{RED}">Cortisol</div></div>
<div class="col" style="left:600px"><div class="trk"><div class="fil" id="ts-f2" style="background:linear-gradient(0deg,#B8500D,{ORANGE})"></div>
  <div class="arr" id="ts-a2" style="color:{ORANGE}">{ico(FLECHA_ABAJO)}</div></div>
  <div class="lab" style="color:{ORANGE}">Testosterona</div></div>
<div id="ts-freno">FRENA</div>
"""
    css = CARD_CSS + f"""
#ts-grid {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px;
  background-image: linear-gradient(rgba(255,255,255,.05) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,.05) 2px, transparent 2px);
  background-size: 68px 68px; }}
.col {{ position: absolute; top: 210px; width: 210px; height: 560px; }}
.trk {{ position: absolute; left: 0; top: 0; width: 210px; height: 460px; border-radius: 26px; background: rgba(255,255,255,.07);
  overflow: hidden; box-shadow: inset 0 0 0 3px rgba(255,255,255,.08); }}
.fil {{ position: absolute; left: 0; bottom: 0; width: 210px; height: 460px; transform-origin: 50% 100%; border-radius: 26px; }}
.arr {{ position: absolute; left: 45px; top: 30px; width: 120px; height: 120px; opacity: 0; }}
.arr svg {{ width: 120px; height: 120px; display: block; filter: drop-shadow(0 0 12px rgba(0,0,0,.6)); }}
.lab {{ position: absolute; left: -60px; top: 482px; width: 330px; text-align: center; font-weight: 900; font-size: 36px;
  text-transform: uppercase; letter-spacing: .02em; }}
#ts-freno {{ position: absolute; left: 432px; top: 410px; width: 156px; text-align: center; font-weight: 900; font-size: 30px;
  letter-spacing: .08em; color: #0A0A0A; background: {WHITE}; border-radius: 12px; padding: 8px 0; opacity: 0; }}
"""
    html = card(cid, "neu", [], None, ["Frena tu", "testosterona"], overlays=bars, hi_line=1)
    html = html.replace('<div class="tshade"></div>', '')
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0, badge=False)
    tl.set("#ts-f1", "{scaleY: 0.32}")
    tl.set("#ts-f2", "{scaleY: 0.82}")
    c = tl.L(T["cortisol2"]) - 0.1
    tl.to("#ts-f1", '{scaleY: 0.96, duration: 0.7, ease: "power3.out"}', c)
    tl.fromto("#ts-a1", "{opacity: 0, y: 30}", '{opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}', c + 0.1)
    f = tl.L(T["frenar"]) - 0.05
    tl.fromto("#ts-freno", "{opacity: 0, scale: 0.5}", '{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)"}', f)
    tl.to("#ts-f2", '{scaleY: 0.3, duration: 0.8, ease: "power3.inOut"}', f + 0.1)
    tl.fromto("#ts-a2", "{opacity: 0, y: -30}", '{opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}', f + 0.3)
    tl.to("#ts-a2", '{y: 14, duration: 0.25, yoyo: true, repeat: 3, ease: "sine.inOut"}', f + 0.6)
    write_comp("testo", b - a, css, html, tl.js())


def sc_como():
    cid, (a, b) = "co", SC["como"]
    tl = TL(a, b - a)
    css = f"""
#root {{ position: absolute; inset: 0; font-family: "HHMont", sans-serif; }}
#co-t {{ position: absolute; left: 0; top: 520px; width: 1080px; text-align: center; font-weight: 900; font-size: 128px; line-height: .98;
  text-transform: uppercase; color: {WHITE}; }}
#co-t span {{ display: block; }}
#co-t .o {{ color: {ORANGE}; text-shadow: 0 0 40px rgba(255,122,26,.6); }}
#co-ar {{ position: absolute; left: 470px; top: 840px; width: 140px; height: 140px; color: {ORANGE}; }}
#co-ar svg {{ width: 140px; height: 140px; display: block; }}
"""
    html = f'<div id="co-t"><span id="co-1">¿Cómo</span><span class="o" id="co-2">se baja?</span></div><div id="co-ar">{ico(FLECHA_ABAJO)}</div>'
    tl.fromto("#co-1", "{y: 60, opacity: 0}", '{y: 0, opacity: 1, duration: 0.3, ease: "power3.out"}', 0.02)
    tl.fromto("#co-2", "{y: 60, opacity: 0}", '{y: 0, opacity: 1, duration: 0.3, ease: "power3.out"}', 0.12)
    tl.fromto("#co-ar", "{y: -40, opacity: 0}", '{y: 0, opacity: 1, duration: 0.35, ease: "power3.out"}', 0.25)
    tl.to("#co-ar", '{y: 22, duration: 0.14, yoyo: true, repeat: 1, ease: "sine.inOut"}', 0.6)
    write_comp("como", b - a, css, html, tl.js())


def sc_duerme():
    cid, (a, b) = "du", SC["duerme"]
    tl = TL(a, b - a)
    pills = "".join(f'<i class="{"on" if i < 4 else "off"}" id="du-p{i}"></i>' for i in range(8))
    data = f"""
<div id="du-dim"></div>
<div id="du-n" class="blk"><small>1 noche de</small><b><span id="du-4">4</span> h</b></div>
<div id="du-pills">{pills}</div>
<div id="du-lab" class="blk2">Cortisol de la tarde siguiente</div>
<div id="du-37"><span>+</span><span id="du-num">0</span><span class="pc">%</span></div>
<div id="du-src" data-layout-ignore>Leproult et al., Sleep 1997</div>
"""
    css = CARD_CSS + f"""
#du-dim {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px; background: #07060A; opacity: 0; }}
#du-n {{ position: absolute; left: 90px; top: 200px; width: 800px; opacity: 0; }}
#du-n small {{ display: block; font-weight: 800; font-size: 34px; letter-spacing: .06em; text-transform: uppercase; color: #C8CDD4; }}
#du-n b {{ display: block; font-weight: 900; font-size: 150px; line-height: 1; color: {ORANGE}; text-shadow: 0 0 40px rgba(255,122,26,.5); }}
#du-pills {{ position: absolute; left: 90px; top: 400px; width: 800px; height: 46px; display: flex; gap: 14px; }}
#du-pills i {{ display: block; width: 84px; height: 46px; border-radius: 12px; opacity: 0; }}
#du-pills i.on {{ background: {ORANGE}; box-shadow: 0 0 18px rgba(255,122,26,.6); }}
#du-pills i.off {{ background: rgba(255,255,255,.06); box-shadow: inset 0 0 0 3px rgba(255,255,255,.22); }}
.blk2 {{ position: absolute; left: 90px; top: 488px; width: 800px; font-weight: 800; font-size: 34px; letter-spacing: .04em;
  text-transform: uppercase; color: #C8CDD4; opacity: 0; }}
#du-37 {{ position: absolute; left: 70px; top: 530px; width: 860px; font-weight: 900; font-size: 210px; line-height: 1; color: {RED};
  letter-spacing: -0.03em; text-shadow: 0 0 50px rgba(255,59,48,.65), 0 0 140px rgba(255,59,48,.3); opacity: 0;
  font-variant-numeric: tabular-nums; transform-origin: 20% 60%; }}
#du-37 .pc {{ font-size: 150px; margin-left: 14px; }}
#du-src {{ position: absolute; right: 150px; bottom: 34px; font-weight: 600; font-size: 22px; color: #8A9099; opacity: 0; }}
"""
    html = card(cid, "sol", [ES.esc_duerme("il-du")], "1", ["Duerme"], overlays=data)
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0, title_n=1)
    cam_to(tl, cid, *u(250, 300), 1.12, 0.6, 1.4, "sine.inOut")
    tl.fromto("#il-du-zz", "{y: 0}", '{y: -16, duration: 0.6, yoyo: true, repeat: 7, ease: "sine.inOut"}', 0)
    tl.to("#il-du-manta", '{y: -3, duration: 0.9, yoyo: true, repeat: 5, ease: "sine.inOut"}', 0)
    # el dato: 1 noche de 4 h
    n = tl.L(T["una2"]) - 0.05
    tl.to("#du-dim", '{opacity: 0.8, duration: 0.35, ease: "power2.out"}', n)
    tl.to("#il-du-zz", '{opacity: 0, duration: 0.2}', n)
    tl.fromto("#du-n", "{y: 30, opacity: 0}", '{y: 0, opacity: 1, duration: 0.4, ease: "power3.out"}', n)
    p = tl.L(T["cuatro2"]) - 0.05
    for i in range(8):
        tl.fromto(f"#du-p{i}", "{scale: 0.3, opacity: 0}", '{scale: 1, opacity: 1, duration: 0.25, ease: "back.out(2)"}', p + 0.05 * i)
    tl.fromto("#du-4", "{scale: 1}", '{scale: 1.18, duration: 0.14, yoyo: true, repeat: 1, ease: "power2.out"}', p)
    s = tl.L(T["sube"]) - 0.05
    tl.fromto("#du-lab", "{y: 20, opacity: 0}", '{y: 0, opacity: 1, duration: 0.35, ease: "power3.out"}', s)
    # +37 %: cuenta rápida y golpe (el momento fuerte del vídeo)
    c0 = tl.L(T["un37"]) - 0.1
    land = tl.L(T["p37"]) + 0.32
    tl.fromto("#du-37", "{opacity: 0, scale: 0.7}", '{opacity: 1, scale: 1, duration: 0.25, ease: "power3.out"}', c0)
    steps = 26
    for i in range(steps + 1):
        v = round(37 * (1 - (1 - i / steps) ** 3))
        tl.set("#du-num", f'{{textContent: "{v}"}}', c0 + (land - c0) * i / steps)
    tl.fromto("#du-37", "{scale: 1}", '{scale: 1.14, duration: 0.09, yoyo: true, repeat: 1, ease: "power2.out"}', land)
    tl.fromto(f"#{cid}-fl", "{opacity: 0}", '{opacity: 0.3, duration: 0.04, yoyo: true, repeat: 1}', land)
    shake(tl, f"#{cid}-shk", land - 0.02, 0.8, 0.5, 5.0)
    tl.fromto("#du-src", "{opacity: 0}", '{opacity: 1, duration: 0.3}', land + 0.1)
    write_comp("duerme", b - a, css, html, tl.js())


def sc_parque():
    cid, (a, b) = "pq", SC["parque"]
    tl = TL(a, b - a)
    ring = f"""
<div id="pq-ring"><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="84" fill="rgba(10,10,10,.55)" stroke="rgba(255,255,255,.18)" stroke-width="14"/>
  <circle id="pq-arc" cx="100" cy="100" r="84" fill="none" stroke="{ORANGE}" stroke-width="14" stroke-linecap="butt" pathLength="1"
   stroke-dasharray="1" stroke-dashoffset="1" transform="rotate(-90 100 100)"/></svg>
  <div id="pq-min"><b id="pq-num">0</b><small>min</small></div></div>
<div id="pq-off">{ico(MOVIL_OFF)}</div>
"""
    css = CARD_CSS + f"""
#pq-ring {{ position: absolute; left: 660px; top: 200px; width: 200px; height: 200px; opacity: 0; }}
#pq-ring svg {{ width: 200px; height: 200px; display: block; }}
#pq-min {{ position: absolute; left: 0; top: 46px; width: 200px; text-align: center; color: {WHITE}; }}
#pq-min b {{ display: block; font-weight: 900; font-size: 76px; line-height: 1; font-variant-numeric: tabular-nums; }}
#pq-min small {{ display: block; font-weight: 800; font-size: 28px; letter-spacing: .08em; text-transform: uppercase; }}
#pq-off {{ position: absolute; left: 700px; top: 430px; width: 120px; height: 120px; opacity: 0; border-radius: 60px; background: rgba(10,10,10,.55); }}
#pq-off svg {{ width: 120px; height: 120px; display: block; }}
"""
    html = card(cid, "sol", [ES.esc_parque("il-pq")], "2", ["Parque,", "sin móvil"], overlays=ring)
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0)
    D = b - a
    # caminar: piernas y brazos alternos, el fondo se mueve (paralaje)
    step = 0.3
    rep = tl.rep(0, step, 99, yoyo=False)
    tl.set("#il-pq-h-legN-t", '{attr: {transform: "rotate(-24)"}}')
    tl.set("#il-pq-h-legF-t", '{attr: {transform: "rotate(22)"}}')
    tl.rot("il-pq-h-legN-t", 22, 0, step, "sine.inOut", repeat=rep, yoyo=True)
    tl.rot("il-pq-h-legF-t", -24, 0, step, "sine.inOut", repeat=rep, yoyo=True)
    tl.rot("il-pq-h-legN-s", 26, 0, step / 2, "sine.inOut", repeat=tl.rep(0, step / 2, 99), yoyo=True)
    tl.rot("il-pq-h-legF-s", 26, step / 2, step / 2, "sine.inOut", repeat=tl.rep(step / 2, step / 2, 99), yoyo=True)
    tl.set("#il-pq-h-armN-u", '{attr: {transform: "rotate(30)"}}')
    tl.set("#il-pq-h-armF-u", '{attr: {transform: "rotate(-30)"}}')
    tl.rot("il-pq-h-armN-u", -20, 0, step, "sine.inOut", repeat=rep, yoyo=True)
    tl.rot("il-pq-h-armF-u", 24, 0, step, "sine.inOut", repeat=rep, yoyo=True)
    tl.to("#il-pq-h", f'{{y: "-=5", duration: {step / 2}, yoyo: true, repeat: {tl.rep(0, step / 2, 99)}, ease: "sine.inOut"}}', 0)
    tl.to("#il-pq-cerca", f'{{x: -330, duration: {D:.2f}, ease: "none"}}', 0)
    tl.to("#il-pq-lejos", f'{{x: -90, duration: {D:.2f}, ease: "none"}}', 0)
    # 20 minutos: anillo que se llena y cuenta
    r = tl.L(T["veinte"]) - 0.05
    end = tl.L(T["parque"]) + 0.3
    tl.fromto("#pq-ring", "{scale: 0.5, opacity: 0}", '{scale: 1, opacity: 1, duration: 0.35, ease: "back.out(2)"}', r)
    tl.to("#pq-arc", f'{{attr: {{"stroke-dashoffset": 0}}, duration: {end - r:.2f}, ease: "power2.out"}}', r)
    for i in range(21):
        tl.set("#pq-num", f'{{textContent: "{i}"}}', r + (end - r) * (1 - (1 - i / 20) ** 2))
    s = tl.L(T["sin"]) - 0.05
    tl.fromto("#pq-off", "{scale: 0.3, opacity: 0, rotation: -20}", '{scale: 1, opacity: 1, rotation: 0, duration: 0.35, ease: "back.out(2.4)"}', s)
    write_comp("parque", D, css, html, tl.js())


def sc_cafe():
    cid, (a, b) = "cf", SC["cafe"]
    tl = TL(a, b - a)
    halves = f"""
<div class="ch" id="cf-L" style="left:0;background:radial-gradient(circle at 50% 38%, #8A4A18 0%, #2A160A 70%)">
  <div class="cs">{ico(SOL)}</div><div class="cup" id="cf-c1">{ico(TAZA)}</div><div class="hr">9:00</div>
  <div class="mk ok" id="cf-ok">{ico(CHECK)}</div></div>
<div class="ch" id="cf-R" style="left:510px;background:radial-gradient(circle at 50% 38%, #26304A 0%, #0B0E16 70%)">
  <div class="cs">{ico(LUNA)}</div><div class="cup" id="cf-c2">{ico(TAZA)}</div><div class="hr">18:00</div>
  <div class="mk no" id="cf-no">{ico(CROSS)}</div><div class="hdim" id="cf-dR"></div></div>
<div id="rt-div2"></div>
"""
    css = CARD_CSS + f"""
.ch {{ position: absolute; top: 0; width: 510px; height: {CARD_H}px; overflow: hidden; }}
.cs {{ position: absolute; left: 205px; top: 214px; width: 100px; height: 100px; opacity: .9; }}
.cs svg, .cup svg, .mk svg {{ width: 100%; height: 100%; display: block; }}
.cup {{ position: absolute; left: 135px; top: 320px; width: 240px; height: 240px; }}
.hr {{ position: absolute; left: 0; top: 580px; width: 510px; text-align: center; font-weight: 900; font-size: 84px; color: {WHITE}; }}
.mk {{ position: absolute; left: 320px; top: 300px; width: 120px; height: 120px; border-radius: 60px; opacity: 0; }}
.mk.ok {{ color: #FFFFFF; background: #2FB36B; box-shadow: 0 0 40px rgba(47,179,107,.7); left: 330px; }}
.mk.no {{ color: #FFFFFF; background: {RED}; box-shadow: 0 0 40px rgba(255,59,48,.7); left: 300px; }}
.mk path {{ stroke-dasharray: 1; stroke-dashoffset: 1; }}
.hdim {{ position: absolute; left: 0; top: 0; width: 510px; height: {CARD_H}px; background: #050608; opacity: 0; }}
#rt-div2 {{ position: absolute; left: 508px; top: 0; width: 4px; height: {CARD_H}px; background: rgba(255,255,255,.22); }}
.vapor {{ stroke-dasharray: 6 8; }}
"""
    html = card(cid, "sol", [], "3", ["Café solo", "por la mañana"], hi_line=1)
    html = html.replace(f'<div class="kb" id="{cid}-kb"></div>', f'<div class="kb" id="{cid}-kb">{halves}</div>')
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0)
    D = b - a
    tl.to("#cf-c1 .vapor", f'{{attr: {{"stroke-dashoffset": -28}}, duration: {D:.2f}, ease: "none"}}', 0)
    tl.to("#cf-c2 .vapor", f'{{attr: {{"stroke-dashoffset": -28}}, duration: {D:.2f}, ease: "none"}}', 0)
    m = tl.L(T["solo"])
    tl.fromto("#cf-ok", "{scale: 0.3, opacity: 0}", '{scale: 1, opacity: 1, duration: 0.3, ease: "back.out(2.4)"}', m)
    tl.to("#cf-ok path", '{strokeDashoffset: 0, duration: 0.25, ease: "power2.out"}', m + 0.1)
    tl.fromto("#cf-c1", "{scale: 1}", '{scale: 1.08, duration: 0.15, yoyo: true, repeat: 1}', m)
    x = m + 0.35
    tl.fromto("#cf-no", "{scale: 0.3, opacity: 0}", '{scale: 1, opacity: 1, duration: 0.3, ease: "back.out(2.4)"}', x)
    tl.to("#cf-no path", '{strokeDashoffset: 0, duration: 0.2, stagger: 0.08, ease: "power2.out"}', x + 0.1)
    tl.to("#cf-dR", '{opacity: 0.55, duration: 0.3}', x + 0.1)
    write_comp("cafe", D, css, html, tl.js())


LISTA = [("reloj", "Despierto a las 3:00"), ("ritmo", "Muerto de día"), ("donut", "Antojo de dulce"),
         ("virus", "Siempre resfriado"), ("bat", "Cero ganas")]


def mini(kind):
    if kind == "reloj":
        return ico(RELOJ, cls="li")
    if kind == "ritmo":
        return ico('<path d="M60 12 A48 48 0 0 0 60 108 Z" fill="#FFD27A"/><path d="M60 12 A48 48 0 0 1 60 108 Z" fill="#5A6B8C"/>', cls="li")
    if kind == "donut":
        return ico(ES.donut(60, 66, 1.5), cls="li")
    if kind == "virus":
        return ico(ES.virus(60, 60, 26, "li-v"), cls="li")
    return ico(ES.bateria(8, 38, "li-b", 0.12, RED, 1.0), cls="li")


def sc_cierre():
    cid, (a, b) = "ci", SC["cierre"]
    tl = TL(a, b - a)
    rows = "".join(f'<div class="row" id="ci-r{i}"><i class="box" id="ci-b{i}"></i>{mini(k)}<span>{t}</span></div>' for i, (k, t) in enumerate(LISTA))
    body = f"""
<div id="ci-q">¿Cuántas <b>tienes?</b></div>
<div id="ci-list">{rows}</div>
<div id="ci-save"><div class="pill">{ico(GUARDAR, cls="bk")}<span>Guárdalo</span></div></div>
<div id="ci-follow">Sígueme para hackear tus hormonas</div>
"""
    css = CARD_CSS + f"""
#ci-q {{ position: absolute; left: 90px; top: 44px; width: 800px; font-weight: 900; font-size: 70px; line-height: 1;
  text-transform: uppercase; color: {WHITE}; }}
#ci-q b {{ color: {ORANGE}; }}
#ci-list {{ position: absolute; left: 90px; top: 146px; width: 800px; }}
.row {{ display: flex; align-items: center; gap: 22px; height: 96px; opacity: 0; }}
.box {{ display: block; width: 58px; height: 58px; border-radius: 14px; box-shadow: inset 0 0 0 5px rgba(255,255,255,.55); flex: none; }}
.li {{ width: 70px; height: 70px; display: block; flex: none; color: {WHITE}; }}
.row span {{ font-weight: 800; font-size: 42px; text-transform: uppercase; color: {WHITE}; white-space: nowrap; }}
#ci-save {{ position: absolute; left: 0; top: 646px; width: {CARD_W}px; height: 80px; display: flex; justify-content: center; opacity: 0; }}
.pill {{ display: flex; align-items: center; gap: 16px; background: {ORANGE}; color: #0A0A0A; border-radius: 40px; padding: 0 40px;
  height: 80px; box-shadow: 0 0 50px rgba(255,122,26,.55); }}
.pill span {{ font-weight: 900; font-size: 46px; letter-spacing: .04em; text-transform: uppercase; }}
.bk {{ width: 44px; height: 44px; display: block; color: #0A0A0A; }}
#ci-follow {{ position: absolute; left: 90px; top: 744px; width: 768px; text-align: center; font-weight: 800; font-size: 28px;
  letter-spacing: .02em; white-space: nowrap; text-transform: uppercase; color: #C8CDD4; opacity: 0; }}
"""
    html = card(cid, "sol", [], overlays=body)
    tl.fromto(f"#{cid}", "{opacity: 0, scale: 0.96}", '{opacity: 1, scale: 1, duration: 0.35, ease: "power3.out"}', 0)
    tl.fromto("#ci-q", "{y: 30, opacity: 0}", '{y: 0, opacity: 1, duration: 0.4, ease: "power3.out"}', 0.05)
    for i in range(5):
        tl.fromto(f"#ci-r{i}", "{x: -40, opacity: 0}", '{x: 0, opacity: 1, duration: 0.35, ease: "power3.out"}', 0.2 + 0.1 * i)
    t = tl.L(T["tienes"])
    for i in range(5):  # una casilla tras otra se enciende: cuenta las tuyas
        tl.to(f"#ci-b{i}", '{boxShadow: "inset 0 0 0 5px #FF7A1A, 0 0 22px rgba(255,122,26,.8)", duration: 0.12, yoyo: true, repeat: 1}', t + 0.12 * i)
    g = tl.L(T["guardalo"]) - 0.05
    tl.to("#ci-list", '{opacity: 0.45, duration: 0.3}', g)
    tl.fromto("#ci-save", "{scale: 0.4, opacity: 0}", '{scale: 1, opacity: 1, duration: 0.45, ease: "back.out(2.2)"}', g)
    tl.to("#ci-save", '{scale: 1.06, duration: 0.35, yoyo: true, repeat: 3, ease: "sine.inOut"}', g + 0.5)
    tl.fromto("#ci-follow", "{y: 16, opacity: 0}", '{y: 0, opacity: 1, duration: 0.4, ease: "power3.out"}', g + 0.5)
    write_comp("cierre", b - a, css, html, tl.js())


# ================================================================ HUD: medidor de cortisol
GX, GY, GW, GH = 250, 176, 200, 118   # medidor pequeño arriba
BIG = dict(cx=540, cy=1010, s=2.5)


def arc(r, v0, v1):
    a0, a1 = math.pi * (1 - v0), math.pi * (1 - v1)
    x0, y0 = 100 + r * math.cos(a0), 108 - r * math.sin(a0)
    x1, y1 = 100 + r * math.cos(a1), 108 - r * math.sin(a1)
    return f"M{x0:.1f} {y0:.1f} A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}"


def build_hud():
    a_title, b_title = SC["titulo"]
    zones = [(0, .38, "#4CC38A"), (.38, .66, GOLD), (.66, 1, RED)]
    ticks = "".join(
        f'<line x1="{100 + 66 * math.cos(math.pi * (1 - i / 10)):.1f}" y1="{108 - 66 * math.sin(math.pi * (1 - i / 10)):.1f}" '
        f'x2="{100 + 58 * math.cos(math.pi * (1 - i / 10)):.1f}" y2="{108 - 58 * math.sin(math.pi * (1 - i / 10)):.1f}" '
        f'stroke="rgba(255,255,255,.45)" stroke-width="3" stroke-linecap="round"/>' for i in range(11))
    gauge = (f'<svg viewBox="0 0 200 118" width="{GW}" height="{GH}">'
             f'<path d="{arc(84, 0, 1)}" fill="none" stroke="#24282F" stroke-width="20"/>'
             + "".join(f'<path d="{arc(84, z0 + .01, z1 - .01)}" fill="none" stroke="{c}" stroke-width="16"/>' for z0, z1, c in zones)
             + ticks
             + '<g id="hd-needle" transform="rotate(-90 100 108)"><path d="M95 108 L100 30 L105 108 Z" fill="#F2F2F2"/></g>'
             + '<circle cx="100" cy="108" r="11" fill="#F2F2F2"/><circle cx="100" cy="108" r="5" fill="#0A0A0A"/></svg>')
    tags = [("normal", "Normal", "#3A3F47", "#E6E8EC"), ("alto", "Alto", RED, "#FFFFFF"), ("nubes", "Por las nubes", RED, "#FFFFFF"),
            ("bajando", "Bajando", ORANGE, "#0A0A0A"), ("ok", "En su sitio", "#2FB36B", "#FFFFFF")]
    tag_html = "".join(f'<span class="tag" id="hd-t-{k}" style="background:{bg};color:{fg}">{txt}</span>' for k, txt, bg, fg in tags)
    css = f"""
#root {{ position: absolute; inset: 0; font-family: "HHMont", sans-serif; }}
#hd-gs {{ position: absolute; left: {GX}px; top: {GY}px; width: {GW}px; height: {GH}px; }}
#hd-gp {{ position: absolute; left: 0; top: 0; width: {GW}px; height: {GH}px; opacity: 0; }}
#hd-gp svg {{ display: block; overflow: visible; }}
#hd-col {{ position: absolute; left: {GX + GW + 26}px; top: {GY + 4}px; width: 360px; height: 110px; opacity: 0; }}
#hd-lab {{ font-weight: 800; font-size: 30px; letter-spacing: .16em; color: {GRAY}; text-transform: uppercase; }}
.tag {{ position: absolute; left: 0; top: 50px; font-weight: 900; font-size: 34px; letter-spacing: .02em; text-transform: uppercase;
  padding: 4px 14px; border-radius: 10px; white-space: nowrap; opacity: 0; }}
"""
    html = (f'<div id="hd-gs"><div id="hd-gp">{gauge}</div></div>'
            f'<div id="hd-col" data-layout-allow-safe-zone><div id="hd-lab">Cortisol</div>{tag_html}</div>')
    tl = TL(0)
    # posición: grande y centrado durante el título; luego vuela arriba
    dx, dy = BIG["cx"] - (GX + GW / 2), BIG["cy"] - (GY + GH / 2)
    tl.set("#hd-gp", f"{{x: {dx:.1f}, y: {dy:.1f}, scale: {BIG['s']}, opacity: 0}}")
    tl.to("#hd-gp", '{opacity: 1, duration: 0.3, ease: "power2.out"}', a_title + 0.05)
    tl.fromto("#hd-gp", f"{{scale: {BIG['s'] * 0.7}}}", f'{{scale: {BIG["s"]}, duration: 0.45, ease: "back.out(1.8)"}}', a_title + 0.05)
    tl.to("#hd-gp", '{x: 0, y: 0, scale: 1, duration: 0.55, ease: "power3.inOut"}', b_title - 0.12)
    tl.fromto("#hd-col", "{x: -20, opacity: 0}", '{x: 0, opacity: 1, duration: 0.35, ease: "power3.out"}', b_title + 0.3)
    # etiquetas
    def tag(k, t):
        tl.to(".tag", '{opacity: 0, duration: 0.12}', t)
        tl.fromto(f"#hd-t-{k}", "{opacity: 0, y: 10}", '{opacity: 1, y: 0, duration: 0.25, ease: "power3.out"}', t + 0.05)
    tag("nubes", b_title + 0.3)
    tl.to("#hd-t-nubes", '{opacity: 0.35, duration: 0.2, yoyo: true, repeat: 5, ease: "steps(1)"}', b_title + 0.7)
    tag("bajando", T["duerme"])
    tag("ok", T["solo"])
    # golpe del título en el medidor (el mismo que el texto)
    shake(tl, "#hd-gs", T["nubes"] - 0.02, 0.75, 0.55, 5.5)
    # aguja: función pura del tiempo (claves + temblor determinista)
    keys = [  # (inicio, valor, duración, curva)
        (a_title, 0.22, 0.4, "out"), (T["cortisol1"], 0.5, 0.45, "out"), (T["nubes"] - 0.05, 1.03, 0.35, "back"),
        (T["una"], 0.82, 0.5, "inout"), (T["dos"], 0.85, 0.4, "out"), (T["tres"], 0.88, 0.4, "out"),
        (T["cuatro"], 0.91, 0.4, "out"), (T["cinco2"], 0.94, 0.4, "out"), (T["frenar"], 0.97, 0.4, "out"),
        (T["como"], 0.9, 0.5, "inout"), (T["duerme"], 0.72, 0.8, "inout"), (T["bajan"] - 0.3, 0.45, 0.9, "inout"),
        (T["manana3"] - 0.2, 0.28, 0.8, "inout")]
    jit = [(0, 0.0), (a_title, 0.004), (T["nubes"], 0.03), (T["nubes"] + 0.7, 0.012), (T["como"], 0.006), (T["duerme"], 0.003)]
    keys_js = json.dumps([[round(t, 3), v, d, e] for t, v, d, e in keys])
    jit_js = json.dumps([[round(t, 3), v] for t, v in jit])
    tl.add(f"""const KEYS = {keys_js}, JIT = {jit_js};
    const ease = {{ out: p => 1 - Math.pow(1 - p, 3), inout: p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2,
      back: p => {{ const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); }} }};
    function needleValue(t) {{
      let v = 0.22;
      for (const [t0, to, d, e] of KEYS) {{
        if (t < t0) break;
        const from = v, p = Math.min(1, (t - t0) / d);
        v = from + (to - from) * ease[e](p);
        if (p < 1) return v;
        v = to;
      }}
      return v;
    }}
    function jitter(t) {{
      let amp = 0;
      for (const [t0, a] of JIT) {{ if (t >= t0) amp = a; }}
      return amp * (Math.sin(t * 37.1) * 0.6 + Math.sin(t * 61.7 + 1.3) * 0.4);
    }}
    const needle = document.getElementById("hd-needle");
    const drv = {{}}; let tv = 0;
    Object.defineProperty(drv, "t", {{ get() {{ return tv; }}, set(x) {{ tv = x;
      const v = needleValue(x) + jitter(x);
      needle.setAttribute("transform", "rotate(" + (-90 + 180 * Math.max(-0.02, Math.min(1.06, v))).toFixed(2) + " 100 108)"); }} }});
    drv.t = 0;
    tl.to(drv, {{ t: {DUR}, duration: {DUR}, ease: "none" }}, 0);""")
    # en el cierre se apaga
    tl.to("#hd-gs, #hd-col", '{opacity: 0, duration: 0.3}', T["guardalo"] - 0.15)
    write_comp("hud", DUR, css, html, tl.js())


# ================================================================ fondo y textura
def build_fondo():
    css = """
#root { position: absolute; inset: 0; background: #0A0A0A; }
.gl { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0; }
#fo-noche { background: radial-gradient(ellipse 70% 45% at 50% 38%, #142033 0%, rgba(10,10,10,0) 70%); opacity: 1; }
#fo-alarma { background: radial-gradient(ellipse 75% 48% at 50% 40%, #3D0F0D 0%, rgba(10,10,10,0) 72%); }
#fo-calma { background: radial-gradient(ellipse 75% 48% at 50% 40%, #3A1E0C 0%, rgba(10,10,10,0) 72%); }
"""
    html = '<div class="gl" id="fo-noche"></div><div class="gl" id="fo-alarma"></div><div class="gl" id="fo-calma"></div>'
    tl = TL(0)
    tl.to("#fo-noche", '{opacity: 0, duration: 0.4}', SC["titulo"][0])
    tl.to("#fo-alarma", '{opacity: 1, duration: 0.4}', SC["titulo"][0])
    tl.to("#fo-alarma", '{opacity: 0.6, duration: 0.2, yoyo: true, repeat: 3}', T["nubes"])
    tl.to("#fo-alarma", '{opacity: 0, duration: 0.6}', SC["como"][0])
    tl.to("#fo-calma", '{opacity: 1, duration: 0.6}', SC["como"][0])
    write_comp("fondo", DUR, css, html, tl.js())


GRAIN = ("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E"
         "%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E"
         "%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")


def build_textura():
    """Grano (componente grain-overlay del registro, movido por la línea de tiempo) + viñeta."""
    css = f"""
#root {{ position: absolute; inset: 0; pointer-events: none; }}
#tx-grain {{ position: absolute; left: -540px; top: -960px; width: 2160px; height: 3840px; background: url("{GRAIN}");
  background-size: 256px 256px; opacity: .07; }}
#tx-vig {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px;
  background: radial-gradient(ellipse 80% 70% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.45) 100%); }}
"""
    html = '<div id="tx-grain"></div><div id="tx-vig"></div>'
    tl = TL(0)
    tl.add(f"""const grain = document.getElementById("tx-grain");
    const gd = {{}}; let gt = 0;
    Object.defineProperty(gd, "t", {{ get() {{ return gt; }}, set(x) {{ gt = x;
      const f = Math.floor(x * 12), h = Math.sin(f * 127.1) * 43758.5453, k = Math.sin(f * 311.7) * 24634.6345;
      const dx = ((h - Math.floor(h)) - 0.5) * 400, dy = ((k - Math.floor(k)) - 0.5) * 400;
      grain.style.transform = "translate(" + dx.toFixed(1) + "px," + dy.toFixed(1) + "px)"; }} }});
    gd.t = 0;
    tl.to(gd, {{ t: {DUR}, duration: {DUR}, ease: "none" }}, 0);""")
    write_comp("textura", DUR, css, html, tl.js())


# ================================================================ subtítulos
HIGHLIGHT = {"tres", "cortisol", "nubes", "madrugada", "mil", "alerta", "muerto", "acelerado", "dulce", "resfriados", "ganas",
             "testosterona", "duerme", "cuatro", "37 %", "20", "parque", "móvil", "café", "guárdalo"}

def skip(wd):
    t = wd["start"]
    return (T["cinco1"] - 0.05 <= t < T["nubes"] - 0.6  # "Cinco señales de que tu cortisol" ya está en grande
            or T["como"] - 0.05 <= t < T["duerme"] - 0.05  # ¿Cómo se baja?
            or T["cuantas"] - 0.05 <= t < T["guardalo"] - 0.05)  # ¿Cuántas de las cinco tienes tú?


def groups(words, maxc=19):
    """Frases (cortadas en la puntuación y en las pausas reales) → trozos de ≤ 18 caracteres.
    Programación dinámica: pocos trozos, sin acabar en "la", "de", "y"… y sin palabras sueltas."""
    ws = [x for x in words if not skip(x)]
    phrases, cur = [], []
    for i, wd in enumerate(ws):
        cur.append(wd)
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        if nxt is None or re.search(r"[.,:?!]$", wd["text"]) or wd.get("pausa"):
            phrases.append(cur)
            cur = []
    out = []
    for ph in phrases:
        n = len(ph)
        best = [(0, [])] + [(1e9, None)] * n
        for j in range(1, n + 1):
            for i in range(j):
                chunk = ph[i:j]
                txt = " ".join(x["text"] for x in chunk)
                if len(txt) > maxc and j - i > 1:
                    continue
                cost = best[i][0] + 10 + (12 if j < n and norm(chunk[-1]["text"]) in FUNC else 0) + (3 if j - i == 1 and n > 1 else 0)
                if cost < best[j][0]:
                    best[j] = (cost, best[i][1] + [chunk])
        out += best[n][1]
    return out


def build_captions():
    gs = groups(WORDS)
    html, js = [], []
    for gi, g in enumerate(gs):
        start = max(0.06, g[0]["start"] - 0.05)
        nxt_start = gs[gi + 1][0]["start"] - 0.05 if gi + 1 < len(gs) else DUR
        end = min(max(g[-1]["end"] + 0.25, start + 0.45), nxt_start)
        spans = []
        for wi, wd in enumerate(g):
            clean = re.sub(r"[.,:?!¿]", "", wd["text"]).lower().replace(" ", " ")
            cls = "w hi" if clean in HIGHLIGHT else "w"
            spans.append(f'<span class="{cls}" id="cg{gi}w{wi}">{re.sub(r"[.,:]$", "", wd["text"])}</span>')
        html.append(f'<div class="cg" id="cg{gi}" data-layout-allow-safe-zone>{" ".join(spans)}</div>')
        js.append(f'tl.fromTo("#cg{gi}", {{opacity: 0, y: 6}}, {{opacity: 1, y: 0, duration: 0.12, ease: "power2.out"}}, {start:.3f});')
        for wi, wd in enumerate(g):
            js.append(f'tl.fromTo("#cg{gi}w{wi}", {{scale: 1.08}}, {{scale: 1, duration: 0.2, ease: "power2.out"}}, {wd["start"]:.3f});')
        js.append(f'tl.to("#cg{gi}", {{opacity: 0, duration: 0.1, ease: "power2.in"}}, {end - 0.1:.3f});')
        js.append(f'tl.set("#cg{gi}", {{opacity: 0, visibility: "hidden"}}, {end:.3f});')
    css = """
#root { position: absolute; inset: 0; font-family: "HHMont", sans-serif; }
.cg { position: absolute; left: 48px; width: 840px; bottom: 640px; text-align: center; opacity: 0;
  font-weight: 900; font-size: 60px; line-height: 1; white-space: nowrap; text-transform: uppercase; color: #F2F2F2; overflow: visible; }
.w { display: inline-block; margin: 0 0.13em; text-shadow: 0 4px 18px rgba(0,0,0,.85), 0 0 2px rgba(0,0,0,.9); }
.w.hi { color: #FF7A1A; }
"""
    write_comp("subtitulos", DUR, css, "\n    ".join(html), "\n    ".join(js))
    return gs


# ================================================================ index
SFX = []  # (archivo, inicio, volumen)


def sfx(name, t, vol):
    SFX.append((name, round(max(0.0, t), 3), vol))


DURS = {"whoosh-short": 0.57, "whoosh": 0.57, "pop": 0.72, "ping": 1.32, "impact-bass-1": 2.12, "impact-bass-2": 2.59,
        "glitch-1": 2.64, "glitch-3": 3.1, "click-soft": 0.37, "sparkle": 1.8, "error": 1.62, "chime": 2.5, "notification": 2.46}


def plan_sfx():
    # golpes de la primera parte (alarma)
    sfx("whoosh-short", T["mira"] - 0.12, 0.3)
    sfx("impact-bass-1", T["cinco1"] - 0.12, 0.3)
    sfx("glitch-1", T["cortisol1"] - 0.15, 0.22)
    sfx("impact-bass-1", T["nubes"] - 0.14, 0.5)
    for k in ("alerta", "ritmo", "dulce", "resfriado", "ganas"):
        sfx("whoosh-short", SC[k][0] - 0.1, 0.3)
        sfx("pop", SC[k][0] - 0.07, 0.35)
    sfx("glitch-3", T["cabeza"] - 0.1, 0.16)
    sfx("click-soft", T["noche1"] - 0.05, 0.5)
    sfx("whoosh-short", SC["testo"][0] - 0.1, 0.3)
    sfx("error", T["frenar"] - 0.55, 0.55)
    # cambio a soluciones
    sfx("whoosh", SC["como"][0] - 0.1, 0.4)
    for k in ("duerme", "parque", "cafe"):
        sfx("whoosh-short", SC[k][0] - 0.1, 0.3)
        sfx("pop", SC[k][0] - 0.07, 0.35)
    sfx("chime", T["duerme"] + 0.05, 0.22)
    land = T["p37"] + 0.32
    sfx("impact-bass-2", land - 2.06, 0.32)   # el pico del golpe cae con el +37 %
    sfx("ping", T["veinte"] - 0.32, 0.5)
    sfx("pop", T["sin"] - 0.1, 0.35)
    sfx("ping", T["solo"] - 0.3, 0.5)
    sfx("click-soft", T["solo"] + 0.35, 0.5)
    # cierre
    sfx("whoosh-short", SC["cierre"][0] - 0.1, 0.3)
    sfx("sparkle", T["guardalo"] - 0.05, 0.35)


def build_index():
    hosts = []
    for k, a, b in SCENES:
        hosts.append(f'      <div id="{k}" class="clip" data-composition-id="{k}" data-composition-src="compositions/{k}.html"\n'
                     f'        data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="1" data-track-kind="graphics"\n'
                     f'        data-width="1080" data-height="1920" style="z-index: 2"></div>')
    audio = [f'      <audio id="voz" class="clip" src="assets/voz.wav" data-start="0" data-duration="{AUDIO:.3f}" data-track-index="5" data-volume="1"></audio>']
    lanes = []  # carriles de Studio sin solapes
    for i, (name, t, vol) in enumerate(sorted(SFX, key=lambda x: x[1])):
        d = min(DURS[name], DUR - t)
        lane = next((k for k, e in enumerate(lanes) if e <= t), None)
        if lane is None:
            lanes.append(0.0)
            lane = len(lanes) - 1
        lanes[lane] = t + d
        audio.append(f'      <audio id="sfx-{i + 1}" class="clip" src="assets/sfx/{name}.mp3" data-start="{t:.3f}" '
                     f'data-duration="{d:.3f}" data-track-index="{6 + lane}" data-volume="{vol}"></audio>')

    def host(cid, z, track, kind="graphics"):
        return (f'      <div id="{cid}" class="clip" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html"\n'
                f'        data-start="0" data-duration="{DUR}" data-track-index="{track}" data-track-kind="{kind}"\n'
                f'        data-width="1080" data-height="1920" style="z-index: {z}"></div>')

    html = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <script src="assets/vendor/camera-shake.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0A0A0A; }}
      #root {{ position: relative; width: 1080px; height: 1920px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
{host("fondo", 1, 0)}

{chr(10).join(hosts)}

{host("hud", 3, 2)}
{host("subtitulos", 4, 3, "captions")}
{host("textura", 5, 4)}

{chr(10).join(audio)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(html)


if __name__ == "__main__":
    os.makedirs(COMP, exist_ok=True)
    for f in (sc_hook, sc_titulo, sc_alerta, sc_ritmo, sc_dulce, sc_resfriado, sc_ganas, sc_testo, sc_como, sc_duerme,
              sc_parque, sc_cafe, sc_cierre, build_hud, build_fondo, build_textura):
        f()
    gs = build_captions()
    plan_sfx()
    build_index()
    for k, a, b in SCENES:
        print(f"{k:10s} {a:6.2f} → {b:6.2f}  ({b - a:4.2f} s)")
    print("DUR", DUR)
    for g in gs:
        print(f'{g[0]["start"]:6.2f}  ' + " ".join(x["text"] for x in g))

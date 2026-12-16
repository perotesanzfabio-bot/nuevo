#!/usr/bin/env python3
"""Genera el Short 04 "Suplementos de testosterona: cuáles funcionan y cuáles son humo" (HyperFrames).

Mismo sistema que el Short 02:
- La voz es assets/voz.wav (ElevenLabs a 1,2x). Los tiempos de cada palabra salen de Whisper
  (assets/transcript.json) corregidos con los silencios reales del audio (ffmpeg silencedetect).
- Todos los cortes y animaciones se anclan a palabras, no a segundos fijos.
- Retención: marcador arriba con los 4 botes (se ve cuánto falta), un sello de veredicto que cae en
  cada suplemento, números que cuentan y un golpe de cámara en cada veredicto.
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
        "con", "para", "ya", "al", "les", "si", "u"}
RED, ORANGE, GOLD, WHITE, GRAY, GREEN = "#FF3B30", "#FF7A1A", "#E9B949", "#F2F2F2", "#9AA1AB", "#2FB36B"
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


# lo que Whisper escribe distinto de como lo queremos en pantalla
FIX = {"Tríbulus,": "Tribulus:", "Asuaganda.": "Ashwagandha:", "bajo.": "bajó.", "Sólo": "Solo", "90%": "90 %", "15%": "15 %",
       "Lo": "¿Lo", "sube,": "sube?"}


def palabras():
    data = json.load(open(os.path.join(HERE, "assets", "transcript.json")))
    raw = data if isinstance(data, list) else data["words"]
    sil, total = silencios()
    ws, i = [], 0
    while i < len(raw):
        t, a, b = raw[i]["text"].strip(), raw[i]["start"], raw[i]["end"]
        nxt = raw[i + 1]["text"].strip() if i + 1 < len(raw) else ""
        if norm(t) == "ah" and norm(nxt) == "zinc":  # "Zinc" sale como "Ah, zinc"
            ws.append(dict(text="Zinc", start=a, end=raw[i + 1]["end"]))
            i += 2
            continue
        if t == "de" and nxt.startswith("aspártico"):  # "D-aspártico"
            ws.append(dict(text="D-" + nxt, start=a, end=raw[i + 1]["end"]))
            i += 2
            continue
        if t not in FIX:  # "15%." → "15 %."
            m = re.match(r"^(.*?)([.,:?!]*)$", t)
            if m.group(1) in FIX:
                t = FIX[m.group(1)] + m.group(2)
        ws.append(dict(text=FIX.get(t, t), start=a, end=b))
        i += 1

    # pausas internas → fronteras entre palabras (la más cercana; las que acaban en puntuación pesan doble)
    inner = [(x0, x1) for x0, x1 in sil if x0 > 0.05 and x1 < total - 0.05]
    lead = next((x1 for x0, x1 in sil if x0 <= 0.05), 0.0)
    tail = next((x0 for x0, x1 in sil if x1 >= total - 0.05), total)
    bounds, prev = [], -1
    for x0, x1 in inner:
        mid, best, bs = (x0 + x1) / 2, None, 1e9
        for k in range(prev + 1, len(ws) - 1):
            bm = (ws[k]["end"] + ws[k + 1]["start"]) / 2
            sc = abs(bm - mid) * (0.5 if re.search(r"[.,?!:]$", ws[k]["text"]) else 1.0)
            if norm(ws[k]["text"]) in FUNC:
                sc *= 3
            if sc < bs:
                best, bs = k, sc
        bounds.append(best)
        prev = best
    starts = [lead] + [x1 for _, x1 in inner]
    ends = [x0 for x0, _ in inner] + [tail]
    idx = [-1] + bounds + [len(ws) - 1]
    for k in range(len(idx) - 1):
        grp = ws[idx[k] + 1: idx[k + 1] + 1]
        if not grp:
            continue
        if k < len(inner):
            grp[-1]["pausa"] = inner[k][1] - inner[k][0]
        a, b = grp[0]["start"], grp[-1]["end"]
        ss, se = starts[k], ends[k]
        for j, wd in enumerate(grp):
            if b - a < 0.05:
                wd["start"] = ss + (se - ss) * j / len(grp)
                wd["end"] = ss + (se - ss) * (j + 1) / len(grp)
            else:
                wd["start"] = ss + (wd["start"] - a) * (se - ss) / (b - a)
                wd["end"] = ss + (wd["end"] - a) * (se - ss) / (b - a)
    return ws, total


WORDS, AUDIO = palabras()


def w(word, n=0, end=False):
    hits = [x for x in WORDS if norm(x["text"]) == norm(word)]
    return round(hits[n]["end" if end else "start"], 3)


# ---------------------------------------------------------------- anclas
T = dict(
    humo=w("humo", 0), bote=w("bote", 0), un=w("un", 1), cincuenta=w("50"), noventa=w("90 %"), subirla=w("subirla"),
    solo=w("solo", 0), uno=w("uno", 0), pruebas=w("pruebas", 0), vamos=w("vamos"),
    tribulus=w("tribulus"), humo2=w("humo", 1), cuatro2=w("cuatro", 1), igual=w("igual"),
    acido=w("ácido"), peor=w("peor"), seis=w("6"), entrenaban=w("entrenaban"), bajo=w("bajó"),
    zinc=w("zinc"), vitd=w("vitamina"), solo2=w("solo", 1), funcionaron=w("funcionaron"), faltaban=w("faltaban"),
    si=w("si", 0), nohay=w("hay", 0), sirvan=w("sirvan"),
    ashwa=w("ashwagandha"), estudio2=w("estudio", 1), quince=w("15 %"), pero=w("pero"), europa=w("europa"),
    desaconsejan=w("desaconsejan"), higado=w("hígado"),
    lo=w("¿lo"), dormir=w("dormir"), siete=w("7"), horas=w("horas"), sobra=w("sobra"), grasa=w("grasa"), perderla=w("perderla"),
    eso=w("eso"), ningun=w("ningún"), bote2=w("bote", 1), guardalo=w("guárdalo"), fin=round(AUDIO, 3),
)
DUR = round(AUDIO + 1.1, 2)
LEAD = 0.08

SCENES = [  # (id, inicio, fin)
    ("hook", 0.0, T["un"] - LEAD),
    ("estudio", T["un"] - LEAD, T["vamos"] - LEAD),
    ("vamos", T["vamos"] - LEAD, T["tribulus"] - LEAD),
    ("tribulus", T["tribulus"] - LEAD, T["acido"] - LEAD),
    ("aspartico", T["acido"] - LEAD, T["zinc"] - LEAD),
    ("zinc", T["zinc"] - LEAD, T["ashwa"] - LEAD),
    ("ashwa", T["ashwa"] - LEAD, T["lo"] - LEAD),
    ("si", T["lo"] - LEAD, T["eso"] - LEAD),
    ("cierre", T["eso"] - LEAD, DUR),
]
SC = {k: (a, b) for k, a, b in SCENES}
# los 4 suplementos: (escena, bote, veredicto del marcador, color, momento del sello)
SUPS = [("tribulus", "tribulus", "Humo", RED, T["humo2"]), ("aspartico", "aspartico", "Peor", RED, T["peor"]),
        ("zinc", "zinc", "Depende", GOLD, T["faltaban"]), ("ashwa", "ashwa", "Dudas", GOLD, T["desaconsejan"])]


# ================================================================ utilidades JS (las mismas del Short 02)
class TL:
    """Acumula líneas de GSAP con tiempos locales de la escena."""

    def __init__(self, t0=0.0, D=None):
        self.t0, self.D, self.lines, self.seen = t0, D, [], set()

    def rep(self, start, dur, want, yoyo=True):
        if self.D is None:
            return want
        n = int((self.D - 0.03 - start) / dur) - 1
        if yoyo and n % 2 == 0:
            n -= 1
        return max(0, min(want, n))

    def L(self, t):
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
        if sel in self.seen:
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
    x = min(0.0, max(CARD_W - CARD_W * s, cx - fx * s))
    y = min(0.0, max(CARD_H - CARD_H * s, cy - fy * s))
    return f"{{x: {x:.1f}, y: {y:.1f}, scale: {s:.3f}"


def cam_set(tl, cid, fx, fy, s):
    tl.set(f"#{cid}-cam", framing(fx, fy, s) + "}")


def cam_to(tl, cid, fx, fy, s, t, dur, ease="power2.inOut"):
    tl.to(f"#{cid}-cam", framing(fx, fy, s) + f', duration: {dur:.2f}, ease: "{ease}"}}', t)


def u(x, y):
    return x * U, y * U


CARD_CSS = f"""
#root {{ position: absolute; inset: 0; font-family: "HHMont", sans-serif; }}
.card {{ position: absolute; left: {CARD_X}px; top: {CARD_Y}px; width: {CARD_W}px; height: {CARD_H}px; border-radius: 34px;
  overflow: hidden; background: #0D0F13; box-shadow: 0 30px 80px rgba(0,0,0,.6); }}
.shk, .cam, .kb, .ill {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px; }}
.cam {{ transform-origin: 0 0; }}
.ill svg {{ display: block; width: {CARD_W}px; height: {CARD_H}px; }}
.tshade {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: 300px;
  background: linear-gradient(180deg, rgba(4,5,7,.78) 0%, rgba(4,5,7,.45) 55%, rgba(4,5,7,0) 100%); }}
.rshade {{ position: absolute; right: 0; top: 0; width: 620px; height: {CARD_H}px;
  background: linear-gradient(90deg, rgba(4,5,7,0) 0%, rgba(4,5,7,.7) 30%, rgba(4,5,7,.82) 100%); }}
.badge {{ position: absolute; left: 90px; top: 44px; width: 118px; height: 118px; border-radius: 26px; display: flex;
  align-items: center; justify-content: center; font-weight: 900; font-size: 92px; line-height: 1; color: #FFFFFF;
  box-shadow: 0 10px 40px rgba(0,0,0,.5); }}
.badge.sig {{ background: {RED}; box-shadow: 0 0 46px rgba(255,59,48,.55), 0 10px 40px rgba(0,0,0,.5); }}
.badge.oro {{ background: {GOLD}; color: #0A0A0A; box-shadow: 0 0 46px rgba(233,185,73,.5), 0 10px 40px rgba(0,0,0,.5); }}
.ttl {{ position: absolute; left: 236px; top: 44px; width: 680px; height: 118px; display: flex; flex-direction: column;
  justify-content: center; }}
.ttl .l {{ display: block; font-weight: 900; font-size: 60px; line-height: 1.02; letter-spacing: -0.01em; text-transform: uppercase;
  color: {WHITE}; white-space: nowrap; text-shadow: 0 4px 22px rgba(0,0,0,.7); }}
.ttl .l.hi {{ color: {ORANGE}; }}
.flash {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px; background: #FFFFFF; opacity: 0; }}
.frame {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px; border-radius: 34px; box-sizing: border-box; }}
.frame.sig {{ border: 3px solid rgba(255,59,48,.55); box-shadow: inset 0 0 60px rgba(255,59,48,.16); }}
.frame.oro {{ border: 3px solid rgba(233,185,73,.6); box-shadow: inset 0 0 60px rgba(233,185,73,.14); }}
.frame.sol {{ border: 3px solid rgba(255,122,26,.7); box-shadow: inset 0 0 60px rgba(255,122,26,.16); }}
.frame.neu {{ border: 3px solid rgba(255,255,255,.12); }}
.stw {{ position: absolute; width: 440px; height: 240px; display: flex; align-items: center; justify-content: center; }}
.stamp {{ position: relative; padding: 4px 26px 10px; border: 10px solid currentColor; border-radius: 22px;
  font-weight: 900; font-size: 104px; line-height: 1; letter-spacing: .02em; text-transform: uppercase; white-space: nowrap;
  text-align: center; background: rgba(8,8,10,.62); opacity: 0; }}
.stamp.r {{ color: {RED}; text-shadow: 0 0 30px rgba(255,59,48,.55); box-shadow: 0 0 50px rgba(255,59,48,.45), inset 0 0 30px rgba(255,59,48,.25); }}
.stamp.g {{ color: {GOLD}; text-shadow: 0 0 30px rgba(233,185,73,.5); box-shadow: 0 0 50px rgba(233,185,73,.4), inset 0 0 30px rgba(233,185,73,.2); }}
.stamp.two {{ font-size: 60px; line-height: 1; padding: 10px 22px 14px; border-width: 8px; }}
.src {{ position: absolute; right: 44px; bottom: 30px; font-weight: 600; font-size: 22px; color: #8A9099; opacity: 0; }}
.small {{ font-weight: 800; font-size: 30px; letter-spacing: .08em; text-transform: uppercase; color: #C8CDD4; }}
"""


def card(cid, kind, ills, badge=None, title=None, overlays="", hi_line=None, shade=True):
    layers = "".join(f'<div class="ill" id="{cid}-i{i}">{svg}</div>' for i, svg in enumerate(ills))
    b = f'<div class="badge {kind}" id="{cid}-badge">{badge}</div>' if badge else ""
    tt = ""
    if title:
        tt = (f'<div class="ttl" id="{cid}-ttl">'
              + "".join(f'<span class="l{" hi" if i == hi_line else ""}" id="{cid}-l{i}">{l}</span>' for i, l in enumerate(title))
              + "</div>")
    sh = '<div class="tshade"></div>' if (badge or title) and shade else ""
    return (f'<div class="card" id="{cid}"><div class="shk" id="{cid}-shk"><div class="cam" id="{cid}-cam">'
            f'<div class="kb" id="{cid}-kb">{layers}</div></div></div>{sh}{overlays}{b}{tt}'
            f'<div class="flash" id="{cid}-fl"></div><div class="frame {kind}"></div></div>')


def card_in(tl, cid, fx, fy, s, title_n=1, badge=True):
    tl.set(f"#{cid}-cam", framing(fx, fy, s * 1.1) + "}")
    cam_to(tl, cid, fx, fy, s, 0, 0.6, "expo.out")
    tl.fromto(f"#{cid}-fl", "{opacity: 0.28}", '{opacity: 0, duration: 0.22, ease: "power2.out"}', 0)
    if badge:
        tl.fromto(f"#{cid}-badge", "{scale: 0.2, rotation: -16, opacity: 0}",
                  '{scale: 1, rotation: 0, opacity: 1, duration: 0.45, ease: "back.out(2.2)"}', 0.04)
    for i in range(title_n):
        tl.fromto(f"#{cid}-l{i}", "{y: 28, opacity: 0}", '{y: 0, opacity: 1, duration: 0.4, ease: "power3.out"}', 0.12 + 0.07 * i)


def shake(tl, sel, t, dur=0.7, intensity=0.4, freq=5.0, profile="handheld-normal-strong"):
    k = math.log(50) / max(0.1, dur - 0.04)
    tl.add(f'if (window.cameraShake) window.cameraShake(tl, "{sel}", {{profile: "{profile}", intensity: {intensity}, '
           f'frequency: {freq}, duration: {dur}, at: {t:.3f}, envelope: function (t) {{ return t >= {dur} ? 0 : '
           f'(t < 0.04 ? t / 0.04 : Math.exp(-(t - 0.04) * {k:.3f})); }} }});')


def stamp(tl, cid, t, rot=-10):
    """El sello cae sobre el bote: entra grande y girado, aterriza justo en la palabra, destello y golpe."""
    tl.fromto(f"#{cid}-st", f"{{opacity: 0, scale: 2.7, rotation: {rot - 9}}}",
              f'{{opacity: 1, scale: 1, rotation: {rot}, duration: 0.2, ease: "power4.in"}}', t - 0.2)
    tl.fromto(f"#{cid}-fl", "{opacity: 0}", '{opacity: 0.26, duration: 0.04, yoyo: true, repeat: 1}', t)
    shake(tl, f"#{cid}-shk", t - 0.02, 0.6, 0.5, 5.5)
    tl.to(f"#{cid}-st", '{scale: 1.05, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.out"}', t + 0.02)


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
GUARDAR = '<path d="M30 12 H90 a6 6 0 0 1 6 6 V108 L60 84 L24 108 V18 a6 6 0 0 1 6 -6 Z" fill="currentColor"/>'
FLECHA_ABAJO = '<path d="M60 12 V100 M24 66 L60 104 L96 66" fill="none" stroke="currentColor" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>'
FLECHA_ARRIBA = '<path d="M60 108 V20 M24 56 L60 16 L96 56" fill="none" stroke="currentColor" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>'
IGUAL = '<path d="M22 44 H98 M22 78 H98" fill="none" stroke="currentColor" stroke-width="16" stroke-linecap="round"/>'
AVISO = ('<path d="M60 10 L114 106 H6 Z" fill="#FFD23F" stroke="#0A0A0A" stroke-width="6" stroke-linejoin="round"/>'
         '<path d="M60 44 V74" stroke="#0A0A0A" stroke-width="12" stroke-linecap="round"/><circle cx="60" cy="90" r="7" fill="#0A0A0A"/>')
HIGADO = ('<path d="M10 70 C6 30, 60 14, 112 22 C160 28, 196 34, 196 54 C196 76, 150 82, 120 104 C96 122, 70 132, 44 120 C24 110, 12 94, 10 70 Z" '
          'fill="#A8433B"/><path d="M96 26 C92 60, 100 90, 118 104" stroke="#7C2C27" stroke-width="5" fill="none"/>'
          '<path d="M24 60 C40 44, 70 40, 88 44" stroke="#C9605A" stroke-width="5" fill="none" stroke-linecap="round" opacity=".7"/>')
MINI_BOTE = ('<rect x="14" y="26" width="52" height="70" rx="10" fill="#23272E"/><rect x="22" y="16" width="36" height="12" rx="3" fill="#23272E"/>'
             '<rect x="18" y="6" width="44" height="14" rx="4" fill="#15171B"/><rect x="14" y="44" width="52" height="34" fill="currentColor"/>')


# ================================================================ escenas
def sc_hook():
    cid, (a, b) = "hk", SC["hook"]
    tl = TL(a, b - a)
    ov = '<div class="stw" style="left:110px;top:250px"><div class="stamp r" id="hk-st">Humo</div></div>'
    html = card(cid, "sig", [ES.esc_hook("il-hk")], overlays=ov)
    bx, by = u(196, 270)   # bote
    hx, hy = u(420, 150)   # cara
    # Fotograma 0 (miniatura): el bote milagro y él mirándolo con los ojos como platos
    cam_set(tl, cid, (bx + hx) / 2, 330, 1.22)
    h = tl.L(T["humo"])
    cam_to(tl, cid, (bx + hx) / 2 - 20, 330, 1.34, 0.02, h - 0.1, "sine.inOut")
    tl.rot("il-hk-h-armN-u", 8, 0.1, 0.6, "sine.inOut")              # alarga la mano hacia el bote
    # "humo": la tapa sale disparada y el bote echa humo
    tl.to("#il-hk-bote-tapa", '{y: -120, x: 40, rotation: 70, transformOrigin: "50% 50%", duration: 0.5, ease: "power2.out"}', h - 0.06)
    tl.to("#il-hk-bote-tapa", '{opacity: 0, duration: 0.2}', h + 0.32)
    for k in range(6):
        tl.fromto(f"#il-hk-humo-{k}", "{scale: 0, opacity: 0, transformOrigin: '50% 50%'}",
                  '{scale: 1.1, opacity: 0.8, duration: 0.35, ease: "back.out(1.6)"}', h - 0.02 + 0.04 * k)
    tl.to("#il-hk-humo", '{y: -70, scale: 1.35, transformOrigin: "50% 100%", duration: 1.1, ease: "power1.out"}', h + 0.1)
    tl.to("#il-hk-humo", '{opacity: 0, duration: 0.5, ease: "power1.in"}', h + 0.7)
    tl.rot("il-hk-h-head", -18, h, 0.18, "power3.out")             # se echa hacia atrás
    tl.rot("il-hk-h-torso", -10, h, 0.25, "power3.out")
    tl.rot("il-hk-h-armN-u", -24, h + 0.05, 0.3, "power3.out")      # mano a la boca (tos)
    tl.rot("il-hk-h-armN-f", 120, h + 0.05, 0.3, "power3.out")
    tl.add(f'tl.to("#il-hk-h-head", {{attr: {{transform: "rotate(-10)"}}, duration: 0.12, yoyo: true, repeat: 3, ease: "sine.inOut"}}, {h + 0.3:.3f});')
    stamp(tl, cid, h + 0.02, -12)
    # "bote": empujón hacia el bote
    cam_to(tl, cid, bx + 40, by - 20, 1.55, tl.L(T["bote"]) - 0.1, 0.45, "expo.out")
    write_comp("hook", b - a, CARD_CSS, html, tl.js())


def sc_estudio():
    cid, (a, b) = "es", SC["estudio"]
    tl = TL(a, b - a)
    ok = [i for i in range(50) if (i * 13) % 50 < 12]                # 12 de 50 ≈ 24,8 %
    none = [i for i in (3, 17, 26, 38, 46, 9, 31) if i not in ok][:5]  # 5 de 50 no prometen nada (90 %)
    cells = "".join(f'<div class="cell{" p" if i not in none else ""}{" ok" if i in ok else " no"}" id="es-c{i}">'
                    f'{ico(MINI_BOTE, "0 0 80 100", "mb")}</div>' for i in range(50))
    grid = f'<div id="es-grid">{cells}</div>'
    stats = f"""
<div class="stat" id="es-s1"><b id="es-n">0</b><span>potenciadores<br>de testosterona</span></div>
<div class="stat" id="es-s2"><b style="color:{ORANGE}">90 %</b><span>prometen<br>subirla</span></div>
<div class="stat" id="es-s3"><b style="color:{GREEN}">1 de 4</b><span>tiene<br>pruebas</span></div>
<div class="src" id="es-src" data-layout-ignore>Clemesha et al., World J Mens Health 2020</div>
"""
    css = CARD_CSS + f"""
#es-grid {{ position: absolute; left: 80px; top: 290px; width: 860px; height: 470px; display: grid;
  grid-template-columns: repeat(10, 86px); grid-auto-rows: 94px; }}
.cell {{ width: 86px; height: 94px; display: flex; align-items: center; justify-content: center; color: #4A505A; opacity: 0; }}
.mb {{ width: 62px; height: 78px; display: block; }}
.stat {{ position: absolute; left: 90px; top: 70px; height: 170px; display: flex; align-items: center; gap: 30px; opacity: 0; }}
.stat b {{ font-weight: 900; font-size: 150px; line-height: 1; color: {WHITE}; letter-spacing: -0.03em; white-space: nowrap;
  font-variant-numeric: tabular-nums; }}
.stat span {{ font-weight: 800; font-size: 40px; line-height: 1.08; text-transform: uppercase; color: #C8CDD4; }}
#es-s1 b {{ min-width: 190px; }}
"""
    html = card(cid, "neu", [], overlays=stats)
    html = html.replace(f'<div class="kb" id="{cid}-kb"></div>', f'<div class="kb" id="{cid}-kb">{grid}</div>')
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0, title_n=0, badge=False)
    tl.fromto("#es-s1", "{y: 30, opacity: 0}", '{y: 0, opacity: 1, duration: 0.35, ease: "power3.out"}', 0.05)
    # 50 botes que aparecen mientras el número cuenta
    c = tl.L(T["cincuenta"]) - 0.12
    tl.to(".cell", '{opacity: 1, duration: 0.18, stagger: 0.016, ease: "power2.out"}', c)
    tl.fromto(".mb", "{scale: 0.3}", '{scale: 1, duration: 0.3, stagger: 0.016, ease: "back.out(2.4)"}', c)
    for i in range(51):
        tl.set("#es-n", f'{{textContent: "{i}"}}', c + 0.016 * i)
    # 90 % prometen
    n = tl.L(T["noventa"]) - 0.08
    tl.to("#es-s1", '{y: -30, opacity: 0, duration: 0.2, ease: "power2.in"}', n - 0.15)
    tl.fromto("#es-s2", "{y: 40, opacity: 0, scale: 0.9}", '{y: 0, opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)"}', n)
    tl.to(".cell.p", f'{{color: "{ORANGE}", duration: 0.15, stagger: 0.012}}', n)
    cam_to(tl, cid, CARD_W / 2, CARD_H / 2 + 60, 1.06, n, 1.4, "sine.inOut")
    # solo 1 de cada 4 tiene pruebas
    s = tl.L(T["solo"]) - 0.06
    tl.to("#es-s2", '{y: -30, opacity: 0, duration: 0.2, ease: "power2.in"}', s - 0.1)
    tl.to(".cell.no", '{opacity: 0.22, color: "#3A3F47", duration: 0.3, stagger: 0.008}', s)
    tl.fromto("#es-s3", "{y: 40, opacity: 0, scale: 0.9}", '{y: 0, opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)"}',
              tl.L(T["uno"]) - 0.05)
    p = tl.L(T["pruebas"]) - 0.1
    tl.to(".cell.ok", f'{{color: "{GREEN}", scale: 1.16, duration: 0.25, stagger: 0.03, ease: "back.out(2.5)"}}', p)
    cam_to(tl, cid, CARD_W / 2, CARD_H / 2 + 80, 1.12, p, 0.8, "power2.out")
    tl.fromto("#es-src", "{opacity: 0}", '{opacity: 1, duration: 0.3}', 0.4)
    write_comp("estudio", b - a, css, html, tl.js())


def sc_vamos():
    cid, (a, b) = "va", SC["vamos"]
    tl = TL(a, b - a)
    ov = '<div id="va-t"><span id="va-1">Uno</span> <span id="va-2">a uno</span></div><div id="va-glow"></div>'
    css = CARD_CSS + f"""
#va-t {{ position: absolute; left: 0; top: 70px; width: {CARD_W}px; text-align: center; font-weight: 900; font-size: 104px;
  text-transform: uppercase; color: {WHITE}; }}
#va-t span {{ display: inline-block; }}
#va-2 {{ color: {ORANGE}; }}
#va-glow {{ position: absolute; left: 60px; top: 300px; width: 900px; height: 460px;
  background: radial-gradient(ellipse 50% 50% at 50% 55%, rgba(255,122,26,.22) 0%, rgba(255,122,26,0) 100%); }}
"""
    html = card(cid, "neu", [], overlays=ov)
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0, title_n=0, badge=False)
    tl.fromto("#va-1", "{y: 50, opacity: 0}", '{y: 0, opacity: 1, duration: 0.3, ease: "power3.out"}', 0.03)
    tl.fromto("#va-2", "{y: 50, opacity: 0}", '{y: 0, opacity: 1, duration: 0.3, ease: "power3.out"}', 0.12)
    tl.to(f"#{cid}", '{opacity: 0.0, duration: 0.25, ease: "power2.in"}', (b - a) - 0.25)
    write_comp("vamos", b - a, css, html, tl.js())


def sup_card(cid, kind, badge, title, ill, overlays, stamp_txt, stamp_cls, src, st_c=(250, 470), shade=True):
    cx, cy = max(230, st_c[0]), st_c[1]
    st = (f'<div class="stw" style="left:{cx - 220:.0f}px;top:{cy - 120:.0f}px">'
          f'<div class="stamp {stamp_cls}" id="{cid}-st">{stamp_txt}</div></div>')
    s = f'<div class="src" id="{cid}-src" data-layout-ignore>{src}</div>'
    return card(cid, kind, [ill], badge, title, overlays=('<div class="rshade"></div>' if shade else "") + overlays + st + s)


CHART = ("M20 140 C70 136, 110 146, 160 140 S250 134, 300 142 S390 146, 460 138")


def sc_tribulus():
    cid, (a, b) = "tb", SC["tribulus"]
    tl = TL(a, b - a)
    ov = f"""
<div id="tb-ch"><div class="small">Testosterona</div>
  <svg viewBox="0 0 480 260" width="480" height="260"><path d="M10 10 V250 H470" fill="none" stroke="rgba(255,255,255,.25)" stroke-width="4"/>
  <path d="M10 140 H470" stroke="rgba(255,255,255,.12)" stroke-width="3" stroke-dasharray="10 12"/>
  <path id="tb-line" d="{CHART}" fill="none" stroke="{ORANGE}" stroke-width="9" stroke-linecap="butt" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
  </svg>
  <div id="tb-wk">{"".join(f'<span id="tb-w{i}">Sem {i + 1}</span>' for i in range(4))}</div></div>
<div id="tb-eq">{ico(IGUAL)}<b>Igual</b></div>
"""
    css = CARD_CSS + f"""
#tb-ch {{ position: absolute; left: 480px; top: 230px; width: 480px; opacity: 0; }}
#tb-ch svg {{ display: block; margin-top: 14px; }}
#tb-wk {{ display: flex; justify-content: space-between; padding: 10px 6px 0 26px; }}
#tb-wk span {{ font-weight: 800; font-size: 28px; color: #C8CDD4; text-transform: uppercase; opacity: 0; }}
#tb-eq {{ position: absolute; left: 560px; top: 610px; display: flex; align-items: center; gap: 18px; opacity: 0; color: {WHITE}; }}
#tb-eq svg {{ width: 90px; height: 90px; display: block; }}
#tb-eq b {{ font-weight: 900; font-size: 84px; text-transform: uppercase; }}
"""
    html = sup_card(cid, "sig", "1", ["Tribulus"], ES.esc_tribulus("il-tb"), ov, "Humo", "r", "Neychev y Mitev, 2005")
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0)
    cam_to(tl, cid, *u(240, 260), 1.08, 0.6, (b - a) - 0.7, "sine.inOut")
    h = tl.L(T["humo2"])
    stamp(tl, cid, h, -10)
    for k in range(6):
        tl.fromto(f"#il-tb-humo-{k}", "{scale: 0, opacity: 0, transformOrigin: '50% 50%'}",
                  '{scale: 1, opacity: 0.75, duration: 0.3, ease: "back.out(1.6)"}', h + 0.03 * k)
    tl.to("#il-tb-humo", '{y: -50, opacity: 0, duration: 1.4, ease: "power1.out"}', h + 0.3)
    # 4 semanas tomándolo: la línea no se mueve
    c = tl.L(T["cuatro2"]) - 0.1
    tl.fromto("#tb-ch", "{opacity: 0, x: 30}", '{opacity: 1, x: 0, duration: 0.3, ease: "power3.out"}', c)
    tl.to("#tb-line", f'{{attr: {{"stroke-dashoffset": 0}}, duration: {tl.L(T["igual"]) - c - 0.05:.2f}, ease: "none"}}', c + 0.1)
    for i in range(4):
        tl.fromto(f"#tb-w{i}", "{opacity: 0, y: 10}", '{opacity: 1, y: 0, duration: 0.2}', c + 0.1 + (tl.L(T["igual"]) - c - 0.2) * i / 3)
    g = tl.L(T["igual"]) - 0.05
    tl.fromto("#tb-eq", "{opacity: 0, scale: 0.5}", '{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)"}', g)
    tl.fromto(f"#{cid}-src", "{opacity: 0}", '{opacity: 1, duration: 0.3}', g)
    write_comp("tribulus", b - a, css, html, tl.js())


def sc_aspartico():
    cid, (a, b) = "as", SC["aspartico"]
    tl = TL(a, b - a)
    ov = f"""
<div id="as-dose">6 g al día</div>
<div id="as-trk"><div id="as-fil"></div></div>
<div id="as-ar">{ico(FLECHA_ABAJO)}</div>
<div id="as-lab" class="small">Testosterona</div>
"""
    css = CARD_CSS + f"""
#as-dose {{ position: absolute; left: 650px; top: 214px; padding: 8px 26px; border-radius: 40px; background: {WHITE}; color: #0A0A0A;
  font-weight: 900; font-size: 46px; text-transform: uppercase; white-space: nowrap; opacity: 0; }}
#as-trk {{ position: absolute; left: 760px; top: 350px; width: 150px; height: 300px; border-radius: 24px; background: rgba(255,255,255,.08);
  box-shadow: inset 0 0 0 3px rgba(255,255,255,.12); overflow: hidden; opacity: 0; }}
#as-fil {{ position: absolute; left: 0; bottom: 0; width: 150px; height: 300px; border-radius: 24px; transform-origin: 50% 100%;
  background: linear-gradient(0deg, #B8500D, {ORANGE}); }}
#as-ar {{ position: absolute; left: 630px; top: 420px; width: 110px; height: 110px; color: {RED}; opacity: 0; }}
#as-ar svg {{ width: 110px; height: 110px; display: block; filter: drop-shadow(0 0 14px rgba(255,59,48,.8)); }}
#as-lab {{ position: absolute; left: 680px; top: 670px; width: 310px; text-align: center; opacity: 0; }}
"""
    html = sup_card(cid, "sig", "2", ["D-aspártico"], ES.esc_aspartico("il-as"), ov, "Peor", "r", "Melville et al., 2015", (187, 420), shade=False)
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0)
    cam_to(tl, cid, *u(250, 270), 1.08, 0.6, (b - a) - 0.7, "sine.inOut")
    # hace curl con la mancuerna hasta que llega el "bajó"
    bj = tl.L(T["bajo"])
    nrep = int((bj - 0.15) / 0.32) - 1
    tl.rot("il-as-h-armN-f", -75, 0.1, 0.32, "sine.inOut", repeat=nrep if nrep % 2 else nrep - 1, yoyo=True)
    stamp(tl, cid, tl.L(T["peor"]), -9)
    s = tl.L(T["seis"]) - 0.08
    tl.fromto("#as-dose", "{opacity: 0, scale: 0.5}", '{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)"}', s)
    tl.set("#as-fil", "{scaleY: 0.86}")
    tl.fromto("#as-trk", "{opacity: 0, y: 20}", '{opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}', s + 0.25)
    tl.fromto("#as-lab", "{opacity: 0}", '{opacity: 1, duration: 0.3}', s + 0.3)
    # "bajó": la barra cae, se pone roja, golpe
    tl.to("#as-fil", f'{{scaleY: 0.5, background: "linear-gradient(0deg, #8E1A14, {RED})", duration: 0.5, ease: "power3.in"}}', bj - 0.2)
    tl.fromto("#as-ar", "{opacity: 0, y: -50}", '{opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}', bj)
    tl.to("#as-ar", f'{{y: 16, duration: 0.22, yoyo: true, repeat: {tl.rep(bj + 0.35, 0.22, 3)}, ease: "sine.inOut"}}', bj + 0.35)
    tl.rot("il-as-h-armN-f", -110, bj + 0.05, 0.3, "power2.in")
    tl.rot("il-as-h-head", 14, bj, 0.4, "power2.out")
    tl.rot("il-as-h-torso", 6, bj, 0.4, "power2.out")
    shake(tl, f"#{cid}-shk", bj + 0.28, 0.5, 0.35, 5)
    tl.fromto(f"#{cid}-src", "{opacity: 0}", '{opacity: 1, duration: 0.3}', bj + 0.2)
    write_comp("aspartico", b - a, css, html, tl.js())


def sc_zinc():
    cid, (a, b) = "zn", SC["zinc"]
    tl = TL(a, b - a)
    ov = f"""
<div class="zr" id="zn-a"><div class="zl">Si te falta</div>
  <div class="zres up" id="zn-ra">{ico(FLECHA_ARRIBA)}<b>Sube</b></div></div>
<div class="zr" id="zn-b"><div class="zl">Si no te falta</div>
  <div class="zres eq" id="zn-rb">{ico(IGUAL)}<b>Sin pruebas</b></div></div>
"""
    css = CARD_CSS + f"""
.zr {{ position: absolute; left: 490px; width: 500px; height: 190px; opacity: 0; }}
#zn-a {{ top: 210px; }} #zn-b {{ top: 440px; }}
.zl {{ display: block; font-weight: 900; font-size: 44px; line-height: 1.1; text-transform: uppercase; color: {WHITE}; white-space: nowrap; }}
.zres {{ display: flex; align-items: center; gap: 14px; margin-top: 10px; opacity: 0; }}
.zres svg {{ width: 80px; height: 80px; display: block; flex: none; }}
.zres b {{ font-weight: 900; font-size: 72px; line-height: 1; text-transform: uppercase; white-space: nowrap; }}
.zres.up {{ color: {ORANGE}; }} .zres.up svg {{ filter: drop-shadow(0 0 14px rgba(255,122,26,.7)); }}
.zres.eq {{ color: #B8BEC7; }}
.zres.eq b {{ font-size: 50px; }}
"""
    html = sup_card(cid, "oro", "3", ["Zinc y", "vitamina D"], ES.esc_zinc("il-zn"), ov,
                    "Solo si<br>te falta", "g two", "Prasad et al., 1996 · Pilz et al., 2011", (250, 520))
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0, title_n=2)
    cam_to(tl, cid, *u(220, 270), 1.07, 0.6, (b - a) - 0.7, "sine.inOut")
    s = tl.L(T["solo2"]) - 0.08
    tl.fromto("#zn-a", "{opacity: 0, x: 40}", '{opacity: 1, x: 0, duration: 0.35, ease: "power3.out"}', s)
    f = tl.L(T["funcionaron"]) + 0.15
    tl.fromto("#zn-ra", "{opacity: 0, scale: 0.5}", '{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}', f)
    tl.to("#zn-ra svg", '{y: -12, duration: 0.25, yoyo: true, repeat: 3, ease: "sine.inOut"}', f + 0.35)
    stamp(tl, cid, tl.L(T["faltaban"]) + 0.1, -8)
    n = tl.L(T["si"]) - 0.08
    tl.to("#zn-a", '{opacity: 0.45, duration: 0.3}', n)
    tl.fromto("#zn-b", "{opacity: 0, x: 40}", '{opacity: 1, x: 0, duration: 0.35, ease: "power3.out"}', n)
    tl.fromto("#zn-rb", "{opacity: 0, scale: 0.5}", '{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}', tl.L(T["nohay"]) - 0.1)
    tl.fromto(f"#{cid}-src", "{opacity: 0}", '{opacity: 1, duration: 0.3}', tl.L(T["nohay"]))
    write_comp("zinc", b - a, css, html, tl.js())


def sc_ashwa():
    cid, (a, b) = "aw", SC["ashwa"]
    tl = TL(a, b - a)
    ov = f"""
<div id="aw-stat"><div class="small">En un estudio</div><div id="aw-big"><span style="margin-right:8px">+</span><span id="aw-num">0</span><span class="pc">%</span></div>
  <div id="aw-who">Hombres de 40 a 70 años</div></div>
<div id="aw-lv"><div id="aw-liv">{ico(HIGADO, "0 0 200 140", "lv")}<div id="aw-av">{ico(AVISO)}</div></div>
  <div id="aw-txt"><small>Autoridades en Europa</small><b>La desaconsejan</b></div></div>
"""
    css = CARD_CSS + f"""
#aw-stat {{ position: absolute; left: 490px; top: 210px; width: 500px; opacity: 0; }}
#aw-big {{ font-weight: 900; font-size: 170px; line-height: 1; color: {GOLD}; letter-spacing: -0.03em; white-space: nowrap;
  text-shadow: 0 0 40px rgba(233,185,73,.5); font-variant-numeric: tabular-nums; transform-origin: 20% 60%; }}
#aw-big .pc {{ font-size: 120px; margin-left: 10px; }}
#aw-who {{ font-weight: 700; font-size: 30px; color: #B8BEC7; }}
#aw-lv {{ position: absolute; left: 490px; top: 470px; width: 500px; height: 280px; opacity: 0; }}
#aw-liv {{ position: relative; width: 170px; height: 119px; }}
.lv {{ width: 170px; height: 119px; display: block; }}
#aw-av {{ position: absolute; left: 190px; top: 10px; width: 86px; height: 86px; }}
#aw-av svg {{ width: 86px; height: 86px; display: block; }}
#aw-txt {{ margin-top: 16px; }}
#aw-txt small {{ display: block; font-weight: 800; font-size: 30px; letter-spacing: .02em; text-transform: uppercase; color: #C8CDD4; white-space: nowrap; }}
#aw-txt b {{ display: block; font-weight: 900; font-size: 46px; line-height: 1.05; text-transform: uppercase; color: {RED}; white-space: nowrap; }}
#aw-red {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: {CARD_H}px; background: {RED}; opacity: 0; }}
"""
    html = sup_card(cid, "oro", "4", ["Ashwagandha"], ES.esc_ashwa("il-aw"), ov + '<div id="aw-red"></div>',
                    "Con<br>dudas", "g two", "Lopresti et al., 2019 · BfR, 2024")
    card_in(tl, cid, CARD_W / 2, CARD_H / 2, 1.0)
    cam_to(tl, cid, *u(230, 260), 1.08, 0.6, 2.4, "sine.inOut")
    # +15 % que cuenta
    e = tl.L(T["estudio2"]) - 0.1
    tl.fromto("#aw-stat", "{opacity: 0, y: 30}", '{opacity: 1, y: 0, duration: 0.35, ease: "power3.out"}', e)
    land = tl.L(T["quince"]) + 0.3
    for i in range(16):
        tl.set("#aw-num", f'{{textContent: "{i}"}}', e + 0.2 + (land - e - 0.2) * (1 - (1 - i / 15) ** 3))
    tl.fromto("#aw-big", "{scale: 1}", '{scale: 1.12, duration: 0.09, yoyo: true, repeat: 1, ease: "power2.out"}', land)
    # "Pero": alarma roja, el hígado
    p = tl.L(T["pero"]) - 0.05
    tl.to("#aw-stat", '{opacity: 0.35, duration: 0.3}', p)
    tl.fromto("#aw-red", "{opacity: 0}", '{opacity: 0.22, duration: 0.05, yoyo: true, repeat: 3}', p)
    shake(tl, f"#{cid}-shk", p, 0.5, 0.35, 6)
    tl.fromto("#aw-lv", "{opacity: 0, x: 40}", '{opacity: 1, x: 0, duration: 0.35, ease: "power3.out"}', p + 0.05)
    tl.fromto("#aw-txt", "{opacity: 0}", '{opacity: 1, duration: 0.3}', tl.L(T["europa"]) - 0.1)
    stamp(tl, cid, tl.L(T["desaconsejan"]), -9)
    hg = tl.L(T["higado"]) - 0.05
    tl.fromto("#aw-liv", "{scale: 1}", '{scale: 1.12, duration: 0.14, yoyo: true, repeat: 3, ease: "sine.inOut"}', hg)
    tl.to("#aw-av", '{rotation: 10, duration: 0.07, yoyo: true, repeat: 5, ease: "none"}', hg)
    tl.fromto(f"#{cid}-src", "{opacity: 0}", '{opacity: 1, duration: 0.3}', p + 0.3)
    write_comp("ashwa", b - a, css, html, tl.js())


def bascula():
    return ico('<rect x="10" y="40" width="300" height="150" rx="34" fill="#E9E4DC"/><rect x="10" y="150" width="300" height="40" rx="20" fill="#CFC8BD"/>'
               '<rect x="100" y="62" width="120" height="56" rx="10" fill="#14181D"/>'
               '<ellipse cx="90" cy="150" rx="40" ry="10" fill="#BDB5A8"/><ellipse cx="230" cy="150" rx="40" ry="10" fill="#BDB5A8"/>',
               "0 0 320 200", "bs")


def sc_si():
    cid, (a, b) = "si", SC["si"]
    tl = TL(a, b - a)
    rows = f"""
<div class="row" id="si-r1"><div class="rill">{ES.esc_duerme("il-sd")}</div><div class="rsh"></div>
  <div class="rt"><small>Dormir</small><b>7–8 h</b></div><div class="ck" id="si-k1">{ico(CHECK)}</div></div>
<div class="row" id="si-r2" style="top:400px;background:radial-gradient(ellipse 70% 90% at 25% 60%, #3A1E0C 0%, #120A05 75%)">
  <div id="si-bs">{bascula()}<div id="si-kg"><span id="si-num">92</span><small>kg</small></div></div>
  <div class="rt"><small>Si te sobra</small><b>Perder grasa</b></div><div class="ck" id="si-k2">{ico(CHECK)}</div></div>
<div id="si-mid"></div>
<div id="si-q"><span id="si-q1">¿Lo que sí</span><span id="si-q2">la sube?</span></div>
"""
    css = CARD_CSS + f"""
.row {{ position: absolute; left: 0; top: 0; width: {CARD_W}px; height: 400px; overflow: hidden; opacity: 0; }}
.rill svg {{ display: block; width: {CARD_W}px; height: 400px; }}
.rsh {{ position: absolute; right: 0; top: 0; width: 560px; height: 400px;
  background: linear-gradient(90deg, rgba(10,6,3,0) 0%, rgba(10,6,3,.72) 40%, rgba(10,6,3,.85) 100%); }}
.rt {{ position: absolute; left: 560px; top: 110px; width: 360px; }}
#si-r2 .rt {{ left: 470px; width: 420px; }}
.rt small {{ display: block; font-weight: 800; font-size: 32px; letter-spacing: .06em; text-transform: uppercase; color: #E3D3C4; }}
.rt b {{ display: block; font-weight: 900; font-size: 92px; line-height: 1; text-transform: uppercase; color: {ORANGE}; white-space: nowrap;
  text-shadow: 0 0 34px rgba(255,122,26,.45); }}
#si-r2 .rt b {{ font-size: 70px; line-height: 1.02; white-space: normal; }}
.ck {{ position: absolute; right: 50px; top: 40px; width: 96px; height: 96px; border-radius: 48px; background: {GREEN}; color: #FFFFFF;
  box-shadow: 0 0 34px rgba(47,179,107,.7); opacity: 0; }}
.ck svg {{ width: 96px; height: 96px; display: block; }}
.ck path {{ stroke-dasharray: 1; stroke-dashoffset: 1; }}
#si-bs {{ position: absolute; left: 70px; top: 110px; width: 340px; height: 212px; }}
.bs {{ width: 340px; height: 212px; display: block; }}
#si-kg {{ position: absolute; left: 110px; top: 70px; width: 120px; height: 56px; display: flex; align-items: baseline; justify-content: center;
  gap: 4px; color: #FF9A4D; font-variant-numeric: tabular-nums; }}
#si-kg span {{ font-weight: 900; font-size: 44px; line-height: 1.2; }}
#si-kg small {{ font-weight: 800; font-size: 28px; }}
#si-mid {{ position: absolute; left: 0; top: 398px; width: {CARD_W}px; height: 4px; background: rgba(255,122,26,.5); opacity: 0; }}
#si-q {{ position: absolute; left: 0; top: 250px; width: {CARD_W}px; text-align: center; font-weight: 900; font-size: 112px; line-height: 1;
  text-transform: uppercase; color: {WHITE}; }}
#si-q span {{ display: block; }}
#si-q2 {{ color: {ORANGE}; text-shadow: 0 0 40px rgba(255,122,26,.55); }}
"""
    html = card(cid, "sol", [], overlays=rows)
    tl.fromto(f"#{cid}-fl", "{opacity: 0.3}", '{opacity: 0, duration: 0.25, ease: "power2.out"}', 0)
    tl.fromto("#si-q1", "{y: 60, opacity: 0}", '{y: 0, opacity: 1, duration: 0.3, ease: "power3.out"}', 0.02)
    tl.fromto("#si-q2", "{y: 60, opacity: 0}", '{y: 0, opacity: 1, duration: 0.3, ease: "power3.out"}', 0.12)
    d = tl.L(T["dormir"]) - 0.12
    tl.to("#si-q", '{y: -80, opacity: 0, duration: 0.25, ease: "power2.in"}', d - 0.1)
    tl.fromto("#si-r1", "{opacity: 0, x: -80}", '{opacity: 1, x: 0, duration: 0.4, ease: "power3.out"}', d)
    tl.fromto("#il-sd-zz", "{y: 0}", f'{{y: -14, duration: 0.5, yoyo: true, repeat: {tl.rep(d, 0.5, 9)}, ease: "sine.inOut"}}', d)
    k1 = tl.L(T["horas"]) - 0.05
    tl.fromto("#si-k1", "{opacity: 0, scale: 0.4}", '{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)"}', k1)
    tl.to("#si-k1 path", '{strokeDashoffset: 0, duration: 0.25, ease: "power2.out"}', k1 + 0.1)
    g = tl.L(T["sobra"]) - 0.2
    tl.fromto("#si-mid", "{opacity: 0}", '{opacity: 1, duration: 0.2}', g)
    tl.fromto("#si-r2", "{opacity: 0, x: 80}", '{opacity: 1, x: 0, duration: 0.4, ease: "power3.out"}', g)
    p = tl.L(T["perderla"])
    kg = list(range(92, 84, -1))
    for i, v in enumerate(kg):
        tl.set("#si-num", f'{{textContent: "{v}"}}', g + 0.35 + (p + 0.2 - g - 0.35) * (1 - (1 - i / (len(kg) - 1)) ** 2))
    tl.fromto("#si-k2", "{opacity: 0, scale: 0.4}", '{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)"}', p)
    tl.to("#si-k2 path", '{strokeDashoffset: 0, duration: 0.25, ease: "power2.out"}', p + 0.1)
    write_comp("si", b - a, css, html, tl.js())


PAPELERA_B = '<ellipse cx="140" cy="26" rx="128" ry="22" fill="#0B0D10"/><ellipse cx="140" cy="26" rx="128" ry="22" fill="none" stroke="#5A616B" stroke-width="8"/>'
PAPELERA_F = ('<path d="M12 26 A128 22 0 0 0 268 26 L246 300 H34 Z" fill="#3A4049"/>'
              + "".join(f'<path d="M{70 + i * 47} 60 L{74 + i * 44} 270" stroke="#2B3038" stroke-width="12" stroke-linecap="round"/>' for i in range(4))
              + '<path d="M12 26 A128 22 0 0 0 268 26" fill="none" stroke="#5A616B" stroke-width="8"/>')


def sc_cierre():
    cid, (a, b) = "ci", SC["cierre"]
    tl = TL(a, b - a)
    rows = [("Tribulus", "Humo", "r"), ("D-aspártico", "Peor", "r"), ("Zinc y vit. D", "Si te falta", "g"),
            ("Ashwagandha", "Con dudas", "g"), ("Dormir y perder grasa", "Sí la sube", "v")]
    chuleta = "".join(f'<div class="cr" id="ci-r{i}"><span class="cn">{n}</span><span class="cv {c}">{v}</span></div>'
                      for i, (n, v, c) in enumerate(rows))
    body = f"""
<div id="ci-t"><span id="ci-t1">Eso no viene</span><span id="ci-t2">en ningún bote</span></div>
<div id="ci-bb">{ico(PAPELERA_B, "0 0 280 310", "pp")}</div>
<div id="ci-bt">{ES.bote_svg("testo", "bt")}</div>
<div id="ci-bf">{ico(PAPELERA_F, "0 0 280 310", "pp")}</div>
<div id="ci-save"><div class="pill">{ico(GUARDAR, cls="bk")}<span>Guárdalo</span></div></div>
<div id="ci-ch">{chuleta}</div>
<div id="ci-follow">Sígueme para hackear tus hormonas</div>
"""
    css = CARD_CSS + f"""
#ci-t {{ position: absolute; left: 0; top: 46px; width: {CARD_W}px; text-align: center; font-weight: 900; font-size: 70px; line-height: 1.02;
  text-transform: uppercase; color: {WHITE}; }}
#ci-t span {{ display: block; }}
#ci-t2 {{ color: {ORANGE}; }}
#ci-bb, #ci-bf {{ position: absolute; left: 370px; top: 460px; width: 280px; height: 310px; }}
.pp {{ width: 280px; height: 310px; display: block; }}
#ci-bt {{ position: absolute; left: 430px; top: 210px; width: 160px; height: 311px; }}
.bt {{ width: 160px; height: 311px; display: block; }}
#ci-save {{ position: absolute; left: 0; top: 40px; width: {CARD_W}px; height: 110px; display: flex; justify-content: center; opacity: 0; }}
.pill {{ display: flex; align-items: center; gap: 20px; background: {ORANGE}; color: #0A0A0A; border-radius: 56px; padding: 0 54px;
  height: 110px; box-shadow: 0 0 60px rgba(255,122,26,.6); }}
.pill span {{ font-weight: 900; font-size: 64px; letter-spacing: .04em; text-transform: uppercase; }}
.bk {{ width: 58px; height: 58px; display: block; color: #0A0A0A; }}
#ci-ch {{ position: absolute; left: 70px; top: 190px; width: 840px; }}
.cr {{ height: 94px; display: flex; align-items: center; justify-content: space-between; padding: 0 16px;
  border-bottom: 2px solid rgba(255,255,255,.08); opacity: 0; }}
.cr:last-child {{ border-bottom: 0; }}
.cn {{ font-weight: 800; font-size: 40px; color: {WHITE}; white-space: nowrap; }}
.cv {{ display: inline-block; padding: 2px 16px 6px; border: 5px solid currentColor; border-radius: 12px; font-weight: 900; font-size: 30px;
  text-transform: uppercase; white-space: nowrap; transform: rotate(-3deg); }}
.cv.r {{ color: {RED}; }} .cv.g {{ color: {GOLD}; }} .cv.v {{ color: {GREEN}; }}
#ci-r4 .cn {{ color: {ORANGE}; }}
#ci-follow {{ position: absolute; left: 0; top: 690px; width: {CARD_W}px; text-align: center; font-weight: 800; font-size: 31px;
  white-space: nowrap; text-transform: uppercase; color: #E3D3C4; opacity: 0; }}
"""
    html = card(cid, "sol", [], overlays=body)
    tl.fromto(f"#{cid}", "{opacity: 0, scale: 0.96}", '{opacity: 1, scale: 1, duration: 0.3, ease: "power3.out"}', 0)
    tl.fromto("#ci-t1", "{y: 40, opacity: 0}", '{y: 0, opacity: 1, duration: 0.3, ease: "power3.out"}', 0.05)
    tl.fromto("#ci-t2", "{y: 40, opacity: 0}", '{y: 0, opacity: 1, duration: 0.3, ease: "power3.out"}', tl.L(T["ningun"]) - 0.15)
    tl.fromto("#ci-bt", "{y: -60, opacity: 0}", '{y: 0, opacity: 1, duration: 0.3, ease: "power3.out"}', 0.1)
    # el bote milagro cae a la papelera (detrás del frente de la papelera)
    n = tl.L(T["ningun"]) - 0.05
    tl.to("#ci-bt", '{y: 440, rotation: 22, duration: 0.42, ease: "power2.in"}', n)
    tl.to("#ci-bt", '{opacity: 0, duration: 0.1}', n + 0.42)
    tl.fromto("#ci-bf", "{scaleY: 1}", '{scaleY: 0.94, transformOrigin: "50% 100%", duration: 0.08, yoyo: true, repeat: 1}', n + 0.38)
    tl.to("#ci-bf", '{scaleY: 0.95, transformOrigin: "50% 100%", duration: 0.07, yoyo: true, repeat: 7}', n + 0.6)
    # Guárdalo: la chuleta con los veredictos (lo que la gente guarda)
    g = tl.L(T["guardalo"]) - 0.05
    tl.to("#ci-t, #ci-bb, #ci-bf", '{opacity: 0, duration: 0.2, ease: "power2.in"}', g - 0.2)
    tl.fromto("#ci-save", "{scale: 0.4, opacity: 0}", '{scale: 1, opacity: 1, duration: 0.45, ease: "back.out(2.2)"}', g)
    tl.to("#ci-save", f'{{scale: 1.06, duration: 0.35, yoyo: true, repeat: {tl.rep(g + 0.9, 0.35, 5)}, ease: "sine.inOut"}}', g + 0.9)
    for i in range(5):
        tl.fromto(f"#ci-r{i}", "{opacity: 0, x: -40}", '{opacity: 1, x: 0, duration: 0.3, ease: "power3.out"}', g + 0.15 + 0.09 * i)
    tl.fromto("#ci-follow", "{y: 16, opacity: 0}", '{y: 0, opacity: 1, duration: 0.4, ease: "power3.out"}', g + 0.7)
    write_comp("cierre", b - a, css, html, tl.js())


# ================================================================ HUD: los 4 botes arriba
SLOT_X = [228, 436, 644, 852]
SLOT_Y, BW, BH = 146, 62, 121
BIG_Y, BIG_S = 860, 2.45


def build_hud():
    va0, va1 = SC["vamos"]
    slots = []
    for i, (scn, kind, verd, col, _) in enumerate(SUPS):
        cls = "r" if col == RED else "g"
        slots.append(f'<div class="slot" id="hd-s{i}" style="left:{SLOT_X[i] - BW / 2:.0f}px"><div class="glow" id="hd-g{i}" data-layout-allow-overflow></div>'
                     f'{ES.bote_svg(kind, "hb")}<div class="kw"><span class="hk {cls}" id="hd-k{i}">{verd}</span></div></div>')
    css = f"""
#root {{ position: absolute; inset: 0; font-family: "HHMont", sans-serif; }}
.slot {{ position: absolute; top: {SLOT_Y}px; width: {BW}px; height: {BH}px; opacity: 0; }}
.hb {{ position: relative; width: {BW}px; height: {BH}px; display: block; }}
.glow {{ position: absolute; pointer-events: none; left: -50px; top: -30px; width: {BW + 100}px; height: {BH + 60}px; opacity: 0;
  background: radial-gradient(ellipse 50% 50% at 50% 50%, rgba(255,122,26,.55) 0%, rgba(255,122,26,0) 100%); }}
.kw {{ position: absolute; left: -64px; top: 62px; width: {BW + 128}px; display: flex; justify-content: center; }}
.hk {{ display: inline-block; padding: 2px 10px 4px; border: 4px solid currentColor; border-radius: 9px; background: rgba(8,8,10,.8);
  font-weight: 900; font-size: 28px; line-height: 1.05; text-transform: uppercase; white-space: nowrap; opacity: 0; }}
.hk.r {{ color: {RED}; box-shadow: 0 0 16px rgba(255,59,48,.5); }}
.hk.g {{ color: {GOLD}; box-shadow: 0 0 16px rgba(233,185,73,.45); }}
"""
    html = f'<div id="hd" data-layout-allow-safe-zone>{"".join(slots)}</div>'
    tl = TL(0)
    # durante "Vamos uno a uno": grandes, en fila dentro de la tarjeta; luego vuelan al marcador
    for i in range(4):
        dy = BIG_Y - (SLOT_Y + BH / 2)
        tl.set(f"#hd-s{i}", f"{{y: {dy:.1f}, scale: {BIG_S}, opacity: 0}}")
        tl.fromto(f"#hd-s{i}", f"{{scale: {BIG_S * 0.5}, opacity: 0}}",
                  f'{{scale: {BIG_S}, opacity: 1, duration: 0.35, ease: "back.out(2)"}}', va0 + 0.12 + 0.08 * i)
        tl.to(f"#hd-s{i}", f'{{y: 0, scale: 1, opacity: 0.5, duration: 0.55, ease: "power3.inOut"}}', va1 - 0.16 + 0.03 * i)
    # cada suplemento: se enciende en su escena y recibe su sello
    for i, (scn, kind, verd, col, t_st) in enumerate(SUPS):
        s0, s1 = SC[scn]
        tl.to(f"#hd-s{i}", '{opacity: 1, scale: 1.2, duration: 0.3, ease: "back.out(2)"}', s0 + 0.45)
        tl.fromto(f"#hd-g{i}", "{opacity: 0}", '{opacity: 1, duration: 0.3}', s0 + 0.45)
        tl.fromto(f"#hd-k{i}", "{opacity: 0, scale: 2.2, rotation: -20}",
                  '{opacity: 1, scale: 1, rotation: -8, duration: 0.18, ease: "power4.in"}', t_st + 0.25)
        tl.to(f"#hd-g{i}", '{opacity: 0, duration: 0.3}', s1 - 0.1)
        tl.to(f"#hd-s{i}", '{scale: 1, opacity: 0.85, duration: 0.3, ease: "power2.out"}', s1 - 0.1)
    # "Lo que sí la sube": el marcador completo
    tl.to(".slot", '{opacity: 1, duration: 0.3}', SC["si"][0] + 0.1)
    # "en ningún bote": los 4 botes caen a la papelera de la tarjeta (los sellos se apagan antes: ya salen en la chuleta)
    tl.to(".hk", '{opacity: 0, duration: 0.25}', SC["cierre"][0])
    n = T["ningun"] + 0.15
    rim_x, rim_y = CARD_X + 510, CARD_Y + 470
    for i in range(4):
        dx, dy = rim_x - SLOT_X[i], rim_y - (SLOT_Y + BH / 2) - 30
        tl.to(f"#hd-s{i}", f'{{x: {dx:.0f}, y: {dy:.0f}, rotation: {(-1) ** i * 160}, scale: 0.85, duration: 0.5, ease: "power2.in"}}',
              n + 0.08 * i)
        tl.to(f"#hd-s{i}", '{opacity: 0, y: "+=60", duration: 0.12, ease: "none"}', n + 0.08 * i + 0.5)
    write_comp("hud", DUR, css, html, tl.js())


# ================================================================ fondo y textura
def build_fondo():
    css = """
#root { position: absolute; inset: 0; background: #0A0A0A; }
.gl { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0; }
#fo-frio { background: radial-gradient(ellipse 70% 45% at 50% 38%, #142033 0%, rgba(10,10,10,0) 70%); opacity: 1; }
#fo-alarma { background: radial-gradient(ellipse 75% 48% at 50% 40%, #3D0F0D 0%, rgba(10,10,10,0) 72%); }
#fo-oro { background: radial-gradient(ellipse 75% 48% at 50% 40%, #33280C 0%, rgba(10,10,10,0) 72%); }
#fo-calma { background: radial-gradient(ellipse 75% 48% at 50% 40%, #3A1E0C 0%, rgba(10,10,10,0) 72%); }
"""
    html = ('<div class="gl" id="fo-frio"></div><div class="gl" id="fo-alarma"></div><div class="gl" id="fo-oro"></div>'
            '<div class="gl" id="fo-calma"></div>')
    tl = TL(0)
    tl.to("#fo-frio", '{opacity: 0.5, duration: 0.4}', SC["estudio"][0])
    tl.to("#fo-frio", '{opacity: 0, duration: 0.4}', SC["tribulus"][0])
    tl.to("#fo-alarma", '{opacity: 1, duration: 0.4}', SC["tribulus"][0])
    tl.to("#fo-alarma", '{opacity: 0, duration: 0.5}', SC["zinc"][0])
    tl.to("#fo-oro", '{opacity: 1, duration: 0.5}', SC["zinc"][0])
    tl.to("#fo-alarma", '{opacity: 1, duration: 0.15}', T["pero"] - 0.05)
    tl.to("#fo-alarma", '{opacity: 0, duration: 0.5}', SC["si"][0])
    tl.to("#fo-oro", '{opacity: 0, duration: 0.5}', SC["si"][0])
    tl.to("#fo-calma", '{opacity: 1, duration: 0.5}', SC["si"][0])
    write_comp("fondo", DUR, css, html, tl.js())


GRAIN = ("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E"
         "%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E"
         "%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")


def build_textura():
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
HIGHLIGHT = {"humo", "bote", "50", "testosterona", "90 %", "pruebas", "tribulus", "igual", "d-aspártico", "peor", "bajó", "zinc", "d",
             "faltaban", "faltan", "ashwagandha", "15 %", "hígado", "dormir", "horas", "grasa", "guárdalo"}


def skip(wd):
    t = wd["start"]
    return (T["vamos"] - 0.05 <= t < T["tribulus"] - 0.05      # "Vamos uno a uno" ya está en grande
            or T["lo"] - 0.05 <= t < T["dormir"] - 0.05       # ¿Lo que sí la sube?
            or T["eso"] - 0.05 <= t < T["guardalo"] - 0.05)   # Eso no viene en ningún bote


def groups(words, maxc=19):
    ws = [x for x in words if not skip(x)]
    phrases, cur = [], []
    for i, wd in enumerate(ws):
        cur.append(wd)
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        if nxt is None or re.search(r"[.,:?!]$", wd["text"]) or wd.get("pausa", 0) > 0.2:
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
                cost = best[i][0] + 10 + (25 if j < n and norm(chunk[-1]["text"]) in FUNC else 0) + (3 if j - i == 1 and n > 1 else 0)
                cost -= 2 if j < n and norm(ph[j]["text"]) == "y" else 0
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
            clean = re.sub(r"[.,:?!¿]", "", wd["text"]).lower()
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


# ================================================================ sonido
SFX = []


def sfx(name, t, vol):
    SFX.append((name, round(max(0.0, t), 3), vol))


DURS = {"whoosh-short": 0.57, "whoosh": 0.57, "pop": 0.72, "ping": 1.32, "impact-bass-1": 2.12, "impact-bass-2": 2.59,
        "glitch-1": 2.64, "glitch-3": 3.1, "click-soft": 0.37, "sparkle": 1.8, "error": 1.62, "chime": 2.5}


def plan_sfx():
    # gancho: la tapa salta, humo y sello
    sfx("pop", T["humo"] - 0.08, 0.45)
    sfx("whoosh", T["humo"] - 0.02, 0.3)
    sfx("impact-bass-1", T["humo"] + 0.02 - 0.14, 0.5)
    # el estudio
    sfx("whoosh-short", SC["estudio"][0] - 0.1, 0.3)
    for k in range(4):
        sfx("click-soft", T["cincuenta"] - 0.1 + 0.22 * k, 0.35)
    sfx("ping", T["noventa"] - 0.32, 0.45)
    sfx("error", T["uno"] - 0.05, 0.4)
    sfx("ping", T["pruebas"] - 0.4, 0.35)
    # uno a uno
    sfx("whoosh-short", SC["vamos"][0] - 0.1, 0.3)
    for i in range(4):
        sfx("pop", SC["vamos"][0] + 0.12 + 0.08 * i - 0.05, 0.25)
    sfx("whoosh", SC["vamos"][1] - 0.2, 0.35)
    # los cuatro veredictos
    for scn, kind, verd, col, t_st in SUPS:
        sfx("whoosh-short", SC[scn][0] - 0.1, 0.28)
        sfx("impact-bass-1", t_st + (0.1 if scn == "zinc" else 0) - 0.14, 0.55)
        sfx("click-soft", t_st + 0.27, 0.4)
    sfx("pop", T["seis"] - 0.1, 0.35)
    sfx("error", T["bajo"] - 0.05, 0.45)
    sfx("ping", T["funcionaron"] - 0.15, 0.4)
    sfx("click-soft", T["nohay"] - 0.1, 0.45)
    sfx("ping", T["quince"] - 0.02, 0.45)
    sfx("glitch-1", T["pero"] - 0.12, 0.25)
    # lo que sí
    sfx("whoosh", SC["si"][0] - 0.1, 0.35)
    sfx("chime", T["dormir"] - 0.05, 0.22)
    sfx("ping", T["horas"] - 0.32, 0.45)
    sfx("ping", T["perderla"] - 0.32, 0.45)
    # cierre
    sfx("whoosh-short", SC["cierre"][0] - 0.1, 0.3)
    sfx("impact-bass-1", T["ningun"] + 0.33 - 0.14, 0.45)
    for i in range(4):
        sfx("pop", T["ningun"] + 0.15 + 0.08 * i + 0.45, 0.25)
    sfx("sparkle", T["guardalo"] - 0.05, 0.35)
    for i in range(5):
        sfx("click-soft", T["guardalo"] + 0.1 + 0.09 * i, 0.22)


def build_index():
    hosts = []
    for k, a, b in SCENES:
        hosts.append(f'      <div id="{k}" class="clip" data-composition-id="{k}" data-composition-src="compositions/{k}.html"\n'
                     f'        data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="1" data-track-kind="graphics"\n'
                     f'        data-width="1080" data-height="1920" style="z-index: 2"></div>')
    audio = [f'      <audio id="voz" class="clip" src="assets/voz.wav" data-start="0" data-duration="{AUDIO:.3f}" data-track-index="5" data-volume="1"></audio>']
    lanes = []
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
    for f in (sc_hook, sc_estudio, sc_vamos, sc_tribulus, sc_aspartico, sc_zinc, sc_ashwa, sc_si, sc_cierre,
              build_hud, build_fondo, build_textura):
        f()
    gs = build_captions()
    plan_sfx()
    build_index()
    for k, a, b in SCENES:
        print(f"{k:10s} {a:6.2f} → {b:6.2f}  ({b - a:4.2f} s)")
    print("DUR", DUR)
    for g in gs:
        print(f'{g[0]["start"]:6.2f}  ' + " ".join(x["text"] for x in g))

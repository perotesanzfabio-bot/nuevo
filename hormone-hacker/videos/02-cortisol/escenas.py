"""Ilustraciones del Short 02 (cortisol): el mismo hombre del Short 01 en escenas nuevas.

Tarjeta grande de 1020×800 px → viewBox 612×480 (1 unidad = 1,667 px).
Las escenas partidas en dos (mañana / noche) usan 306×480 por mitad.
"""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comun"))
import ilustraciones as IL  # noqa: E402
from ilustraciones import figura, manta, cama, taza, zs  # noqa: E402

W, H = 612, 480
FLOOR = 440


# pañuelo en la mano (se añade a los objetos que el personaje puede sujetar)
IL.HOLD["panuelo"] = lambda pid="": ('<path d="M-12 50 C-20 40 -8 30 0 38 C8 28 22 40 12 52 C18 62 4 70 -2 62 C-10 70 -22 60 -12 50 Z" fill="#F4F6F8"/>'
                                     '<path d="M-6 46 l8 6 l6 -8" stroke="#C9CED4" stroke-width="1.6" fill="none"/>')


# ---------------------------------------------------------------- base
def defs(p, mood, w=W, h=H):
    bg = {"noche": ("#141B26", "#07090D"), "frio": ("#1B2027", "#0B0D11"), "calido": ("#3A2414", "#140B06"),
          "alarma": ("#2A1214", "#0C0607"), "parque": ("#F6C27A", "#E98F45")}[mood]
    return (f'<defs><linearGradient id="{p}-bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{bg[0]}"/><stop offset="1" stop-color="{bg[1]}"/></linearGradient>'
            f'<radialGradient id="{p}-vig" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>'
            f'<radialGradient id="{p}-sun"><stop offset="0" stop-color="#FFF1C9"/><stop offset=".35" stop-color="#FFC56B"/><stop offset="1" stop-color="#FF7A1A" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{p}-blue"><stop offset="0" stop-color="#8FC1FF" stop-opacity=".6"/><stop offset="1" stop-color="#8FC1FF" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{p}-red"><stop offset="0" stop-color="#FF3B30" stop-opacity=".55"/><stop offset="1" stop-color="#FF3B30" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="{p}-clip"><rect width="{w}" height="{h}"/></clipPath></defs>')


def wrap(p, mood, body, w=W, h=H, vig=True):
    v = f'<rect width="{w}" height="{h}" fill="url(#{p}-vig)"/>' if vig else ""
    return (f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">{defs(p, mood, w, h)}'
            f'<g clip-path="url(#{p}-clip)"><rect width="{w}" height="{h}" fill="url(#{p}-bg)"/>{body}{v}</g></svg>')


def suelo(color, y=FLOOR, w=W):
    return f'<rect x="0" y="{y}" width="{w}" height="{H - y + 20}" fill="{color}"/>'


def ventana(x, y, w, h, frame, glass, inner=""):
    return (f'<g transform="translate({x},{y})"><rect width="{w}" height="{h}" rx="6" fill="{glass}"/>{inner}'
            f'<rect width="{w}" height="{h}" rx="6" fill="none" stroke="{frame}" stroke-width="7"/>'
            f'<path d="M{w / 2} 0 V{h} M0 {h / 2} H{w}" stroke="{frame}" stroke-width="5"/></g>')


def luna(cx, cy, r, bg):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#E4E9F0" opacity=".9"/>'
            f'<circle cx="{cx + r * .45}" cy="{cy - r * .35}" r="{r * .9}" fill="{bg}"/>')


def estrellas(pts):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#DDE3EA" opacity=".8"/>' for x, y, r in pts)


def mesilla(x, y, p, hora="3:00", col="#FF3B30"):
    """Mesilla con despertador digital. El texto de la hora lleva id para animarlo."""
    return (f'<g transform="translate({x},{y})"><rect x="0" y="0" width="112" height="96" rx="8" fill="#1E232B"/>'
            f'<rect x="8" y="34" width="96" height="6" rx="3" fill="#2B313A"/><rect x="8" y="96" width="10" height="{FLOOR - y - 96}" fill="#1E232B"/>'
            f'<rect x="94" y="96" width="10" height="{FLOOR - y - 96}" fill="#1E232B"/>'
            f'<ellipse cx="56" cy="-18" rx="70" ry="34" fill="url(#{p}-red)"/>'
            f'<rect x="10" y="-44" width="92" height="44" rx="10" fill="#08090B" stroke="#2B313A" stroke-width="3"/>'
            f'<text id="{p}-hora" data-layout-ignore="" x="56" y="-12" text-anchor="middle" font-family="HHMont" font-weight="800" font-size="28" fill="{col}">{hora}</text></g>')


def garabato(x, y, p, s=1.0):
    """Nube de líneas enredadas: la cabeza a mil."""
    d = ("M0 0 C10 -30 40 -34 44 -8 C48 18 10 22 6 0 C2 -26 34 -44 60 -30 C84 -16 70 14 46 10 C22 6 30 -30 64 -36 "
         "C96 -40 104 -6 84 8 C66 20 52 -6 72 -18 C92 -30 118 -16 112 6 C106 26 80 24 82 4")
    return (f'<g id="{p}-ruido" transform="translate({x},{y}) scale({s})" data-layout-ignore="">'
            f'<g transform="translate(56,-8)"><g id="{p}-ruido-a" transform="rotate(0)"><g transform="translate(-56,8)"><path d="{d}" fill="none" stroke="#FF5A4E" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g></g></g>'
            f'<g transform="translate(62,-12)" opacity=".55"><g id="{p}-ruido-b" transform="rotate(0)"><g transform="translate(-56,8) rotate(-6)"><path d="{d}" fill="none" stroke="#F2F2F2" stroke-width="3" stroke-linecap="round"/></g></g></g>'
            f'<path d="M-16 -40 l10 8 M120 -42 l-8 10 M-20 14 l12 -4 M128 20 l-12 -6" stroke="#FF5A4E" stroke-width="4" stroke-linecap="round"/></g>')


def bateria(x, y, p, nivel=0.15, col="#FF3B30", s=1.0):
    return (f'<g id="{p}-bat" transform="translate({x},{y}) scale({s})">'
            f'<rect x="0" y="0" width="92" height="44" rx="9" fill="#0B0C0E" stroke="#E6E8EC" stroke-width="4"/>'
            f'<rect x="92" y="14" width="8" height="16" rx="3" fill="#E6E8EC"/>'
            f'<rect id="{p}-bat-fill" x="7" y="7" width="{78 * nivel:.1f}" height="30" rx="4" fill="{col}"/></g>')


def sofa(x, y, col="#2F343C", col2="#3A4049", w=300):
    return (f'<g transform="translate({x},{y})"><rect x="20" y="0" width="{w - 40}" height="130" rx="30" fill="{col}"/>'
            f'<rect x="0" y="62" width="{w}" height="92" rx="26" fill="{col2}"/>'
            f'<rect x="-6" y="40" width="44" height="120" rx="20" fill="{col}"/><rect x="{w - 38}" y="40" width="44" height="120" rx="20" fill="{col}"/>'
            f'<rect x="14" y="150" width="14" height="{FLOOR - y - 150}" fill="#1A1D22"/><rect x="{w - 28}" y="150" width="14" height="{FLOOR - y - 150}" fill="#1A1D22"/></g>')


def donut(x, y, s=1.0, id_=""):
    i = f' id="{id_}"' if id_ else ""
    return (f'<g{i} transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="0" rx="34" ry="14" fill="#C9822F"/>'
            f'<ellipse cx="0" cy="-4" rx="31" ry="11" fill="#E85A9A"/><ellipse cx="0" cy="-4" rx="10" ry="4" fill="#6B3A1C"/>'
            + "".join(f'<rect x="{dx}" y="{dy}" width="7" height="2.6" rx="1.3" fill="{c}" transform="rotate({r} {dx} {dy})"/>'
                      for dx, dy, r, c in [(-22, -8, 20, "#FFE45A"), (-8, -12, -30, "#7FE0FF"), (12, -11, 40, "#FFFFFF"), (20, -4, -10, "#7FE0FF"),
                                           (-16, 0, -40, "#FFFFFF"), (6, 0, 10, "#FFE45A")])
            + "</g>")


def chocolate(x, y, r=-8):
    cells = "".join(f'<rect x="{-34 + i * 23}" y="{-22 + j * 15}" width="20" height="12" rx="2" fill="#5A3020"/>' for i in range(3) for j in range(3))
    return (f'<g transform="translate({x},{y}) rotate({r})"><rect x="-38" y="-26" width="76" height="50" rx="4" fill="#3E2016"/>{cells}'
            f'<path d="M-38 6 H38 V24 H-38 Z" fill="#C9302C"/><path d="M-38 6 L-30 0 L-22 6 L-14 0 L-6 6 L2 0 L10 6 L18 0 L26 6 L34 0 L38 4" fill="#C9302C"/>'
            f'<text x="0" y="20" text-anchor="middle" font-family="HHMont" font-weight="900" font-size="11" fill="#F2F2F2" data-layout-ignore="">CHOCO</text></g>')


def galleta(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><circle r="16" fill="#D9A25A"/>'
            + "".join(f'<circle cx="{a}" cy="{b}" r="2.6" fill="#4A2A18"/>' for a, b in [(-6, -5), (5, -7), (7, 4), (-4, 6), (0, 0)])
            + "</g>")


def virus(x, y, r, id_, col="#7BD389"):
    spikes = "".join(f'<path d="M0 0 L{(r + 9) * c:.1f} {(r + 9) * s:.1f}" stroke="{col}" stroke-width="3.5"/>'
                     f'<circle cx="{(r + 9) * c:.1f}" cy="{(r + 9) * s:.1f}" r="3.6" fill="{col}"/>'
                     for c, s in [(1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (0, -1), (.7, -.7)])
    return (f'<g transform="translate({x},{y})"><g id="{id_}">{spikes}<circle r="{r}" fill="{col}"/>'
            f'<circle cx="{-r * .3:.1f}" cy="{-r * .2:.1f}" r="{r * .18:.1f}" fill="#245A30"/><circle cx="{r * .3:.1f}" cy="{-r * .2:.1f}" r="{r * .18:.1f}" fill="#245A30"/>'
            f'<path d="M{-r * .35:.1f} {r * .3:.1f} q{r * .35:.1f} {-r * .25:.1f} {r * .7:.1f} 0" stroke="#245A30" stroke-width="2.6" fill="none"/></g></g>')


def panuelos(x, y):
    return (f'<g transform="translate({x},{y})"><rect x="-34" y="-30" width="68" height="40" rx="6" fill="#6FA8DC"/>'
            f'<rect x="-34" y="-30" width="68" height="12" rx="6" fill="#8DBDE6"/>'
            f'<path d="M-10 -30 C-14 -50 8 -56 6 -40 C18 -52 22 -36 10 -30 Z" fill="#F4F6F8"/></g>')


def bola_papel(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-12 0 C-14 -12 -2 -16 4 -12 C14 -14 16 -2 12 4 C14 12 2 14 -4 12 C-12 12 -14 6 -12 0 Z" fill="#F0F2F4"/>'
            f'<path d="M-6 -4 l6 4 l5 -6 M-2 6 l6 -3" stroke="#C9CED4" stroke-width="1.6" fill="none"/></g>')


def arbol(x, y, s=1.0, c1="#3E7D4A", c2="#2F6A3C"):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-8" y="-70" width="16" height="70" rx="4" fill="#6B4126"/>'
            f'<circle cx="0" cy="-104" r="46" fill="{c2}"/><circle cx="-30" cy="-84" r="32" fill="{c1}"/>'
            f'<circle cx="28" cy="-86" r="34" fill="{c1}"/><circle cx="4" cy="-128" r="32" fill="{c1}"/></g>')


def arbusto(x, y, s=1.0, c="#3E7D4A"):
    return (f'<g transform="translate({x},{y}) scale({s})"><circle cx="-18" cy="-12" r="20" fill="{c}"/><circle cx="8" cy="-18" r="24" fill="{c}"/>'
            f'<circle cx="30" cy="-10" r="16" fill="{c}"/></g>')


# ---------------------------------------------------------------- escenas
LYING = dict(lean=0, head=0, legN=(0, 0), legF=(0, 0))


def esc_hook(p="il-hk"):
    """3:00 de la madrugada, tumbado con los ojos como platos mirando al techo."""
    body = [ventana(376, 56, 150, 170, "#232933", "#0E1520", luna(106, 42, 16, "#0E1520")
                    + estrellas([(30, 30, 2), (52, 120, 1.6), (120, 140, 1.4)])),
            f'<ellipse cx="450" cy="150" rx="190" ry="150" fill="url(#{p}-blue)" opacity=".35"/>',
            suelo("#0A0C10"),
            mesilla(14, 300, p),
            cama(150, 330, 440, "#363C45", "#2A2F36", False)]
    pose = dict(LYING, armN=(4, 2), armF=(2, 2), head=-4)
    body.append(figura(f"{p}-h", "baja", "despierto", pose, 380, 318, 1.0, -90))
    body.append(manta(300, 326, 290, "#4A515B", "#5E6670", f"{p}-manta"))
    return wrap(p, "noche", "".join(body))


def esc_alerta(p="il-al"):
    """Sentado en la cama, manos a la cabeza, con ruido encima: la cabeza a mil."""
    body = [ventana(420, 40, 140, 160, "#232933", "#0E1520", luna(100, 40, 15, "#0E1520")),
            f'<ellipse id="{p}-pulso" cx="250" cy="250" rx="220" ry="200" fill="url(#{p}-red)" opacity="0"/>',
            suelo("#0A0C10"),
            mesilla(500, 300, p, "3:07"),
            cama(60, 340, 430, "#363C45", "#2A2F36", False)]
    pose = dict(lean=-4, head=-6, legN=(90, 0), legF=(88, 0), armN=(212, -64), armF=(204, -58))
    body.append(figura(f"{p}-h", "baja", "despierto", pose, 190, 330, 1.0))
    body.append(manta(200, 336, 290, "#4A515B", "#5E6670", f"{p}-manta"))
    body.append(garabato(252, 168, p, 0.95))
    return wrap(p, "noche", "".join(body))


def esc_manana(p="il-mn"):
    """Mitad izquierda: por la mañana, muerto (bostezo, taza)."""
    w = 306
    body = [ventana(150, 60, 130, 150, "#4A4F57", "#C9D3DC", f'<circle cx="92" cy="44" r="20" fill="#F5F0E0" opacity=".9"/>'),
            f'<path d="M150 210 L40 {FLOOR} L180 {FLOOR} L280 210 Z" fill="#C9D3DC" opacity=".08"/>',
            suelo("#15181D", w=w)]
    pose = dict(lean=10, head=-14, armN=(62, 98), armF=(10, 10), holdN="taza", legN=(4, 0), legF=(-6, 0))
    body.append(figura(f"{p}-h", "baja", "bostezo", pose, 116, 288, 0.98))
    body.append(bateria(196, 232, p, 0.14, "#FF3B30", 0.9))
    return wrap(p, "frio", "".join(body), w=w)


def esc_noche(p="il-nc"):
    """Mitad derecha: por la noche, acelerado (ojos abiertos, móvil)."""
    w = 306
    body = [estrellas([(40, 40, 2), (120, 70, 1.6), (230, 34, 1.8), (270, 110, 1.4), (60, 130, 1.4)]),
            luna(220, 92, 26, "#141B26"),
            suelo("#07090D", w=w),
            cama(18, 330, 300, "#30363F", "#262A31", False)]
    pose = dict(LYING, armN=(118, 62), armF=(10, 6), holdN="movil", head=-6)
    body.append(figura(f"{p}-h", "baja", "despierto", pose, 210, 318, 0.86, -90))
    body.append(manta(150, 326, 170, "#4A515B", "#5E6670", f"{p}-manta"))
    body.append(bateria(196, 160, p, 1.0, "#FFB21A", 0.9).replace(f'id="{p}-bat"', f'id="{p}-bat2"'))
    return wrap(p, "noche", "".join(body), w=w)


def esc_dulce(p="il-dl"):
    """El estrés te pide dulce: la mano va directa al donut."""
    body = [f'<rect x="0" y="0" width="{W}" height="{FLOOR}" fill="#161B22"/>',
            f'<ellipse id="{p}-brillo" cx="400" cy="300" rx="170" ry="120" fill="url(#{p}-sun)" opacity=".45"/>',
            suelo("#0A0C10"),
            IL.mesa(250, 320, 330, "#2A2F36", "#3A4049").replace("372", str(FLOOR)),
            IL.taburete(150, 362, "#30353C").replace("372", str(FLOOR)),
            chocolate(500, 300, -10), galleta(548, 314, 0.9), galleta(452, 316, 0.8),
            donut(392, 312, 1.25, f"{p}-donut")]
    pose = dict(lean=20, head=16, armN=(84, 8), armF=(64, 30), legN=(88, 92), legF=(84, 88))
    body.append(figura(f"{p}-h", "baja", "despierto", pose, 150, 352, 1.0))
    return wrap(p, "frio", "".join(body))


def esc_resfriado(p="il-rs"):
    """Pillas todos los resfriados: manta, termómetro, pañuelos y virus alrededor."""
    body = [f'<rect x="0" y="0" width="{W}" height="{FLOOR}" fill="#18202A"/>',
            suelo("#0C0F13"),
            sofa(40, 250, "#2F3A44", "#384552", 360),
            f'<rect x="430" y="330" width="130" height="14" rx="6" fill="#3A4049"/><rect x="488" y="344" width="14" height="{FLOOR - 344}" fill="#2A2F36"/>',
            panuelos(495, 330)]
    pose = dict(lean=4, head=8, armN=(40, 60), armF=(10, 10), legN=(88, 92), legF=(84, 88), holdN="panuelo")
    body.append(figura(f"{p}-h", "baja", "enfermo", pose, 200, 326, 1.0))
    # manta por encima de los hombros
    body.append(f'<path d="M140 232 C150 196 230 192 250 230 C262 270 262 320 266 352 L262 404 L150 404 C134 360 128 280 140 232 Z" fill="#9A4A3A"/>'
                f'<path d="M140 232 C150 196 230 192 250 230" stroke="#B8604E" stroke-width="8" fill="none"/>'
                f'<path d="M172 260 v130 M206 256 v140 M238 262 v128" stroke="#86402F" stroke-width="5" opacity=".6"/>')
    body.append(bola_papel(320, 432, 1.0) + bola_papel(360, 436, 0.8) + bola_papel(420, 430, 1.1) + bola_papel(80, 434, 0.9))
    body.append(virus(70, 196, 16, f"{p}-v1") + virus(400, 110, 20, f"{p}-v2") + virus(500, 210, 14, f"{p}-v3")
                + virus(330, 200, 11, f"{p}-v4", "#A6E39A"))
    return wrap(p, "frio", "".join(body))


def esc_ganas(p="il-gn"):
    """Cero ganas: tirado en el sofá, batería al 0 %."""
    body = [f'<rect x="0" y="0" width="{W}" height="{FLOOR}" fill="#10141A"/>',
            suelo("#0A0C0F"),
            sofa(60, 250, "#2F343C", "#3A4049", 380)]
    pose = dict(lean=-24, head=10, armN=(14, 30), armF=(10, 24), legN=(80, 84), legF=(76, 82))
    body.append(figura(f"{p}-h", "baja", "cansado", pose, 230, 344, 1.0))
    body.append(bateria(300, 110, p, 0.05, "#FF3B30", 1.3))
    return wrap(p, "frio", "".join(body))


def esc_duerme(p="il-du"):
    """Duerme: el mismo hombre, ya con la camiseta naranja, durmiendo a gusto."""
    body = [ventana(380, 40, 150, 170, "#5A3A22", "#20160F", luna(100, 50, 18, "#20160F")),
            f'<circle cx="455" cy="120" r="160" fill="url(#{p}-sun)" opacity=".18"/>',
            suelo("#1A100A"), cama(120, 330, 470, "#6B4A33", "#5A3A22", True)]
    pose = dict(LYING, armN=(16, 20), armF=(6, 6), head=-4)
    body.append(figura(f"{p}-h", "alta", "dormido", pose, 350, 318, 1.0, -90))
    body.append(manta(250, 326, 340, "#B8500D", "#FF7A1A", f"{p}-manta"))
    body.append(zs(150, 220, p).replace('font-size="30"', 'font-size="40"').replace('font-size="22"', 'font-size="30"')
                .replace('font-size="16"', 'font-size="22"'))
    return wrap(p, "calido", "".join(body))


def esc_parque(p="il-pq"):
    """20 minutos en un parque: camina con el sol, árboles en paralaje."""
    lejos = "".join(arbol(x, 330, s, "#C98A4A", "#B5773C") for x, s in [(40, .8), (190, .7), (330, .85), (480, .75), (640, .8), (790, .7)])
    cerca = "".join(arbol(x, FLOOR - 6, s) for x, s in [(-10, 1.2), (250, 1.05), (520, 1.25), (800, 1.1)])
    arb = "".join(arbusto(x, FLOOR - 4, s) for x, s in [(120, 1), (380, 1.2), (660, 1), (930, 1.1)])
    body = [f'<circle id="{p}-sol" cx="470" cy="110" r="150" fill="url(#{p}-sun)"/><circle cx="470" cy="110" r="38" fill="#FFF6E0"/>',
            f'<g id="{p}-lejos" opacity=".55">{lejos}</g>',
            f'<rect x="-20" y="{FLOOR - 70}" width="{W + 400}" height="140" fill="#6FA35A"/>',
            f'<g id="{p}-cerca">{cerca}{arb}</g>',
            f'<rect x="-20" y="{FLOOR - 8}" width="{W + 40}" height="60" fill="#C9A36A"/>',
            f'<path d="M-20 {FLOOR - 8} H{W + 20}" stroke="#B08A54" stroke-width="4"/>']
    pose = dict(lean=4, head=-4, armN=(0, 20), armF=(0, 18), legN=(0, 4), legF=(0, 4))
    body.append(figura(f"{p}-h", "alta", "feliz", pose, 280, FLOOR - 138, 0.86))
    return wrap(p, "parque", "".join(body), vig=False)


ESCENAS = {"hook": esc_hook, "alerta": esc_alerta, "manana": esc_manana, "noche": esc_noche, "dulce": esc_dulce,
           "resfriado": esc_resfriado, "ganas": esc_ganas, "duerme": esc_duerme, "parque": esc_parque}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    cells = []
    for k, f in ESCENAS.items():
        svg = f(f"t-{k}")
        wpx = 510 if k in ("manana", "noche") else 1020
        cells.append(f'<div style="width:{wpx}px;height:800px;display:inline-block;vertical-align:top;margin:6px;outline:1px solid #333">'
                     f'<style>.c-{k} svg{{width:{wpx}px;height:800px;display:block}}</style><div class="c-{k}">{svg}</div></div>')
    html = ('<html><head><style>@font-face{font-family:"HHMont";src:url("assets/fonts/Montserrat-latin.woff2");font-weight:100 900}'
            'body{margin:0;background:#000;width:2100px}</style></head><body>' + "".join(cells) + "</body></html>")
    out = os.path.join(here, "prueba-escenas.html")
    open(out, "w").write(html)
    print(out)

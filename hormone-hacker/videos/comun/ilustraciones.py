"""Ilustraciones vectoriales (SVG) de los Shorts: un mismo hombre en dos versiones.

- "baja": sudadera gris, pelo revuelto, ojeras, gesto cansado.
- "alta": camiseta naranja, pelo peinado, barba de pocos días, gesto despierto.

Cada escena es un SVG de 840×400 (la tarjeta de un panel). El personaje tiene
articulaciones con id propio (`<pid>-armN-u`, `<pid>-armN-f`, `<pid>-head`, `<pid>-torso`…)
que las escenas giran con GSAP para animarlo.
"""
import math

# ---------------------------------------------------------------- paleta
SKIN, SKIN_SH, SKIN_LT = "#E2A57D", "#C2845E", "#F0BE98"
HAIR = "#2A211C"
LOOK = {
    "baja": dict(top="#5E646D", top_sh="#474C54", top_lt="#737983", pants="#2C3036", pants_sh="#22252A",
                 shoe="#1B1D21", sole="#3A3E45", sleeve_long=True),
    "alta": dict(top="#F27321", top_sh="#C85A14", top_lt="#FF9A4D", pants="#1E2126", pants_sh="#15171A",
                 shoe="#EDEDED", sole="#BDBDBD", sleeve_long=False),
}

# medidas (escala 1)
T, NECK = 106, 12
UA, FA = 58, 54
TH, SH = 72, 70


def g(inner, tr="", id_=None, extra=""):
    i = f' id="{id_}"' if id_ else ""
    t = f' transform="{tr}"' if tr else ""
    return f"<g{i}{t}{extra}>{inner}</g>"


def limb(length, w, color):
    return f'<path d="M0 0 L0 {length}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'


def joint(pid, name, x, y, ang, inner):
    """Articulación: grupo exterior colocado + grupo interior animable (rotate)."""
    return g(g(inner, "rotate(0)", f"{pid}-{name}"), f"translate({x:.1f},{y:.1f}) rotate({ang:.1f})")


# ---------------------------------------------------------------- objetos que se sujetan con la mano
def hold_movil(pid="m"):
    gl = (f'<defs><radialGradient id="{pid}-glow"><stop offset="0" stop-color="#CFE6FF" stop-opacity=".75"/>'
          f'<stop offset="1" stop-color="#CFE6FF" stop-opacity="0"/></radialGradient></defs>'
          f'<ellipse id="{pid}-glowm" cx="-4" cy="66" rx="70" ry="54" fill="url(#{pid}-glow)" opacity=".9"/>')
    return (gl + '<g transform="translate(0,58) rotate(90)"><rect x="-11" y="-20" width="22" height="40" rx="5" fill="#15171B"/>'
            '<rect x="-8.5" y="-16" width="17" height="32" rx="2.5" fill="#BFD8F2"/></g>')


def hold_taza(pid=""):
    return ('<g transform="translate(6,56)"><rect x="-9" y="-12" width="20" height="24" rx="4" fill="#ECE6DF"/>'
            '<path d="M11 -6 a6 6 0 0 1 0 12" stroke="#ECE6DF" stroke-width="4" fill="none"/>'
            '<rect x="-9" y="-12" width="20" height="5" rx="2" fill="#6B4A33"/></g>')


def hold_lata(pid=""):
    return ('<g transform="translate(4,56)"><rect x="-9" y="-16" width="18" height="32" rx="4" fill="#C9A227"/>'
            '<rect x="-9" y="-6" width="18" height="9" fill="#F2F2F2" opacity=".85"/>'
            '<rect x="-7" y="-19" width="14" height="4" rx="2" fill="#9A9A9A"/></g>')


def hold_mancuerna(pid=""):
    return ('<g transform="translate(0,56)"><circle r="19" fill="#1E2024"/><circle r="19" fill="none" stroke="#3A3D42" stroke-width="3"/>'
            '<circle r="7" fill="#4A4E55"/></g>')


def hold_pulgar(pid=""):
    return (f'<path d="M-4 50 C-6 36, 0 30, 4 34 L6 46" stroke="{SKIN}" stroke-width="9" stroke-linecap="round" fill="none"/>')


def hold_tenedor(pid=""):
    return ('<g transform="translate(0,56) rotate(-20)"><rect x="-2" y="-30" width="4" height="34" rx="2" fill="#D8D8D8"/>'
            '<path d="M-6 -42 v12 M-2 -42 v12 M2 -42 v12 M6 -42 v12" stroke="#D8D8D8" stroke-width="2.4"/>'
            '<ellipse cx="0" cy="-46" rx="8" ry="5" fill="#FFD25A"/></g>')


HOLD = {"pulgar": hold_pulgar, "movil": hold_movil, "taza": hold_taza, "lata": hold_lata, "mancuerna": hold_mancuerna, "tenedor": hold_tenedor}


# ---------------------------------------------------------------- cabeza
def cabeza(pid, look, mood, tilt):
    L = LOOK[look]
    p = []
    p.append(f'<ellipse cx="-9" cy="-33" rx="7" ry="10" fill="{SKIN_SH}"/>')  # oreja
    p.append(f'<path d="M-6 -33 a3 4 0 0 1 0 0" />')
    p.append(f'<ellipse cx="6" cy="-36" rx="30" ry="36" fill="{SKIN}"/>')  # cráneo + cara
    p.append(f'<path d="M-20 -22 C-14 4, 22 6, 35 -14 L36 -30 C30 -6, 0 0, -20 -26 Z" fill="{SKIN_SH}" opacity=".35"/>')  # mandíbula
    if look == "alta":
        p.append(f'<path d="M-14 -24 C-8 2, 24 4, 36 -16 L35 -24 C26 -8, 2 -4, -14 -26 Z" fill="{HAIR}" opacity=".28"/>')  # barba corta
    # pelo
    if look == "alta":
        p.append(f'<path d="M-25 -42 C-30 -78, 10 -88, 36 -64 C40 -58, 39 -53, 37 -50 C30 -57, 20 -60, 6 -57 '
                 f'C-2 -55,-8 -49,-11 -40 L-13 -30 C-20 -32,-25 -37,-25 -42 Z" fill="{HAIR}"/>')
        p.append(f'<path d="M6 -78 C20 -80, 32 -72, 36 -64" stroke="#4A3B32" stroke-width="3" fill="none"/>')
    else:
        p.append(f'<path d="M-26 -40 C-34 -60,-20 -84, 4 -80 L0 -90 L14 -78 L22 -88 L26 -74 L40 -76 L34 -62 C38 -58,38 -54,36 -50 '
                 f'C30 -57, 18 -58, 6 -55 C-2 -53,-8 -48,-11 -40 L-13 -30 C-20 -32,-25 -36,-26 -40 Z" fill="{HAIR}"/>')
    # ojos
    if mood == "dormido":
        p.append(f'<path d="M10 -40 q6 5 12 0 M27 -40 q4 4 8 0" stroke="{HAIR}" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
    elif mood == "bostezo":
        p.append(f'<path d="M10 -41 q6 -4 12 0 M27 -41 q4 -3 8 0" stroke="{HAIR}" stroke-width="2.8" fill="none" stroke-linecap="round"/>')
        p.append(f'<path d="M11 -34 q5 2.5 10 0 M27 -34 q4 2 8 0" stroke="#8C6A86" stroke-width="2" fill="none" opacity=".55"/>')
    elif mood == "despierto":
        for (ex, rx) in ((16, 6.6), (31, 5.0)):
            p.append(f'<ellipse cx="{ex}" cy="-41" rx="{rx}" ry="6.2" fill="#FBF7F2"/>')
            p.append(f'<circle cx="{ex + 1.6}" cy="-41" r="{1.9 if rx > 6 else 1.6}" fill="#231B16"/>')
            p.append(f'<path d="M{ex - rx + 1} -32.5 q{rx} 3 {2 * rx - 2} 0" stroke="#8C6A86" stroke-width="2.2" fill="none" opacity=".6"/>')
    else:
        for (ex, rx) in ((16, 5.6), (31, 4.2)):
            p.append(f'<ellipse cx="{ex}" cy="-40" rx="{rx}" ry="4.2" fill="#FBF7F2"/>')
            p.append(f'<circle cx="{ex + 1.4}" cy="-40" r="{2.7 if rx > 5 else 2.2}" fill="#231B16"/>')
            p.append(f'<circle cx="{ex + 2.2}" cy="-41.2" r=".9" fill="#FFFFFF"/>')
            if mood in ("cansado", "enfermo"):
                p.append(f'<rect x="{ex - rx - 1}" y="-46" width="{2 * rx + 2}" height="6.4" fill="{SKIN}"/>')  # párpado caído
                p.append(f'<path d="M{ex - rx} -39.6 h{2 * rx}" stroke="{SKIN_SH}" stroke-width="1.6"/>')
                p.append(f'<path d="M{ex - rx + 1} -33.5 q{rx} 3 {2 * rx - 2} 0" stroke="#8C6A86" stroke-width="2" fill="none" opacity=".55"/>')  # ojeras
    # cejas
    if mood in ("cansado", "enfermo"):
        p.append(f'<path d="M10 -51 l11 3 M27 -48 l9 -2" stroke="{HAIR}" stroke-width="3.4" stroke-linecap="round"/>')
    elif mood == "despierto":
        p.append(f'<path d="M9 -53 q6 -5 13 -6 M27 -59 q5 1 10 5" stroke="{HAIR}" stroke-width="3.4" fill="none" stroke-linecap="round"/>')
    elif mood == "bostezo":
        p.append(f'<path d="M10 -52 q6 -3 12 -1 M27 -52 q5 -2 9 1" stroke="{HAIR}" stroke-width="3.4" fill="none" stroke-linecap="round"/>')
    elif mood == "dormido":
        p.append(f'<path d="M10 -50 l11 0 M27 -49 l8 0" stroke="{HAIR}" stroke-width="3.2" stroke-linecap="round"/>')
    else:
        p.append(f'<path d="M10 -51 q6 -4 12 -1 M27 -52 q5 -3 9 0" stroke="{HAIR}" stroke-width="3.4" fill="none" stroke-linecap="round"/>')
    # nariz
    p.append(f'<path d="M35 -39 Q43 -30 36 -26" stroke="{SKIN_SH}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    if mood == "enfermo":
        p.append(f'<circle cx="39" cy="-29" r="6" fill="#E0564A" opacity=".9"/>')  # nariz roja
        p.append(f'<ellipse cx="22" cy="-26" rx="8" ry="5" fill="#E0564A" opacity=".35"/>')  # mejilla

    # boca
    if mood == "feliz":
        p.append(f'<path d="M17 -19 Q25 -10 33 -18" stroke="#7A3B2C" stroke-width="3" fill="none" stroke-linecap="round"/>')
    elif mood == "dormido":
        p.append(f'<path d="M20 -16 q6 2 11 0" stroke="#7A3B2C" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
    elif mood == "bostezo":
        p.append(f'<ellipse cx="26" cy="-15" rx="7" ry="10" fill="#4A1E16"/><ellipse cx="26" cy="-9" rx="4.5" ry="3" fill="#C5675A"/>')
    elif mood == "despierto":
        p.append(f'<path d="M20 -16 h11" stroke="#7A3B2C" stroke-width="3" fill="none" stroke-linecap="round"/>')
    elif mood == "enfermo":
        p.append(f'<path d="M19 -15 Q25 -18 31 -15" stroke="#7A3B2C" stroke-width="3" fill="none" stroke-linecap="round"/>')
    else:
        p.append(f'<path d="M18 -15 Q25 -19 32 -15" stroke="#7A3B2C" stroke-width="3" fill="none" stroke-linecap="round"/>')
    return joint(pid, "head", 8, -T - NECK, tilt, "".join(p))


# ---------------------------------------------------------------- figura
def figura(pid, look, mood, pose, x, y, s=1.0, rot=0.0):
    """pose: lean, head, armN=(u,f), armF=(u,f), legN=(t,k), legF=(t,k), holdN, holdF.
    Ángulos "hacia delante" en grados (delante = +x, hacia donde mira)."""
    L = LOOK[look]
    P = dict(lean=0, head=0, armN=(6, 10), armF=(-4, 8), legN=(4, 0), legF=(-4, 0), holdN=None, holdF=None)
    P.update(pose)

    def arm(name, ua, fa, near, hold):
        top, sleeve_w = (L["top"] if near else L["top_sh"]), 24
        sk = SKIN if near else SKIN_SH
        f_in = []
        if L["sleeve_long"]:
            f_in.append(limb(FA - 4, 22, top))
        else:
            f_in.append(limb(FA, 18, sk))
        f_in.append(f'<circle cx="0" cy="{FA}" r="10.5" fill="{sk}"/>')
        if hold:
            f_in.append(HOLD[hold](f"{pid}-{name}"))
        fore = joint(pid, f"{name}-f", 0, UA, -fa, "".join(f_in))
        u_in = []
        if L["sleeve_long"]:
            u_in.append(limb(UA, sleeve_w, top))
        else:
            u_in.append(limb(UA, 19, sk))
            u_in.append(limb(24, sleeve_w + 2, top))
        u_in.append(fore)
        sx = 6 if near else -8
        return joint(pid, f"{name}-u", sx, -T + 16, -ua, "".join(u_in))

    def leg(name, tk, near):
        t, k = tk
        col = L["pants"] if near else L["pants_sh"]
        shoe = (f'<g transform="translate(0,{SH})"><rect x="-10" y="-8" width="40" height="18" rx="8" fill="{L["shoe"]}"/>'
                f'<rect x="-10" y="6" width="40" height="5" rx="2.5" fill="{L["sole"]}"/></g>')
        shin = joint(pid, f"{name}-s", 0, TH, k, limb(SH, 26, col) + shoe)
        return joint(pid, f"{name}-t", 4 if near else -4, 0, -t, limb(TH, 31, col) + shin)

    # tronco
    tor = []
    tor.append(arm("armF", *P["armF"], False, P["holdF"]))
    tor.append(f'<path d="M2 {-T + 4} L6 {-T - NECK - 6}" stroke="{SKIN_SH}" stroke-width="17" stroke-linecap="round"/>')  # cuello
    if L["sleeve_long"]:
        tor.append(f'<rect x="-30" y="{-T - 6}" width="60" height="{T + 14}" rx="24" fill="{L["top"]}"/>')
        tor.append(f'<rect x="-30" y="{-T - 6}" width="22" height="{T + 14}" rx="12" fill="{L["top_sh"]}" opacity=".7"/>')
        tor.append(f'<ellipse cx="-16" cy="{-T - 2}" rx="17" ry="9" fill="{L["top_sh"]}"/>')  # capucha
        tor.append(f'<path d="M-6 -26 h30 a4 4 0 0 1 4 4 v14 h-38 z" fill="{L["top_sh"]}" opacity=".8"/>')  # bolsillo
        tor.append(f'<path d="M10 {-T + 2} v22 M16 {-T + 2} v18" stroke="#D9DCE0" stroke-width="2.4" stroke-linecap="round"/>')  # cordones
    else:
        tor.append(f'<rect x="-28" y="{-T - 4}" width="56" height="{T + 10}" rx="22" fill="{L["top"]}"/>')
        tor.append(f'<rect x="-28" y="{-T - 4}" width="20" height="{T + 10}" rx="12" fill="{L["top_sh"]}" opacity=".75"/>')
        tor.append(f'<path d="M14 {-T - 2} q10 8 -2 16" stroke="{L["top_sh"]}" stroke-width="3" fill="none"/>')  # cuello camiseta
        tor.append(f'<path d="M2 {-T + 30} q14 6 24 -2" stroke="{L["top_sh"]}" stroke-width="2.4" fill="none" opacity=".7"/>')  # pecho
    tor.append(cabeza(pid, look, mood, P["head"]))
    tor_g = joint(pid, "torso", 0, 0, P["lean"], "".join(tor))

    near_arm = arm("armN", *P["armN"], True, P["holdN"])
    near_arm_g = g(near_arm, f"rotate({P['lean']:.1f})")
    parts = [
        leg("legF", P["legF"], False),
        tor_g,
        leg("legN", P["legN"], True),
        f'<rect x="-27" y="-12" width="54" height="22" rx="10" fill="{L["pants"]}"/>',  # cadera
        near_arm_g,
    ]
    # el brazo cercano va dentro de un grupo girado igual que el tronco, pero por encima de todo
    return g("".join(parts), f"translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s})", f"{pid}")


# ---------------------------------------------------------------- escenarios
def defs(p, warm):
    a, b = ("#3A2414", "#1A0F08") if warm else ("#1B2027", "#0D0F13")
    return (f'<defs><linearGradient id="{p}-bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
            f'<radialGradient id="{p}-vig" cx=".5" cy=".45" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>'
            f'<radialGradient id="{p}-sun"><stop offset="0" stop-color="#FFF1C9"/><stop offset=".35" stop-color="#FFC56B"/><stop offset="1" stop-color="#FF7A1A" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{p}-tv"><stop offset="0" stop-color="#7FB3FF" stop-opacity=".55"/><stop offset="1" stop-color="#7FB3FF" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="{p}-clip"><rect width="840" height="400" rx="28"/></clipPath></defs>')


def wrap(p, warm, body):
    return (f'<svg viewBox="0 0 840 400" width="840" height="400" preserveAspectRatio="xMinYMid slice" xmlns="http://www.w3.org/2000/svg">{defs(p, warm)}'
            f'<g clip-path="url(#{p}-clip)"><rect width="840" height="400" fill="url(#{p}-bg)"/>{body}'
            f'<rect width="840" height="400" fill="url(#{p}-vig)"/></g></svg>')


def suelo(color, y=372):
    return f'<rect x="0" y="{y}" width="840" height="{400 - y}" fill="{color}"/>'


def reloj(x, y, txt, warm):
    c = "#FF7A1A" if warm else "#8C939D"
    return (f'<g transform="translate({x},{y})"><rect x="-46" y="-20" width="92" height="40" rx="10" fill="#0B0C0E" stroke="{c}" stroke-width="2"/>'
            f'<text x="0" y="9" text-anchor="middle" font-family="HHMont" font-weight="800" font-size="24" fill="{c}">{txt}</text></g>')


def ventana_noche(x, y):
    return (f'<g transform="translate({x},{y})"><rect width="120" height="140" rx="6" fill="#0E1520" stroke="#2B313A" stroke-width="6"/>'
            f'<path d="M60 0 V140 M0 70 H120" stroke="#2B313A" stroke-width="5"/><circle cx="88" cy="34" r="13" fill="#DDE3EA" opacity=".85"/>'
            f'<circle cx="94" cy="30" r="12" fill="#0E1520"/><circle cx="24" cy="24" r="2" fill="#DDE3EA"/><circle cx="40" cy="98" r="1.6" fill="#DDE3EA"/></g>')


def cama(x, y, w, sheet, blanket, warm):
    return (f'<g transform="translate({x},{y})"><rect x="0" y="0" width="{w}" height="70" rx="14" fill="{sheet}"/>'
            f'<rect x="-14" y="-60" width="22" height="150" rx="8" fill="{"#5A3A22" if warm else "#2A2E35"}"/>'
            f'<rect x="0" y="62" width="{w}" height="22" rx="6" fill="{"#4A2F1C" if warm else "#23262C"}"/>'
            f'<ellipse cx="62" cy="-6" rx="56" ry="20" fill="#E8E4DE" opacity="{.95 if warm else .55}"/></g>')


def manta(x, y, w, color, color2, id_=""):
    return (f'<g id="{id_}">' if id_ else "<g>") + (f'<path d="M{x} {y} C{x + 40} {y - 34}, {x + w - 60} {y - 40}, {x + w} {y - 16} L{x + w} {y + 56} L{x} {y + 56} Z" fill="{color}"/>'
            f'<path d="M{x} {y} C{x + 40} {y - 34}, {x + w - 60} {y - 40}, {x + w} {y - 16}" stroke="{color2}" stroke-width="8" fill="none"/></g>')


def mesa(x, y, w, color, top):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="14" rx="6" fill="{top}"/>'
            f'<rect x="{x + 18}" y="{y + 14}" width="12" height="{372 - y - 14}" fill="{color}"/>'
            f'<rect x="{x + w - 30}" y="{y + 14}" width="12" height="{372 - y - 14}" fill="{color}"/>')


def taburete(x, y, color):
    return (f'<rect x="{x - 34}" y="{y}" width="68" height="12" rx="6" fill="{color}"/>'
            f'<path d="M{x - 22} {y + 12} L{x - 30} 372 M{x + 22} {y + 12} L{x + 30} 372" stroke="{color}" stroke-width="8"/>')


def taza(x, y):
    return (f'<g transform="translate({x},{y})"><rect x="-11" y="-26" width="22" height="26" rx="5" fill="#ECE6DF"/>'
            f'<path d="M11 -20 a7 7 0 0 1 0 13" stroke="#ECE6DF" stroke-width="4" fill="none"/>'
            f'<path d="M-4 -34 q4 -6 0 -12 M4 -34 q4 -6 0 -12" stroke="#ECE6DF" stroke-width="2" fill="none" opacity=".5"/></g>')


def bollo(x, y):
    return (f'<g transform="translate({x},{y})"><ellipse cx="0" cy="0" rx="48" ry="8" fill="#D9D4CC"/>'
            f'<path d="M-40 -6 C-30 -38, 30 -38, 40 -6 C30 -12, 20 -10, 14 -4 C8 -16,-8 -16,-14 -4 C-20 -10,-30 -12,-40 -6 Z" fill="#D9932F"/>'
            f'<path d="M-8 -26 C-4 -18,-4 -12,-6 -6 M8 -26 C4 -18,4 -12,6 -6" stroke="#9A5E1A" stroke-width="3" fill="none"/></g>')


def plato_huevos(x, y):
    return (f'<g transform="translate({x},{y})"><ellipse cx="0" cy="0" rx="56" ry="12" fill="#F2F0EC"/>'
            f'<ellipse cx="-16" cy="-4" rx="22" ry="7" fill="#FFFFFF"/><circle cx="-16" cy="-6" r="6" fill="#FFB22E"/>'
            f'<ellipse cx="16" cy="-3" rx="20" ry="7" fill="#FFFFFF"/><circle cx="16" cy="-5" r="6" fill="#FFB22E"/>'
            f'<path d="M30 -6 q8 -8 16 -2" stroke="#6BA34A" stroke-width="6" fill="none" stroke-linecap="round"/></g>'
            f'<g transform="translate({x + 84},{y})"><rect x="-12" y="-40" width="24" height="40" rx="4" fill="#A8D4F2" opacity=".55"/>'
            f'<rect x="-12" y="-40" width="24" height="40" rx="4" fill="none" stroke="#DDEFFC" stroke-width="2"/></g>')


def zs(x, y, pid):
    return (f'<g id="{pid}-zz" data-layout-ignore="" font-family="HHMont" font-weight="900" fill="#FFC56B">'
            f'<text x="{x}" y="{y}" font-size="30">Z</text><text x="{x + 24}" y="{y - 26}" font-size="22">z</text>'
            f'<text x="{x + 42}" y="{y - 46}" font-size="16">z</text></g>')


# ---------------------------------------------------------------- escenas
LYING = dict(lean=0, head=0, legN=(0, 0), legF=(0, 0))


def esc_cama_movil(p="il-cm"):
    body = [ventana_noche(200, 36), suelo("#0B0D10"), cama(40, 250, 440, "#3A4049", "#2A2F36", False)]
    pose = dict(LYING, armN=(112, 64), armF=(10, 6), holdN="movil", head=-6)
    body.append(figura(f"{p}-h", "baja", "cansado", pose, 270, 238, 0.95, -90))
    body.append(manta(190, 244, 290, "#4A515B", "#5E6670", f"{p}-manta"))
    return wrap(p, False, "".join(body))


def esc_ventana_sol(p="il-vs"):
    body = [f'<circle id="{p}-halo" cx="310" cy="150" r="230" fill="url(#{p}-sun)" opacity=".8"/>',
            f'<g transform="translate(220,40)"><rect width="200" height="230" rx="8" fill="#FFD48A"/>'
            f'<rect width="200" height="230" rx="8" fill="none" stroke="#6B4126" stroke-width="10"/>'
            f'<path d="M100 0 V230 M0 115 H200" stroke="#6B4126" stroke-width="8"/>'
            f'<circle id="{p}-sol" cx="140" cy="70" r="30" fill="#FFF3D6"/></g>',
            f'<path id="{p}-rayos" d="M220 270 L-50 372 L170 372 L420 270 Z" fill="#FFD48A" opacity=".22"/>',
            suelo("#2A1A10")]
    pose = dict(lean=-3, head=-10, armN=(96, 20), armF=(118, 14))
    body.append(figura(f"{p}-h", "alta", "feliz", pose, 170, 218))
    return wrap(p, True, "".join(body))


def esc_bollo(p="il-bo"):
    body = [suelo("#0B0D10"), f'<rect x="0" y="0" width="840" height="372" fill="#1A1E24" opacity=".4"/>',
            f'<rect x="70" y="40" width="160" height="10" rx="4" fill="#2A2F36"/>',
            mesa(220, 250, 280, "#2A2F36", "#3A4049"),
            taburete(130, 302, "#30353C"),
            bollo(370, 248), taza(300, 250), taza(430, 250), taza(462, 250)]
    pose = dict(lean=22, head=18, armN=(62, 58), armF=(70, 40), legN=(88, 92), legF=(84, 88), holdN="taza")
    body.append(figura(f"{p}-h", "baja", "cansado", pose, 130, 290))
    return wrap(p, False, "".join(body))


def esc_huevos(p="il-hu"):
    body = [f'<circle cx="700" cy="60" r="200" fill="url(#{p}-sun)" opacity=".35"/>', suelo("#2A1A10"),
            mesa(220, 250, 280, "#5A3A22", "#8A5A36"), taburete(130, 302, "#6B4126"),
            plato_huevos(370, 246)]
    pose = dict(lean=0, head=-2, armN=(52, 112), armF=(64, 30), legN=(88, 92), legF=(84, 88), holdN="tenedor")
    body.append(figura(f"{p}-h", "alta", "feliz", pose, 130, 290))
    return wrap(p, True, "".join(body))


def esc_oficina(p="il-of"):
    body = [f'<rect x="0" y="0" width="840" height="372" fill="#141A22"/>', suelo("#0B0D10"),
            f'<ellipse cx="390" cy="190" rx="170" ry="120" fill="url(#{p}-tv)"/>',
            mesa(240, 250, 280, "#2A2F36", "#3A4049"),
            f'<g transform="translate(390,150)"><rect x="-74" y="-48" width="148" height="96" rx="8" fill="#0C0F14" stroke="#3A4049" stroke-width="4"/>'
            f'<rect id="{p}-pantalla" x="-66" y="-40" width="132" height="80" rx="4" fill="#5E8FD6" opacity=".85"/>'
            f'<path d="M-50 -24 h60 M-50 -10 h90 M-50 4 h40" stroke="#DDEBFF" stroke-width="5" stroke-linecap="round" opacity=".7"/>'
            f'<rect x="-8" y="48" width="16" height="52" fill="#2A2F36"/></g>',
            f'<rect x="290" y="242" width="110" height="8" rx="3" fill="#2A2F36"/>',
            f'<g transform="translate(122,0)"><rect x="-44" y="160" width="20" height="140" rx="9" fill="#262A31"/>'
            f'<rect x="-40" y="298" width="90" height="14" rx="6" fill="#262A31"/><path d="M5 312 V352 M-30 366 L5 352 L40 366" stroke="#262A31" stroke-width="8" fill="none"/></g>']
    pose = dict(lean=26, head=18, armN=(76, 30), armF=(80, 24), legN=(88, 92), legF=(84, 88))
    body.append(figura(f"{p}-h", "baja", "cansado", pose, 130, 290))
    return wrap(p, False, "".join(body))


def esc_gimnasio(p="il-gy"):
    plates = "".join(f'<rect x="{330 + i * 26}" y="{170 - i * 6}" width="18" height="{120 + i * 12}" rx="5" fill="{c}"/>'
                     for i, c in enumerate(["#3A2414", "#4A2F1C", "#5A3A22"]))
    body = [f'<circle cx="420" cy="120" r="220" fill="url(#{p}-sun)" opacity=".28"/>', suelo("#2A1A10"),
            f'<rect x="290" y="60" width="14" height="312" fill="#3A2414"/><rect x="450" y="60" width="14" height="312" fill="#3A2414"/>'
            f'<rect x="270" y="120" width="214" height="10" rx="4" fill="#5A3A22"/>', plates]
    pose = dict(lean=-2, head=-4, armN=(8, 18), armF=(4, 14), holdN="mancuerna", holdF="mancuerna", legN=(8, 0), legF=(-8, 0))
    body.append(figura(f"{p}-h", "alta", "feliz", pose, 190, 218))
    return wrap(p, True, "".join(body))


def esc_sofa(p="il-so"):
    latas = "".join(f'<g transform="translate({x},{372}) rotate({r})"><rect x="-9" y="-30" width="18" height="30" rx="4" fill="#C9A227"/>'
                    f'<rect x="-9" y="-19" width="18" height="8" fill="#F2F2F2" opacity=".8"/></g>' for x, r in [(380, 0), (408, 70), (436, 0)])
    body = [f'<rect x="0" y="0" width="840" height="372" fill="#10141A"/>', suelo("#0A0C0F"),
            f'<ellipse id="{p}-luz" cx="400" cy="180" rx="260" ry="190" fill="url(#{p}-tv)"/>',
            f'<g transform="translate(420,160)"><rect x="-90" y="-60" width="180" height="110" rx="8" fill="#0B0D10" stroke="#2B313A" stroke-width="5"/>'
            f'<rect id="{p}-tvs" x="-82" y="-52" width="164" height="94" rx="4" fill="#4F86D9"/>'
            f'<rect x="-50" y="50" width="100" height="10" rx="4" fill="#2B313A"/></g>',
            f'<g><rect x="30" y="200" width="300" height="120" rx="30" fill="#2F343C"/><rect x="10" y="250" width="340" height="90" rx="26" fill="#3A4049"/>'
            f'<rect x="20" y="330" width="16" height="42" fill="#23262C"/><rect x="324" y="330" width="16" height="42" fill="#23262C"/></g>',
            latas]
    pose = dict(lean=-20, head=4, armN=(36, 108), armF=(20, 24), legN=(84, 86), legF=(80, 84), holdN="lata")
    body.append(figura(f"{p}-h", "baja", "cansado", pose, 170, 276))
    return wrap(p, False, "".join(body))


def esc_durmiendo(p="il-du"):
    body = [f'<g transform="translate(190,30)"><rect width="140" height="150" rx="6" fill="#20160F" stroke="#5A3A22" stroke-width="6"/>'
            f'<path d="M70 0 V150 M0 75 H140" stroke="#5A3A22" stroke-width="5"/><circle cx="96" cy="44" r="18" fill="#FFE3B0"/>'
            f'<circle cx="104" cy="38" r="16" fill="#20160F"/></g>',
            suelo("#1A100A"), cama(40, 250, 440, "#6B4A33", "#5A3A22", True)]
    pose = dict(LYING, armN=(16, 20), armF=(6, 6), head=-4)
    body.append(figura(f"{p}-h", "alta", "dormido", pose, 270, 238, 0.95, -90))
    body.append(manta(150, 244, 330, "#B8500D", "#FF7A1A", f"{p}-manta"))
    body.append(zs(150, 160, p))
    return wrap(p, True, "".join(body))


def esc_retrato(look, p):
    warm = look == "alta"
    body = [suelo("#2A1A10" if warm else "#0B0D10")]
    if warm:
        body.insert(0, f'<circle cx="220" cy="120" r="240" fill="url(#{p}-sun)" opacity=".35"/>')
        pose = dict(lean=-3, head=-6, armN=(40, 112), armF=(-10, 20), holdN="pulgar")
        body.append(figura(f"{p}-h", "alta", "feliz", pose, 220, 218))
    else:
        pose = dict(lean=10, head=16, armN=(4, 34), armF=(0, 30))
        body.append(figura(f"{p}-h", "baja", "cansado", pose, 220, 222))
    return wrap(p, warm, "".join(body))


ESCENAS = {
    "cama_movil": esc_cama_movil, "ventana_sol": esc_ventana_sol, "bollo": esc_bollo, "huevos": esc_huevos,
    "oficina": esc_oficina, "gimnasio": esc_gimnasio, "sofa": esc_sofa, "durmiendo": esc_durmiendo,
}


def retrato(look, p):
    return esc_retrato(look, p)


if __name__ == "__main__":
    # hoja de prueba: todas las ilustraciones en un HTML
    import os
    cells = [f(f"t{i}") for i, f in enumerate(ESCENAS.values())] + [retrato("baja", "tr1"), retrato("alta", "tr2")]
    html = ('<html><head><style>@font-face{font-family:"HHMont";src:url("assets/fonts/Montserrat-latin.woff2");font-weight:100 900}'
            'body{margin:0;background:#000;display:grid;grid-template-columns:repeat(2,840px);gap:16px;padding:16px;width:1728px}</style></head><body>'
            + "".join(f"<div>{c}</div>" for c in cells) + "</body></html>")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prueba-ilustraciones.html")
    open(out, "w").write(html)
    print(out)

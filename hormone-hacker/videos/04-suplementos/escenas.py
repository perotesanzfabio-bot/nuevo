"""Ilustraciones del Short 04 (suplementos de testosterona).

Mismo sistema que el Short 02: tarjeta de 1020×800 px → viewBox 612×480 (1 unidad = 1,667 px).
Reutiliza el fondo, el suelo y la ventana del Short 02 y al mismo hombre de `comun/ilustraciones.py`.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "comun"))
import importlib.util  # noqa: E402
import ilustraciones as IL  # noqa: E402
from ilustraciones import figura, cama, manta, zs, LYING  # noqa: E402

# las escenas del Short 02 (wrap, defs, suelo, ventana, luna, estrellas, esc_duerme), con otro nombre para no chocar con este módulo
_spec = importlib.util.spec_from_file_location("escenas02", os.path.join(HERE, "..", "02-cortisol", "escenas.py"))
E02 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E02)

W, H = 612, 480
FLOOR = 440
wrap, suelo, ventana, luna, estrellas = E02.wrap, E02.suelo, E02.ventana, E02.luna, E02.estrellas

# colores de etiqueta de cada bote
BOTES = {
    "testo": ("TESTO MAX", "#FF3B30"),
    "tribulus": ("TRIBULUS", "#3E9A5A"),
    "aspartico": ("D-ASPÁRTICO", "#7A4FD6"),
    "zinc": ("ZINC", "#4F86C6"),
    "vitd": ("VIT. D", "#E9B949"),
    "ashwa": ("ASHWAGANDHA", "#9C6B3E"),
}


def bote(x, y, s, kind, id_="", sticker=None):
    """Bote de cápsulas genérico (sin marcas reales). Origen: centro de la base.
    Grupo exterior colocado + grupo interior `{id_}` animable; la tapa es `{id_}-tapa`."""
    name, col = BOTES[kind]
    n = len(name)
    fs = min(21.0, 80.0 / (0.74 * n))
    i = f' id="{id_}"' if id_ else ""
    it = f' id="{id_}-tapa"' if id_ else ""
    st = ""
    if sticker:
        pts = []
        import math
        for k in range(24):
            r = 30 if k % 2 == 0 else 23
            a = k * math.pi / 12
            pts.append(f"{38 + r * math.cos(a):.1f},{-128 + r * math.sin(a):.1f}")
        st = (f'<g transform="rotate(14 38 -128)"><polygon points="{" ".join(pts)}" fill="#FFD23F"/>'
              f'<text data-layout-ignore="" x="38" y="-124" text-anchor="middle" font-family="HHMont" font-weight="900" font-size="13" '
              f'fill="#B3170F">{sticker}</text><text data-layout-ignore="" x="38" y="-112" text-anchor="middle" font-family="HHMont" '
              f'font-weight="800" font-size="7" fill="#B3170F">TESTO</text></g>')
    body = (f'<ellipse cx="0" cy="2" rx="52" ry="8" fill="#000" opacity=".35"/>'
            f'<rect x="-46" y="-150" width="92" height="150" rx="16" fill="#23272E"/>'
            f'<rect x="-46" y="-150" width="26" height="150" rx="12" fill="#2E333B"/>'
            f'<rect x="28" y="-140" width="8" height="128" rx="4" fill="#3A4049" opacity=".7"/>'
            f'<rect x="-33" y="-166" width="66" height="22" rx="5" fill="#23272E"/>'
            f'<rect x="-46" y="-114" width="92" height="80" fill="{col}"/>'
            f'<rect x="-46" y="-114" width="92" height="7" fill="#000" opacity=".18"/>'
            f'<path d="M-4 -104 l-8 14 h8 l-4 12 l14 -18 h-8 l4 -8 z" fill="#FFFFFF" opacity=".92"/>'
            f'<text data-layout-ignore="" x="0" y="-58" text-anchor="middle" font-family="HHMont" font-weight="900" font-size="{fs:.1f}" '
            f'fill="#FFFFFF">{name}</text>'
            f'<text data-layout-ignore="" x="0" y="-42" text-anchor="middle" font-family="HHMont" font-weight="700" font-size="7.5" '
            f'fill="#FFFFFF" opacity=".8">60 CÁPSULAS</text>'
            f'<g{it}><rect x="-38" y="-196" width="76" height="32" rx="7" fill="#15171B"/>'
            + "".join(f'<line x1="{-30 + k * 10}" y1="-191" x2="{-30 + k * 10}" y2="-169" stroke="#2B2F36" stroke-width="3"/>' for k in range(7))
            + '</g>' + st)
    return f'<g transform="translate({x},{y}) scale({s})"><g{i}>{body}</g></g>'


def bote_svg(kind, cls="bt", id_=""):
    """El bote solo, en un <svg> propio (para la cuadrícula, el HUD y la papelera)."""
    i = f' id="{id_}"' if id_ else ""
    return f'<svg class="{cls}"{i} viewBox="-54 -202 108 210" xmlns="http://www.w3.org/2000/svg">{bote(0, 0, 1, kind)}</svg>'


def humo(x, y, id_, s=1.0):
    """Nube de humo: 6 bolas con id propio para inflarlas por turnos."""
    balls = [(0, 0, 26), (-24, -18, 22), (22, -22, 24), (-6, -46, 28), (26, -58, 20), (-30, -62, 18)]
    out = []
    for k, (bx, by, r) in enumerate(balls):
        c = "#C9CED4" if k % 2 == 0 else "#9AA1AB"
        out.append(f'<g transform="translate({bx},{by})"><circle id="{id_}-{k}" r="{r}" fill="{c}" opacity="0"/></g>')
    blur = (f'<defs><filter id="{id_}-bl" x="-60%" y="-60%" width="220%" height="220%">'
            f'<feGaussianBlur stdDeviation="4.5"/></filter></defs>')
    return f'{blur}<g transform="translate({x},{y}) scale({s})"><g id="{id_}" filter="url(#{id_}-bl)">{"".join(out)}</g></g>'


def mesa(y, col="#2A2F36", top="#3A4049"):
    return (f'<rect x="0" y="{y}" width="{W}" height="{H - y}" fill="{col}"/>'
            f'<rect x="0" y="{y - 8}" width="{W}" height="12" rx="3" fill="{top}"/>')


def espejo(f):
    """Da la vuelta al personaje (mira hacia la izquierda)."""
    return f'<g transform="matrix(-1,0,0,1,{2 * f[0]},0)">{f[1]}</g>'


def estante(x, y, w):
    """Estantería del fondo con botes pequeños, desenfocados."""
    kinds = ["zinc", "tribulus", "vitd", "ashwa", "aspartico", "testo"]
    b = [f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="3" fill="#2B313A"/>']
    for k in range(5):
        b.append(f'<g opacity=".45">{bote(x + 26 + k * (w - 40) / 4.4, y, 0.32, kinds[k % 6])}</g>')
    return "".join(b)


# ---------------------------------------------------------------- escenas
def esc_hook(p="il-hk"):
    """El bote milagro: TESTO MAX +300 %. Él lo mira con los ojos como platos."""
    body = [estante(330, 150, 250), estante(330, 260, 250),
            f'<ellipse cx="190" cy="260" rx="230" ry="200" fill="url(#{p}-red)" opacity=".35"/>',
            mesa(400)]
    pose = dict(lean=10, head=8, armN=(64, 30), armF=(30, 40), legN=(2, 0), legF=(-2, 0))
    body.append(espejo((440, figura(f"{p}-h", "baja", "despierto", pose, 440, 300, 1.0))))
    body.append(mesa(404))  # el borde de la mesa tapa las piernas
    body.append(bote(196, 404, 1.42, "testo", f"{p}-bote", sticker="+300%"))
    body.append(humo(196, 404 - 196 * 1.42 - 10, f"{p}-humo", 1.5))
    return wrap(p, "frio", "".join(body))


def esc_tribulus(p="il-tb"):
    body = [f'<ellipse cx="170" cy="250" rx="220" ry="200" fill="url(#{p}-red)" opacity=".25"/>', mesa(420),
            bote(150, 424, 1.45, "tribulus", f"{p}-bote"), humo(150, 424 - 196 * 1.45 - 6, f"{p}-humo", 1.0)]
    return wrap(p, "alarma", "".join(body))


def esc_aspartico(p="il-as"):
    body = [f'<ellipse cx="200" cy="250" rx="230" ry="200" fill="url(#{p}-red)" opacity=".22"/>', suelo("#140C0C"),
            f'<rect x="20" y="360" width="190" height="16" rx="5" fill="#3A4049"/><rect x="34" y="376" width="12" height="64" fill="#2B313A"/>'
            f'<rect x="184" y="376" width="12" height="64" fill="#2B313A"/>',
            bote(112, 362, 1.12, "aspartico", f"{p}-bote")]
    pose = dict(lean=-2, head=-4, armN=(10, 120), armF=(6, 18), holdN="mancuerna", legN=(8, 0), legF=(-8, 0))
    body.append(figura(f"{p}-h", "alta", "feliz", pose, 300, FLOOR - 142, 1.0))
    return wrap(p, "alarma", "".join(body))


def esc_zinc(p="il-zn"):
    body = [f'<ellipse cx="160" cy="260" rx="220" ry="190" fill="url(#{p}-sun)" opacity=".14"/>', mesa(420),
            bote(92, 424, 1.12, "zinc", f"{p}-b1"), bote(208, 424, 1.12, "vitd", f"{p}-b2")]
    return wrap(p, "frio", "".join(body))


def esc_ashwa(p="il-aw"):
    hojas = "".join(f'<path d="M{x} {y} q18 -26 36 0 q-18 26 -36 0 z" fill="#4E8A4A" transform="rotate({r} {x + 18} {y})"/>'
                    for x, y, r in ((250, 330, -20), (262, 300, 30), (232, 350, 60)))
    body = [f'<ellipse cx="160" cy="260" rx="220" ry="190" fill="url(#{p}-sun)" opacity=".16"/>', mesa(420), hojas,
            bote(150, 424, 1.45, "ashwa", f"{p}-bote")]
    return wrap(p, "frio", "".join(body))


def esc_duerme(p="il-du"):
    return E02.esc_duerme(p)


ESCENAS = {"hook": esc_hook, "tribulus": esc_tribulus, "aspartico": esc_aspartico, "zinc": esc_zinc, "ashwa": esc_ashwa,
           "duerme": esc_duerme}

if __name__ == "__main__":
    cells = []
    for k, f in ESCENAS.items():
        cells.append(f'<div style="width:1020px;height:800px;display:inline-block;vertical-align:top;margin:6px;outline:1px solid #333">'
                     f'<style>.c-{k} svg{{width:1020px;height:800px;display:block}}</style><div class="c-{k}">{f(f"t-{k}")}</div></div>')
    cells.append('<div style="display:inline-block;background:#111;padding:20px">'
                 + "".join(f'<div style="display:inline-block;width:120px;height:234px">{bote_svg(k)}</div>' for k in BOTES)
                 + '<style>.bt{width:120px;height:234px}</style></div>')
    html = ('<html><head><style>@font-face{font-family:"HHMont";src:url("assets/fonts/Montserrat-latin.woff2");font-weight:100 900}'
            'body{margin:0;background:#000;width:2100px}</style></head><body>' + "".join(cells) + "</body></html>")
    out = os.path.join(HERE, "prueba-escenas.html")
    open(out, "w").write(html)
    print(out)

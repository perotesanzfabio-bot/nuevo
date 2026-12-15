#!/usr/bin/env python3
"""Miniatura del Short 02 (1080×1920). Genera miniatura.html; la captura se hace con Playwright.

Tres bloques que se leen en pequeño: la hora 3:00 en rojo, la cara del hombre despierto en la cama
y "CORTISOL ↑" con la pastilla "5 señales".
"""
import os

import escenas as E

HERE = os.path.dirname(os.path.abspath(__file__))

# Escena del gancho, con la cámara cerca de la cara (mismo dibujo que el segundo 0 del vídeo)
ZOOM = "122 214 250 180"  # x y ancho alto en unidades del viewBox (612×480); proporción de la tarjeta 1020×736
svg = E.esc_hook("mi-hk").replace('viewBox="0 0 612 480"', f'viewBox="{ZOOM}"', 1)

ARROW_UP = ('<svg viewBox="0 0 20 20"><path d="M10 18 V3 M3 10 L10 3 L17 10" stroke="currentColor" stroke-width="3.6" '
            'fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: "HHMont"; src: url("assets/fonts/Montserrat-latin.woff2") format("woff2"); font-weight: 100 900; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0A0A0A; font-family: "HHMont", sans-serif; position: relative; }}
#glow {{ position: absolute; inset: 0; background:
  radial-gradient(ellipse 60% 22% at 50% 23%, rgba(255,59,48,.30) 0%, rgba(10,10,10,0) 100%),
  radial-gradient(ellipse 70% 30% at 50% 80%, rgba(255,59,48,.10) 0%, rgba(10,10,10,0) 100%); }}
#reloj {{ position: absolute; left: 50%; top: 286px; transform: translateX(-50%); width: 760px; height: 300px;
  border-radius: 44px; background: #08090B; border: 6px solid #2B313A;
  box-shadow: 0 0 0 2px #000, 0 30px 80px rgba(0,0,0,.8), 0 0 120px rgba(255,59,48,.25);
  display: flex; align-items: center; justify-content: center; }}
#reloj span {{ color: #FF3B30; font-weight: 800; font-size: 250px; line-height: 1; letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums; text-shadow: 0 0 40px rgba(255,59,48,.75), 0 0 90px rgba(255,59,48,.45); }}
.card {{ position: absolute; left: 30px; top: 640px; width: 1020px; height: 736px; border-radius: 32px; overflow: hidden;
  border: 4px solid #FF3B30; box-shadow: 0 0 70px rgba(255,59,48,.35); }}
.card svg {{ display: block; width: 1020px; height: 736px; }}
.card .luz {{ position: absolute; inset: 0; background: radial-gradient(ellipse 55% 70% at 0% 45%, rgba(255,59,48,.28) 0%, rgba(255,59,48,0) 100%); }}
#q {{ position: absolute; left: 0; width: 1080px; top: 1338px; display: flex; justify-content: center; }}
#q span {{ background: #F2F2F2; color: #0A0A0A; font-weight: 900; font-size: 56px; padding: 6px 40px; border-radius: 48px;
  text-transform: uppercase; box-shadow: 0 10px 40px rgba(0,0,0,.8); }}
#titulo {{ position: absolute; left: 0; width: 1080px; top: 1450px; display: flex; justify-content: center; align-items: center;
  gap: 14px; color: #F2F2F2; font-weight: 900; font-size: 132px; letter-spacing: -0.02em; line-height: 1; text-transform: uppercase; }}
#titulo svg {{ width: 104px; height: 104px; color: #FF3B30; }}
</style></head><body>
<div id="glow"></div>
<div id="reloj"><span>3:00</span></div>
<div class="card">{svg}<div class="luz"></div></div>
<div id="q"><span>5 señales</span></div>
<div id="titulo">Cortisol {ARROW_UP}</div>
</body></html>"""

out = os.path.join(HERE, "miniatura.html")
open(out, "w").write(html)
print(out)

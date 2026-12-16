#!/usr/bin/env python3
"""Miniatura del Short 04 (1080×1920). Genera miniatura.html; la captura se hace con Playwright.

Tres bloques que se leen en pequeño: "TESTOSTERONA EN BOTE", el bote milagro con la tapa saltando,
el humo y el sello rojo HUMO (el mismo dibujo del segundo 1 del vídeo), y la pastilla "4 suplementos a examen".
"""
import os
import re

import escenas as E

HERE = os.path.dirname(os.path.abspath(__file__))

# Escena del gancho, encuadrada en el bote y en la cara de él
ZOOM = "70 30 420 354"  # x y ancho alto en unidades del viewBox (612×480); proporción de la tarjeta 1020×860
svg = E.esc_hook("mi-hk").replace('viewBox="0 0 612 480"', f'viewBox="{ZOOM}"', 1)
# la tapa sale disparada y el humo se ve
svg = svg.replace('<g id="mi-hk-bote-tapa">', '<g id="mi-hk-bote-tapa" transform="translate(34,-62) rotate(38 0 -180)">', 1)
svg = re.sub(r'(<circle id="mi-hk-humo-\d+"[^>]*?)opacity="0"', r'\1opacity=".82"', svg)
assert 'transform="translate(34,-62)' in svg and 'opacity=".82"' in svg

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: "HHMont"; src: url("assets/fonts/Montserrat-latin.woff2") format("woff2"); font-weight: 100 900; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0A0A0A; font-family: "HHMont", sans-serif; position: relative; }}
#glow {{ position: absolute; inset: 0; background:
  radial-gradient(ellipse 60% 26% at 50% 48%, rgba(255,59,48,.26) 0%, rgba(10,10,10,0) 100%),
  radial-gradient(ellipse 60% 14% at 50% 14%, rgba(255,122,26,.16) 0%, rgba(10,10,10,0) 100%); }}
#top {{ position: absolute; left: 0; width: 1080px; top: 250px; text-align: center; font-weight: 900; line-height: 1;
  text-transform: uppercase; letter-spacing: -0.02em; }}
#top .a {{ display: block; font-size: 116px; color: #FF7A1A; text-shadow: 0 0 50px rgba(255,122,26,.45); }}
#top .b {{ display: block; font-size: 116px; color: #F2F2F2; margin-top: 10px; }}
.card {{ position: absolute; left: 30px; top: 540px; width: 1020px; height: 860px; border-radius: 32px; overflow: hidden;
  border: 4px solid #FF3B30; box-shadow: 0 0 70px rgba(255,59,48,.35); }}
.card svg {{ display: block; width: 1020px; height: 860px; }}
.stamp {{ position: absolute; left: 70px; top: 120px; padding: 2px 34px 12px; border: 14px solid #FF3B30; border-radius: 26px;
  color: #FF3B30; background: rgba(8,8,10,.6); font-weight: 900; font-size: 150px; line-height: 1; text-transform: uppercase;
  transform: rotate(-11deg); text-shadow: 0 0 36px rgba(255,59,48,.6);
  box-shadow: 0 0 60px rgba(255,59,48,.5), inset 0 0 36px rgba(255,59,48,.28); }}
#q {{ position: absolute; left: 0; width: 1080px; top: 1462px; display: flex; justify-content: center; }}
#q span {{ background: #F2F2F2; color: #0A0A0A; font-weight: 900; font-size: 56px; padding: 8px 44px; border-radius: 50px;
  text-transform: uppercase; box-shadow: 0 10px 40px rgba(0,0,0,.8); }}
</style></head><body>
<div id="glow"></div>
<div id="top"><span class="a">Testosterona</span><span class="b">en bote</span></div>
<div class="card">{svg}<div class="stamp">Humo</div></div>
<div id="q"><span>4 suplementos a examen</span></div>
</body></html>"""

out = os.path.join(HERE, "miniatura.html")
open(out, "w").write(html)
print(out)

#!/usr/bin/env python3
"""Miniatura del Short 01 (1080×1920). Genera miniatura.html; la captura se hace con Playwright."""
import os

import ilustraciones as IL

HERE = os.path.dirname(os.path.abspath(__file__))

ARROW = {
    "down": '<svg viewBox="0 0 20 20"><path d="M10 2 V17 M3 10 L10 17 L17 10" stroke="currentColor" stroke-width="3.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "up": '<svg viewBox="0 0 20 20"><path d="M10 18 V3 M3 10 L10 3 L17 10" stroke="currentColor" stroke-width="3.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: "HHMont"; src: url("assets/fonts/Montserrat-latin.woff2") format("woff2"); font-weight: 100 900; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0A0A0A; font-family: "HHMont", sans-serif; position: relative; }}
#glow {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 45% 72%, #3A1E0C 0%, rgba(10,10,10,0) 45%); }}
#titulo {{ position: absolute; left: 0; width: 1080px; top: 320px; text-align: center; color: #F2F2F2; font-weight: 900;
  font-size: 104px; letter-spacing: -0.02em; text-transform: uppercase; line-height: 1; }}
.card {{ position: absolute; left: 30px; width: 1020px; height: 500px; border-radius: 32px; overflow: hidden; }}
.card svg {{ display: block; width: 1020px; height: 500px; }}
#a {{ top: 470px; border: 4px solid rgba(110,118,128,.7); }}
#b {{ top: 1050px; border: 4px solid #FF7A1A; box-shadow: 0 0 60px rgba(255,122,26,.35); }}
.shade {{ position: absolute; inset: 0; background: linear-gradient(90deg, rgba(0,0,0,0) 36%, rgba(6,7,9,.8) 52%, rgba(6,7,9,.9) 100%); }}
#b .shade {{ background: linear-gradient(90deg, rgba(0,0,0,0) 36%, rgba(14,7,2,.75) 52%, rgba(14,7,2,.9) 100%); }}
.lab {{ position: absolute; left: 480px; top: 170px; display: flex; flex-direction: column; gap: 6px; }}
.lab .k {{ font-weight: 800; font-size: 34px; letter-spacing: 0.06em; text-transform: uppercase; }}
.lab .v {{ display: flex; align-items: center; gap: 12px; font-weight: 900; font-size: 140px; line-height: .95; letter-spacing: -0.03em; }}
.lab .v svg {{ width: 92px; height: 92px; }}
#a .k {{ color: #9AA1AB; }} #a .v {{ color: #DDE1E6; }}
#b .k {{ color: #F2F2F2; }} #b .v {{ color: #FF7A1A; }}
#q {{ position: absolute; left: 0; width: 1080px; top: 982px; display: flex; justify-content: center; }}
#q span {{ background: #F2F2F2; color: #0A0A0A; font-weight: 900; font-size: 56px; padding: 6px 40px; border-radius: 48px;
  text-transform: uppercase; box-shadow: 0 10px 40px rgba(0,0,0,.8); }}
</style></head><body>
<div id="glow"></div>
<div id="titulo">Testosterona</div>
<div class="card" id="a">{IL.retrato("baja", "mi-pb")}<div class="shade"></div>
  <div class="lab"><span class="k">Duerme 5 h</span><span class="v">BAJA {ARROW["down"]}</span></div></div>
<div class="card" id="b">{IL.retrato("alta", "mi-pa")}<div class="shade"></div>
  <div class="lab"><span class="k">Duerme 8 h</span><span class="v">ALTA {ARROW["up"]}</span></div></div>
<div id="q"><span>¿Cuál eres tú?</span></div>
</body></html>"""

out = os.path.join(HERE, "miniatura.html")
open(out, "w").write(html)
print(out)

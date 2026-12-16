# Vídeos

Proyectos de vídeo del canal. Los hechos con el plugin **Lemo-Opuscar** (vídeos generados con código) van en una carpeta por vídeo.

Licencia de Lemo-Opuscar: los vídeos que se hagan con él son nuestros, se pueden monetizar y no hace falta mencionar al autor.
Galería de estilos: https://lemomo-ai.github.io/lemo-opuscar/

## Shorts hechos con HyperFrames

| Short | Proyecto | MP4 |
|---|---|---|
| 01 · Testosterona baja vs alta | `01-testosterona/` | `01-testosterona-baja-vs-alta.mp4` · miniatura `01-testosterona-miniatura.png` |
| 02 · 5 señales de cortisol alto | `02-cortisol/` | `02-cortisol-senales.mp4` · miniatura `02-cortisol-miniatura.png` |
| 04 · Suplementos de testosterona: humo o no | `04-suplementos/` | `04-suplementos-testosterona.mp4` · miniatura `04-suplementos-miniatura.png` |

`comun/ilustraciones.py` es el hombre dibujado en SVG (lo usa el 02 y los siguientes; el 01 guarda su copia original). En cada proyecto, `python3 build.py` regenera las escenas; luego se comprueba y se renderiza con el CLI de HyperFrames (`--fps 60 --quality delivery`, telemetría apagada con `HYPERFRAMES_NO_TELEMETRY=1`).

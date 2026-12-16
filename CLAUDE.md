# Hormone Hacker — contexto del proyecto

Lee esto al empezar. Resume lo decidido hasta ahora para no tener que preguntarlo otra vez.

## Quién y qué
- El usuario habla **español** (de España). Responde siempre en español, claro y directo, sin rollos.
- Ya tiene otro canal de YouTube: **Monigote Curioso**. Este repositorio es para su **segundo canal**.
- **Canal:** **Hormone Hacker** (nombre en inglés, contenido en español).
- **Nicho:** salud masculina y hormonas: testosterona, cortisol, dopamina, sueño, comida real y proteína, biohacking. La comida es la herramienta, no el tema único.
- **Público:** hombres jóvenes.
- **Formato:** sobre todo **Shorts verticales** (1080×1920); de vez en cuando algún vídeo de ~5 min.
- **Canal reciclado:** se reutiliza un canal antiguo de gaming (269 suscriptores, sin strikes). Pasos en `hormone-hacker/canal/reciclar-canal-antiguo.md`.

## Estilo visual (SIN DECIDIR)
- **El usuario dijo "olvídate de monigote".** No proponer ni mencionar el monigote/Espartano salvo que él lo saque.
- También descartó Lemo-Opuscar y los estilos clásicos (grabados, estatuas) para los vídeos.
- Cuando pida ideas o guiones, dar **solo contenido**, sin hablar de estilo visual.
- Paleta usada hasta ahora (por si sirve): fondo `#0A0A0A`, blanco `#F2F2F2`, acento naranja `#FF7A1A`, dorado `#E9B949`. Tipografía Montserrat.
- Foto de perfil y banner: prompts para ChatGPT en `hormone-hacker/canal/prompts-imagenes.md` (estética de estatuas griegas, negro y dorado).

## El kit (`hormone-hacker/kit/`) — en pausa (era para el monigote)
- `hh.js`: todo se dibuja con Canvas 2D. `HH.figure()` (el Espartano con articulaciones y 19 poses en `POSES`, `HH.mixPose()` para animar entre poses), `HH.P` (objetos: cama, mesilla con hora, ventana, puerta, silla, mesa, reloj, móvil, huevo, filete, sartén, agua, café, mancuerna, barra, suplementos, sol, luna, cerebro con barra de carga, corazón, reloj de arena, foco, ondas, notificación) y `HH.UI` (medidor, nivel con flecha, número, etiqueta, subtítulo con palabra en naranja, checklist, bocadillo, tachado, prohibido, hora).
- `sheet.html` + `render-sheet.mjs` → `hoja-de-estilo.png` (`node hormone-hacker/kit/render-sheet.mjs [salida.png] [escala]`).
- Las piernas usan ángulos absolutos (0 = vertical); brazos relativos al tronco. Pendiente de pulir: poses "pensando", "comiendo" y "eufórico" (el brazo tapa la cabeza).
- Cuando un guion necesite un objeto o pose que no existe, se añade al kit y se queda.
- Render: Playwright con el Chromium preinstalado (`require('playwright')` vía `createRequire`, no `npx playwright install`) + ffmpeg.

## Skills instaladas (`.claude/skills/`)
- GSAP (greensock/gsap-skills, MIT): `gsap-core`, `gsap-timeline`, `gsap-utils`, `gsap-plugins`, `gsap-performance`.
- iArt (iart-ai/motion-skills, MIT): `javascript-animation`, `explainer-video`, `animated-infographic`, `motion-art-direction`, `animation-principles`.
- EffectCraft (storytold/effectcraft, MIT): `effectcraft`. Necesita el programa `effectcraft-cli` (v0.26.0, alfa); aquí no se ha podido ejecutar todavía.
- HyperFrames (heygen-com/hyperframes, Apache 2.0, commit 312d2f8): `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling`. HTML → MP4 (Chrome + FFmpeg); el CLI se baja de npm. Lleva telemetría: usar siempre `HYPERFRAMES_NO_TELEMETRY=1` y no enviar `feedback`.
- Remotion: disponible como plugin (`remotion:*`). Licencia gratis para particulares y empresas de hasta 3 personas.
- MCP for Blender (ahujasid/mcp-for-blender, GPL): configurado en `.mcp.json` (telemetría desactivada, modo seguro). Solo funciona en un ordenador con Blender abierto y el addon activado (`uvx mcp-for-blender install-addon`); en la nube no hay Blender.
- onetake (feitangyuan/onetake): NO instalado: licencia PolyForm **no comercial** y el canal se va a monetizar.
- **No** se instaló claude-mem (hooks, servidor, cuenta con prueba de pago, telemetría; y en la nube no persiste). Este archivo hace de memoria.

## Contenido: reglas
- Investigación de X (Twitter) resumida en `hormone-hacker/investigacion/analisis-tweets.md`. Shorts en español que triunfan (vidIQ, dic 2026) e ideas propias en `investigacion/vidiq-shorts-que-triunfan-dic2026.md`. Para empezar: **cortisol** (síntomas y cómo bajarlo) y **recetas con proteína**.
- Formatos que funcionan: "X señales de…", comparativas en pantalla partida, recetas paso a paso con cantidades, listas problema → solución.
- **Nunca recomendar** fármacos o sustancias prohibidas o sin receta (meldonium, bromantane, modafinil, cerebrolysin, péptidos inyectables, TRT casera) ni carne o leche crudas. Si salen, como historia o para desmentir.
- **Comprobar los datos en la fuente original** antes de usarlos; no copiar tweets tal cual, reescribir con voz propia.
- La voz en off propia y los guiones originales evitan problemas de monetización por "contenido reutilizado".
- Descripción del canal (2 versiones) en `hormone-hacker/canal/identidad.md`; siempre con el aviso de "contenido divulgativo".

## Búsquedas (vidIQ, dic 2026, volumen mensual aprox.)
- testosterona ~384k (BR 61 %, ES 10 %) · aumentar testosterona ~67k (ES 14 %)
- dopamina ~677k (ES 14 %) · detox de dopamina ~53k, +66 % (ES 23 %)
- cortisol ~1,8M (sobre todo inglés) · proteína ~179k
- cansancio ~134k (ES 27 %) · insomnio ~321k · dormir bien ~82k
- ayuno intermitente ~47k (MX 36 %, ES 21 %)

## Producción de vídeo (cómo se hizo el Short 01)
- Proyecto HyperFrames en `hormone-hacker/videos/01-testosterona/`: `python3 build.py` genera escenas y subtítulos; `index.html` monta todo. MP4 final en `hormone-hacker/videos/`.
- Voz: ElevenLabs (Martin Osborne) acelerada a 1,2× con `ffmpeg -filter:a atempo=1.2`.
- Tiempos palabra a palabra: Whisper (`hyperframes transcribe --model small --language es`). Necesita el entorno **shorts-monigote** (deja Hugging Face) y bajar el modelo con curl a `~/.cache/hyperframes/whisper/models/ggml-small.bin` (el CLI no usa el proxy).
- Diseño: pantalla partida arriba/abajo (BAJA gris / ALTA naranja), subtítulos en la banda segura de Shorts (y ≤ 1248).
- v2 (persona dibujada, gratis): `ilustraciones.py` dibuja en SVG al mismo hombre en dos versiones (sudadera gris cansado / camiseta naranja en forma) con articulaciones animables (`<pid>-armN-u`, `-f`, `-head`…) y 8 escenas (cama+móvil, ventana con sol, bollo, huevos, oficina, gimnasio, sofá, durmiendo) + 2 retratos. Tarjetas de 1020×464 (x 30, y 192 y 698; subtítulos con bottom 640 px (fuera del margen de HyperFrames, que es muy conservador: la interfaz de YouTube empieza hacia y 1450); la ilustración puede salir de la zona segura, el texto no), texto a la derecha, `hud.html` con rótulo y medidor. Render: `--fps 60 --quality delivery`.
- Short 02 (cortisol), `hormone-hacker/videos/02-cortisol/`: `python3 build.py` lo genera todo (escenas, HUD, subtítulos, `index.html` con los sonidos). Ilustraciones compartidas en `hormone-hacker/videos/comun/ilustraciones.py` (moods nuevos: despierto, bostezo, enfermo) y escenas propias en `02-cortisol/escenas.py` (viewBox 612×480 para tarjeta 1020×800 en x 30, y 322). Medidor de cortisol arriba (y 176–294). Tiempos: Whisper se desvía hasta 0,4 s; `build.py` los corrige con los silencios reales (`ffmpeg silencedetect`) y ancla cada corte a una palabra. Componentes del registro usados: camera-shake (sacado a `assets/vendor/camera-shake.js`, con envolvente para golpes cortos), grain-overlay, count-up y rgb-glitch-text (adaptados). Efectos de sonido de media-use (Pixabay). Sin música (no hay fuente gratis; vidIQ la genera con créditos).
- Short 04 (suplementos), `hormone-hacker/videos/04-suplementos/`: mismo sistema que el 02 (`escenas.py` importa las escenas del 02 con `importlib` para no chocar de nombre). Pensado para retener: marcador arriba con los 4 botes (se ve cuánto queda), sello de veredicto que cae en la palabra (HUMO, PEOR, SOLO SI TE FALTA, CON DUDAS) con golpe de cámara y de sonido, números que cuentan (50 botes, +15 %), y al final una chuleta con los 5 veredictos para que la guarden. Ojo: no repetir ids entre el sello (`<cid>-st`) y otros bloques; GSAP anima todos los elementos con el mismo id.

## Guiones
- `hormone-hacker/guiones/01-testosterona-baja-vs-alta.md`: hecho (idea 7, pantalla partida, ~35 s).
- `hormone-hacker/guiones/02-cortisol-senales.md`: guion hecho (5 señales + 3 formas de bajarlo, ~43 s, datos comprobados en los estudios). Texto limpio para ElevenLabs en `.elevenlabs.txt` (sin "la hormona del estrés"). Vídeo hecho: `videos/02-cortisol-senales.mp4` (41 s, voz a 1,2×).
- `hormone-hacker/guiones/03-nino-interior.md`: reflexión del niño interior (texto del usuario, ~35 s, sin datos). Falta vídeo.
- `hormone-hacker/guiones/04-suplementos-testosterona.md`: suplementos de testosterona, humo o no (tribulus, D-aspártico, zinc/vit. D, ashwagandha → dormir y perder grasa; ~42 s, fuentes comprobadas). Vídeo hecho: `videos/04-suplementos-testosterona.mp4` (44,5 s, voz a 1,2×).
- Publicación (título, miniatura, descripción, comentario fijado): `01-testosterona-baja-vs-alta.publicacion.md`, `02-cortisol-senales.publicacion.md` y `04-suplementos-testosterona.publicacion.md`. Miniaturas en `videos/0X-...-miniatura.png` (las genera `miniatura.py` de cada proyecto + captura con Playwright).

## Pendiente
1. Más guiones de Shorts (detox de dopamina, cena con proteína, hombre estrogénico vs con testosterona).
2. Decidir estilo visual y voz (sintética o la suya).
3. Posible: pack `iart-ai/tiktok-video-skills` (ofrecido, sin respuesta).

## Repositorio
- `perotesanzfabio-bot/nuevo` es **público**: no subir datos personales (el PDF del análisis de tweets no se subió, solo un resumen).
- Commits en español.

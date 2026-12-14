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

## Estilo visual (decidido)
- **Pictograma sobre negro**, como en las referencias que mandó el usuario ("No mires el móvil al despertar", "4 hábitos para recuperar tu atención"):
  fondo negro, **monigote blanco macizo sin cara**, objetos en gris, **un solo color de acento**, una escena por idea cada 2–3 s,
  subtítulos grandes abajo sincronizados con la voz, etiquetas pequeñas arriba, barras de progreso, relojes, contadores, checklists.
- **Personaje:** **el Espartano**: el monigote con **penacho naranja** en la cabeza (marca del canal).
- **Paleta:** fondo `#0A0A0A`, blanco `#F2F2F2`, grises, acento naranja `#FF7A1A`, dorado `#E9B949` (logros), luz `#F1E7A6`.
- **Tipografía:** Montserrat (bold/extra bold, mayúsculas).
- El usuario **descartó** Lemo-Opuscar y los estilos clásicos (grabados, estatuas): quiere este estilo de monigote.
- Foto de perfil y banner: prompts para ChatGPT en `hormone-hacker/canal/prompts-imagenes.md` (estética de estatuas griegas, negro y dorado).

## El kit (`hormone-hacker/kit/`)
- `hh.js`: todo se dibuja con Canvas 2D. `HH.figure()` (el Espartano con articulaciones y 19 poses en `POSES`, `HH.mixPose()` para animar entre poses), `HH.P` (objetos: cama, mesilla con hora, ventana, puerta, silla, mesa, reloj, móvil, huevo, filete, sartén, agua, café, mancuerna, barra, suplementos, sol, luna, cerebro con barra de carga, corazón, reloj de arena, foco, ondas, notificación) y `HH.UI` (medidor, nivel con flecha, número, etiqueta, subtítulo con palabra en naranja, checklist, bocadillo, tachado, prohibido, hora).
- `sheet.html` + `render-sheet.mjs` → `hoja-de-estilo.png` (`node hormone-hacker/kit/render-sheet.mjs [salida.png] [escala]`).
- Las piernas usan ángulos absolutos (0 = vertical); brazos relativos al tronco. Pendiente de pulir: poses "pensando", "comiendo" y "eufórico" (el brazo tapa la cabeza).
- Cuando un guion necesite un objeto o pose que no existe, se añade al kit y se queda.
- Render: Playwright con el Chromium preinstalado (`require('playwright')` vía `createRequire`, no `npx playwright install`) + ffmpeg.

## Skills instaladas (`.claude/skills/`)
- GSAP (greensock/gsap-skills, MIT): `gsap-core`, `gsap-timeline`, `gsap-utils`, `gsap-plugins`, `gsap-performance`.
- iArt (iart-ai/motion-skills, MIT): `javascript-animation`, `explainer-video`, `animated-infographic`, `motion-art-direction`, `animation-principles`.
- **No** se instaló claude-mem (hooks, servidor, cuenta con prueba de pago, telemetría; y en la nube no persiste). Este archivo hace de memoria.

## Contenido: reglas
- Investigación de X (Twitter) resumida en `hormone-hacker/investigacion/analisis-tweets.md`. Para empezar: **cortisol** (síntomas y cómo bajarlo) y **recetas con proteína**.
- Formatos que funcionan: "X señales de…", comparativas en pantalla partida, recetas paso a paso con cantidades, listas problema → solución.
- **Nunca recomendar** fármacos o sustancias prohibidas o sin receta (meldonium, bromantane, modafinil, cerebrolysin, péptidos inyectables, TRT casera) ni carne o leche crudas. Si salen, como historia o para desmentir.
- **Comprobar los datos en la fuente original** antes de usarlos; no copiar tweets tal cual, reescribir con voz propia.
- La voz en off propia y los guiones originales evitan problemas de monetización por "contenido reutilizado".
- Descripción del canal (2 versiones) en `hormone-hacker/canal/identidad.md`; siempre con el aviso de "contenido divulgativo".

## Pendiente
1. **Short de prueba (~30 s):** "Si te despiertas a las 3 de la mañana, mira esto" (cortisol), animado con el kit, MP4 1080×1920. Falta: el guion (enseñárselo antes de animar) y decidir voz (sintética para probar o la suya).
2. Guiones de los otros primeros Shorts: "Hábitos de hombre estrogénico vs con testosterona" y "La cena con más proteína en 10 minutos" → `hormone-hacker/guiones/`.
3. Pulir las poses pendientes del kit.
4. Posible: pack `iart-ai/tiktok-video-skills` (ofrecido, sin respuesta).

## Repositorio
- `perotesanzfabio-bot/nuevo` es **público**: no subir datos personales (el PDF del análisis de tweets no se subió, solo un resumen).
- Commits en español.

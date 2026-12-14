# Kit de dibujo de Hormone Hacker

Todo lo que sale en los vídeos se dibuja con código (Canvas 2D), en el estilo de pictograma: fondo negro, monigote blanco macizo con **penacho espartano naranja**, objetos en gris y un solo color de acento.

![Hoja de estilo](hoja-de-estilo.png)

## Archivos
| Archivo | Qué es |
|---|---|
| `hh.js` | El kit: paleta, el Espartano con articulaciones y poses, objetos (`HH.P`) y gráficos (`HH.UI`) |
| `sheet.html` | Hoja de estilo con todas las piezas |
| `render-sheet.mjs` | Exporta la hoja a PNG: `node render-sheet.mjs [salida.png] [escala]` |
| `fonts/` | Montserrat (licencia OFL en `fonts/OFL.txt`) |

## Uso rápido
```js
HH.figure(ctx, { x: 540, y: 1500, H: 600, pose: 'bebiendo' });          // monigote apoyado en el suelo
HH.figure(ctx, { x, y, H, pose: HH.mixPose('de_pie', 'euforico', t) }); // animar entre dos poses (t de 0 a 1)
HH.P.cama(ctx, x, suelo, u); HH.P.mesilla(ctx, x, suelo, u, { hora: '3:00' });
HH.UI.subtitulo(ctx, [{ t: 'tu' }, { t: 'cortisol', acento: true }, { t: 'se' }, { t: 'dispara' }], 540, 1700);
```

## Poses
de_pie, andando, corriendo, sentado, sentado_movil, de_pie_movil, bebiendo, comiendo, pensando, estresado, cansado, euforico, sacando_musculo, curl, press, sentadilla, señalando, tumbado, tumbado_movil.

Cada pose son ángulos de tronco, cabeza, hombros, codos, caderas y rodillas. Para añadir una, se copia otra en `POSES` dentro de `hh.js` y se cambian los ángulos.

## Objetos y gráficos
- **Objetos:** cama, manta, mesilla con hora, ventana (sol/luna), puerta (abierta/cerrada), silla, mesa, reloj, móvil, huevo, huevo frito, filete, sartén, vaso de agua, café, mancuerna, barra, suplementos, sol, luna, cerebro con barra de carga, corazón, reloj de arena, foco de luz, ondas, notificación.
- **Gráficos:** medidor por bloques, nivel vertical con flecha, número grande, etiqueta, subtítulo con palabra clave en naranja, checklist, bocadillo de pensamiento, tachado, prohibido, hora.

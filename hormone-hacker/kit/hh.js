// Hormone Hacker · kit de dibujo
// Monigote pictograma blanco con penacho espartano, objetos en gris y gráficos,
// todo dibujado en Canvas 2D. Se carga con <script src="hh.js"></script> y queda en window.HH.
(function () {
  'use strict';

  // ---------- Paleta ----------
  const C = {
    bg: '#0A0A0A',        // fondo negro
    white: '#F2F2F2',     // monigote y textos
    farWhite: '#C9C9C9',  // brazo y pierna del fondo
    g1: '#262626',        // gris muy oscuro (sombras, cristales)
    g2: '#3E3E3E',        // gris oscuro (muebles)
    g3: '#5E5E5E',        // gris medio
    g4: '#8C8C8C',        // gris claro (bordes, detalles)
    g5: '#BDBDBD',        // gris muy claro
    accent: '#FF7A1A',    // naranja Hormone Hacker (penacho, horas, alertas)
    accentDark: '#B8500D',
    gold: '#E9B949',      // dorado (logros, yema)
    light: '#F1E7A6',     // luz cálida (sol, puerta abierta)
    meat: '#B5452A',
    water: '#8FB8D9',
  };
  const FONT = '"HHSans", Montserrat, "Helvetica Neue", Arial, sans-serif';

  // ---------- Utilidades ----------
  const rad = (d) => (d * Math.PI) / 180;
  // dirección de un ángulo: 0 = abajo, 90 = adelante (derecha), 180 = arriba, -90 = atrás
  const dir = (deg) => [Math.sin(rad(deg)), Math.cos(rad(deg))];
  const add = (p, v, l) => [p[0] + v[0] * l, p[1] + v[1] * l];
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = {
    linear: (t) => t,
    inOut: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    out: (t) => 1 - Math.pow(1 - t, 3),
    back: (t) => { const c = 1.7; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); },
  };

  function capsule(ctx, a, b, w, color, outline) {
    ctx.lineCap = 'round';
    if (outline) {
      ctx.strokeStyle = outline.color; ctx.lineWidth = w + outline.w * 2;
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
    }
    ctx.strokeStyle = color; ctx.lineWidth = w;
    ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
  }
  function limb(ctx, pts, w, color, outline) {
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    const path = () => { ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); };
    if (outline) { ctx.strokeStyle = outline.color; ctx.lineWidth = w + outline.w * 2; path(); ctx.stroke(); }
    ctx.strokeStyle = color; ctx.lineWidth = w; path(); ctx.stroke();
  }
  function poly(ctx, pts, color, outline) {
    ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])));
    if (outline) { ctx.lineJoin = 'round'; ctx.strokeStyle = outline.color; ctx.lineWidth = outline.w * 2; ctx.stroke(); }
    ctx.fillStyle = color; ctx.fill();
  }
  function disc(ctx, x, y, r, color, outline) {
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2);
    if (outline) { ctx.strokeStyle = outline.color; ctx.lineWidth = outline.w * 2; ctx.stroke(); }
    ctx.fillStyle = color; ctx.fill();
  }
  function rrect(ctx, x, y, w, h, r, fill, stroke, lw) {
    ctx.beginPath(); ctx.roundRect(x, y, w, h, r);
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 2; ctx.stroke(); }
  }
  function text(ctx, s, x, y, size, color, opts = {}) {
    ctx.font = `${opts.weight || 700} ${size}px ${FONT}`;
    ctx.fillStyle = color; ctx.textAlign = opts.align || 'center'; ctx.textBaseline = opts.base || 'middle';
    if (opts.spacing) ctx.letterSpacing = opts.spacing + 'px'; else ctx.letterSpacing = '0px';
    ctx.fillText(s, x, y);
    ctx.letterSpacing = '0px';
  }

  // ---------- Poses ----------
  // t: inclinación del tronco (+ adelante) · head: cabeza (+ mira abajo)
  // aN/eN: hombro y codo del brazo cercano · aF/eF: brazo del fondo (relativos al tronco; + adelante)
  // hN/kN, hF/kF: cadera (ángulo absoluto, 0 = vertical) y rodilla (negativa = se dobla hacia atrás)
  const POSES = {
    de_pie:        { t: 0,   head: 0,   aN: 6,   eN: 4,   aF: -6,  eF: 4,   hN: 3,   kN: 0,   hF: -3,  kF: 0 },
    andando:       { t: 4,   head: 0,   aN: 28,  eN: 22,  aF: -26, eF: 12,  hN: 24,  kN: -8,  hF: -20, kF: -30 },
    corriendo:     { t: 14,  head: -4,  aN: -50, eN: 95,  aF: 55,  eF: 85,  hN: 60,  kN: -60, hF: -30, kF: -70 },
    sentado:       { t: -4,  head: 0,   aN: 28,  eN: 52,  aF: 20,  eF: 50,  hN: 88,  kN: -88, hF: 84,  kF: -86, ground: 'hip' },
    sentado_movil: { t: 12,  head: 28,  aN: 22,  eN: 112, aF: 18,  eF: 100, hN: 88,  kN: -88, hF: 84,  kF: -86, ground: 'hip' },
    de_pie_movil:  { t: 4,   head: 26,  aN: 16,  eN: 112, aF: 10,  eF: 96,  hN: 3,   kN: 0,   hF: -3,  kF: 0 },
    bebiendo:      { t: -6,  head: -24, aN: 34,  eN: 140, aF: -6,  eF: 6,   hN: 3,   kN: 0,   hF: -3,  kF: 0 },
    comiendo:      { t: 6,   head: 8,   aN: 24,  eN: 128, aF: 14,  eF: 70,  hN: 3,   kN: 0,   hF: -3,  kF: 0 },
    pensando:      { t: 2,   head: -10, aN: 18,  eN: 150, aF: 16,  eF: 76,  hN: 3,   kN: 0,   hF: -3,  kF: 0 },
    estresado:     { t: 14,  head: 30,  aN: 140, eN: 140, aF: 128, eF: 140, hN: 6,   kN: -4,  hF: -4,  kF: -4 },
    cansado:       { t: 12,  head: 36,  aN: -2,  eN: 6,   aF: 8,   eF: 4,   hN: 8,   kN: -10, hF: -2,  kF: -8 },
    euforico:      { t: -4,  head: -14, aN: 142, eN: 14,  aF: 168, eF: 8,   hN: 8,   kN: 0,   hF: -8,  kF: 0 },
    sacando_musculo: { t: 0, head: 0,   aN: 92,  eN: 100, aF: -92, eF: -100, hN: 10, kN: 0,   hF: -10, kF: 0 },
    curl:          { t: 0,   head: 6,   aN: 8,   eN: 122, aF: -8,  eF: 6,   hN: 5,   kN: 0,   hF: -5,  kF: 0 },
    press:         { t: 0,   head: -8,  aN: 172, eN: 4,   aF: 168, eF: 4,   hN: 10,  kN: 0,   hF: -10, kF: 0 },
    sentadilla:    { t: 30,  head: -24, aN: 80,  eN: 0,   aF: 74,  eF: 0,   hN: 80,  kN: -120, hF: 74, kF: -116 },
    señalando:     { t: 0,   head: -4,  aN: 98,  eN: 0,   aF: -6,  eF: 8,   hN: 3,   kN: 0,   hF: -3,  kF: 0 },
    tumbado:       { t: -90, head: 0,   aN: 4,   eN: 0,   aF: -4,  eF: 0,   hN: 90,  kN: 0,   hF: 92,  kF: 0,  ground: 'hip' },
    tumbado_movil: { t: -90, head: 8,   aN: 70,  eN: 70,  aF: 0,   eF: 0,   hN: 90,  kN: 0,   hF: 94,  kF: -10, ground: 'hip' },
  };

  function pose(name) { return POSES[name]; }
  function mixPose(a, b, t) {
    const A = typeof a === 'string' ? POSES[a] : a, B = typeof b === 'string' ? POSES[b] : b;
    const o = {};
    for (const k of Object.keys(A)) o[k] = typeof A[k] === 'number' ? lerp(A[k], B[k] ?? A[k], t) : (t < 0.5 ? A[k] : B[k]);
    return o;
  }

  // ---------- El Espartano ----------
  // figure(ctx, {x, y, H, pose, facing, crest, ground}) → devuelve las articulaciones en coordenadas de pantalla
  function figure(ctx, o) {
    const H = o.H || 300, P = typeof o.pose === 'string' ? POSES[o.pose] : (o.pose || POSES.de_pie);
    const f = o.facing === -1 ? -1 : 1;
    const R = 0.092 * H, neck = 0.012 * H, torso = 0.285 * H, ua = 0.155 * H, fa = 0.15 * H, th = 0.23 * H, sh = 0.24 * H;
    const LW = 0.088 * H, TW = 0.19 * H, gap = Math.max(2, 0.01 * H);
    const OUT = { color: o.bg || C.bg, w: gap };

    // esqueleto local (mirando a la derecha, cadera en 0,0)
    const hip = [0, 0];
    const sho = add(hip, dir(180 - P.t), torso);
    const down = -P.t;
    const elbN = add(sho, dir(down + P.aN), ua), handN = add(elbN, dir(down + P.aN + P.eN), fa);
    const elbF = add(sho, dir(down + P.aF), ua), handF = add(elbF, dir(down + P.aF + P.eF), fa);
    const kneeN = add(hip, dir(P.hN), th), footN = add(kneeN, dir(P.hN + P.kN), sh);
    const kneeF = add(hip, dir(P.hF), th), footF = add(kneeF, dir(P.hF + P.kF), sh);
    const headA = P.t + P.head * 0.6;
    const head = add(sho, [Math.sin(rad(headA)), -Math.cos(rad(headA))], neck + R);

    // colocación en pantalla
    let ox = o.x, oy = o.y;
    if ((o.ground || P.ground || 'feet') === 'feet') {
      const low = Math.max(footN[1], footF[1], kneeN[1], kneeF[1]) + LW / 2;
      oy = o.y - low;
    }
    const T = (p) => [ox + p[0] * f, oy + p[1]];
    const J = { hip: T(hip), sho: T(sho), elbN: T(elbN), handN: T(handN), elbF: T(elbF), handF: T(handF),
      kneeN: T(kneeN), footN: T(footN), kneeF: T(kneeF), footF: T(footF), head: T(head), R, H, facing: f };

    const far = o.farColor || C.farWhite, near = o.color || C.white;
    // brazo y pierna del fondo
    limb(ctx, [J.hip, J.kneeF, J.footF], LW, far, OUT);
    limb(ctx, [J.sho, J.elbF, J.handF], LW, far, OUT);
    // tronco
    const tTop = add(sho, dir(-P.t), TW * 0.32), tBot = add(hip, dir(180 - P.t), TW * 0.2);
    capsule(ctx, T(tTop), T(tBot), TW, near, OUT);
    // pierna cercana
    limb(ctx, [J.hip, J.kneeN, J.footN], LW, near, OUT);
    // penacho + cabeza
    if (o.crest !== false) crest(ctx, J.head, R, rad(headA) * f, f, OUT, o.crestColor);
    disc(ctx, J.head[0], J.head[1], R, near, OUT);
    if (o.eyes) eyes(ctx, J.head, R, f, o.eyes);
    // brazo cercano
    limb(ctx, [J.sho, J.elbN, J.handN], LW, near, OUT);
    return J;
  }

  function crest(ctx, c, R, ang, f, OUT, color) {
    ctx.save(); ctx.translate(c[0], c[1]); ctx.rotate(ang); ctx.scale(f, 1); ctx.rotate(rad(-14));
    const cy = -0.72 * R, rx = 1.22 * R, ry = 1.0 * R;
    ctx.beginPath(); ctx.ellipse(-0.12 * R, cy, rx, ry, 0, Math.PI, Math.PI * 2); ctx.closePath();
    ctx.lineJoin = 'round'; ctx.strokeStyle = OUT.color; ctx.lineWidth = OUT.w * 2; ctx.stroke();
    ctx.fillStyle = color || C.accent; ctx.fill();
    // plumas
    ctx.strokeStyle = C.accentDark; ctx.lineWidth = Math.max(1.5, R * 0.07); ctx.lineCap = 'round';
    for (let i = 1; i <= 5; i++) {
      const a = Math.PI + (i / 6) * Math.PI;
      const x0 = -0.12 * R + Math.cos(a) * rx * 0.55, y0 = cy + Math.sin(a) * ry * 0.55;
      const x1 = -0.12 * R + Math.cos(a) * rx * 0.92, y1 = cy + Math.sin(a) * ry * 0.92;
      ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    }
    ctx.restore();
  }

  // ojos opcionales: 'abiertos' (como platos), 'cerrados'
  function eyes(ctx, c, R, f, kind) {
    const ex = c[0] + 0.42 * R * f, ey = c[1] - 0.05 * R;
    if (kind === 'cerrados') {
      ctx.strokeStyle = C.bg; ctx.lineWidth = R * 0.12; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(ex - 0.18 * R, ey); ctx.lineTo(ex + 0.18 * R, ey); ctx.stroke();
    } else {
      disc(ctx, ex, ey, 0.24 * R, C.bg); disc(ctx, ex + 0.06 * R * f, ey, 0.1 * R, C.white);
    }
  }

  // ---------- Objetos (u = unidad: 1 con un monigote de 300 px) ----------
  const P = {};
  P.suelo = (ctx, x0, x1, y, u = 1) => { ctx.fillStyle = C.g3; ctx.fillRect(x0, y, x1 - x0, Math.max(2, 2 * u)); };

  P.cama = (ctx, x, y, u = 1, o = {}) => { // x = cabecero, y = suelo, hacia la derecha
    const w = (o.w || 300) * u;
    rrect(ctx, x, y - 150 * u, 22 * u, 150 * u, 6 * u, C.g3);                 // cabecero
    rrect(ctx, x + w - 16 * u, y - 80 * u, 16 * u, 80 * u, 5 * u, C.g3);      // piecero
    rrect(ctx, x + 10 * u, y - 82 * u, w - 16 * u, 26 * u, 4 * u, C.g2);      // somier
    rrect(ctx, x + 18 * u, y - 108 * u, w - 32 * u, 30 * u, 10 * u, C.g4);    // colchón
    rrect(ctx, x + 26 * u, y - 128 * u, 70 * u, 24 * u, 12 * u, C.g5);       // almohada
    return { top: y - 108 * u, headX: x + 60 * u };
  };
  P.manta = (ctx, x, y, w, u = 1) => { rrect(ctx, x, y, w, 30 * u, 12 * u, C.g4); rrect(ctx, x, y, w, 8 * u, 4 * u, C.g5); };

  P.mesilla = (ctx, x, y, u = 1, o = {}) => { // x = centro
    rrect(ctx, x - 50 * u, y - 100 * u, 100 * u, 100 * u, 6 * u, C.g2);
    rrect(ctx, x - 40 * u, y - 80 * u, 80 * u, 26 * u, 4 * u, C.g3);
    ctx.fillStyle = C.g4; ctx.fillRect(x - 14 * u, y - 68 * u, 28 * u, 4 * u);
    if (o.hora) { rrect(ctx, x - 40 * u, y - 132 * u, 80 * u, 32 * u, 5 * u, C.g1, C.g3, 2 * u); text(ctx, o.hora, x, y - 115 * u, 21 * u, C.accent, { weight: 800 }); }
  };

  P.ventana = (ctx, x, y, w, h, u = 1, o = {}) => { // modo: 'sol' | 'luna' | 'noche'
    rrect(ctx, x, y, w, h, 6 * u, C.g1, C.g4, 5 * u);
    ctx.save(); ctx.beginPath(); ctx.rect(x + 4 * u, y + 4 * u, w - 8 * u, h - 8 * u); ctx.clip();
    if (o.modo === 'sol') {
      const cx = x + w / 2, cy = y + h * 0.82;
      disc(ctx, cx, cy, w * 0.2, C.light);
      ctx.strokeStyle = C.light; ctx.lineWidth = 4 * u; ctx.lineCap = 'round';
      for (let i = 0; i < 7; i++) { const a = Math.PI + (i / 6) * Math.PI, r0 = w * 0.27, r1 = w * 0.36;
        ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0); ctx.lineTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); ctx.stroke(); }
    } else if (o.modo === 'luna') {
      disc(ctx, x + w * 0.62, y + h * 0.32, w * 0.15, C.g5); disc(ctx, x + w * 0.69, y + h * 0.27, w * 0.13, C.g1);
    }
    ctx.restore();
    ctx.fillStyle = C.g4; ctx.fillRect(x + w / 2 - 2.5 * u, y, 5 * u, h); ctx.fillRect(x, y + h / 2 - 2.5 * u, w, 5 * u);
  };

  P.puerta = (ctx, x, y, u = 1, o = {}) => { // x = izquierda, y = suelo
    const w = 110 * u, h = 230 * u;
    rrect(ctx, x, y - h, w, h, 4 * u, o.abierta ? C.light : C.g2, C.g4, 5 * u);
    if (o.abierta) poly(ctx, [[x, y - h], [x + 30 * u, y - h + 14 * u], [x + 30 * u, y - 6 * u], [x, y]], C.g3);
    else disc(ctx, x + w - 18 * u, y - h / 2, 6 * u, C.g4);
  };

  P.silla = (ctx, x, y, u = 1) => { // x = centro del asiento
    capsule(ctx, [x - 55 * u, y - 175 * u], [x - 55 * u, y], 12 * u, C.g3);
    rrect(ctx, x - 62 * u, y - 96 * u, 120 * u, 14 * u, 5 * u, C.g3);
    capsule(ctx, [x + 50 * u, y - 86 * u], [x + 50 * u, y], 10 * u, C.g3);
    return { seat: y - 96 * u };
  };

  P.mesa = (ctx, x, y, u = 1, o = {}) => { const w = (o.w || 180) * u;
    rrect(ctx, x, y - 130 * u, w, 12 * u, 4 * u, C.g4);
    capsule(ctx, [x + 14 * u, y - 122 * u], [x + 14 * u, y], 8 * u, C.g3); capsule(ctx, [x + w - 14 * u, y - 122 * u], [x + w - 14 * u, y], 8 * u, C.g3);
    return { top: y - 130 * u };
  };

  P.reloj = (ctx, x, y, r, u = 1, o = {}) => { // reloj de pared analógico; o.h, o.m
    disc(ctx, x, y, r, C.g1); ctx.strokeStyle = C.g4; ctx.lineWidth = 5 * u; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.stroke();
    for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; ctx.fillStyle = C.g4;
      ctx.beginPath(); ctx.arc(x + Math.cos(a) * r * 0.8, y + Math.sin(a) * r * 0.8, 2.5 * u, 0, Math.PI * 2); ctx.fill(); }
    const hA = ((o.h || 3) % 12 + (o.m || 0) / 60) / 12 * Math.PI * 2 - Math.PI / 2, mA = (o.m || 0) / 60 * Math.PI * 2 - Math.PI / 2;
    capsule(ctx, [x, y], [x + Math.cos(hA) * r * 0.5, y + Math.sin(hA) * r * 0.5], 6 * u, C.white);
    capsule(ctx, [x, y], [x + Math.cos(mA) * r * 0.72, y + Math.sin(mA) * r * 0.72], 4 * u, C.accent);
    disc(ctx, x, y, 5 * u, C.white);
  };

  P.movil = (ctx, x, y, u = 1, o = {}) => { // centro
    ctx.save(); ctx.translate(x, y); ctx.rotate(rad(o.rot || 0));
    if (o.brillo) { const g = ctx.createRadialGradient(0, 0, 4 * u, 0, 0, 70 * u); g.addColorStop(0, 'rgba(255,255,255,0.35)'); g.addColorStop(1, 'rgba(255,255,255,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 70 * u, 0, Math.PI * 2); ctx.fill(); }
    rrect(ctx, -11 * u, -19 * u, 22 * u, 38 * u, 5 * u, C.g1, C.white, 3.5 * u);
    rrect(ctx, -7 * u, -14 * u, 14 * u, 26 * u, 2 * u, o.brillo ? C.g5 : C.g3);
    if (o.aviso) disc(ctx, 9 * u, -18 * u, 6 * u, C.accent);
    ctx.restore();
  };

  P.huevo = (ctx, x, y, u = 1, o = {}) => {
    if (o.frito) { ctx.fillStyle = C.white; ctx.beginPath(); ctx.ellipse(x, y, 46 * u, 32 * u, 0, 0, Math.PI * 2); ctx.fill(); disc(ctx, x + 6 * u, y - 4 * u, 15 * u, C.gold); return; }
    ctx.fillStyle = C.white; ctx.beginPath(); ctx.ellipse(x, y, 26 * u, 34 * u, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.beginPath(); ctx.ellipse(x + 8 * u, y + 6 * u, 14 * u, 22 * u, 0, 0, Math.PI * 2); ctx.fill();
  };

  P.filete = (ctx, x, y, u = 1) => {
    ctx.fillStyle = C.meat; ctx.beginPath();
    ctx.moveTo(x - 60 * u, y - 10 * u); ctx.bezierCurveTo(x - 60 * u, y - 45 * u, x + 10 * u, y - 50 * u, x + 50 * u, y - 30 * u);
    ctx.bezierCurveTo(x + 75 * u, y - 15 * u, x + 60 * u, y + 30 * u, x + 10 * u, y + 30 * u);
    ctx.bezierCurveTo(x - 30 * u, y + 30 * u, x - 60 * u, y + 20 * u, x - 60 * u, y - 10 * u); ctx.fill();
    ctx.strokeStyle = C.g5; ctx.lineWidth = 6 * u; ctx.beginPath(); ctx.moveTo(x - 50 * u, y - 14 * u); ctx.bezierCurveTo(x - 45 * u, y - 38 * u, x + 10 * u, y - 42 * u, x + 44 * u, y - 24 * u); ctx.stroke();
    ctx.strokeStyle = 'rgba(0,0,0,0.35)'; ctx.lineWidth = 4 * u;
    for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.moveTo(x - 30 * u + i * 26 * u, y - 18 * u); ctx.lineTo(x - 10 * u + i * 26 * u, y + 18 * u); ctx.stroke(); }
  };

  P.sarten = (ctx, x, y, u = 1) => {
    capsule(ctx, [x + 70 * u, y], [x + 160 * u, y - 10 * u], 14 * u, C.g3);
    ctx.fillStyle = C.g2; ctx.beginPath(); ctx.ellipse(x, y, 80 * u, 22 * u, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = C.g1; ctx.beginPath(); ctx.ellipse(x, y - 4 * u, 66 * u, 15 * u, 0, 0, Math.PI * 2); ctx.fill();
  };

  P.vaso = (ctx, x, y, u = 1, o = {}) => { // y = base
    const lvl = o.nivel ?? 0.7;
    poly(ctx, [[x - 22 * u, y - 70 * u], [x + 22 * u, y - 70 * u], [x + 17 * u, y], [x - 17 * u, y]], 'rgba(255,255,255,0.12)');
    poly(ctx, [[x - 22 * u + 5 * u * (1 - lvl), y - 70 * u * lvl], [x + 22 * u - 5 * u * (1 - lvl), y - 70 * u * lvl], [x + 17 * u, y], [x - 17 * u, y]], C.water);
    ctx.strokeStyle = C.g5; ctx.lineWidth = 3 * u; ctx.beginPath(); ctx.moveTo(x - 22 * u, y - 70 * u); ctx.lineTo(x - 17 * u, y); ctx.lineTo(x + 17 * u, y); ctx.lineTo(x + 22 * u, y - 70 * u); ctx.stroke();
  };

  P.cafe = (ctx, x, y, u = 1, o = {}) => {
    rrect(ctx, x - 28 * u, y - 52 * u, 56 * u, 52 * u, 8 * u, C.g5);
    ctx.strokeStyle = C.g5; ctx.lineWidth = 7 * u; ctx.beginPath(); ctx.arc(x + 30 * u, y - 28 * u, 13 * u, -Math.PI / 2, Math.PI / 2); ctx.stroke();
    if (o.humo !== false) { ctx.strokeStyle = C.g4; ctx.lineWidth = 4 * u; ctx.lineCap = 'round';
      for (let i = -1; i <= 1; i++) { ctx.beginPath(); ctx.moveTo(x + i * 14 * u, y - 62 * u); ctx.bezierCurveTo(x + i * 14 * u - 8 * u, y - 76 * u, x + i * 14 * u + 8 * u, y - 86 * u, x + i * 14 * u, y - 100 * u); ctx.stroke(); } }
  };

  P.mancuerna = (ctx, x, y, u = 1, o = {}) => { // centro
    ctx.save(); ctx.translate(x, y); ctx.rotate(rad(o.rot || 0));
    capsule(ctx, [-34 * u, 0], [34 * u, 0], 9 * u, C.g4);
    rrect(ctx, -46 * u, -24 * u, 16 * u, 48 * u, 4 * u, C.g5); rrect(ctx, 30 * u, -24 * u, 16 * u, 48 * u, 4 * u, C.g5);
    ctx.restore();
  };

  P.barra = (ctx, x, y, u = 1, o = {}) => { // centro
    const w = (o.w || 300) * u; capsule(ctx, [x - w / 2, y], [x + w / 2, y], 8 * u, C.g4);
    for (const s of [-1, 1]) { rrect(ctx, x + s * (w / 2 - 40 * u) - 9 * u, y - 46 * u, 18 * u, 92 * u, 5 * u, C.g5); rrect(ctx, x + s * (w / 2 - 62 * u) - 7 * u, y - 36 * u, 14 * u, 72 * u, 4 * u, C.g4); }
  };

  P.pastillas = (ctx, x, y, u = 1) => { // y = base del bote
    rrect(ctx, x - 26 * u, y - 70 * u, 52 * u, 70 * u, 8 * u, C.g5); rrect(ctx, x - 29 * u, y - 86 * u, 58 * u, 18 * u, 5 * u, C.accent);
    rrect(ctx, x - 18 * u, y - 52 * u, 36 * u, 28 * u, 4 * u, C.g3);
    for (const [dx, a] of [[50, 20], [76, -30], [62, 70]]) { ctx.save(); ctx.translate(x + dx * u, y - 8 * u); ctx.rotate(rad(a));
      rrect(ctx, -12 * u, -6 * u, 24 * u, 12 * u, 6 * u, C.white); ctx.fillStyle = C.accent; ctx.beginPath(); ctx.roundRect(0, -6 * u, 12 * u, 12 * u, [0, 6 * u, 6 * u, 0]); ctx.fill(); ctx.restore(); }
  };

  P.sol = (ctx, x, y, r, u = 1) => {
    disc(ctx, x, y, r, C.light); ctx.strokeStyle = C.light; ctx.lineWidth = 6 * u; ctx.lineCap = 'round';
    for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; ctx.beginPath(); ctx.moveTo(x + Math.cos(a) * r * 1.3, y + Math.sin(a) * r * 1.3); ctx.lineTo(x + Math.cos(a) * r * 1.6, y + Math.sin(a) * r * 1.6); ctx.stroke(); }
  };
  P.luna = (ctx, x, y, r) => { disc(ctx, x, y, r, C.g5); disc(ctx, x + r * 0.45, y - r * 0.3, r * 0.85, C.bg); };

  P.cerebro = (ctx, x, y, r, u = 1, o = {}) => { // cabeza de perfil con cerebro (como en las referencias)
    disc(ctx, x, y, r, C.white); rrect(ctx, x - r * 0.45, y + r * 0.6, r * 0.9, r * 0.9, r * 0.25, C.white);
    const br = r * 0.62; ctx.save(); ctx.translate(x, y - r * 0.05);
    ctx.strokeStyle = C.g2; ctx.lineWidth = 4 * u; ctx.beginPath(); ctx.ellipse(-br * 0.2, 0, br * 0.62, br * 0.55, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(br * 0.22, 0, br * 0.62, br * 0.55, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-br * 0.3, -br * 0.2); ctx.bezierCurveTo(-br * 0.1, 0, -br * 0.4, br * 0.2, -br * 0.15, br * 0.35); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(br * 0.35, -br * 0.25); ctx.bezierCurveTo(br * 0.15, -br * 0.05, br * 0.45, br * 0.15, br * 0.2, br * 0.35); ctx.stroke();
    ctx.restore();
    if (o.carga != null) { // barra "ARRANCANDO… x%"
      const w = r * 1.6, bx = x - w / 2, by = y - r - 70 * u;
      text(ctx, o.texto || `ARRANCANDO… ${Math.round(o.carga * 100)}%`, x, by - 22 * u, 22 * u, C.white, { weight: 700 });
      rrect(ctx, bx, by, w, 18 * u, 9 * u, null, C.white, 3 * u); rrect(ctx, bx + 4 * u, by + 4 * u, Math.max(10 * u, (w - 8 * u) * o.carga), 10 * u, 5 * u, C.white);
    }
  };

  P.corazon = (ctx, x, y, s, color = C.accent) => {
    ctx.fillStyle = color; ctx.beginPath(); ctx.moveTo(x, y + s * 0.35);
    ctx.bezierCurveTo(x - s * 1.1, y - s * 0.35, x - s * 0.45, y - s * 1.05, x, y - s * 0.45);
    ctx.bezierCurveTo(x + s * 0.45, y - s * 1.05, x + s * 1.1, y - s * 0.35, x, y + s * 0.35); ctx.fill();
  };

  P.reloj_arena = (ctx, x, y, u = 1, o = {}) => { // centro
    const p = o.progreso ?? 0.4;
    rrect(ctx, x - 40 * u, y - 70 * u, 80 * u, 9 * u, 3 * u, C.g5); rrect(ctx, x - 40 * u, y + 61 * u, 80 * u, 9 * u, 3 * u, C.g5);
    ctx.strokeStyle = C.g5; ctx.lineWidth = 4 * u; ctx.beginPath();
    ctx.moveTo(x - 30 * u, y - 61 * u); ctx.lineTo(x - 4 * u, y); ctx.lineTo(x - 30 * u, y + 61 * u); ctx.moveTo(x + 30 * u, y - 61 * u); ctx.lineTo(x + 4 * u, y); ctx.lineTo(x + 30 * u, y + 61 * u); ctx.stroke();
    const top = (1 - p) * 0.8, bot = p * 0.8;
    poly(ctx, [[x - 28 * u * top, y - 4 * u - 52 * u * top], [x + 28 * u * top, y - 4 * u - 52 * u * top], [x, y - 3 * u]], C.light);
    poly(ctx, [[x - 26 * u, y + 58 * u], [x + 26 * u, y + 58 * u], [x + 26 * u * (1 - bot * 0.6), y + 58 * u - 50 * u * bot], [x - 26 * u * (1 - bot * 0.6), y + 58 * u - 50 * u * bot]], C.light);
  };

  P.foco = (ctx, x, y, u = 1, o = {}) => { // cono de luz desde arriba hasta y
    const top = o.top ?? 0, w = (o.w || 150) * u;
    const g = ctx.createLinearGradient(0, top, 0, y); g.addColorStop(0, 'rgba(255,255,255,0.35)'); g.addColorStop(1, 'rgba(255,255,255,0.05)');
    poly(ctx, [[x - 16 * u, top], [x + 16 * u, top], [x + w / 2, y], [x - w / 2, y]], g);
    ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.beginPath(); ctx.ellipse(x, y, w / 2, 10 * u, 0, 0, Math.PI * 2); ctx.fill();
    rrect(ctx, x - 26 * u, top - 4 * u, 52 * u, 8 * u, 4 * u, C.white);
  };

  P.ondas = (ctx, x, y, r, u = 1, o = {}) => { // ondas concéntricas temblorosas (ruido, estrés)
    const n = o.n || 6, ph = o.fase || 0;
    for (let i = 1; i <= n; i++) {
      const rr = r * (i / n); ctx.strokeStyle = `rgba(255,255,255,${0.55 - i * 0.06})`; ctx.lineWidth = 2 * u; ctx.beginPath();
      for (let k = 0; k <= 80; k++) { const a = (k / 80) * Math.PI * 2, wob = 1 + 0.06 * Math.sin(a * 9 + ph + i);
        const px = x + Math.cos(a) * rr * wob, py = y + Math.sin(a) * rr * wob; k ? ctx.lineTo(px, py) : ctx.moveTo(px, py); }
      ctx.stroke();
    }
  };

  P.campana = (ctx, x, y, s, o = {}) => { // notificación
    ctx.fillStyle = C.white; ctx.beginPath(); ctx.moveTo(x - s, y + s * 0.6);
    ctx.quadraticCurveTo(x - s * 0.8, y - s * 0.9, x, y - s); ctx.quadraticCurveTo(x + s * 0.8, y - s * 0.9, x + s, y + s * 0.6); ctx.closePath(); ctx.fill();
    disc(ctx, x, y + s * 0.8, s * 0.25, C.white); if (o.aviso !== false) disc(ctx, x + s * 0.8, y - s * 0.7, s * 0.32, C.accent);
  };

  // ---------- Gráficos (UI) ----------
  const UI = {};
  UI.medidor = (ctx, x, y, w, valor, u = 1, o = {}) => { // barra por bloques con etiqueta encima
    const n = o.bloques || 6, gap = 6 * u, bw = (w - gap * (n - 1)) / n, h = o.h || 22 * u;
    if (o.etiqueta) text(ctx, o.etiqueta, x + w / 2, y - 22 * u, 20 * u, C.white, { weight: 700, spacing: 1 });
    for (let i = 0; i < n; i++) { const on = (i + 0.5) / n <= valor;
      rrect(ctx, x + i * (bw + gap), y, bw, h, 3 * u, on ? (o.color || C.white) : null, on ? null : C.g4, 2.5 * u); }
  };
  UI.nivel = (ctx, x, y, h, valor, u = 1, o = {}) => { // termómetro vertical (testosterona, cortisol…)
    const w = 34 * u; rrect(ctx, x - w / 2, y - h, w, h, w / 2, C.g1, C.g4, 3 * u);
    const fh = Math.max(w, h * valor); rrect(ctx, x - w / 2 + 5 * u, y - fh + 5 * u, w - 10 * u, fh - 10 * u, (w - 10 * u) / 2, o.color || C.accent);
    if (o.etiqueta) text(ctx, o.etiqueta, x, y + 26 * u, 18 * u, C.white, { weight: 700, spacing: 1 });
    if (o.flecha) { const ay = y - h - 26 * u, d = o.flecha === 'arriba' ? -1 : 1; ctx.fillStyle = o.color || C.accent;
      poly(ctx, [[x, ay + d * 14 * u], [x - 14 * u, ay - d * 8 * u], [x + 14 * u, ay - d * 8 * u]], o.color || C.accent); }
  };
  UI.numero = (ctx, s, x, y, u = 1, o = {}) => text(ctx, s, x, y, (o.size || 120) * u, o.color || C.white, { weight: 800 });
  UI.etiqueta = (ctx, s, x, y, u = 1, o = {}) => text(ctx, s.toUpperCase(), x, y, (o.size || 22) * u, o.color || C.white, { weight: 700, spacing: 1.5 });
  UI.subtitulo = (ctx, palabras, x, y, u = 1, o = {}) => { // palabras: [{t:'TU', acento:false}, …]
    ctx.font = `800 ${(o.size || 54) * u}px ${FONT}`; const sp = ctx.measureText(' ').width;
    const ws = palabras.map((p) => ({ ...p, w: ctx.measureText(p.t.toUpperCase()).width }));
    let total = ws.reduce((s, p) => s + p.w, 0) + sp * (ws.length - 1), cx = x - total / 2;
    for (const p of ws) { text(ctx, p.t.toUpperCase(), cx, y, (o.size || 54) * u, p.acento ? C.accent : C.white, { weight: 800, align: 'left' }); cx += p.w + sp; }
  };
  UI.checklist = (ctx, items, x, y, u = 1) => { // items: [{t, ok}]
    ctx.font = `700 ${16 * u}px ${FONT}`; let cx = x;
    const ws = items.map((it) => ctx.measureText(it.t.toUpperCase()).width + 44 * u); const total = ws.reduce((a, b) => a + b, 0) + 8 * u * (items.length - 1); cx = x - total / 2;
    items.forEach((it, i) => { rrect(ctx, cx, y - 15 * u, ws[i], 30 * u, 15 * u, it.ok ? C.g2 : null, it.ok ? C.white : C.g3, 2 * u);
      disc(ctx, cx + 16 * u, y, 8 * u, it.ok ? C.accent : null); if (!it.ok) { ctx.strokeStyle = C.g4; ctx.lineWidth = 2 * u; ctx.beginPath(); ctx.arc(cx + 16 * u, y, 8 * u, 0, Math.PI * 2); ctx.stroke(); }
      text(ctx, it.t.toUpperCase(), cx + 30 * u, y + 1 * u, 16 * u, it.ok ? C.white : C.g4, { align: 'left' }); cx += ws[i] + 8 * u; });
  };
  UI.bocadillo = (ctx, x, y, r, contenido, u = 1) => { // pensamiento
    disc(ctx, x, y, r, C.bg, { color: C.white, w: 2 * u }); disc(ctx, x - r * 0.75, y + r * 1.05, r * 0.16, C.bg, { color: C.white, w: 2 * u }); disc(ctx, x - r * 0.95, y + r * 1.35, r * 0.09, C.white);
    text(ctx, contenido, x, y + 4 * u, r * 0.9, C.white, { weight: 800 });
  };
  UI.tachado = (ctx, x0, x1, y, u = 1) => { ctx.strokeStyle = C.accent; ctx.lineWidth = 6 * u; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y - 4 * u); ctx.stroke(); };
  UI.prohibido = (ctx, x, y, r, u = 1) => { ctx.strokeStyle = C.accent; ctx.lineWidth = 7 * u; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x - r * 0.7, y - r * 0.7); ctx.lineTo(x + r * 0.7, y + r * 0.7); ctx.stroke(); };
  UI.hora = (ctx, s, x, y, u = 1, o = {}) => text(ctx, s, x, y, (o.size || 64) * u, o.color || C.white, { weight: 700 });

  window.HH = { C, FONT, POSES, pose, mixPose, figure, P, UI, ease, lerp, text, rrect, disc, capsule };
})();

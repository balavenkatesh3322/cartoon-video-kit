// Canvas textures for "The $100,000 Check Made Out to a Company That Didn't Exist".
// Blender loads each as data/tex/<name>.png (signs unlit, surfaces tiled). Painted, slightly weathered, ink-edged: never a flat clean rectangle.
const C = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
const rnd = (s) => () => (s = (s * 16807) % 2147483647) / 2147483647;
const INK = '#2b1f1c';
const grain = (g, w, h, col, n, seed = 7, a = 0.08) => { const r = rnd(seed); g.globalAlpha = a; g.fillStyle = col; for (let i = 0; i < n; i++) g.fillRect(r() * w, r() * h, 1 + r() * 3, 1 + r() * 3); g.globalAlpha = 1; };
const board = (g, w, h, bg, edge = INK, lw = 14, rad = 26) => { g.fillStyle = bg; g.beginPath(); g.roundRect(lw / 2, lw / 2, w - lw, h - lw, rad); g.fill(); g.lineWidth = lw; g.strokeStyle = edge; g.stroke(); grain(g, w, h, '#000', 900, 3, 0.05); };
const txt = (g, s, x, y, size, col, font = 'Georgia, serif', weight = '900', align = 'center', stroke = null, sw = 0) => {
  g.font = `${weight} ${size}px ${font}`; g.textAlign = align; g.textBaseline = 'middle';
  if (stroke) { g.lineWidth = sw; g.strokeStyle = stroke; g.lineJoin = 'round'; g.strokeText(s, x, y); } g.fillStyle = col; g.fillText(s, x, y); };
const fit = (g, s, maxW, size, font = 'Georgia, serif', weight = '900') => { let k = size; g.font = `${weight} ${k}px ${font}`; while (g.measureText(s).width > maxW && k > 10) { k -= 2; g.font = `${weight} ${k}px ${font}`; } return k; };
const sign = (lines, bg, fg, w = 1024, h = 320, edge = INK, font = 'Georgia, serif') => C(w, h, (g) => { board(g, w, h, bg, edge);
  const n = lines.length; lines.forEach((s, i) => { const k = fit(g, s, w - 90, (h - 60) / n * 0.78, font); txt(g, s, w / 2, 30 + (h - 60) * (i + 0.5) / n, k, fg, font); }); });

export const TEXTURES = {
  // ---------- the hero prop ----------
  check: () => C(1400, 600, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#e3f2d9'); gr.addColorStop(1, '#cfe6c4'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.globalAlpha = 0.12; for (let i = 0; i < 40; i++) { g.strokeStyle = '#2f6b3a'; g.beginPath(); g.arc(w / 2, h * 1.6, 200 + i * 22, 0, 7); g.stroke(); } g.globalAlpha = 1;
    g.lineWidth = 14; g.strokeStyle = '#2f6b3a'; g.strokeRect(14, 14, w - 28, h - 28); g.lineWidth = 3; g.strokeRect(34, 34, w - 68, h - 68);
    txt(g, 'BANK OF THE PENINSULA', 70, 92, 40, '#2f6b3a', 'Georgia, serif', '700', 'left');
    txt(g, 'No. 0001', w - 70, 92, 38, '#2f6b3a', 'Georgia, serif', '700', 'right');
    txt(g, 'August 1998', w - 70, 160, 40, INK, '"Comic Sans MS", cursive', '700', 'right');
    txt(g, 'PAY TO THE', 70, 250, 30, '#2f6b3a', 'Georgia, serif', '700', 'left'); txt(g, 'ORDER OF', 70, 290, 30, '#2f6b3a', 'Georgia, serif', '700', 'left');
    txt(g, 'Google Inc.', 300, 272, 92, '#1d3fa0', '"Comic Sans MS", cursive', '700', 'left'); g.fillStyle = '#2f6b3a'; g.fillRect(290, 318, 720, 4);
    g.fillStyle = '#fff'; g.fillRect(1060, 222, 280, 96); g.lineWidth = 5; g.strokeStyle = '#2f6b3a'; g.strokeRect(1060, 222, 280, 96);
    txt(g, '$100,000.00', 1200, 272, 56, '#1d3fa0', '"Comic Sans MS", cursive', '700');
    txt(g, 'One hundred thousand and 00/100', 90, 392, 46, '#1d3fa0', '"Comic Sans MS", cursive', '700', 'left'); g.fillRect(80, 424, 1000, 3);
    txt(g, 'DOLLARS', 1110, 404, 34, '#2f6b3a', 'Georgia, serif', '700', 'left');
    txt(g, 'MEMO  a search engine', 70, 520, 34, '#2f6b3a', 'Georgia, serif', '700', 'left');
    g.save(); g.translate(1050, 505); g.rotate(-0.08); txt(g, 'Andy B.', 0, 0, 70, '#1d3fa0', '"Brush Script MT", cursive', '700', 'left'); g.restore(); g.fillStyle = '#2f6b3a'; g.fillRect(960, 540, 380, 3);
    grain(g, w, h, '#355b2e', 3000, 9, 0.06);
  }),
  stamp_void: () => C(512, 256, (g, w, h) => { g.translate(w / 2, h / 2); g.rotate(-0.12); g.lineWidth = 16; g.strokeStyle = '#d23a2e'; g.strokeRect(-220, -90, 440, 180);
    txt(g, 'NO SUCH', 0, -32, 62, '#d23a2e', 'Impact, sans-serif'); txt(g, 'COMPANY', 0, 40, 62, '#d23a2e', 'Impact, sans-serif'); }),
  stamp_inc: () => C(512, 512, (g, w, h) => { g.translate(w / 2, h / 2); g.lineWidth = 18; g.strokeStyle = '#2b7a3a'; g.beginPath(); g.arc(0, 0, 220, 0, 7); g.stroke(); g.lineWidth = 6; g.beginPath(); g.arc(0, 0, 182, 0, 7); g.stroke();
    txt(g, 'GOOGLE INC.', 0, -54, 58, '#2b7a3a', 'Impact, sans-serif'); txt(g, 'INCORPORATED', 0, 22, 46, '#2b7a3a', 'Impact, sans-serif'); txt(g, 'SEPT 1998', 0, 88, 40, '#2b7a3a', 'Impact, sans-serif'); }),

  // ---------- signs (3-6 per video, each carries a joke or a fact) ----------
  sign_bedroom: () => sign(['THIS IS A BEDROOM', '(allegedly)'], '#f4ecd2', '#8c1d2c', 1024, 360),
  sign_expo: () => sign(['SEARCH ENGINE EXPO 1998', '20 ENGINES · 0 NEEDED'], '#2e3a5c', '#f2c14e', 1600, 360, '#f2c14e'),
  sign_findo: () => sign(['FINDO!'], '#e2453c', '#fff', 768, 256),
  sign_seekr: () => sign(['SEEKR'], '#3f8f6f', '#fff', 768, 256),
  sign_lookup: () => sign(['LOOK-IT-UP'], '#8a3fd1', '#fff', 768, 256),
  sign_engine20: () => sign(['ENGINE #20'], '#f2b733', INK, 768, 256),
  sign_librarian: () => sign(['ASK A LIBRARIAN', 'since 1883'], '#c0557a', '#fff7e6', 1024, 360),
  sign_bank: () => sign(['BANK OF THE PENINSULA', 'EST. 1891'], '#1f4a3a', '#f2d27a', 1600, 330, '#f2d27a'),
  sign_teller: () => sign(['NO COMPANY?', 'NO CASH.'], '#f6efe0', '#b8282b', 768, 360),
  sign_calendar: () => C(512, 640, (g, w, h) => { board(g, w, h, '#fbf6e8', INK, 10, 12); g.fillStyle = '#d23a2e'; g.fillRect(10, 10, w - 20, 140);
    txt(g, 'SEPT', w / 2, 82, 96, '#fff', 'Impact, sans-serif'); txt(g, '1998', w / 2, 260, 150, INK, 'Impact, sans-serif');
    for (let i = 0; i < 4; i++) for (let j = 0; j < 7; j++) { const x = 46 + j * 66, y = 380 + i * 62; g.strokeStyle = '#c9bfa8'; g.lineWidth = 2; g.strokeRect(x - 26, y - 24, 56, 50); if ((i * 7 + j) < 20) txt(g, 'X', x + 2, y + 2, 40, '#d23a2e', 'Impact, sans-serif'); } }),
  flag_seed: () => sign(['SEED', '$100K'], '#f6efe0', '#2f6b3a', 512, 380),
  flag_seriesA: () => sign(['SERIES A', '$25 MILLION'], '#f6efe0', '#1d3fa0', 768, 380),
  flag_billion: () => sign(['$1,000,000,000+'], '#f2c14e', INK, 1024, 256),
  sign_mailbox: () => sign(['No. 8'], '#f6efe0', INK, 256, 128),
  sign_parking: () => sign(['INVESTOR', 'PARKING ONLY'], '#2a6fd1', '#fff', 512, 380),
  sign_pizza: () => sign(['FOUNDERS', 'PIZZA CO.', 'slices for sale'], '#b8282b', '#fff3d6', 900, 520),

  // ---------- screens & small prints ----------
  screen_search: () => C(512, 384, (g, w, h) => { g.fillStyle = '#f4f7fb'; g.fillRect(0, 0, w, h); g.fillStyle = '#c6cfdb'; g.fillRect(0, 0, w, 34);
    for (const [i, c] of ['#e2453c', '#f2b733', '#56d46a'].entries()) { g.fillStyle = c; g.beginPath(); g.arc(20 + i * 22, 17, 7, 0, 7); g.fill(); }
    txt(g, 'BackRub?', w / 2, 120, 70, '#3a62d0', 'Georgia, serif', '900'); g.strokeStyle = '#7d8aa0'; g.lineWidth = 4; g.strokeRect(70, 186, w - 140, 50); txt(g, 'search...', 92, 211, 28, '#9aa3b2', 'Arial', '400', 'left');
    for (let i = 0; i < 4; i++) { g.fillStyle = '#c9d3e2'; g.fillRect(70, 266 + i * 26, 260 + (i * 53) % 110, 12); } }),
  screen_code: () => C(512, 384, (g, w, h) => { g.fillStyle = '#101a14'; g.fillRect(0, 0, w, h); const r = rnd(5);
    for (let i = 0; i < 15; i++) { g.fillStyle = ['#56d46a', '#8fd4ff', '#f2c14e'][i % 3]; g.fillRect(24 + (i % 4) * 20, 22 + i * 23, 120 + r() * 300, 10); } }),
  poster_band: () => sign(['THE PAGERANKS', 'live @ the quad'], '#2f2a4a', '#f08a24', 512, 720),
  poster_math: () => C(512, 720, (g, w, h) => { board(g, w, h, '#f6efe0', INK, 12, 16); txt(g, 'LINKS', w / 2, 90, 86, '#3a62d0', 'Impact, sans-serif');
    const P = [[120, 260], [380, 240], [250, 420], [120, 580], [390, 560]]; g.strokeStyle = INK; g.lineWidth = 6; for (const [a, b] of [[0, 1], [0, 2], [1, 2], [2, 3], [2, 4], [4, 1]]) { g.beginPath(); g.moveTo(...P[a]); g.lineTo(...P[b]); g.stroke(); }
    P.forEach(([x, y], i) => { g.fillStyle = ['#e2453c', '#f2b733', '#56d46a', '#3a62d0', '#8a3fd1'][i]; g.beginPath(); g.arc(x, y, 38, 0, 7); g.fill(); g.stroke(); }); }),
  hdd_label: () => sign(['4 GB', 'HARD DRIVE'], '#d3d9df', INK, 512, 256),
  card_maxed: () => C(512, 320, (g, w, h) => { board(g, w, h, '#3d6fb5', INK, 10, 30); g.fillStyle = '#e5c158'; g.fillRect(50, 110, 80, 60); txt(g, '**** 1998', 60, 230, 50, '#dfe8f5', 'Courier New', '700', 'left');
    g.save(); g.translate(w / 2, h / 2); g.rotate(-0.25); txt(g, 'MAXED', 0, 0, 110, '#e2453c', 'Impact, sans-serif', '900', 'center', '#fff', 10); g.restore(); }),
  bill: () => C(512, 240, (g, w, h) => { g.fillStyle = '#9ccf7f'; g.fillRect(0, 0, w, h); g.lineWidth = 10; g.strokeStyle = '#3f7a3a'; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = '#d8ecc8'; g.beginPath(); g.ellipse(w / 2, h / 2, 70, 82, 0, 0, 7); g.fill(); g.stroke(); txt(g, '$', w / 2, h / 2 + 4, 110, '#3f7a3a', 'Georgia, serif'); txt(g, '100', 60, 50, 46, '#3f7a3a', 'Georgia, serif', '900', 'left'); txt(g, '100', w - 60, h - 46, 46, '#3f7a3a', 'Georgia, serif', '900', 'right'); }),
  coin: () => C(256, 256, (g, w, h) => { g.fillStyle = '#e0ac3a'; g.beginPath(); g.arc(w / 2, h / 2, w / 2, 0, 7); g.fill(); txt(g, '$', w / 2, h / 2 + 6, 150, '#a8731c', 'Georgia, serif'); }),

  // ---------- painted surfaces (tiled) ----------
  wood_floor: () => C(512, 512, (g, w, h) => { const r = rnd(3); for (let i = 0; i < 8; i++) { const c = ['#b07a45', '#a06a3a', '#bb854e', '#9a643a'][i % 4]; g.fillStyle = c; g.fillRect(0, i * 64, w, 64);
      const off = r() * w; g.fillStyle = INK; g.fillRect(0, i * 64, w, 3); g.fillRect(off, i * 64, 3, 64); for (let k = 0; k < 6; k++) { g.globalAlpha = 0.15; g.fillRect(r() * w, i * 64 + 10 + r() * 44, 60 + r() * 120, 2); g.globalAlpha = 1; } } }),
  porch_boards: () => C(512, 512, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#c9b48e' : '#bda67c'; g.fillRect(i * 64, 0, 64, h); g.fillStyle = INK; g.fillRect(i * 64, 0, 3, h); } grain(g, w, h, '#5a4020', 1500, 4, 0.12); }),
  siding: () => C(512, 512, (g, w, h) => { for (let i = 0; i < 10; i++) { const gr = g.createLinearGradient(0, i * 51, 0, i * 51 + 51); gr.addColorStop(0, '#f6f1e6'); gr.addColorStop(1, '#d8cdb8'); g.fillStyle = gr; g.fillRect(0, i * 51, w, 51); g.fillStyle = '#6b5a48'; g.fillRect(0, i * 51 + 48, w, 3); } }),
  shingles: () => C(512, 512, (g, w, h) => { for (let i = 0; i < 12; i++) for (let j = 0; j < 9; j++) { const x = j * 64 - (i % 2) * 32, y = i * 43; g.fillStyle = ['#7a3b2e', '#8a4a3a', '#6e3428'][(i + j) % 3]; g.fillRect(x, y, 62, 44); g.fillStyle = INK; g.fillRect(x, y + 40, 64, 3); g.fillRect(x, y, 3, 44); } }),
  grass: () => C(512, 512, (g, w, h) => { g.fillStyle = '#6fae48'; g.fillRect(0, 0, w, h); const r = rnd(8); for (let i = 0; i < 2600; i++) { g.strokeStyle = ['#5a9a3c', '#86c25a', '#4c8a34'][i % 3]; g.lineWidth = 2; const x = r() * w, y = r() * h; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 8, y - 8 - r() * 10); g.stroke(); } }),
  driveway: () => C(512, 512, (g, w, h) => { g.fillStyle = '#b9b2a6'; g.fillRect(0, 0, w, h); grain(g, w, h, '#5d574e', 6000, 6, 0.25); g.fillStyle = '#8f887c'; g.fillRect(0, 254, w, 4); g.fillRect(254, 0, 4, h); }),
  carpet_dorm: () => C(256, 256, (g, w, h) => { g.fillStyle = '#4f6f8f'; g.fillRect(0, 0, w, h); grain(g, w, h, '#2e4458', 3000, 2, 0.4); grain(g, w, h, '#7a9ab8', 1500, 9, 0.3); }),
  wall_dorm: () => C(512, 512, (g, w, h) => { g.fillStyle = '#e9dcc0'; g.fillRect(0, 0, w, h); for (let i = 0; i < 8; i++) for (let j = 0; j < 4; j++) { g.strokeStyle = '#cdbd9c'; g.lineWidth = 3; g.strokeRect(j * 128 + (i % 2) * 64, i * 64, 128, 64); } }),
  expo_carpet: () => C(512, 512, (g, w, h) => { g.fillStyle = '#9a2f3f'; g.fillRect(0, 0, w, h); g.strokeStyle = '#f2c14e'; g.lineWidth = 6; for (let i = -4; i < 8; i++) { g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128 + 512, h); g.stroke(); g.beginPath(); g.moveTo(i * 128 + 512, 0); g.lineTo(i * 128, h); g.stroke(); } grain(g, w, h, '#000', 2000, 3, 0.15); }),
  marble: () => C(512, 512, (g, w, h) => { for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.fillStyle = (i + j) % 2 ? '#efe7d6' : '#cfc2a8'; g.fillRect(i * 128, j * 128, 128, 128); g.strokeStyle = INK; g.lineWidth = 3; g.strokeRect(i * 128, j * 128, 128, 128); }
    const r = rnd(4); g.globalAlpha = 0.25; g.strokeStyle = '#8a7d6a'; for (let k = 0; k < 30; k++) { g.beginPath(); let x = r() * w, y = r() * h; g.moveTo(x, y); for (let s = 0; s < 6; s++) { x += (r() - 0.5) * 60; y += r() * 30; g.lineTo(x, y); } g.stroke(); } g.globalAlpha = 1; }),
  bank_wall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#2e5a46'; g.fillRect(0, 0, w, h); for (let j = 0; j < 4; j++) { g.strokeStyle = '#e5c158'; g.lineWidth = 6; g.strokeRect(j * 128 + 16, 40, 96, 200); g.strokeRect(j * 128 + 16, 280, 96, 200); }
    grain(g, w, h, '#000', 1500, 5, 0.12); }),
  pizza_top: () => C(1024, 1024, (g, w, h) => { const cx = w / 2, cy = h / 2; g.fillStyle = '#d89a4a'; g.beginPath(); g.arc(cx, cy, 512, 0, 7); g.fill(); g.fillStyle = '#c0392b'; g.beginPath(); g.arc(cx, cy, 470, 0, 7); g.fill();
    g.fillStyle = '#f5c45a'; g.beginPath(); g.arc(cx, cy, 455, 0, 7); g.fill(); const r = rnd(12);
    for (let i = 0; i < 60; i++) { g.globalAlpha = 0.5; g.fillStyle = '#ffd98a'; g.beginPath(); g.arc(cx + (r() - 0.5) * 800, cy + (r() - 0.5) * 800, 20 + r() * 40, 0, 7); g.fill(); } g.globalAlpha = 1;
    for (let i = 0; i < 26; i++) { const a = r() * 7, d = 60 + r() * 360, x = cx + Math.cos(a) * d, y = cy + Math.sin(a) * d; g.fillStyle = '#c8382e'; g.beginPath(); g.arc(x, y, 38, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 5; g.stroke(); g.fillStyle = '#a02a22'; g.beginPath(); g.arc(x - 8, y - 6, 7, 0, 7); g.fill(); }
    for (let i = 0; i < 40; i++) { const a = r() * 7, d = r() * 420; g.fillStyle = '#3f8f3a'; g.fillRect(cx + Math.cos(a) * d, cy + Math.sin(a) * d, 14, 8); }
    g.strokeStyle = INK; g.lineWidth = 8; g.beginPath(); g.arc(cx, cy, 506, 0, 7); g.stroke(); }),
  checker_cloth: () => C(256, 256, (g, w, h) => { for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.fillStyle = (i + j) % 2 ? '#e2453c' : '#fbf6e8'; g.fillRect(i * 64, j * 64, 64, 64); } }),
  space: () => C(1024, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#1b2a6b'); gr.addColorStop(1, '#4b3a9a'); g.fillStyle = gr; g.fillRect(0, 0, w, h); const r = rnd(21);
    for (let i = 0; i < 500; i++) { g.fillStyle = r() > 0.8 ? '#ffe9a8' : '#ffffff'; const s = r() * 3 + 1; g.fillRect(r() * w, r() * h, s, s); } }),
  sky_morning: () => C(1024, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#5f9ee0'); gr.addColorStop(0.7, '#bfe0f6'); gr.addColorStop(1, '#ffe6c2'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }),
};

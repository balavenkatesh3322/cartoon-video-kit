// "The $100,000 Check Made Out to a Company That Didn't Exist": shot plan, camera flight, acting and prop timing.
// Timed to Raw/voice_v2/voice_final.wav (62.84 s, 30 fps). Word start frames are in WORDS below (Whisper).
// Every clause = a story action + a camera move. Composition changes <= 2 s (long holds are auto-split with orbits).
// Coordinates: three.js Y-up metres, set-local (SET_X is added). Cards: feet at (x, y, z); head centre ~1.59 m above y.
export const FPS = 30, TOTAL = 1894, XF = 8;
const SET_X = { porch: 0, dorm: 60, expo: 120, drawer: 180, bank: 240, pizza: 300 };

// ---------- shots (one per set visit; moving dissolves of XF frames between them) ----------
export const SHOTS = [
  { id: 'hook', a: 0, b: 154, set: 'porch' },
  { id: 'cantcash', a: 155, b: 184, set: 'bank' },
  { id: 'tease', a: 185, b: 259, set: 'pizza' },
  { id: 'dorm', a: 260, b: 533, set: 'dorm' },
  { id: 'expo', a: 534, b: 638, set: 'expo' },
  { id: 'porch', a: 639, b: 922, set: 'porch' },
  { id: 'drawer', a: 923, b: 1053, set: 'drawer' },
  { id: 'bank', a: 1054, b: 1183, set: 'bank' },
  { id: 'pizza', a: 1184, b: 1730, set: 'pizza' },
  { id: 'planet', a: 1731, b: 1893, set: 'pizza' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const SH = (id) => SHOTS.find((s) => s.id === id);

// ---------- math ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const q = (x, n = 2) => Math.round(x * 10 ** n) / 10 ** n;
const seq = (f, list) => { let v = list[0][1]; for (const [k, x] of list) if (f >= k) v = x; return v; };
const add3 = (a, b) => a.map((v, i) => v + b[i]);
const sub3 = (a, b) => a.map((v, i) => v - b[i]);
const len3 = (a) => Math.hypot(...a);
const W = (set, p) => [p[0] + SET_X[set], p[1], p[2]];

// ---------- camera: subject-framed compositions (set-local) ----------
// k(f, subjects, {yaw, pitch, mode, fov, roll, m, from, ly}): subjects = actor names or [x, y, z] points.
// The camera distance is solved so every subject fits the 9:16 frame (heads never cropped), and it tracks them.
// mode: cu (face + shoulders) | ms (head to waist) | ws (full body). yaw = degrees around Y (0 = camera on +z looking -z).
const k = (f, subj, o = {}) => ({ f, subj, mode: 'ms', yaw: 0, pitch: 8, roll: 2, ...o });
const PO_Y = 0.45; // porch deck height
const FOVM = { cu: 34, ms: 38, ws: 44 };
const RAW = {
  hook: [
    k(0, ['andy', 'larry'], { yaw: 18, from: { k: 1.7, pitch: 14, yaw: 10 }, m: 14, roll: -2 }),
    k(40, ['larry', [-2.3, 1.62, 1.05]], { mode: 'cu', yaw: -12, pitch: 4, m: 10 }),
    k(92, ['larry', 'sergey', [-8.2, 1.2, 0.6], [-8.2, 3.2, 0.6]], { mode: 'ws', yaw: 62, pitch: 6, m: 12, roll: -1.5 }),
    k(128, ['larry', 'sergey'], { mode: 'cu', yaw: -22, pitch: 2, m: 9, roll: 2.5 }),
  ],
  cantcash: [k(155, ['teller', 'larry', [-1.4, 1.25, -2.0]], { yaw: 18, pitch: 12, from: { k: 1.5, yaw: -20 }, m: 9, roll: -2 })],
  tease: [
    k(185, ['andy', [-8.2, -2.52 + 4.6, 1.6]], { mode: 'ws', yaw: 14, pitch: 16, from: { k: 3.5, pitch: 30, yaw: 30 }, m: 18, roll: 3 }),
    k(222, ['andy', 'larry', 'sergey'], { yaw: -16, pitch: 6, m: 12, roll: -2.5 }),
  ],
  dorm: [
    k(260, ['larry', 'sergey'], { mode: 'ws', yaw: 4, pitch: 14, from: { k: 1.5, pitch: 25 }, m: 14, roll: 1.5 }),
    k(306, ['larry', [1.2, 0.95, -3.0]], { yaw: 24, pitch: 10, m: 11, roll: -2 }),
    k(352, ['sergey', 'larry'], { mode: 'ws', yaw: -24, pitch: 10, m: 12 }),
    k(386, ['sergey'], { mode: 'cu', yaw: 14, pitch: 2, m: 9, roll: -2.5 }),
    k(410, ['sergey', [0.6, 0.8, -2.5]], { yaw: -18, pitch: 18, m: 10 }),
    k(445, ['sergey', [3.8, 0.5, -3.3]], { yaw: -32, pitch: 14, m: 10, roll: -1.5 }),
    k(469, ['larry', [-2.7, 1.8, -2.8]], { mode: 'ws', yaw: 22, pitch: 8, m: 12 }),
    k(506, ['larry', 'student', [-2.7, 2.4, -3.0]], { mode: 'ws', yaw: -14, pitch: 4, m: 10, roll: -2.5 }),
  ],
  expo: [
    k(534, ['exec', 'crowdA'], { yaw: 12, pitch: 6, from: { k: 1.6, yaw: -20 }, m: 10, roll: -2 }),
    k(563, ['librarian'], { yaw: -22, pitch: 4, m: 10, roll: 2.5 }),
    k(604, ['larry', 'sergey'], { yaw: 18, pitch: 6, m: 10, roll: -1.5 }),
  ],
  porch: [
    k(639, ['larry', 'sergey', 'andy'], { mode: 'ws', yaw: 4, pitch: 12, from: { k: 2.4, pitch: 28 }, m: 20, roll: -1 }),
    k(689, ['andy', 'larry'], { yaw: 16, pitch: 6, m: 10 }),
    k(746, ['andy'], { mode: 'ws', yaw: 38, pitch: 10, m: 8, roll: -2 }),
    k(776, ['andy', [6.9, 1.3, 4.4]], { yaw: 22, pitch: 10, m: 9, roll: 1.5 }),
    k(799, ['andy', [6.4, 0.93, 5.0]], { yaw: -10, pitch: 30, m: 8, roll: -2 }),
    k(842, ['larry', 'sergey', [6.4, 1.73, 4.8]], { yaw: -24, pitch: 6, m: 10 }),
    k(880, ['larry', 'sergey', [-8.2, 1.0, 0.6], [-8.2, 3.4, 0.6]], { mode: 'ws', yaw: 74, pitch: 6, m: 12, roll: -2.5 }),
  ],
  drawer: [
    k(923, ['larry', 'sergey', [0, 0.62, 0.3]], { yaw: 6, pitch: 22, from: { k: 1.4, pitch: 30 }, m: 11, roll: -2 }),
    k(954, ['sergey', [0.9, 1.55, -2.97]], { yaw: -16, pitch: 4, m: 10 }),
    k(986, ['larry', 'sergey', [0.05, 0.6, 0.2]], { yaw: -6, pitch: 32, m: 11, roll: -2 }),
    k(1024, ['larry', 'sergey'], { yaw: 20, pitch: 6, m: 10, roll: 2.5 }),
  ],
  bank: [
    k(1054, ['larry', 'sergey'], { yaw: -12, pitch: 8, from: { k: 1.6, yaw: 20 }, m: 11, roll: -1.5 }),
    k(1077, ['teller', 'larry'], { yaw: 22, pitch: 6, m: 10 }),
    k(1120, ['teller', [1.2, 1.25, -2.0]], { yaw: 8, pitch: 12, m: 8, roll: -2 }),
    k(1158, ['larry', 'sergey', 'teller'], { mode: 'ws', yaw: -16, pitch: 8, m: 10, roll: 2.5 }),
  ],
  pizza: [
    k(1184, ['larry', 'sergey', [0, 0.96, -0.6]], { mode: 'ws', yaw: 0, pitch: 18, from: { k: 1.6, pitch: 28 }, m: 14, roll: -1.5 }),
    k(1258, ['larry', [0, 1.0, -0.6]], { yaw: 16, pitch: 26, m: 10 }),
    k(1322, ['larry', 'sergey', 'student'], { mode: 'ws', yaw: 24, pitch: 10, m: 12, roll: -2 }),
    k(1372, ['andy', [-1.0, 1.4, -0.4]], { yaw: -26, pitch: 10, m: 10, roll: 1.5 }),
    k(1430, ['andy', [-1.0, 1.6, -0.2]], { mode: 'cu', yaw: -8, pitch: 4, m: 10 }),
    k(1486, ['vc1', 'vc2'], { mode: 'ws', yaw: 30, pitch: 6, m: 10, roll: 2 }),
    k(1542, ['vc1', 'sergey'], { yaw: 10, pitch: 8, m: 10, roll: -1.5 }),
    k(1587, ['vc2', [1.0, 1.6, -0.2]], { mode: 'cu', yaw: 16, pitch: 4, m: 10 }),
    k(1629, ['andy', [-1.0, 1.2, -0.4]], { yaw: -22, pitch: 10, m: 10, roll: -2 }),
    k(1676, ['andy'], { mode: 'ws', yaw: -20, pitch: 16, m: 10, roll: 1 }),
  ],
  planet: [
    k(1731, ['andy'], { yaw: 18, pitch: 8, from: { k: 6, pitch: 35, yaw: 30 }, m: 18, roll: -2 }),
    k(1786, ['andy', 'larry', 'sergey'], { yaw: -12, pitch: 3, fov: 46, m: 12, roll: 2.5 }),
    k(1832, ['larry', 'sergey', [-6.0, -2.52 + 1.8, 7.0]], { yaw: 14, pitch: 4, m: 10 }),
  ],
};
// split any hold longer than ~56 frames with a small orbit (composition change <= 2.2 s)
const CAMS = {};
for (const [id, list] of Object.entries(RAW)) {
  const S = SH(id), out = [];
  list.forEach((C, i) => { out.push(C); const nf = i + 1 < list.length ? list[i + 1].f : S.b + 1, gap = nf - C.f, n = Math.floor(gap / 56);
    for (let j = 1; j <= n; j++) out.push({ ...C, f: C.f + Math.round(j * gap / (n + 1)), from: undefined, m: 14, yaw: C.yaw + (j % 2 ? 13 : -11), pitch: C.pitch + (j % 2 ? -3 : 4), tight: j % 2 ? 0.9 : 1.05, roll: -(C.roll || 0) * 0.8 }); });
  CAMS[id] = out;
}
export const COMPS = SHOTS.flatMap((S) => CAMS[S.id].map((C, i, a) => [S.id, C.f, i + 1 < a.length ? a[i + 1].f - 1 : S.b]));
// camera keeps inside walls/ceilings (RULEBOOK 51)
const BOUNDS = { dorm: [[-4.3, 4.3], [0.4, 3.0], [-3.8, 7]], drawer: [[-4.8, 4.8], [0.4, 3.0], [-2.8, 7]], bank: [[-8.7, 8.7], [0.4, 4.8], [-5.8, 9]], expo: [[-12.5, 12.5], [0.4, 6.5], [-6.8, 9]] };
const clampCam = (set, p) => { const B = BOUNDS[set]; if (!B) { if (set === 'porch' && Math.abs(p[0]) < 5.8 && p[1] < 7.5 && p[2] < -1.9) return [p[0], p[1], -1.9]; return p; } return p.map((v, i) => clamp(v, B[i][0], B[i][1])); };
const KICKS = [{ f: 164, a: 0.035 }, { f: 950, a: 0.02 }, { f: 1153, a: 0.04 }, { f: 1508, a: 0.025 }, { f: 1798, a: 0.03 }];
// subject points (set-local) at frame f, smoothed over +-5 frames so hops don't jerk the lens
const POS = new Map();
const posAt = (f, sid) => { const key = sid + f; if (POS.has(key)) return POS.get(key); const S = SH(sid), m = {};
  for (const a of actorsAt(clamp(f, S.a, S.b), null, sid)) m[JSON.parse(a.key)[0]] = [a.x - SET_X[S.set], a.y, a.z, a.s || 1];
  POS.set(key, m); return m; };
const subjPts = (C, f, sid) => { const P0 = posAt(f - 5, sid), P1 = posAt(f, sid), P2_ = posAt(f + 5, sid), pts = [];
  for (const s of C.subj) {
    if (Array.isArray(s)) { pts.push([s[0], s[1] + 0.25, s[2]], [s[0], s[1] - 0.15, s[2]]); continue; }
    const p = P1[s]; if (!p) continue; const a = P0[s] || p, b = P2_[s] || p, x = p[0], y = Math.abs(a[1] - b[1]) < 0.3 ? Math.min(a[1], p[1], b[1]) : p[1], z = p[2], h = y + 1.59 * p[3];
    pts.push([x, h + 0.5, z], [x - 0.4, h, z], [x + 0.4, h, z]);
    pts.push([x, C.mode === 'ws' ? y + 0.05 : C.mode === 'ms' ? h - 1.3 : h - 1.02, z]);
  }
  return pts; };
const fit = (pts, yaw, pitch, fov, tight = 1) => { // look at bbox centre, solve the distance so every point is inside 84% of the frame
  const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]; for (const p of pts) for (let i = 0; i < 3; i++) { mn[i] = Math.min(mn[i], p[i]); mx[i] = Math.max(mx[i], p[i]); }
  const look = mn.map((v, i) => (v + mx[i]) / 2), cy = Math.cos(pitch), dir = [Math.sin(yaw) * cy, Math.sin(pitch), Math.cos(yaw) * cy];
  const fw = dir.map((v) => -v), rt = [Math.cos(yaw), 0, -Math.sin(yaw)], up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]];
  const tv = Math.tan((fov * Math.PI) / 360) * 0.84 * tight, th = tv * 0.5625, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  let lo = 0.6, hi = 90; for (let it = 0; it < 30; it++) { const D = (lo + hi) / 2, cam = add3(look, dir.map((v) => v * D)); let ok = true;
    for (const p of pts) { const d = sub3(p, cam), z = dot(d, fw); if (z < 0.4 || Math.abs(dot(d, rt) / z) > th || Math.abs(dot(d, up) / z) > tv) { ok = false; break; } }
    if (ok) hi = D; else lo = D; }
  return { pos: add3(look, dir.map((v) => v * hi)), look, fov };
};
const DEG = Math.PI / 180;
const resolve = (C, f, sid, fromK) => { const o = fromK ? C.from : null, fov = C.fov ?? FOVM[C.mode];
  const r = fit(subjPts(C, f, sid), (C.yaw + (o?.yaw || 0)) * DEG, (C.pitch + (o?.pitch || 0)) * DEG, fov, C.tight || 1);
  if (o?.k) r.pos = add3(r.look, sub3(r.pos, r.look).map((v) => v * o.k));
  return { ...r, roll: C.roll || 0, drift: C.drift }; };
const drifted = (C, u) => { // slow drift after the move: push in a touch, slide sideways, roll breathes
  const d = sub3(C.look, C.pos), L = len3(d) || 1, side = [d[2] / L, 0, -d[0] / L], kk = (C.drift ?? 1) * L * 0.05;
  return { pos: add3(add3(C.pos, d.map((v) => (v / L) * kk * u)), side.map((v) => v * kk * 0.8 * Math.sin(u * 1.6))), look: C.look, fov: C.fov * (1 - 0.02 * u), roll: (C.roll || 0) * Math.sin(u * 1.4 + 0.3) };
};
export const camAt = (f, sid) => {
  const S = sid ? SH(sid) : shotAt(f), K = CAMS[S.id];
  let i = 0; for (let j = 0; j < K.length; j++) if (f >= K[j].f) i = j;
  const C = K[i], nf = i + 1 < K.length ? K[i + 1].f : S.b + 1 + XF, m = C.m ?? 12;
  const u = clamp((f - C.f - m) / Math.max(1, nf - C.f - m)), R = resolve(C, f, S.id);
  let cam;
  const prev = i > 0 ? drifted(resolve(K[i - 1], f, S.id), 1) : C.from ? { ...resolve(C, f, S.id, true), roll: 0 } : null;
  if (prev && f < C.f + m) { const t = easeOut((f - C.f) / m), d0 = drifted(R, 0); cam = { pos: lerp3(prev.pos, d0.pos, t), look: lerp3(prev.look, d0.look, t), fov: lerp(prev.fov, d0.fov, t), roll: lerp(prev.roll || 0, d0.roll, t) }; }
  else cam = drifted(R, f < C.f ? 0 : u);
  cam.look = add3(cam.look, [0.012 * Math.sin(f * 0.37) + 0.006 * Math.sin(f * 1.13), 0.009 * Math.sin(f * 0.29 + 1) + 0.004 * Math.sin(f * 1.7), 0]);
  for (const kk of KICKS) { const d = f - kk.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * kk.a * (1 - d / 8); cam.look = add3(cam.look, [s * 2, s * 3, 0]); cam.roll += s * 25; } }
  const set = S.set; return { pos: W(set, clampCam(set, cam.pos)), look: W(set, cam.look), fov: cam.fov, roll: cam.roll };
};
export const dofAt = (f, sid) => { const C = camAt(f, sid); return { focus: Math.max(0.3, len3(sub3(C.look, C.pos))), cinf: 2 }; };


// ---------- cast (approved design sheet: check-to-nobody_cast.js) ----------
const O = {
  larry: { outfit: 'sweater', top: '#8c1d2c', shirt: '#f4f1e8', letter: 'S', trim: '#f4f1e8', pants: '#3b5f8f', shoes: '#f4f1e8', hair: '#3a2a22', hairStyle: 'hair' },
  sergey: { outfit: 'hoodie', top: '#2f9e8f', pants: '#2f3c5c', shoes: '#e2453c', hair: '#1e1714', hairStyle: 'curly', backpack: '#f08a24' },
  andy: { outfit: 'cardigan', top: '#3f7f8c', shirt: '#f6e7b4', pants: '#7a5a3a', shoes: '#4a2c1e', hair: '#9a958c', hairStyle: 'bald', glasses: 'round' },
  exec: { outfit: 'suit', top: '#5b4b8a', tie: '#f2b733', shirt: '#f4f1e8', pants: '#2b2f3d', hat: 'fedora', hatCol: '#2a2428', band: '#f2b733', moustache: true },
  librarian: { outfit: 'dress', top: '#c0557a', hair: '#5a3b2a', hairStyle: 'bun', glasses: 'round', shoes: '#2b1f1c' },
  vc1: { outfit: 'pinstripe', top: '#2e3a5c', tie: '#d8a12a', hanky: '#e2453c', hat: 'tophat', hatCol: '#1d1b22' },
  vc2: { outfit: 'pinstripe', top: '#4a6b3a', tie: '#e5e0d0', hanky: '#f2b733', hair: '#c9813f', hairStyle: 'spiky', beard: '#c9813f' },
  teller: { outfit: 'suit', top: '#3a7a4a', shirt: '#f4f1e8', tie: '#e2a33a', hat: 'cap', hatCol: '#e2a33a', hair: '#2b211c' },
  student: { outfit: 'tee', top: '#f2b733', pants: '#3b5f8f', hair: '#c9813f', hairStyle: 'pigtails', shoes: '#3d6fb5' },
  // expo crowd: extras in the same locked style, new colourways
  crowdA: { outfit: 'tee', top: '#3d6fb5', pants: '#2b2f3d', hair: '#1e1714', hairStyle: 'curly', shoes: '#f4f1e8' },
  crowdB: { outfit: 'hoodie', top: '#e2a33a', pants: '#3b5f8f', hair: '#6b4226', hairStyle: 'long' },
  crowdC: { outfit: 'vest', top: '#7a5a3a', shirt: '#f4f1e8', hat: 'beanie', hatCol: '#3f8f6f' },
};
const blinkAt = (f, seed) => { const per = 46 + (seed * 17) % 37, ph = (f + seed * 13) % per; return ph < 2 ? 0.5 : ph < 4 ? 1 : 0; };
const talkAt = (f, on) => (on ? q(0.5 + 0.5 * Math.sin(f * 1.9), 1) : 0);
// one character card. o = look, opts = acting. Everything that changes the drawing goes into the key.
const actor = (who, opts, pos, s = 1) => {
  const o = O[who], op = { ...opts };
  for (const k of ['look', 'headTilt', 'talk', 'walk', 'squash']) if (op[k] != null) op[k] = q(op[k], k === 'headTilt' ? 0 : 2);
  for (const k of ['L', 'R']) if (op[k] && typeof op[k] === 'object') op[k] = { ...op[k], t: q(op[k].t, 2) };
  return { key: JSON.stringify([who, op]), draw: ({ g }) => { g.save(); g.translate(300, 975); T_.rick(g, o, op); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], s };
};
let T_ = null;
// body layer: sway + weight shift + head tilt drift + eye darts (seeded), never beat-pulsed
const life = (f, seed, base = {}) => ({ headTilt: 3 * Math.sin(f * 0.045 + seed) + 1.5 * Math.sin(f * 0.11 + seed * 2), look: base.look ?? q(0.35 * Math.sign(Math.sin(f * 0.031 + seed * 1.7)) * (Math.abs(Math.sin(f * 0.031 + seed * 1.7)) > 0.4 ? 1 : 0.3), 1), blink: blinkAt(f, seed), ...base });
const sway = (f, seed, p, amp = 0.025) => [p[0] + amp * Math.sin(f * 0.05 + seed), p[1], p[2] + amp * 0.5 * Math.cos(f * 0.04 + seed)];
const arms = (a, b, t) => ({ a, b, t: clamp(t) });
const walkTo = (f, f0, f1, p0, p1) => { const t = smooth(ramp(f, f0, f1)); const moving = f > f0 && f < f1; return { p: lerp3(p0, p1, t), walk: moving ? q(((f - f0) / 9) % 1, 2) : null }; };
const hop = (f, f0, h = 0.12, d = 8) => (f >= f0 && f < f0 + d ? h * Math.sin(Math.PI * (f - f0) / d) : 0);

// planet helpers (pizza grows: top surface height and spread)
const GROW = (f) => (f < 1678 ? 1 : f < 1731 ? lerp(1, 25, smooth(ramp(f, 1678, 1728))) : 25);
const topY = (sc) => 0.96 - 0.18 * (sc - 1) + 0.12 * (1 + 0.25 * (sc - 1));

export const actorsAt = (f, T, sid) => {
  if (T) T_ = T; const S = sid ? SH(sid) : shotAt(f), out = [], A = (who, opts, p, s) => out.push(actor(who, opts, W(S.set, p), s));
  switch (S.id) {
    case 'hook': {
      // Andy hands the check over (frame 0 is mid-action), then everyone turns to the ghost lot on "doesn't exist"
      const give = smooth(ramp(f, 0, 30)), shock = f >= 128;
      A('andy', { ...life(f, 3, { look: -0.5 }), expr: seq(f, [[0, 'smugsmile'], [52, 'beam'], [128, 'think']]), R: arms('holdUp', 'point', give), L: 'hip', propR: f < 24 ? 'check' : null }, sway(f, 3, [-1.6, PO_Y, 0.1]));
      A('larry', { ...life(f, 1, { look: f < 100 ? 0.5 : -0.7 }), expr: seq(f, [[0, 'grin'], [40, 'beam'], [100, 'nervous'], [128, 'shock']]), L: f < 100 ? arms('hang', 'holdUp', give) : 'hang', R: shock ? 'mouth' : 'hang', propL: f >= 24 && f < 100 ? 'check' : null }, [-2.5, PO_Y + hop(f, 40) + hop(f, 128, 0.1), 0.3]);
      A('sergey', { ...life(f, 2, { look: f < 100 ? 0.6 : -0.8 }), expr: seq(f, [[0, 'beam'], [62, 'laugh'], [109, 'think'], [133, 'shock']]), L: f < 100 ? 'wave' : 'point', R: shock ? 'mouth' : 'hang' }, sway(f, 2, [-3.3, PO_Y + hop(f, 62, 0.08), -0.2]));
      break;
    }
    case 'cantcash': {
      A('teller', { ...life(f, 7, { look: -0.3 }), expr: f < 164 ? 'stern' : 'shock', L: f < 164 ? 'hang' : 'up', R: f < 164 ? arms('hang', 'up', ramp(f, 158, 164)) : 'up' }, [-1.6, 0, -2.9]);
      A('larry', { ...life(f, 1, { look: 0.4 }), expr: f < 164 ? 'grin' : 'shock', R: f < 164 ? 'point' : 'mouth' }, [-0.5, hop(f, 166, 0.1), -1.0]);
      A('sergey', { ...life(f, 2, { look: 0.5 }), expr: f < 166 ? 'beam' : 'nervous', L: f < 166 ? 'thumb' : 'chin' }, sway(f, 2, [-2.4, 0, -1.2]));
      break;
    }
    case 'tease': case 'planet': {
      const sc = GROW(f), y = topY(sc), K = S.id === 'tease' ? 1 : 1;
      const rich = S.id === 'tease' ? f >= 210 : f >= 1790, last = S.id === 'planet' && f >= 1834;
      A('andy', { ...life(f, 3, { look: rich ? 0 : 0.4 }), expr: S.id === 'tease' ? seq(f, [[185, 'shock'], [210, 'laugh']]) : seq(f, [[1731, 'nervous'], [1759, 'shock'], [1790, 'laugh'], [1850, 'beam']]), L: rich ? 'up' : 'hold', R: rich ? 'up' : 'holdUp', propR: rich ? null : 'slice', squash: hop(f, S.id === 'tease' ? 210 : 1790, 0.12, 10) }, [-8.2, y + hop(f, S.id === 'tease' ? 210 : 1790, 0.25, 12), 4.4]);
      if (S.id === 'planet' || f >= 222) {
        A('larry', { ...life(f, 1), expr: last ? seq(f, [[1834, 'shock'], [1862, 'laugh']]) : rich ? 'beam' : 'grin', L: rich ? 'up' : 'hang', R: last ? 'mouth' : 'wave' }, [-6.9, y + hop(f, 1798, 0.15), 5.1]);
        A('sergey', { ...life(f, 2), expr: last ? seq(f, [[1834, 'shock'], [1868, 'laugh']]) : rich ? 'laugh' : 'beam', L: 'up', R: last ? 'mouth' : 'up' }, [-9.5, y + hop(f, 1804, 0.15), 5.0]);
        if (S.id === 'planet') { A('vc1', { ...life(f, 5), expr: rich ? 'beam' : 'sly', L: 'thumb', R: 'hold', propR: 'cash' }, [-5.4, y, 3.4]); A('vc2', { ...life(f, 6), expr: rich ? 'laugh' : 'smirk', L: 'hip', R: 'up' }, [-10.8, y, 3.6]); }
      }
      break;
    }
    case 'dorm': {
      const toBunk = walkTo(f, 470, 500, [0.2, 0, -1.6], [-1.3, 0, -1.7]);
      A('larry', { ...life(f, 1, { look: f < 386 ? 0.6 : -0.3 }), expr: seq(f, [[260, 'think'], [308, 'grin'], [346, 'beam'], [386, 'nervous'], [424, 'shock'], [469, 'bored'], [501, 'sleepy']]),
        L: f < 410 ? arms('hold', 'hang', 0.5 + 0.5 * Math.sin(f * 0.6)) : f < 469 ? 'mouth' : 'hold', R: f < 410 ? 'hold' : f < 469 ? 'cross' : 'hang', walk: toBunk.walk }, toBunk.p);
      A('sergey', { ...life(f, 2, { look: -0.5 }), expr: seq(f, [[260, 'grin'], [319, 'beam'], [386, 'nervous'], [417, 'shock'], [449, 'sly'], [482, 'laugh']]),
        L: f >= 386 && f < 410 ? 'hip' : f >= 417 && f < 469 ? 'holdUp' : 'hang', R: f >= 386 && f < 410 ? 'hip' : 'hold', propR: f >= 410 && f < 469 ? 'creditcard' : f >= 445 && f < 469 ? 'hdd' : null, squash: f >= 386 && f < 400 ? q(0.05 * Math.sin((f - 386) * 0.9), 2) : 0 }, sway(f, 2, [2.5, 0, -1.6]));
      if (f >= 340) A('student', { ...life(f, 9, { look: 0.7 }), expr: f < 469 ? 'smirk' : 'laugh', L: 'mouth', R: 'hang', propR: 'slice' }, [-3.8, 0, 0.6]);
      break;
    }
    case 'expo': {
      const execTalk = f >= 534 && f < 562, libTalk = f >= 572 && f < 632;
      A('exec', { ...life(f, 4, { look: 0.8 }), expr: seq(f, [[534, 'laugh'], [552, 'smugsmile'], [563, 'laugh']]), L: 'hip', R: arms('point', 'hip', 0.5 + 0.5 * Math.sin(f * 0.4)), talk: talkAt(f, execTalk), squash: q(0.025 * Math.abs(Math.sin(f * 0.5)), 2) }, [-2.6, 0, -3.4]);
      A('crowdA', { ...life(f, 11), expr: 'laugh', L: 'mouth', R: 'hip', squash: q(0.03 * Math.abs(Math.sin(f * 0.55 + 1)), 2) }, [-1.5, 0, -3.1]);
      A('crowdB', { ...life(f, 12), expr: f < 563 ? 'smirk' : 'laugh', L: 'point', R: 'hang' }, [-3.7, 0, -2.8]);
      A('crowdC', { ...life(f, 13, { look: 0.6 }), expr: seq(f, [[534, 'grin'], [570, 'laugh']]), L: 'cross', R: 'cross' }, [6.6, 0, -3.3]);
      A('librarian', { ...life(f, 8, { look: -0.6 }), expr: seq(f, [[534, 'neutral'], [563, 'smirk'], [606, 'smugsmile']]), L: 'hold', R: f >= 590 && f < 606 ? 'up' : 'point', propL: 'book', talk: talkAt(f, libTalk) }, [9.2, 0, -1.0]);
      A('larry', { ...life(f, 1, { look: -0.6 }), expr: seq(f, [[534, 'nervous'], [575, 'angry'], [606, 'bored']]), L: 'hang', R: f < 600 ? 'chin' : 'hang', headTilt: f >= 606 ? -8 : undefined }, sway(f, 1, [3.3, 0, 1.4]));
      A('sergey', { ...life(f, 2, { look: -0.5 }), expr: seq(f, [[534, 'shock'], [563, 'nervous'], [606, 'sleepy']]), L: 'hang', R: 'hang', headTilt: f >= 606 ? 9 : undefined }, sway(f, 2, [4.2, 0, 1.2]));
      break;
    }
    case 'porch': {
      const andyOut = walkTo(f, 691, 715, [0.1, PO_Y, -1.7], [0.9, PO_Y, -0.4]);
      // sprint: porch -> steps -> lawn -> driver door (30 frames, cartoon fast)
      const run = (u) => u < 0.25 ? lerp3([0.9, PO_Y, -0.4], [0.3, PO_Y, 0.7], u / 0.25) : u < 0.4 ? lerp3([0.3, PO_Y, 0.7], [0.4, 0, 1.6], (u - 0.25) / 0.15) : lerp3([0.4, 0, 1.6], [7.6, 0, 3.9], (u - 0.4) / 0.6);
      const ru = smooth(ramp(f, 748, 776)), running = f > 748 && f < 776;
      const andyP = f < 748 ? andyOut.p : run(ru);
      A('andy', { ...life(f, 3, { look: f < 748 ? -0.5 : 0.3 }), expr: seq(f, [[639, 'neutral'], [691, 'think'], [721, 'smugsmile'], [747, 'grin'], [778, 'smirk'], [842, 'neutral']]),
        L: f < 778 ? (running ? 'hold' : 'hang') : 'hold', R: f < 748 ? (f >= 721 ? 'chin' : 'hang') : f < 778 ? (running ? 'hold' : 'hang') : arms('hold', 'point', 0.5 + 0.5 * Math.sin(f * 0.9)),
        propL: f >= 778 && f < 842 ? 'checkbook' : null, propR: f >= 778 && f < 842 ? 'pen' : null, walk: f < 748 ? andyOut.walk : running ? q(((f - 748) / 5) % 1, 2) : null, squash: running ? 0.04 : 0 }, andyP);
      const fol = walkTo(f, 776, 830, [0, 0, 0], [1, 1, 1]).p[0];
      const larryP = f < 776 ? [-0.6, PO_Y, 0.45] : lerp3([-0.6, PO_Y, 0.45], [5.2, 0, 4.7], fol), sergP = f < 776 ? [0.25, PO_Y, 0.55] : lerp3([0.25, PO_Y, 0.55], [4.5, 0, 4.1], fol);
      if (f >= 776 && fol < 1) { larryP[1] = lerp(PO_Y, 0, clamp(fol * 4)); sergP[1] = lerp(PO_Y, 0, clamp(fol * 4)); }
      A('larry', { ...life(f, 1, { look: f < 721 ? 0.4 : 0.8 }), expr: seq(f, [[639, 'grin'], [693, 'beam'], [748, 'shock'], [790, 'beam'], [842, 'think'], [859, 'nervous'], [885, 'shock']]),
        L: f < 748 ? 'holdUp' : 'hang', R: f < 748 ? 'hold' : f >= 885 ? 'mouth' : 'hang', propL: f < 748 ? 'hdd' : null, walk: f > 776 && fol < 1 ? q(((f - 776) / 8) % 1, 2) : null }, larryP);
      A('sergey', { ...life(f, 2, { look: 0.6 }), expr: seq(f, [[639, 'beam'], [701, 'grin'], [748, 'laugh'], [805, 'beam'], [842, 'think'], [880, 'shock']]),
        L: f < 748 ? 'wave' : f >= 880 ? 'mouth' : 'hang', R: f >= 859 && f < 880 ? 'chin' : 'hang', walk: f > 776 && fol < 1 ? q(((f - 776) / 8 + 0.5) % 1, 2) : null }, sergP);
      if (f >= 842) A('student', { ...life(f, 9, { look: -0.5 }), expr: seq(f, [[842, 'grin'], [880, 'shock']]), L: 'point', R: 'hang' }, [-4.4, 0, 2.6]);
      break;
    }
    case 'drawer': {
      const lean = smooth(ramp(f, 986, 1000)) * 0.12;
      A('larry', { ...life(f, 1, { look: 0.2 }), expr: seq(f, [[923, 'think'], [950, 'neutral'], [963, 'bored'], [975, 'sleepy'], [990, 'sly'], [1003, 'grin']]), L: 'hang', R: f >= 990 ? 'mouth' : f >= 963 ? 'chin' : 'hang', talk: talkAt(f, f >= 992 && f < 1030), headTilt: f >= 975 && f < 986 ? -12 : undefined }, [-0.6, -lean, -1.75 + lean]);
      A('sergey', { ...life(f, 2, { look: -0.2 }), expr: seq(f, [[923, 'grin'], [956, 'bored'], [968, 'sleepy'], [988, 'shock'], [1010, 'think']]), L: f >= 1010 ? 'chin' : 'hang', R: 'hang', headTilt: f >= 968 && f < 988 ? 14 : undefined }, [0.6, -lean, -1.8 + lean]);
      break;
    }
    case 'bank': {
      const cheer = f >= 1153;
      A('teller', { ...life(f, 7, { look: f < 1120 ? -0.4 : 0 }), expr: seq(f, [[1054, 'stern'], [1077, 'smugsmile'], [1153, 'shock'], [1165, 'beam']]), L: f >= 1077 && f < 1120 ? 'point' : f >= 1140 && f < 1153 ? 'up' : 'hang', R: cheer ? 'up' : 'hang' }, [1.6, 0, -2.9]);
      A('larry', { ...life(f, 1, { look: 0.5 }), expr: seq(f, [[1054, 'think'], [1096, 'nervous'], [1120, 'sly'], [1153, 'laugh']]), L: cheer ? 'up' : 'hang', R: cheer ? 'up' : f >= 1120 ? 'point' : 'chin', squash: hop(f, 1153, 0.08, 10) }, [-0.6, hop(f, 1155, 0.2, 12), -1.0]);
      A('sergey', { ...life(f, 2, { look: 0.6 }), expr: seq(f, [[1054, 'nervous'], [1077, 'think'], [1126, 'grin'], [1153, 'beam']]), L: cheer ? 'up' : 'chin', R: cheer ? 'up' : 'hang', propR: f >= 1120 && f < 1153 ? null : null }, [0.4, hop(f, 1160, 0.2, 12), -1.0]);
      break;
    }
    case 'pizza': {
      const sc = GROW(f), big = f >= 1678, y = f < 1686 ? lerp(0, topY(sc), smooth(ramp(f, 1678, 1686))) + 0.5 * Math.sin(Math.PI * ramp(f, 1678, 1686)) : topY(sc), gk = 1 + (sc - 1) * 0.42, spread = (p) => big ? [p[0] * gk, y, (p[2] + 0.6) * gk - 0.6] : p;
      const vcIn = walkTo(f, 1488, 1520, [5.6, 0, -0.6], [2.7, 0, -1.2]), vc2In = walkTo(f, 1492, 1526, [6.4, 0, 0.2], [3.4, 0, -0.3]);
      A('larry', { ...life(f, 1), expr: seq(f, [[1184, 'grin'], [1260, 'beam'], [1324, 'sly'], [1404, 'grin'], [1565, 'laugh'], [1678, 'shock']]), L: f >= 1260 && f < 1324 ? arms('hold', 'point', 0.5 + 0.5 * Math.sin(f * 0.5)) : f >= 1324 && f < 1374 ? 'holdUp' : 'hang', R: f >= 1324 && f < 1374 ? 'hold' : 'hang', propL: f >= 1324 && f < 1374 ? 'slice' : null }, spread([-0.9, 0, -2.75]));
      A('sergey', { ...life(f, 2), expr: seq(f, [[1184, 'beam'], [1269, 'grin'], [1351, 'laugh'], [1508, 'shock'], [1530, 'beam'], [1678, 'shock']]), L: f >= 1324 && f < 1374 ? 'holdUp' : 'hang', R: f >= 1260 && f < 1324 ? 'point' : 'hang', propL: f >= 1324 && f < 1374 ? 'cash' : null }, spread([0.9, 0, -2.75]));
      A('andy', { ...life(f, 3, { look: 0.6 }), expr: seq(f, [[1184, 'smugsmile'], [1374, 'grin'], [1404, 'beam'], [1640, 'nervous'], [1656, 'shock'], [1688, 'shock']]), L: f >= 1384 ? 'holdUp' : 'hang', R: f < 1384 ? arms('hang', 'holdUp', ramp(f, 1360, 1384)) : 'hold', propR: f < 1404 && f >= 1340 ? 'check' : null, propL: f >= 1404 ? 'slice' : null }, spread([-2.6, 0, -1.0]));
      if (f >= 1488) {
        A('vc1', { ...life(f, 5, { look: -0.6 }), expr: seq(f, [[1488, 'smugsmile'], [1508, 'beam'], [1565, 'sly']]), L: 'hold', R: f >= 1508 ? 'holdUp' : 'hold', propL: 'briefcase', propR: 'cash', walk: vcIn.walk }, spread(vcIn.p));
        A('vc2', { ...life(f, 6, { look: -0.6 }), expr: seq(f, [[1488, 'sly'], [1517, 'laugh'], [1598, 'smirk']]), L: 'thumb', R: 'hold', propR: 'cash', walk: vc2In.walk }, spread(vc2In.p));
      } else if (f >= 1324) A('student', { ...life(f, 9, { look: -0.4 }), expr: 'grin', L: 'hold', R: 'mouth', propL: 'slice' }, [3.2, 0, -0.8]);
      break;
    }
  }
  return out;
};

// ---------- story-timed 3D props (Blender d_sets_check.py animate_sets reads these) ----------
const P2 = Math.PI / 2;
export const fxAt = (f, sid) => {
  const S = sid ? SH(sid) : shotAt(f), fx = { pose: {} };
  switch (S.id) {
    case 'hook': {
      // the check: Andy's hand -> Larry -> held up to the lens (macro) -> flutters as the ghost lot appears
      const a = [-1.75, 1.45, 0.35], b = [-2.35, 1.55, 0.75], up = [-2.3, 1.62, 1.05];
      let p = f < 30 ? lerp3(a, b, smooth(f / 30)) : f < 92 ? lerp3(b, up, smooth(ramp(f, 34, 48))) : lerp3(up, [-2.5, 1.5, 0.75], smooth(ramp(f, 92, 110)));
      const wob = 0.12 * Math.sin(f * 0.21);
      fx.pose.check_p = [p[0], p[1] + 0.01 * Math.sin(f * 0.3), p[2], 0.15 * Math.sin(f * 0.17), wob, 0.05 * Math.sin(f * 0.23), f < 34 ? 0.7 : 1];
      fx.ghost = f < 109 ? 0 : q(back(ramp(f, 109, 124)) * (f > 133 ? 0.92 + 0.08 * Math.sin(f * 1.3) : 1), 2);
      fx.mailflag = smooth(ramp(f, 60, 70));
      break;
    }
    case 'cantcash': fx.void = f >= 164 ? 1 : 0; fx.ring = f >= 164 ? [SET_X.bank - 1.4, 1.26, -2.0, (f - 164) / 12] : null; break;
    case 'tease': case 'planet': {
      fx.grow = 25; fx.space = 1; fx.slice = 0.15; fx.thin = 0.55; const t0 = S.id === 'tease' ? 210 : 1790;
      fx.pose.billion = [-8.2, topY(25) + 4.2 - 0.1 * Math.sin(f * 0.1), 1.6, 0, 0.12 * Math.sin(f * 0.05), 0.04 * Math.sin(f * 0.07), q(f < t0 ? 0.01 : back(ramp(f, t0, t0 + 12)) * 0.9, 2)];
      if (f >= t0) fx.rain = [-8.2, topY(25), 4.4, 64, 6, 6, 1.6];
      if (S.id === 'planet' && f >= 1834) { // the check made out to nobody flutters past the lens
        const u = ramp(f, 1834, 1880); fx.pose.check_s = [lerp(-4.0, -7.4, u), topY(25) + lerp(2.6, 1.1, u) + 0.2 * Math.sin(f * 0.25), lerp(7.6, 6.4, u), 0.25 * Math.sin(f * 0.2), 0.24 + 0.45 * Math.sin(f * 0.15), 0.3 * Math.sin(f * 0.17), 0.8]; }
      break;
    }
    case 'dorm': fx.cards = smooth(ramp(f, 417, 440)); fx.bunkshake = f >= 469 && f < 533 ? 1 : 0; if (f >= 388 && f < 412) fx.burst = [2.5, 1.0, -1.4, (f - 388) / 24, 0.6]; break;
    case 'expo': fx.confetti = 1; break;
    case 'porch': {
      fx.cardoor = smooth(ramp(f, 764, 774)) * (1 - smooth(ramp(f, 830, 842)));
      fx.carshake = f >= 774 && f < 780 ? 1 : 0;
      fx.ghost = f < 859 ? 0 : q(back(ramp(f, 880, 896)) * (0.9 + 0.1 * Math.sin(f * 1.1)), 2);
      if (f >= 786) { // the written check lies on the hood, flips up as "Google Incorporated" is said
        const lift = smooth(ramp(f, 842, 860)); fx.pose.check_p = [6.4, 0.93 + lift * 0.8, 5.0 - lift * 0.2, -P2 + lift * 1.3, 0, 0.12 + lift * 0.1 * Math.sin(f * 0.2), q(smooth(ramp(f, 786, 800)), 2)]; }
      break;
    }
    case 'drawer': fx.drawer = f < 945 ? 1 : f < 986 ? 1 - smooth(ramp(f, 945, 953)) : smooth(ramp(f, 986, 996)); fx.pages = smooth(ramp(f, 960, 986)); break;
    case 'bank': {
      fx.stamp = f < 1146 ? 0 : back(ramp(f, 1146, 1153), 0.5); fx.vault = smooth(ramp(f, 1153, 1183));
      fx.checkslide = smooth(ramp(f, 1100, 1120));
      if (f >= 1153 && f < 1166) fx.ring = [SET_X.bank + 1.2, 1.3, -2.0, (f - 1153) / 13];
      if (f >= 1155 && f < 1185) fx.burst = [1.2, 1.3, -1.8, (f - 1155) / 30, 1.0];
      break;
    }
    case 'pizza': {
      const settle = 1 - smooth(ramp(f, 1668, 1688)); // slices settle back before the pizza grows into a planet
      fx.cut = f >= 1260 && f < 1300 ? 1 : 0; fx.slice = smooth(ramp(f, 1285, 1310)) * (0.15 + 0.85 * settle);
      fx.w3 = smooth(ramp(f, 1384, 1410)) * settle; fx.w0 = smooth(ramp(f, 1550, 1574)) * settle; fx.w7 = smooth(ramp(f, 1556, 1580)) * settle;
      fx.thin = lerp(1, 0.55, smooth(ramp(f, 1640, 1665)));
      fx.grow = GROW(f); fx.space = f >= 1688 ? 1 : 0;
      if (f >= 1508 && f < 1530) fx.burst = [2.7, 1.2, -1.0, (f - 1508) / 22, 0.8];
      if (f >= 1351 && f < 1376) fx.burst = [-0.8, 1.1, -1.4, (f - 1351) / 25, 0.6];
      break;
    }
  }
  return fx;
};

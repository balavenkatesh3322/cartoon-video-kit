// ---------- "The $100,000 Check Made Out to a Company That Didn't Exist" : new cast, locked rick.js look ----------
// New outfits / props for this video only. Thick FC ink, soft shade, painted detail, same as rick.js.

// V-neck college sweater over a collared shirt (the student founders)
OUTFIT.sweater = (g, b, o) => {
  const c = o.top ?? "#8c1d2c"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  P(g, [[b.cx - 34, b.y0 - 12], [b.cx + 34, b.y0 - 12], [b.cx, b.y0 + 70]]); fillLine(g, o.shirt ?? "#f4f1e8", 3);
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 - 6], [b.cx + s * 26, b.y0 - 14], [b.cx + s * 20, b.y0 + 12]]); fillLine(g, "#ffffff", 2.5); }
  line(g, [[b.cx - 34, b.y0 - 12], [b.cx, b.y0 + 70], [b.cx + 34, b.y0 - 12]], 7, mulc(c, 0.75));
  g.fillStyle = mulc(c, 0.75); g.fillRect(b.x0 - 20, b.y1 - 34, b.w + 40, 24);
  for (let i = -5; i <= 5; i++) line(g, [[b.cx + i * 14, b.y1 - 34], [b.cx + i * 14, b.y1 - 10]], 2, mulc(c, 0.6));
  if (o.letter) { g.fillStyle = o.trim ?? "#f4f1e8"; g.font = "900 46px Georgia, serif"; g.textAlign = "center"; g.fillText(o.letter, b.cx - 34, b.y0 + 120); g.lineWidth = 2; g.strokeStyle = FC; g.strokeText(o.letter, b.cx - 34, b.y0 + 120); }
};
// Cardigan with elbow-patch feel and big buttons (the investor)
OUTFIT.cardigan = (g, b, o) => {
  const c = o.top ?? "#3f7f8c"; g.fillStyle = o.shirt ?? "#f6e7b4"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let k = 0; k < 6; k++) line(g, [[b.x0 - 20, b.y0 + 10 + k * 36], [b.x1 + 20, b.y0 + 10 + k * 36]], 2, mulc(o.shirt ?? "#f6e7b4", 0.85));
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 14, b.y0 - 20], [b.cx + s * 100, b.y0 - 20], [b.cx + s * 100, b.y1 + 20], [b.cx + s * 22, b.y1 + 20], [b.cx + s * 18, b.y0 + 90]]); fillLine(g, c, 3); }
  for (const k of [100, 140, 180]) ell(g, b.cx - 24, b.y0 + k, 7, 7, "#e5c158", 2.5);
  P(g, [[b.cx + 30, b.y0 + 130], [b.cx + 62, b.y0 + 130], [b.cx + 62, b.y0 + 160], [b.cx + 30, b.y0 + 160]]); fillLine(g, mulc(c, 0.8), 2.5);
};
// Pinstripe banker suit (the big VC firms)
OUTFIT.pinstripe = (g, b, o) => {
  OUTFIT.suit(g, b, { ...o, top: o.top ?? "#2e3a5c", tie: o.tie ?? "#d8a12a" });
  g.save(); g.globalAlpha = 0.35; for (let i = -6; i <= 6; i++) line(g, [[b.cx + i * 16, b.y0 + 80], [b.cx + i * 16, b.y1 + 20]], 1.6, "#d9dde8"); g.restore();
  P(g, [[b.cx + 28, b.y0 + 34], [b.cx + 52, b.y0 + 30], [b.cx + 50, b.y0 + 44], [b.cx + 30, b.y0 + 46]]); fillLine(g, o.hanky ?? "#e2453c", 2.5);
};

// --- props held in the hand (cards only carry what a character holds; world props/FX are 3D) ---
PROPS.check = (g, x, y) => { g.save(); g.translate(x, y - 10); g.rotate(-8 * D2R);
  P(g, [[-62, -28], [62, -28], [62, 28], [-62, 28]]); fillLine(g, "#dff0d6", 4, FC);
  g.fillStyle = "#2f6b3a"; g.font = "bold 15px Georgia, serif"; g.textAlign = "left"; g.fillText("Google Inc.", -54, -6);
  g.font = "bold 17px Georgia, serif"; g.textAlign = "right"; g.fillText("$100,000", 56, 16);
  line(g, [[-54, 4], [10, 4]], 2, "#6a8f6a"); line(g, [[-54, 20], [-6, 20]], 2, "#6a8f6a"); g.restore(); };
PROPS.checkbook = (g, x, y) => { P(g, [[x - 48, y - 22], [x + 48, y - 22], [x + 48, y + 24], [x - 48, y + 24]]); fillLine(g, "#4d2f22", 4, FC); P(g, [[x - 42, y - 30], [x + 42, y - 30], [x + 42, y - 18], [x - 42, y - 18]]); fillLine(g, "#dff0d6", 3, FC); };
PROPS.pen = (g, x, y) => { line(g, [[x - 6, y + 12], [x + 18, y - 34]], 9, FC); line(g, [[x - 6, y + 12], [x + 18, y - 34]], 5, "#e2453c"); ell(g, x + 18, y - 34, 4, 4, "#e5c158", 0); };
PROPS.slice = (g, x, y) => { P(g, [[x - 30, y - 34], [x + 34, y - 30], [x + 4, y + 44]]); fillLine(g, "#f5c45a", 4, FC);
  P(g, [[x - 34, y - 40], [x + 38, y - 36], [x + 36, y - 24], [x - 32, y - 28]]); fillLine(g, "#c9813f", 3.5, FC);
  for (const [dx, dy] of [[-8, -12], [12, -6], [2, 14]]) ell(g, x + dx, y + dy, 7, 7, "#d8433a", 2.5); };
PROPS.hdd = (g, x, y) => { P(g, [[x - 34, y - 24], [x + 34, y - 24], [x + 34, y + 24], [x - 34, y + 24]]); fillLine(g, "#9aa3ad", 4, FC); ell(g, x - 6, y, 15, 15, "#d3d9df", 2.5); ell(g, x - 6, y, 4, 4, FC, 0); ell(g, x + 22, y + 14, 4, 4, "#56d46a", 0); };
PROPS.creditcard = (g, x, y) => { P(g, [[x - 30, y - 18], [x + 30, y - 18], [x + 30, y + 18], [x - 30, y + 18]]); fillLine(g, "#3d6fb5", 3.5, FC); g.fillStyle = "#e5c158"; g.fillRect(x - 22, y - 8, 14, 10); line(g, [[x - 22, y + 10], [x + 20, y + 10]], 2.5, "#dfe8f5"); };

export const CAST = {
  larry:   { name: "LARRY (founder)", o: { outfit: "sweater", top: "#8c1d2c", shirt: "#f4f1e8", letter: "S", trim: "#f4f1e8", pants: "#3b5f8f", shoes: "#f4f1e8", hair: "#3a2a22", hairStyle: "hair" },
             opts: { expr: "grin", L: "hang", R: "holdUp", propR: "hdd" } },
  sergey:  { name: "SERGEY (founder)", o: { outfit: "hoodie", top: "#2f9e8f", pants: "#2f3c5c", shoes: "#e2453c", hair: "#1e1714", hairStyle: "curly", backpack: "#f08a24" },
             opts: { expr: "beam", L: "wave", R: "hold", propR: "creditcard" } },
  andy:    { name: "ANDY (the investor)", o: { outfit: "cardigan", top: "#3f7f8c", shirt: "#f6e7b4", pants: "#7a5a3a", shoes: "#4a2c1e", hair: "#9a958c", hairStyle: "bald", glasses: "round" },
             opts: { expr: "smugsmile", L: "hold", R: "holdUp", propL: "checkbook", propR: "check" } },
  exec:    { name: "MOCKER: search exec", o: { outfit: "suit", top: "#5b4b8a", tie: "#f2b733", shirt: "#f4f1e8", pants: "#2b2f3d", hat: "fedora", hatCol: "#2a2428", band: "#f2b733", moustache: true },
             opts: { expr: "laugh", L: "hip", R: "point" } },
  librarian: { name: "MOCKER: librarian", o: { outfit: "dress", top: "#c0557a", hair: "#5a3b2a", hairStyle: "bun", glasses: "round", shoes: "#2b1f1c" },
             opts: { expr: "smirk", L: "hold", R: "point", propL: "book" } },
  vc1:     { name: "VC firm #1", o: { outfit: "pinstripe", top: "#2e3a5c", tie: "#d8a12a", hanky: "#e2453c", hat: "tophat", hatCol: "#1d1b22" },
             opts: { expr: "beam", L: "hold", R: "holdUp", propL: "briefcase", propR: "cash" } },
  vc2:     { name: "VC firm #2", o: { outfit: "pinstripe", top: "#4a6b3a", tie: "#e5e0d0", hanky: "#f2b733", hair: "#c9813f", hairStyle: "spiky", beard: "#c9813f" },
             opts: { expr: "sly", L: "thumb", R: "hold", propR: "cash" } },
  teller:  { name: "Extra: bank teller", o: { outfit: "suit", top: "#3a7a4a", shirt: "#f4f1e8", tie: "#e2a33a", hat: "cap", hatCol: "#e2a33a", hair: "#2b211c" },
             opts: { expr: "shock", L: "up", R: "up" } },
  student: { name: "Extra: dorm student", o: { outfit: "tee", top: "#f2b733", pants: "#3b5f8f", hair: "#c9813f", hairStyle: "pigtails", shoes: "#3d6fb5" },
             opts: { expr: "laugh", L: "mouth", R: "hang", propR: "slice" } },
};

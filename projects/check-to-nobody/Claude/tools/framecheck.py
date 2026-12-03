"""Framing check from data/frames.json (no render): projects every actor's head into the 9:16 camera.
Flags frames where no face is fully inside the frame (empty / cropped-face) and faces that are too big (over-zoom).
usage: python3 tools/framecheck.py [data/frames.json] [--allow a-b,c-d]   (allow = intentional insert frames)"""
import json, math, sys
src = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'data/frames.json'
allow = []
if '--allow' in sys.argv:
    for r in sys.argv[sys.argv.index('--allow') + 1].split(','):
        a, b = r.split('-'); allow.append((int(a), int(b)))
F = json.load(open(src)); HEAD, HR = 1.59, 0.36
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): l = math.sqrt(dot(a, a)) or 1; return [v / l for v in a]
bad, rows = [], []
for fr in F:
    c = fr['cam']; fw = norm(sub(c['look'], c['pos'])); rt = norm(cross(fw, [0, 1, 0])); up = cross(rt, fw)
    tv = math.tan(math.radians(c['fov']) / 2); th = tv * 0.5625; best = None
    for a in fr['actors']:
        s = a.get('s', 1); d = sub([a['x'], a['y'] + HEAD * s, a['z']], c['pos']); z = dot(d, fw)
        if z < 0.3: continue
        x, y, r = dot(d, rt) / z / th, dot(d, up) / z / tv, HR * s / z / tv   # r = head radius in half-frame-heights
        full = abs(x) + r * 1.78 < 1 and abs(y) + r < 1
        if full and (best is None or r > best[1]): best = (a['who'], r, x, y)
    ok = best is not None and best[1] < 0.42 or any(a <= fr['f'] <= b for a, b in allow)
    rows.append((fr['f'], fr['sid'], best))
    if not ok: bad.append(fr['f'])
runs = []
for f in bad:
    if runs and f == runs[-1][1] + 1: runs[-1][1] = f
    else: runs.append([f, f])
for a, b in runs:
    r = rows[(a + b) // 2]; print(f'{a:5d}-{b:<5d} {b-a+1:4d}f  {r[1]:9s}', 'face too big: %s r=%.2f' % (r[2][0], r[2][1]) if r[2] else 'NO FULL FACE')
print(f'{len(bad)} bad frames of {len(F)} ({100*len(bad)/len(F):.1f}%)')

"""Lista largura x altura (cm) dos nós de um .dot e pares que se encostam (< 8 pt)."""
import sys, json, subprocess, itertools
r = subprocess.run(['dot', '-Tjson', sys.argv[1]], capture_output=True)
j = json.loads(r.stdout.decode('utf-8', 'replace'), strict=False)
B = []
for o in j['objects']:
    if 'pos' not in o: continue
    x, y = map(float, o['pos'].split(',')); w = float(o['width']) * 72; h = float(o['height']) * 72
    B.append((o['name'], x - w / 2, x + w / 2, y - h / 2, y + h / 2))
if '-l' in sys.argv:
    for b in sorted(B, key=lambda b: b[1] - b[2]):
        print(f'{b[0][:38]:38s} {(b[2]-b[1])/28.35:5.1f} x {(b[4]-b[3])/28.35:4.1f} cm')
for a, b in itertools.combinations(B, 2):
    gx = max(a[1], b[1]) - min(a[2], b[2]); gy = max(a[3], b[3]) - min(a[4], b[4])
    if gx < 8 and gy < 8: print('encostam:', a[0], b[0], round(gx), round(gy))

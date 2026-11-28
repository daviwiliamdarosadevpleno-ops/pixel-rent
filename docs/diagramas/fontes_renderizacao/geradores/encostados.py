"""Lista pares de nós de um .dot que se tocam/sobrepõem (mesma regra de margem do aviso do Graphviz)."""
import subprocess, sys
saida = subprocess.run(['dot', '-Tplain', sys.argv[1]], capture_output=True, text=True).stdout
n = [l.split() for l in saida.splitlines() if l.startswith('node')]
b = {x[1]: tuple(map(float, x[2:6])) for x in n}
m = 3.2 / 72
for a in b:
    for c in b:
        if a < c:
            x1, y1, w1, h1 = b[a]; x2, y2, w2, h2 = b[c]
            if abs(x1 - x2) < (w1 + w2) / 2 + 2 * m and abs(y1 - y2) < (h1 + h2) / 2 + 2 * m:
                print(a, c)

"""Aplica posições fixas (coordenadas com y para baixo, em pt) e desenha raias de fundo num .dot (neato).

Uso: python3 layout_raias.py <arquivo.dot> <layout.json>
layout.json: {"altura": H, "nos": {nome: [x, y]}, "raias": [[x1, x2, cor, titulo_html, subtitulo]], "topo_titulos": y}
As raias vão de y = topo_raias até y = altura. Âncoras invisíveis em (0,0) e (largura, topo) fixam a caixa do desenho
para que o neato não translade o conteúdo em relação ao fundo.
"""
import json, re, sys
p, lj = sys.argv[1], sys.argv[2]
L = json.load(open(lj)); s = open(p, encoding='utf-8').read()
H = L['altura']; topo = L.get('topo_raias', -40)
s = re.sub(r'pos="[-\d.]+,[-\d.]+!", ', '', s)
s = re.sub(r'\n  (raia_t\d|ancora_\w+) \[[^\n]*', '', s)
for n, (x, y) in L['nos'].items():
    s, k = re.subn(r'(\n\s+%s \[)' % re.escape(n), r'\1pos="%d,%d!", ' % (x, H - y), s, count=1)
    assert k == 1, n
bg = ''
extra = []
largura = max(r[1] for r in L['raias'])
for i, (x1, x2, cor, tit, sub) in enumerate(L['raias']):
    Y1, Y2 = H - topo, 0
    bg += f'c 7 -#9AA0A6 C 7 -{cor} P 4 {x1} {Y1} {x2} {Y1} {x2} {Y2} {x1} {Y2} '
    extra.append(f'  raia_t{i} [shape=plaintext, style="", fontsize=11, pos="{(x1 + x2) / 2:.0f},{H - topo - 20}!", '
                 f'label=<<B>{tit}</B>' + (f'<BR/><FONT POINT-SIZE="8">{sub}</FONT>' if sub else '') + '>];')
extra.append(f'  ancora_a [shape=point, style=invis, width=0.01, pos="0,0!"];')
extra.append(f'  ancora_b [shape=point, style=invis, width=0.01, pos="{largura},{H - topo}!"];')
s = re.sub(r'_background="[^"]*", ', '', s)
s = s.replace('graph [', 'graph [_background="' + bg + '", ', 1)
s = s.replace('\n  edge [', '\n' + '\n'.join(extra) + '\n  edge [', 1)
open(p, 'w', encoding='utf-8').write(s)
print('ok', p)

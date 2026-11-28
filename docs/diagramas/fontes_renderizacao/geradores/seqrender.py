"""Renderizador de diagramas de sequência para o subconjunto de sintaxe Mermaid usado no Pixel Rent.

Uso: python3 seqrender.py <entrada.mmd> <saida.svg>

Por que existe: o Mermaid CLI disponível ignorava parte da configuração de fonte e sobrepunha textos.
Este script mede cada texto com a própria fonte DejaVu Sans (PIL) e posiciona tudo em pontos (pt),
de modo que o tamanho impresso da fonte é conhecido: todo texto com pelo menos 8,5 pt.

Sintaxe aceita: title, autonumber, actor/participant X as Rótulo, A->>B: texto, A-->>B: texto,
break/alt/critical/loop/opt <guarda>, else <guarda>, option <guarda>, end, Note over A[,B]: texto.
<br/> quebra linha.
"""
import re, sys, html
from PIL import ImageFont

FONTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTE_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
_cache = {}


def larg(txt, pt, bold=False):
    k = (pt, bold)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(FONTE_B if bold else FONTE, pt * 10)
    return _cache[k].getlength(txt) / 10.0


TAM_MSG, TAM_NOTA, TAM_PART, TAM_TIT = 8.5, 8.5, 9, 13
LH_MSG, LH_NOTA = 10.5, 10.5
TAM_NUM = 8.5

src = open(sys.argv[1], encoding='utf-8').read().split('\n')
saida = sys.argv[2]
titulo = ''
parts = []          # (alias, rótulo, tipo)
eventos = []        # sequência de eventos
numerar = False
for l in src:
    s = l.strip()
    if not s or s.startswith('%%') or s == 'sequenceDiagram':
        continue
    if s == 'autonumber':
        numerar = True; continue
    m = re.match(r'title (.*)', s)
    if m:
        titulo = m[1]; continue
    m = re.match(r'(actor|participant) (\w+) as (.*)', s)
    if m:
        parts.append((m[2], m[3].split('<br/>'), m[1])); continue
    m = re.match(r'Note over (\w+)(?:,(\w+))?: (.*)', s)
    if m:
        eventos.append(('nota', m[1], m[2] or m[1], m[3].split('<br/>'))); continue
    m = re.match(r'(break|alt|critical|loop|opt) ?(.*)', s)
    if m and not re.match(r'\w+-', s):
        eventos.append(('abre', m[1], m[2])); continue
    m = re.match(r'(else|option) ?(.*)', s)
    if m:
        eventos.append(('senao', m[2])); continue
    if s == 'end':
        eventos.append(('fecha',)); continue
    m = re.match(r'(\w+)(-->>|->>)(\w+): (.*)', s)
    if m:
        eventos.append(('msg', m[1], m[3], m[2] == '-->>', m[4].split('<br/>'))); continue
    raise SystemExit('linha não reconhecida: ' + s)

idx = {a: i for i, (a, _, _) in enumerate(parts)}
n = len(parts)

# ---------- larguras das caixas dos participantes
caixa = []
for a, rot, tipo in parts:
    w = max(larg(t, TAM_PART, True) for t in rot) + 14
    caixa.append(max(w, 60))

# ---------- restrições de distância entre linhas de vida
gaps = [max((caixa[i] + caixa[i + 1]) / 2 + 8, 60) for i in range(n - 1)]
restr = []  # (i, j, distância mínima)
prof = 0
for e in eventos:
    if e[0] == 'msg':
        i, j = idx[e[1]], idx[e[2]]
        w = max(larg(t, TAM_MSG) for t in e[4]) + (22 if numerar else 10)
        if i == j:
            if i < n - 1:
                restr.append((i, i + 1, w + 24))
        else:
            restr.append((min(i, j), max(i, j), w + 10))
    elif e[0] == 'nota':
        i, j = sorted((idx[e[1]], idx[e[2]]))
        w = max(larg(t, TAM_NOTA) for t in e[3]) + 14
        if i == j:
            if i < n - 1:
                restr.append((i, i + 1, w / 2 + 20))
        else:
            restr.append((i, j, w - 30))
    elif e[0] in ('abre', 'senao'):
        pass
# menor soma de distâncias que atende a todas as restrições (programação linear)
from scipy.optimize import linprog
if n > 1:
    A, bvec = [], []
    for i, j, d in restr:
        A.append([-1.0 if i <= k < j else 0.0 for k in range(n - 1)]); bvec.append(-d)
    res = linprog([1.0] * (n - 1), A_ub=A or None, b_ub=bvec or None, bounds=[(g, None) for g in gaps], method='highs')
    assert res.success, res.message
    gaps = list(res.x)
MARG = 18
xs = [MARG + caixa[0] / 2]
for g in gaps:
    xs.append(xs[-1] + g)

# frames: largura mínima para o rótulo da guarda (amplia a margem esquerda se preciso)
# ---------- layout vertical
y_titulo = 18
y_caixa = 34
h_caixa = max(len(r) for _, r, _ in parts) * 11 + 12
for k, (a, r, t) in enumerate(parts):
    if t == 'actor':
        h_caixa = max(h_caixa, 44)
y = y_caixa + h_caixa + 14
el = []          # elementos SVG
pilha = []       # frames abertos: dict(tipo, guarda, y0, partes usadas, divisorias)
num = 0
frames_fechados = []
extremo = [0.0]  # maior x ocupado por textos de mensagens próprias


def usa(*ps):
    for f in pilha:
        f['usados'].update(ps)


def texto(x, yb, linhas, pt, anchor='middle', bold=False, cor='#202124', italic=False):
    out = []
    for k, t in enumerate(linhas):
        out.append(f'<text x="{x:.1f}" y="{yb + k * (LH_MSG if pt >= 8.5 else LH_NOTA):.1f}" font-size="{pt}" '
                   f'text-anchor="{anchor}" fill="{cor}"{" font-weight=\"bold\"" if bold else ""}'
                   f'{" font-style=\"italic\"" if italic else ""}>{html.escape(t)}</text>')
    return out


for e in eventos:
    if e[0] == 'msg':
        _, a, b, resp, linhas = e
        i, j = idx[a], idx[b]
        usa(a, b)
        num += 1
        cor = '#3C4043'
        if i == j:
            x = xs[i]
            yl = y + 9
            el += texto(x + 16 + (10 if numerar else 0), yl, linhas, TAM_MSG, 'start')
            extremo.append(x + 26 + max(larg(t, TAM_MSG) for t in linhas))
            y1 = yl + (len(linhas) - 1) * LH_MSG + 6
            el.append(f'<path d="M{x:.1f},{y1:.1f} h22 v12 h-22" fill="none" stroke="{cor}" stroke-width="1"'
                      f'{" stroke-dasharray=\"4,3\"" if resp else ""} marker-end="url(#seta{"A" if resp else "C"})"/>')
            if numerar:
                el.append(f'<circle cx="{x:.1f}" cy="{y1:.1f}" r="7" fill="#202124"/>'
                          f'<text x="{x:.1f}" y="{y1 + 3:.1f}" font-size="{TAM_NUM}" text-anchor="middle" fill="white" font-weight="bold">{num}</text>')
            y = y1 + 12 + 6
        else:
            xa, xb = xs[i], xs[j]
            yl = y + 8
            el += texto((xa + xb) / 2 + (5 if numerar else 0), yl, linhas, TAM_MSG)
            ya = yl + (len(linhas) - 1) * LH_MSG + 6
            d = 1 if xb > xa else -1
            el.append(f'<line x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb - d * 1:.1f}" y2="{ya:.1f}" stroke="{cor}" stroke-width="1"'
                      f'{" stroke-dasharray=\"4,3\"" if resp else ""} marker-end="url(#seta{"A" if resp else "C"})"/>')
            if numerar:
                el.append(f'<circle cx="{xa:.1f}" cy="{ya:.1f}" r="7" fill="#202124"/>'
                          f'<text x="{xa:.1f}" y="{ya + 3:.1f}" font-size="{TAM_NUM}" text-anchor="middle" fill="white" font-weight="bold">{num}</text>')
            y = ya + 7
    elif e[0] == 'nota':
        _, a, b, linhas = e
        i, j = sorted((idx[a], idx[b]))
        usa(a, b)
        w = max(larg(t, TAM_NOTA) for t in linhas) + 14
        x0, x1 = xs[i], xs[j]
        if i != j:
            x0, x1 = x0 - 24, x1 + 24
        cx = (x0 + x1) / 2
        w = max(w, x1 - x0)
        h = len(linhas) * LH_NOTA + 8
        y += 4
        el.append(f'<rect x="{cx - w / 2:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#FFF8E1" stroke="#B08900" stroke-width="0.8"/>')
        el += texto(cx, y + 11, linhas, TAM_NOTA)
        y += h + 5
    elif e[0] == 'abre':
        _, tipo, guarda = e
        pilha.append(dict(tipo=tipo, guarda=guarda, y0=y, usados=set(), div=[], nivel=len(pilha)))
        y += 19
    elif e[0] == 'senao':
        f = pilha[-1]
        f['div'].append((y + 2, e[1]))
        y += 18
    elif e[0] == 'fecha':
        f = pilha.pop()
        y += 3
        f['y1'] = y
        frames_fechados.append(f)
        for g in pilha:
            g['usados'].update(f['usados'])
        y += 6

# ---------- desenha frames (depois de saber os participantes usados)
CORES = {'break': '#A50E0E', 'alt': '#1F3864', 'critical': '#7B1FA2', 'loop': '#1F3864', 'opt': '#1F3864'}
fr = []
for f in sorted(frames_fechados, key=lambda f: f['nivel']):
    ids = [idx[a] for a in f['usados']] or [0]
    pad = 14 - 4 * f['nivel']
    x0 = xs[min(ids)] - max(caixa[min(ids)] / 2, 30) - pad + 10
    x1 = xs[max(ids)] + max(caixa[max(ids)] / 2, 30) + pad - 10
    rot = f['tipo']
    guarda = f'[{f["guarda"]}]' if f['guarda'] else ''
    wrot = larg(rot, TAM_NOTA, True) + 12
    wg = larg(guarda, TAM_NOTA) + wrot + 14
    if x1 - x0 < wg:
        x1 = x0 + wg
    x0 = max(x0, 4)
    cor = CORES[f['tipo']]
    fr.append(f'<rect x="{x0:.1f}" y="{f["y0"]:.1f}" width="{x1 - x0:.1f}" height="{f["y1"] - f["y0"]:.1f}" fill="none" stroke="{cor}" stroke-width="1"/>')
    fr.append(f'<path d="M{x0:.1f},{f["y0"]:.1f} h{wrot:.1f} v9 l-5,6 h{-(wrot - 5):.1f} z" fill="{cor}" />')
    fr.append(f'<text x="{x0 + 5:.1f}" y="{f["y0"] + 11:.1f}" font-size="{TAM_NOTA}" font-weight="bold" fill="white">{rot}</text>')
    fr.append(f'<text x="{x0 + wrot + 6:.1f}" y="{f["y0"] + 11:.1f}" font-size="{TAM_NOTA}" fill="{cor}" font-weight="bold">{html.escape(guarda)}</text>')
    for yd, g in f['div']:
        fr.append(f'<line x1="{x0:.1f}" y1="{yd:.1f}" x2="{x1:.1f}" y2="{yd:.1f}" stroke="{cor}" stroke-width="0.8" stroke-dasharray="5,3"/>')
        fr.append(f'<text x="{x0 + 6:.1f}" y="{yd + 12:.1f}" font-size="{TAM_NOTA}" fill="{cor}" font-weight="bold">{html.escape("[" + g + "]")}</text>')

y_fim = y + 6
# ---------- participantes e linhas de vida
pp = []
for k, (a, rot, tipo) in enumerate(parts):
    x = xs[k]
    pp.append(f'<line x1="{x:.1f}" y1="{y_caixa + h_caixa:.1f}" x2="{x:.1f}" y2="{y_fim:.1f}" stroke="#9AA0A6" stroke-width="0.9" stroke-dasharray="3,3"/>')
    if tipo == 'actor':
        cy = y_caixa + 6
        pp.append(f'<g stroke="#1F3864" stroke-width="1.2" fill="none"><circle cx="{x:.1f}" cy="{cy:.1f}" r="5"/>'
                  f'<line x1="{x:.1f}" y1="{cy + 5:.1f}" x2="{x:.1f}" y2="{cy + 18:.1f}"/>'
                  f'<line x1="{x - 8:.1f}" y1="{cy + 10:.1f}" x2="{x + 8:.1f}" y2="{cy + 10:.1f}"/>'
                  f'<line x1="{x:.1f}" y1="{cy + 18:.1f}" x2="{x - 7:.1f}" y2="{cy + 27:.1f}"/>'
                  f'<line x1="{x:.1f}" y1="{cy + 18:.1f}" x2="{x + 7:.1f}" y2="{cy + 27:.1f}"/></g>')
        pp += texto(x, y_caixa + h_caixa - 3, rot, TAM_PART, bold=True)
    else:
        w = caixa[k]
        pp.append(f'<rect x="{x - w / 2:.1f}" y="{y_caixa:.1f}" width="{w:.1f}" height="{h_caixa:.1f}" rx="3" fill="#E8F0FE" stroke="#1F3864" stroke-width="1"/>')
        y0 = y_caixa + h_caixa / 2 - (len(rot) - 1) * 5.5 + 3.5
        pp += [t.replace('font-size="9"', 'font-size="9"') for t in texto(x, y0, rot, TAM_PART, bold=True)]

largura = max(xs[-1] + caixa[-1] / 2 + MARG, max((float(re.search(r'width="([\d.]+)"', f).group(1)) + float(re.search(r'x="([\d.]+)"', f).group(1)) + 6) for f in fr if f.startswith('<rect')) if fr else 0)
for f in eventos:
    pass
# notas e textos podem passar da última linha de vida: amplia a largura se necessário
for item in el:
    m = re.match(r'<rect x="([-\d.]+)" y="[\d.]+" width="([\d.]+)"', item)
    if m:
        largura = max(largura, float(m[1]) + float(m[2]) + 6)
largura = max(largura, max(extremo) + 8)
tw = larg(titulo, TAM_TIT, True)
largura = max(largura, tw + 2 * MARG)
altura = y_fim + 8
defs = ('<defs><marker id="setaC" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
        '<path d="M0,0 L10,5 L0,10 z" fill="#3C4043"/></marker>'
        '<marker id="setaA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
        '<path d="M0,0 L10,5 L0,10" fill="none" stroke="#3C4043" stroke-width="1.5"/></marker></defs>')
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura:.1f}pt" height="{altura:.1f}pt" viewBox="0 0 {largura:.1f} {altura:.1f}" font-family="DejaVu Sans">',
       defs, f'<rect x="0" y="0" width="{largura:.1f}" height="{altura:.1f}" fill="white"/>',
       f'<text x="{largura / 2:.1f}" y="{y_titulo}" font-size="{TAM_TIT}" font-weight="bold" text-anchor="middle" fill="#202124">{html.escape(titulo)}</text>']
svg += pp + fr + el + ['</svg>']
open(saida, 'w', encoding='utf-8').write('\n'.join(svg) + '\n')
print(f'ok {saida}: {largura / 28.35:.1f} x {altura / 28.35:.1f} cm, {num} mensagens')

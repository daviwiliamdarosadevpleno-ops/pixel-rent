"""Diagramas de classes UML em páginas, com layout em grade (posições fixas) para caber em A3/A4 paisagem.

Uso: python3 class_layout.py <modelo.py> <dir_diagramas>

O modelo (mesmo formato de class_emit.py: TITULO, SUBTITULO, PACOTES, CLASSES, RELACOES, NOTAS, DETALHE)
acrescenta PAGINAS, uma lista de dicionários:
    dict(nome='02b_..._p1', subtitulo='...', linhas=[ [bloco, bloco, ...], ... ])
    bloco = ('pacote', [[Classe, Classe], [Classe]])   # colunas empilhadas dentro do pacote
          | ('nota', índice_em_NOTAS)
          | ('legenda', None)
Uma classe com prefixo '~' é desenhada como referência compacta (só o nome e onde está detalhada).
Para cada página são gerados <nome>.puml e fontes_renderizacao/<nome>.dot (neato, posições fixas).
Uma relação aparece na página quando as duas pontas estão nela (completas ou como referência).
"""
import sys, html, runpy, json, subprocess
from PIL import ImageFont
_FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 85)


def larg_titulo(t):
    return _FB.getlength(t) / 10.0

modelo = runpy.run_path(sys.argv[1])
outdir = sys.argv[2]
P, C, R = modelo['PACOTES'], modelo['CLASSES'], modelo['RELACOES']
NOTAS = modelo.get('NOTAS', [])
DET = modelo.get('DETALHE', True)
LEGENDA = modelo.get('LEGENDA', '')
GX, GY, PAD, TOPO_PKG = 22, 20, 12, 20     # espaços entre colunas/linhas, margem interna e título do pacote (pt)
GX, GY = modelo.get('GX', GX), modelo.get('GY', GY)
GYB = modelo.get('GY_BLOCOS', 20)   # espaço vertical entre linhas de blocos
F_CORPO, F_EST = 8.5, 8


def est(c):
    s = c.get('estereotipo')
    base = {'record': 'record', 'enum': 'enumeration', 'interface': 'interface', 'abstract': 'abstract'}.get(c['tipo'])
    return [x for x in (base, s) if x]


LIMITE = 44


def quebrar(t, limite=None):
    LIM = limite or LIMITE
    """Quebra um membro longo após vírgulas ou antes de « (continuação recuada)."""
    if len(t) <= LIM:
        return [t]
    partes, atual = [], ''
    tokens = t.replace('  «', ' \x00«').split(' ')
    for tok in tokens:
        tok = tok.replace('\x00', '')
        cand = (atual + ' ' + tok) if atual else tok
        if len(cand) > LIM and atual.strip():
            partes.append(atual); atual = '      ' + tok
        else:
            atual = cand
    partes.append(atual)
    return partes


def membros(lst, limite=None):
    return '<BR/>'.join(html.escape(l) for t in lst for l in quebrar(t, limite))


def caixa(nome, c, cor, ref=None):
    e = est(c)
    cab = ''.join(f'<FONT POINT-SIZE="{F_EST}">«{html.escape(x)}»</FONT><BR/>' for x in e)
    rot = c.get('rotulo', nome)
    nm = f'<I>{html.escape(rot)}</I>' if c['tipo'] in ('interface', 'abstract') else html.escape(rot)
    linhas = [f'<TR><TD BGCOLOR="{cor}" ALIGN="CENTER">{cab}<B>{nm}</B></TD></TR>']
    if ref:
        linhas.append(f'<TR><TD ALIGN="CENTER"><FONT POINT-SIZE="{F_EST}"><I>{html.escape(ref)}</I></FONT></TD></TR>')
    elif DET and c['tipo'] != 'externo':
        if c['tipo'] == 'enum':
            vals = c.get('valores', [])
            linhas.append('<TR><TD ALIGN="LEFT" BALIGN="LEFT">' + (membros(vals, c.get('limite')) or ' ') + '</TD></TR>')
        attrs, mets = c.get('attrs', []), c.get('metodos', [])
        if c['tipo'] != 'enum' or attrs:
            linhas.append('<TR><TD ALIGN="LEFT" BALIGN="LEFT">' + (membros(attrs, c.get('limite')) or ' ') + '</TD></TR>')
        if c['tipo'] != 'enum' or mets:
            linhas.append('<TR><TD ALIGN="LEFT" BALIGN="LEFT">' + (membros(mets, c.get('limite')) or ' ') + '</TD></TR>')
    borda = '#9AA0A6' if (c['tipo'] == 'externo' or ref) else '#1F3864'
    estilo = ' STYLE="dashed"' if (c['tipo'] == 'externo' or ref) else ''
    return (f'label=<<TABLE BORDER="1" CELLBORDER="1" CELLSPACING="0" CELLPADDING="3" COLOR="{borda}"{estilo}>'
            + ''.join(linhas) + '</TABLE>>')


def nota_label(texto):
    linhas = '<BR ALIGN="LEFT"/>'.join(html.escape(t) for t in texto.split('\n')) + '<BR ALIGN="LEFT"/>'
    return f'shape=note, style=filled, fillcolor="#FFF8E1", color="#B08900", fontsize={F_EST}, margin="0.1,0.06", label=<{linhas}>'


ESTILO = {
    'inh':   'arrowhead=onormal, arrowsize=1.1',
    'impl':  'arrowhead=onormal, arrowsize=1.1, style=dashed',
    'dep':   'arrowhead=vee, style=dashed, color="#5F6368"',
    'assoc': 'arrowhead=vee',
    'comp':  'dir=back, arrowtail=diamond, arrowhead=none, arrowsize=1.1',
    'agg':   'dir=back, arrowtail=odiamond, arrowhead=none, arrowsize=1.1',
    'nest':  'dir=back, arrowtail=odot, arrowhead=none, arrowsize=1.1',   # aninhamento (⊕ na classe externa)
}
SIMB = {'inh': '--|>', 'impl': '..|>', 'dep': '..>', 'assoc': '-->', 'comp': '*--', 'agg': 'o--', 'nest': '+--'}


def medir(nos):
    med = ('digraph M { node [shape=plain, fontname="DejaVu Sans", fontsize=%s];\n' % F_CORPO
           + '\n'.join(f'"{n}" [{a}];' for n, a in nos.items()) + '\n}')
    r = subprocess.run(['dot', '-Tjson'], input=med.encode('utf-8'), capture_output=True, check=True)
    js = json.loads(r.stdout.decode('utf-8', 'replace'), strict=False)
    return {o['name']: (float(o['width']) * 72, float(o['height']) * 72) for o in js['objects']}


def re_decl(n, linha):
    import re
    return re.match(r'^\s*(?:class|interface|enum|abstract class) (?:"[^"]+" as )?' + n + r'\b', linha) is not None


def pagina(pg, total, k):
    nome = pg['nome']
    nos, cor_de, refs = {}, {}, {}
    # 1) nós
    for linha in pg['linhas']:
        for tipo, conteudo in linha:
            if tipo == 'nota':
                nos[f'nota{conteudo}'] = nota_label(NOTAS[conteudo][0])
            elif tipo == 'legenda':
                nos['legenda'] = nota_label(LEGENDA).replace('#FFF8E1', '#F8F9FA').replace('#B08900', '#9AA0A6')
            else:
                pkg, cols = tipo, conteudo
                for col in cols:
                    for n in col:
                        ref = n.startswith('~')
                        n0 = n.lstrip('~')
                        c = C[n0]
                        assert c['pkg'] == pkg or (c['tipo'] == 'externo' and pkg in ('ext',) + tuple(modelo.get('EXTERNO_EM', ()))), \
                            f'{nome}: {n0} (pacote {c["pkg"]}) desenhada no bloco do pacote {pkg}'
                        cor = P[c['pkg']][0] if c['pkg'] in P else '#FFFFFF'
                        if ref:
                            refs[n0] = pg.get('refs', {}).get(n0) or c.get('ref', pg.get('ref_padrao', 'detalhada em outra página'))
                        nos[n0] = caixa(n0, c, cor, refs.get(n0))
    tam = medir(nos)
    # 2) posições: linhas de blocos; cada bloco = colunas empilhadas
    pos, pacotes = {}, []
    y = 0.0
    largura_total = 0.0
    larguras_linhas, alturas_linhas = [], []
    for linha in pg['linhas']:
        x = 0.0
        alt_linha = 0.0
        for tipo, conteudo in linha:
            if tipo in ('nota', 'legenda'):
                n = 'legenda' if tipo == 'legenda' else f'nota{conteudo}'
                w, h = tam[n]
                pos[n] = (x + w / 2, y + h / 2)
                x += w + GX
                alt_linha = max(alt_linha, h)
                continue
            pkg, cols = tipo, conteudo
            x0 = x
            xc = x + PAD
            alt_bloco = 0.0
            for col in cols:
                larg = max(tam[n.lstrip('~')][0] for n in col)
                yc = y + TOPO_PKG + PAD
                for n in col:
                    n0 = n.lstrip('~')
                    w, h = tam[n0]
                    pos[n0] = (xc + larg / 2, yc + h / 2)
                    yc += h + GY
                alt_bloco = max(alt_bloco, yc - GY - y + PAD)
                xc += larg + GX
            x1 = xc - GX + PAD
            x1 = max(x1, x0 + larg_titulo(P[pkg][1]) + 16)
            pacotes.append([pkg, x0, x1, y, y + alt_bloco])
            alt_linha = max(alt_linha, alt_bloco)
            x = x1 + GX
        # pacotes desta linha ficam com a altura da linha
        for p_ in pacotes:
            if abs(p_[3] - y) < 0.01:
                p_[4] = y + alt_linha
        largura_total = max(largura_total, x - GX)
        larguras_linhas.append(round((x - GX) / 28.35, 1)); alturas_linhas.append(round(alt_linha / 28.35, 1))
        y += alt_linha + GYB
    H = y - GYB
    # 3) .dot
    def ret(x1, x2, y1, y2, cor, borda):
        return f'c 7 -{borda} C 7 -{cor} P 4 {x1:.1f} {H - y1:.1f} {x2:.1f} {H - y1:.1f} {x2:.1f} {H - y2:.1f} {x1:.1f} {H - y2:.1f} '
    bg = ''.join(ret(x1, x2, y1, y2, P[pk][0], '#9AA0A6') for pk, x1, x2, y1, y2 in pacotes)
    k, total = pg.get('pagina_de', (k, total))
    tit = html.escape(modelo['TITULO'] + (f' (página {k} de {total})' if total > 1 else ''))
    sub = html.escape(pg.get('subtitulo', modelo['SUBTITULO']))
    g = [f'// {nome} — gerado por geradores/class_layout.py a partir de {sys.argv[1].split("/")[-1]} (equivalente a {nome}.puml)',
         'digraph Classes {',
         f'graph [_background="{bg}", layout=neato, inputscale=72, splines=true, overlap=true, pad=0.05, '
         f'fontname="DejaVu Sans", fontsize=14, labelloc=t, label=<<B>{tit}</B><BR/><FONT POINT-SIZE="9">{sub}</FONT>>];',
         f'node [shape=plain, fontname="DejaVu Sans", fontsize={F_CORPO}];',
         f'edge [fontname="DejaVu Sans", fontsize={F_EST}, color="#3C4043", fontcolor="#3C4043", penwidth=1.0];']
    for pk, x1, x2, y1, y2 in pacotes:
        rot = html.escape(P[pk][1])
        g.append(f'"t_{pk}_{x1:.0f}" [shape=plaintext, height=0.15, width=0.2, margin=0, fontsize={F_CORPO}, '
                 f'label=<<B>{rot}</B>>, pos="{x1 + 7 + larg_titulo(P[pk][1]) / 2:.1f},{H - y1 - 10:.1f}!"];')
    for n, a in nos.items():
        x, yy = pos[n]
        g.append(f'"{n}" [{a}, pos="{x:.1f},{H - yy:.1f}!"];')
    presentes = set(pos)
    rel_pg = []
    for rel in R:
        a, b, tp, rot = rel[0], rel[1], rel[2], rel[3]
        if tp == 'pkgdep' or a not in presentes or b not in presentes:
            continue
        mult = rel[4] if len(rel) > 4 else ''
        extra = f', label="{rot}"' if rot else ''
        if mult:
            extra += f', headlabel="{mult}", labeldistance=1.5, labelangle=25'
        g.append(f'"{a}" -> "{b}" [{ESTILO[tp]}{extra}];')
        rel_pg.append(rel)
    # dependências entre pacotes: segmento entre os centros, cortado nas bordas dos retângulos
    ret_de = {}
    for pk, x1, x2, y1, y2 in pacotes:
        ret_de.setdefault(pk, (x1, x2, y1, y2))

    def borda(r, cx, cy, dx, dy):
        x1, x2, y1, y2 = r
        ts = []
        if dx: ts += [(x1 - cx) / dx, (x2 - cx) / dx]
        if dy: ts += [(y1 - cy) / dy, (y2 - cy) / dy]
        t = min(t for t in ts if t > 0)
        return cx + dx * t, cy + dy * t
    pkg_rel, usados = [], []
    for rel in R:
        if rel[2] != 'pkgdep' or pg.get('sem_pkgdep') or rel[0] not in ret_de or rel[1] not in ret_de:
            continue
        a, b = ret_de[rel[0]], ret_de[rel[1]]
        ca = ((a[0] + a[1]) / 2, (a[2] + a[3]) / 2); cb = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2)
        dx, dy = cb[0] - ca[0], cb[1] - ca[1]
        pa = borda(a, ca[0], ca[1], dx, dy); pb = borda(b, cb[0], cb[1], -dx, -dy)
        L = (dx * dx + dy * dy) ** 0.5 or 1
        ux, uy = dx / L, dy / L
        pa = (pa[0] + 3 * ux, pa[1] + 3 * uy); pb = (pb[0] - 9 * ux, pb[1] - 9 * uy)   # fora dos retângulos
        for _ in range(10):   # afasta pontas que caíram muito perto de outras
            if all(abs(pa[0] - q[0]) + abs(pa[1] - q[1]) > 14 for q in usados):
                break
            pa = (pa[0] - 14 * uy, pa[1] + 14 * ux)
        usados.append(pa); usados.append(pb)
        na, nb = f'pd_{rel[0]}_{rel[1]}_a', f'pd_{rel[0]}_{rel[1]}_b'
        g.append(f'"{na}" [shape=point, width=0.01, style=invis, pos="{pa[0]:.1f},{H - pa[1]:.1f}!"];')
        g.append(f'"{nb}" [shape=point, width=0.01, style=invis, pos="{pb[0]:.1f},{H - pb[1]:.1f}!"];')
        g.append(f'"{na}" -> "{nb}" [arrowhead=vee, style=dashed, penwidth=1.5, color="#1F3864", fontcolor="#1F3864", label="{rel[3]}"];')
        pkg_rel.append(rel)
    for i, (texto, ancora) in enumerate(NOTAS):
        if f'nota{i}' in presentes and ancora and ancora in presentes:
            g.append(f'"nota{i}" -> "{ancora}" [style=dotted, arrowhead=none, color="#B08900"];')
    g.append(f'"ancora_a" [shape=point, style=invis, width=0.01, pos="-14,-14!"];')
    g.append('}')
    open(f'{outdir}/fontes_renderizacao/{nome}.dot', 'w', encoding='utf-8').write('\n'.join(g) + '\n')
    # 4) .puml
    p = [f'@startuml {nome}',
         "' Compilado com PlantUML 1.2025.10 sem erros (etapa 4 do gerar_tudo.sh, 25/11/2026).",
         f"' Gerado do mesmo modelo usado para o PNG/SVG (fontes_renderizacao/{nome}.dot) por geradores/class_layout.py.",
         '!theme plain', 'skinparam defaultFontName "DejaVu Sans"', 'skinparam defaultFontSize 9', 'skinparam shadowing false',
         'skinparam classAttributeIconSize 0', 'skinparam packageStyle rectangle', 'hide circle', 'hide empty members']
    if not DET:
        p.append('hide members')
    p.append(f'title {modelo["TITULO"]}' + (f' (página {k} de {total})' if total > 1 else '') + f'\\n{pg.get("subtitulo", modelo["SUBTITULO"])}')
    p.append('')

    def decl(n, c, ind):
        e = est(c)
        kw = {'class': 'class', 'record': 'class', 'enum': 'enum', 'interface': 'interface',
              'abstract': 'abstract class', 'externo': 'class'}[c['tipo']]
        if c['tipo'] == 'externo' and c.get('externo_interface'):
            kw = 'interface'
        st = ''.join(f' <<{x}>>' for x in e if not (c['tipo'] == 'enum' and x == 'enumeration')
                     and not (c['tipo'] == 'interface' and x == 'interface') and not (c['tipo'] == 'abstract' and x == 'abstract'))
        rot = c.get('rotulo')
        cab = f'{kw} "{rot}" as {n}' if rot else f'{kw} {n}'
        if n in refs:
            return [f'{ind}{cab}{st} <<{refs[n]}>>']
        linhas = [f'{ind}{cab}{st} {{']
        if DET:
            for v in c.get('valores', []):
                linhas.append(f'{ind}  {v}')
            if c.get('valores') and (c.get('attrs') or c.get('metodos')):
                linhas.append(f'{ind}  --')
            for a_ in c.get('attrs', []):
                linhas.append(f'{ind}  {a_}')
            for m in c.get('metodos', []):
                linhas.append(f'{ind}  {m}')
        linhas.append(f'{ind}}}')
        return linhas

    vistos = set()
    for pk, *_ in pacotes:
        if pk in vistos or pk not in P:
            continue
        vistos.add(pk)
        membros = [n for n in pos if n in C and C[n]['pkg'] == pk]
        if not membros:
            continue
        p.append(f'package "{P[pk][1]}" as pkg_{pk} {P[pk][0]} {{')
        for n in membros:
            p += decl(n, C[n], '  ')
        p.append('}')
    for n in pos:
        if n in C and C[n]['pkg'] not in P:
            p += decl(n, C[n], '')
    declaradas = [n for n in pos if n in C]
    assert all(any(re_decl(n, l) for l in p) for n in declaradas), 'classe sem declaração no .puml'
    p.append('')
    for rel in pkg_rel:
        p.append(f'pkg_{rel[0]} ..> pkg_{rel[1]}' + (f' : {rel[3]}' if rel[3] else ''))
    for rel in rel_pg:
        a, b, tp, rot = rel[0], rel[1], rel[2], rel[3]
        mult = rel[4] if len(rel) > 4 else ''
        rot_p = rot.replace('\\n', ' ') if rot else ''
        ms = f' "{mult}"' if mult else ''
        p.append(f'{a} {SIMB[tp]}{ms} {b}' + (f' : {rot_p}' if rot_p else ''))
    for i, (texto, ancora) in enumerate(NOTAS):
        if f'nota{i}' not in presentes:
            continue
        if ancora and ancora in presentes:
            p.append(f'note bottom of {ancora}')
        else:
            p.append(f'note as N{i}')
        p += ['  ' + t for t in texto.split('\n')]
        p.append('end note')
    if 'legenda' in presentes:
        p.append('legend bottom')
        p += ['  ' + t for t in LEGENDA.split('\n')]
        p.append('endlegend')
    p.append('@enduml')
    open(f'{outdir}/{nome}.puml', 'w', encoding='utf-8').write('\n'.join(p) + '\n')
    cheias = [n for n in pos if n in C and n not in refs]
    print(f'ok {nome}: {len(cheias)} classes completas, {len(refs)} referências, {len(rel_pg)} relações, '
          f'{largura_total / 28.35:.1f} x {H / 28.35:.1f} cm (sem título); linhas (larg.) {larguras_linhas} (alt.) {alturas_linhas}')
    return set(cheias), rel_pg + pkg_rel


todas, rels = set(), []
for k, pg in enumerate(modelo['PAGINAS'], 1):
    ch, rp = pagina(pg, len(modelo['PAGINAS']), k)
    dup = todas & ch
    if dup:
        print('  aviso: classes completas em mais de uma página:', sorted(dup))
    todas |= ch
    rels += [tuple(r[:4]) for r in rp]
faltam = set(n for n, c in C.items() if c['tipo'] != 'externo' and not c.get('ref')) - todas
if faltam:
    print('  aviso: classes do modelo sem página completa:', sorted(faltam))
fora = [r for r in R if tuple(r[:4]) not in rels and not (r[2] == 'pkgdep' and modelo.get('PKGDEP_EM_OUTRA_PAGINA'))]
if fora:
    print('  aviso: relações que não aparecem em nenhuma página:', [r[:3] for r in fora])

"""Gera o DER do Pixel Rent (PlantUML + Graphviz) a partir do dump SQL e do JSON de der.py.

Uso: python3 der_emit.py <dump.sql> <der_extraido.json> <dir_diagramas> [LR|TB]
Fontes: corpo 9 pt, menor texto 8 pt (critério de legibilidade em A3 paisagem).
"""
import re, sys, json, html

sql = open(sys.argv[1], encoding='utf-8').read()
D = json.load(open(sys.argv[2]))
outdir = sys.argv[3]
RANKDIR = 'TB'
NODES = {}
T = D['tables']

def simpl(e):
    e = re.sub(r'::(character varying|text|numeric|integer)(\[\])?', '', e)
    e = e.replace('(', '').replace(')', '')
    m = re.match(r"(\w+) = ANY ARRAY\[(.*)\]$", e.strip())
    if m:
        return f"{m[1]} ∈ {{{', '.join(x.strip().strip(chr(39)) for x in m[2].split(','))}}}"
    return e.strip().replace("'", "")

checks, defaults = {}, {}
for name, body in re.findall(r'CREATE TABLE public\.(\w+) \((.*?)\n\);', sql, re.S):
    checks[name] = [simpl(x) for x in re.findall(r'CONSTRAINT \w+ CHECK \((.*)\)\s*,?\s*$', body, re.M)]
    for col, dv in re.findall(r'^\s+(\w+) [^\n]*? DEFAULT (.+?)(?: NOT NULL)?,?$', body, re.M):
        dv = re.sub(r"::[a-z ]+", '', dv).strip()
        defaults[(name, col)] = dv
seq = set(re.findall(r'ALTER TABLE ONLY public\.(\w+) ALTER COLUMN (\w+) SET DEFAULT nextval', sql))

GRUPOS = [('Catálogo de jogos', ['genero', 'jogo', 'jogo_plataforma', 'plataforma']),
          ('Mídias', ['midia', 'midia_fisica', 'midia_digital']),
          ('Pessoas', ['cliente', 'funcionario']),
          ('Locações', ['locacao', 'item_locacao']),
          ('Auditoria', ['auditoria_locacao'])]
COR = {'Catálogo de jogos': '#E8F0FE', 'Mídias': '#E6F4EA', 'Pessoas': '#FEF7E0', 'Locações': '#FCE8E6', 'Auditoria': '#F1F3F4'}
ESPECIALIZACAO = {'fk_mf_midia_tipo', 'fk_md_midia_tipo'}

def marcas(t, c):
    m = []
    if any(c in cols for _, cols in T[t]['pk']): m.append('PK')
    if any(c in f['cols'] for f in T[t]['fk']): m.append('FK')
    if any(cols == [c] for _, cols in T[t]['uk']): m.append('UK')
    return m

def uks_compostas(t):
    return [(n, cols) for n, cols in T[t]['uk'] if len(cols) > 1]

def extras_fk(t):
    ex = []
    for f in T[t]['fk']:
        ex.append(f'FK {f["nome"]} →')
        acao = (' ' + f['acao'].replace('ON DELETE', 'on delete').lower()) if f['acao'] else ''
        ex.append(f'    {f["ref"]} ({", ".join(f["rcols"])}){acao}')
        if f['nome'] in ESPECIALIZACAO:
            ex.append('    {especialização disjunta de midia}')
    if t == 'auditoria_locacao':
        ex += ['id_locacao: referência lógica a', '    locacao, sem FK (preserva DELETE)']
    return ex

def extras(t):
    ex = [f'UK {n} ({", ".join(cols)})' for n, cols in uks_compostas(t)]
    for n, tt, col, cond in D['unique_index']:
        if tt == t:
            ex += [f'UK parcial {n} ({col})', f'    WHERE {cond}']
    for x in checks[t]:
        if len(x) > 44 and '∈' in x:
            a, b = x.split('∈', 1)
            ex += [f'CHECK {a.strip()} ∈', f'    {b.strip()}']
        elif len(x) > 40 and ' AND ' in x:
            a, b = x.split(' AND ', 1)
            ex += [f'CHECK {a.strip()}', f'    AND {b.strip()}']
        else:
            ex.append(f'CHECK {x}')
    return ex

def tipo_txt(t, c):
    tp = c['tipo']
    if (t, c['nome']) in seq:
        tp += ' (sequência)'
    elif (t, c['nome']) in defaults:
        tp += ' = ' + defaults[(t, c['nome'])]
    return tp

def tipo_html(t, c):
    tx = tipo_txt(t, c)
    if len(tx) > 20 and ' = ' in tx:
        a, b = tx.split(' = ', 1)
        return html.escape(a) + '<BR/>= ' + html.escape(b)
    return html.escape(tx)

# ------------------------------------------------------------------ Graphviz (grade fixa para A3 paisagem)
import subprocess, tempfile, os
GRUPO_DE = {t: gn for gn, ts in GRUPOS for t in ts}
for t in T:
    gnome = GRUPO_DE[t]
    rows = [f'<TR><TD COLSPAN="3" BGCOLOR="#1F3864" ALIGN="CENTER"><FONT COLOR="white"><B>{t}</B></FONT></TD></TR>']
    for c in T[t]['cols']:
        mk = marcas(t, c['nome']); nome = html.escape(c['nome'])
        if 'PK' in mk: nome = f'<B><U>{nome}</U></B>'
        elif 'FK' in mk: nome = f'<I>{nome}</I>'
        chaves = ("<FONT COLOR='#1A73E8'><B>" + " ".join(mk) + "</B></FONT> ") if mk else ""
        rows.append(f'<TR><TD ALIGN="LEFT" BGCOLOR="{COR[gnome]}">{nome}</TD>'
                    f'<TD ALIGN="LEFT" BALIGN="LEFT" BGCOLOR="{COR[gnome]}"><FONT POINT-SIZE="8" COLOR="#3C4043">{tipo_html(t, c)}</FONT></TD>'
                    f'<TD ALIGN="LEFT" BGCOLOR="{COR[gnome]}"><FONT POINT-SIZE="8">{chaves}<FONT COLOR="#5F6368">{"NN" if c["nn"] else "NULL"}</FONT></FONT></TD></TR>')
    for e in extras_fk(t):
        rows.append(f'<TR><TD COLSPAN="3" ALIGN="LEFT" BGCOLOR="#F8F9FA"><FONT POINT-SIZE="8" COLOR="#1F3864">{html.escape(e)}</FONT></TD></TR>')
    for e in extras(t):
        rows.append(f'<TR><TD COLSPAN="3" ALIGN="LEFT" BGCOLOR="white"><FONT POINT-SIZE="8" COLOR="#5F6368">{html.escape(e)}</FONT></TD></TR>')
    NODES[t] = (f'label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="2" COLOR="#1F3864">'
                f'<TR><TD COLSPAN="3" BGCOLOR="{COR[gnome]}" ALIGN="LEFT"><FONT POINT-SIZE="8"><I>{gnome}</I></FONT></TD></TR>{"".join(rows)}</TABLE>>')
LEG = ('label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" COLOR="#9AA0A6">'
       '<TR><TD ALIGN="LEFT"><B>Legenda</B></TD></TR>'
       '<TR><TD ALIGN="LEFT" BALIGN="LEFT"><FONT POINT-SIZE="8"><B><U>coluna</U></B> = PK · <I>coluna</I> = FK · UK = UNIQUE<BR/>NN / NULL = NOT NULL / aceita nulo<BR/>'
       '= valor = DEFAULT · (sequência) = gerado por sequence<BR/>Sem ação rotulada = ON DELETE NO ACTION<BR/>Tracejado = referência lógica sem FK<BR/>'
       'Nome da FK e ação: rodapé azul da tabela filha<BR/>Cores: azul catálogo · verde mídias · amarelo pessoas<BR/>rosa locações · cinza auditoria</FONT></TD></TR>'
       '</TABLE>>')
NODES['legenda'] = LEG
# Medição dos nós com o próprio Graphviz
med = 'digraph M { node [shape=plain, fontname="DejaVu Sans", fontsize=9];\n' + '\n'.join(f'"{n}" [{a}];' for n, a in NODES.items()) + '\n}'
js = json.loads(subprocess.run(['dot', '-Tjson'], input=med, capture_output=True, text=True, check=True).stdout)
TAM = {o['name']: (float(o['width']) * 72, float(o['height']) * 72) for o in js['objects']}
# Grade: 4 colunas x 3 linhas; células listadas de cima para baixo dentro de cada célula
GRADE = [
    [['genero', 'legenda'], ['jogo'], ['jogo_plataforma'], ['plataforma']],
    [['midia_fisica'], ['midia'], ['midia_digital'], ['funcionario']],
    [['cliente'], ['locacao'], ['item_locacao'], ['auditoria_locacao']],
]
GX, GY, EMP = 34, 40, 12          # espaços horizontais, verticais e entre nós empilhados (pt)
larg = [max(max(TAM[n][0] for n in GRADE[r][c]) for r in range(3)) for c in range(4)]
alt = [max(sum(TAM[n][1] for n in GRADE[r][c]) + EMP * (len(GRADE[r][c]) - 1) for c in range(4)) for r in range(3)]
pos = {}
y = sum(alt) + GY * 2
for r in range(3):
    x = 0
    for c in range(4):
        yy = y
        for n in GRADE[r][c]:
            w, h = TAM[n]
            pos[n] = (x + larg[c] / 2, yy - h / 2)
            yy -= h + EMP
        x += larg[c] + GX
    y -= alt[r] + GY
g = ['digraph DER {',
     'graph [layout=neato, inputscale=72, splines=true, overlap=true, forcelabels=true, pad=0.15,',
     ' fontname="DejaVu Sans", fontsize=14, labelloc=t,',
     ' label=<<B>06 — Diagrama Entidade-Relacionamento (DER) — Pixel Rent</B><BR/><FONT POINT-SIZE="9">Modelo físico do schema public (PostgreSQL) · 12 tabelas · gerado de sql/estrutura/pixelrent_estrutura_completa.sql · as 6 views estão no 06b</FONT>>];',
     'node [shape=plain, fontname="DejaVu Sans", fontsize=9];',
     'edge [fontname="DejaVu Sans", fontsize=8, fontcolor="#3C4043", color="#3C4043", penwidth=1.2, dir=both, arrowsize=0.9];']
for n, a in NODES.items():
    g.append(f'"{n}" [{a}, pos="{pos[n][0]:.1f},{pos[n][1]:.1f}!"];')
for t, v in T.items():
    for f in v['fk']:
        nn = all(next(c for c in v['cols'] if c['nome'] == x)['nn'] for x in f['cols'])
        pkcols = [cols for _, cols in v['pk']][0]
        sub = set(pkcols) <= set(f['cols'])
        filho = 'teeodot' if sub else 'crowodot'
        pai = 'teetee' if nn else 'teeodot'
        lab = f['nome']
        if f['acao']:
            lab += '\\n' + f['acao'].replace('ON DELETE', 'on delete').lower()
        if f['nome'] in ESPECIALIZACAO:
            lab += '\\n{especialização disjunta}'
        g.append(f'"{f["ref"]}" -> "{t}" [arrowtail={pai}, arrowhead={filho}, tooltip="{lab}"];')
g.append('"locacao" -> "auditoria_locacao" [dir=none, style=dashed, color="#9AA0A6", tooltip="referência lógica (sem FK)"];')
# legenda de cardinalidade com ligações desenhadas (mesmas pontas das FKs), abaixo de plataforma
from PIL import ImageFont as _IF
_f = _IF.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 80)
x0 = pos['plataforma'][0] - TAM['plataforma'][0] / 2 + 4
yt = pos['plataforma'][1] - TAM['plataforma'][1] / 2 - 22
_m = 'digraph M { "t" [shape=plaintext, height=0.15, width=0.2, margin=0, fontname="DejaVu Sans", fontsize=8, label=<<B>Cardinalidade (pé de galinha)</B>>]; }'
_wt = float(json.loads(subprocess.run(['dot', '-Tjson'], input=_m, capture_output=True, text=True, check=True).stdout)['objects'][0]['width']) * 72
g.append(f'"lc_tit" [shape=plaintext, height=0.15, width=0.2, margin=0, fontsize=8, label=<<B>Cardinalidade (pé de galinha)</B>>, '
         f'pos="{x0 + _wt / 2:.1f},{yt:.1f}!"];')
AMOSTRAS = [('teetee', 'crowodot', '', 'pai: exatamente 1 (FK NOT NULL) · filho: 0..N'),
            ('teeodot', 'crowodot', '', 'pai: 0..1 (FK aceita NULL) · filho: 0..N'),
            ('teetee', 'teeodot', '', 'pai: 1 · filho: 0..1 (FK é a PK: subtipo)'),
            ('none', 'none', 'style=dashed, color="#9AA0A6", ', 'referência lógica, sem FK')]
for i, (cauda, cabeca, extra, texto) in enumerate(AMOSTRAS):
    yy = yt - 20 - i * 19
    g.append(f'"lc_a{i}" [shape=point, width=0.01, style=invis, pos="{x0:.1f},{yy:.1f}!"];')
    g.append(f'"lc_b{i}" [shape=point, width=0.01, style=invis, pos="{x0 + 52:.1f},{yy:.1f}!"];')
    g.append(f'"lc_a{i}" -> "lc_b{i}" [{extra}dir=both, arrowtail={cauda}, arrowhead={cabeca}];')
    _m = 'digraph M { "t" [shape=plaintext, height=0.15, width=0.2, margin=0, fontname="DejaVu Sans", fontsize=8, label="%s"]; }' % texto
    _j = json.loads(subprocess.run(['dot', '-Tjson'], input=_m, capture_output=True, text=True, check=True).stdout)
    w = float(_j['objects'][0]['width']) * 72
    g.append(f'"lc_t{i}" [shape=plaintext, height=0.15, width=0.2, margin=0, fontsize=8, label="{texto}", pos="{x0 + 60 + w / 2:.1f},{yy:.1f}!"];')
g.append('}')
open(outdir + '/fontes_renderizacao/06_der_pixelrent.dot', 'w', encoding='utf-8').write('\n'.join(g) + '\n')

# ------------------------------------------------------------------ PlantUML
p = ['@startuml 06_der_pixelrent', "' Compilado com PlantUML 1.2025.10 sem erros (etapa 4 do gerar_tudo.sh, 25/11/2026). Gerado por geradores/der_emit.py a partir do dump SQL",
     '!theme plain', 'skinparam defaultFontName "DejaVu Sans"', 'skinparam defaultFontSize 9',
     'skinparam linetype ortho', 'skinparam shadowing false',
     'skinparam entity {', '  BackgroundColor #FFFFFF', '  BorderColor #1F3864', '}', 'hide circle', 'left to right direction',
     'title 06 — Diagrama Entidade-Relacionamento (DER) — Pixel Rent\\nModelo físico do schema public (PostgreSQL) · 12 tabelas', '']
for gnome, tabs in GRUPOS:
    p.append(f'package "{gnome}" {COR[gnome]} {{')
    for t in tabs:
        p.append(f'  entity "{t}" as {t} {{')
        cols = T[t]['cols']
        pks = [c for c in cols if 'PK' in marcas(t, c['nome'])]
        for c in pks:
            p.append(f'    * {c["nome"]} : {tipo_txt(t, c)} <<{",".join(marcas(t, c["nome"]))}>>')
        p.append('    --')
        for c in cols:
            if c in pks: continue
            mk = marcas(t, c['nome'])
            p.append(f'    {"* " if c["nn"] else ""}{c["nome"]} : {tipo_txt(t, c)}{" <<" + ",".join(mk) + ">>" if mk else ""}')
        ex = [e.replace('{', '(').replace('}', ')') for e in extras(t)]
        if ex:
            p.append('    ..')
            p += [f'    {e.strip()}' for e in ex]
        p.append('  }')
    p.append('}')
p.append('')
for t, v in T.items():
    for f in v['fk']:
        nn = all(next(c for c in v['cols'] if c['nome'] == x)['nn'] for x in f['cols'])
        pkcols = [cols for _, cols in v['pk']][0]
        sub = set(pkcols) <= set(f['cols'])
        pai = '||' if nn else '|o'
        filho = 'o|' if sub else 'o{'
        rot = f['nome']
        if f['acao']:
            rot += ' [' + f['acao'].replace('ON DELETE', 'on delete').lower() + ']'
        if f['nome'] in ESPECIALIZACAO:
            rot += ' (especialização disjunta)'
        p.append(f'{f["ref"]} {pai}--{filho} {t} : {rot}')
p.append('locacao .. auditoria_locacao : referência lógica (sem FK)')
p.append('legend right\n  PK = chave primária · FK = chave estrangeira · UK = UNIQUE · * = NOT NULL\n'
         '  = valor = DEFAULT · (sequência) = gerado por sequence\n'
         '  ||--o{ = um para zero ou muitos · |o--o{ = zero ou um para zero ou muitos\n'
         '  ||--o| = um para zero ou um (especialização disjunta de midia)\n'
         '  sem rótulo de ação = ON DELETE NO ACTION · linha pontilhada = referência lógica sem FK\n'
         '  As 6 views não fazem parte do DER (ver 06b).\nendlegend')
p.append('@enduml')
open(outdir + '/06_der_pixelrent.puml', 'w', encoding='utf-8').write('\n'.join(p) + '\n')
print('ok DER', RANKDIR)

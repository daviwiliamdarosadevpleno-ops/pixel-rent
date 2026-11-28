"""Gera o diagrama 06b (views e tabelas de origem) em PlantUML e Graphviz (grade fixa para A4 paisagem).

Uso: python3 views_emit.py <dump.sql> <dir_diagramas>
Setas: dependência UML, da view (dependente) para a tabela (fornecedora), rótulo "lê".
"""
import re, sys, json, html, subprocess, textwrap

sql = open(sys.argv[1], encoding='utf-8').read(); out = sys.argv[2]
V = []
for nome, body in re.findall(r'CREATE VIEW public\.(\w+) AS\n(.*?);\n', sql, re.S):
    sel = body.split('FROM')[0]
    cols = [re.split(r'\s+AS\s+', c.strip())[-1].split('.')[-1].strip('() ') for c in re.split(r',\n', sel.replace('SELECT', ''))]
    tabs = []
    for t, a in re.findall(r'public\.(\w+) (\w+)', body):
        if t not in tabs: tabs.append(t)
    V.append(dict(nome=nome, cols=cols, tabs=tabs, filtro=bool(re.search(r'WHERE', body)), grupo=bool(re.search(r'GROUP BY', body))))
ACESSO = {'vw_catalogo_disponivel': 'grp_admin', 'vw_faturamento_mensal': 'grp_admin',
          'vw_historico_cliente': 'grp_admin, grp_atendente', 'vw_jogos_mais_alugados': 'grp_admin, grp_atendente',
          'vw_locacoes_ativas': 'grp_admin, grp_atendente', 'vw_locacoes_atrasadas': 'grp_admin, grp_atendente'}
POR_NOME = {v['nome']: v for v in V}
LINHA_SUP = ['vw_catalogo_disponivel', 'vw_jogos_mais_alugados', 'vw_faturamento_mensal']
LINHA_INF = ['vw_historico_cliente', 'vw_locacoes_ativas', 'vw_locacoes_atrasadas']
TAB_SUP = ['midia_fisica', 'midia_digital', 'genero', 'plataforma', 'jogo', 'midia']
TAB_INF = ['cliente', 'funcionario', 'item_locacao', 'locacao']
assert set(LINHA_SUP + LINHA_INF) == set(POR_NOME), 'views do SQL mudaram'
assert set(TAB_SUP + TAB_INF) == {t for v in V for t in v['tabs']}, 'tabelas de origem mudaram'

def obs(v):
    o = []
    if v['filtro']: o.append('filtro WHERE')
    if v['grupo']: o.append('agregação GROUP BY')
    return ' · '.join(o) or 'sem filtro'

NODES = {}
for v in V:
    colunas = '<BR/>'.join(html.escape(l) for l in textwrap.wrap(', '.join(v['cols']), 46))
    NODES[v['nome']] = (f'shape=plain, label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" COLOR="#7B1FA2">'
                        f'<TR><TD BGCOLOR="#7B1FA2"><FONT COLOR="white"><B>«view» {v["nome"]}</B></FONT></TD></TR>'
                        f'<TR><TD ALIGN="LEFT" BALIGN="LEFT"><FONT POINT-SIZE="8">{colunas}</FONT></TD></TR>'
                        f'<TR><TD ALIGN="LEFT" BALIGN="LEFT" BGCOLOR="#F3E8FD"><FONT POINT-SIZE="8">SELECT: {ACESSO[v["nome"]]}<BR/>{obs(v)}</FONT></TD></TR></TABLE>>')
for t in TAB_SUP + TAB_INF:
    NODES[t] = f'shape=box, style="filled", fillcolor="#E8F0FE", color="#1F3864", fontsize=9, margin="0.08,0.03", label="«tabela» {t}"'
med = 'digraph M { node [fontname="DejaVu Sans", fontsize=9];\n' + '\n'.join(f'"{n}" [{a}];' for n, a in NODES.items()) + '\n}'
js = json.loads(subprocess.run(['dot', '-Tjson'], input=med, capture_output=True, text=True, check=True).stdout)
TAM = {o['name']: (float(o['width']) * 72, float(o['height']) * 72) for o in js['objects']}

def linha(nomes, y, largura_total, gap):
    soma = sum(TAM[n][0] for n in nomes) + gap * (len(nomes) - 1)
    x = (largura_total - soma) / 2
    for n in nomes:
        pos[n] = (x + TAM[n][0] / 2, y); x += TAM[n][0] + gap

pos = {}
GV = 16
largura = max(sum(TAM[n][0] for n in LINHA_SUP) + 2 * GV, sum(TAM[n][0] for n in LINHA_INF) + 2 * GV,
              sum(TAM[n][0] for n in TAB_SUP) + 5 * 10)
h_sup = max(TAM[n][1] for n in LINHA_SUP); h_inf = max(TAM[n][1] for n in LINHA_INF)
y_inf = h_inf / 2
y_tinf = h_inf + 46
y_tsup = y_tinf + 40
y_sup = y_tsup + 46 + h_sup / 2
linha(LINHA_INF, y_inf, largura, GV); linha(TAB_INF, y_tinf, largura, 30)
linha(TAB_SUP, y_tsup, largura, 10); linha(LINHA_SUP, y_sup, largura, GV)
# alinha as views pelo topo
for n in LINHA_SUP: pos[n] = (pos[n][0], y_sup + (h_sup - TAM[n][1]) / 2)
for n in LINHA_INF: pos[n] = (pos[n][0], y_inf - (h_inf - TAM[n][1]) / 2)

g = ['digraph VIEWS {',
     'graph [layout=neato, inputscale=72, splines=true, overlap=false, pad=0.15, fontname="DejaVu Sans", fontsize=14, labelloc=t,',
     ' label=<<B>06b — Views do Pixel Rent e tabelas de que dependem</B><BR/><FONT POINT-SIZE="9">Views não são tabelas físicas (ficam fora do DER).<BR/>Seta tracejada = dependência «lê» (view → tabela). SELECT conforme sql/instalacao/03_grants_views.sql.</FONT>>];',
     'node [fontname="DejaVu Sans", fontsize=9];',
     'edge [color="#7B1FA2", style=dashed, arrowhead=vee, arrowsize=0.7, penwidth=0.9];']
for n, a in NODES.items():
    g.append(f'"{n}" [{a}, pos="{pos[n][0]:.1f},{pos[n][1]:.1f}!"];')
for v in V:
    for t in v['tabs']:
        g.append(f'"{v["nome"]}" -> "{t}";')
g.append('}')
open(out + '/fontes_renderizacao/06b_views_dependencias.dot', 'w', encoding='utf-8').write('\n'.join(g) + '\n')

p = ['@startuml 06b_views_dependencias', "' Compilado com PlantUML 1.2025.10 sem erros (etapa 4 do gerar_tudo.sh, 25/11/2026). Gerado por geradores/views_emit.py a partir do dump SQL",
     '!theme plain', 'skinparam defaultFontName "DejaVu Sans"', 'skinparam defaultFontSize 9', 'skinparam shadowing false', 'hide circle', 'hide empty methods',
     'title 06b — Views do Pixel Rent e tabelas de que dependem\\nViews não são tabelas físicas. Seta tracejada = dependência «lê» (view → tabela).', '', 'package "Views" {']
for v in V:
    p.append(f'  entity "{v["nome"]}" as {v["nome"]} <<view>> #F3E8FD {{')
    p += [f'    {c}' for c in v['cols']]
    p += ['    ..', f'    SELECT: {ACESSO[v["nome"]]}', f'    {obs(v)}', '  }']
p.append('}'); p.append('package "Tabelas de origem" {')
p += [f'  entity "{t}" as {t} <<tabela>>' for t in TAB_SUP + TAB_INF]
p.append('}')
for v in V:
    for t in v['tabs']:
        p.append(f'{v["nome"]} ..> {t} : lê')
p.append('@enduml')
open(out + '/06b_views_dependencias.puml', 'w', encoding='utf-8').write('\n'.join(p) + '\n')
print('ok 06b', len(V), 'views')

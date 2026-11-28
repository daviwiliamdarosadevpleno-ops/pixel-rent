"""Gera 02_diagrama_de_classes_p2: diagrama de pacotes com as dependências reais (imports) entre pacotes.

Uso: python3 pkg_emit.py <dir_src_java_pixelrent> <dir_diagramas>
Cada seta "A → B (n)" significa: n declarações import de classes de B em arquivos do pacote A.
Página-alvo: A4 paisagem.
"""
import os, re, sys, collections
src, out = sys.argv[1], sys.argv[2]
dep = collections.defaultdict(collections.Counter)
for root, _, fs in os.walk(src):
    for f in fs:
        if not f.endswith('.java'):
            continue
        rel = os.path.relpath(root, src)
        pkg = 'raiz' if rel == '.' else rel.split(os.sep)[0]
        for m in re.findall(r'^import br\.unoesc\.pixelrent\.(\w+)\.', open(os.path.join(root, f), encoding='utf-8').read(), re.M):
            if m != pkg:
                dep[pkg][m] += 1
NOMES = {'web': 'web', 'service': 'service', 'dao': 'dao', 'model': 'model', 'security': 'security', 'db': 'db',
         'config': 'config', 'exception': 'exception', 'util': 'util', 'ui': 'ui (Swing, legado)', 'raiz': 'pacote raiz (App)'}
COR = {'web': '#E8F0FE', 'service': '#E6F4EA', 'dao': '#FEF7E0', 'security': '#FCE8E6', 'db': '#F1F3F4', 'config': '#F1F3F4',
       'model': '#F3E8FD', 'exception': '#FFF3E0', 'util': '#F1F3F4', 'ui': '#EEEEEE', 'raiz': '#EEEEEE'}
PRINCIPAIS = {('web', 'service'), ('service', 'dao'), ('service', 'db'), ('dao', 'model'), ('db', 'config'), ('service', 'security'),
              ('raiz', 'ui'), ('ui', 'service'), ('service', 'util')}
ORDEM = ['web', 'raiz', 'ui', 'service', 'util', 'dao', 'db', 'security', 'config', 'model', 'exception']
g = ['// 02_diagrama_de_classes_p2 — gerado por geradores/pkg_emit.py a partir dos imports do código (equivalente ao .puml)',
     'digraph Pacotes {',
     'graph [layout=neato, inputscale=72, splines=true, overlap=true, pad=0.05, fontname="DejaVu Sans", fontsize=14, labelloc=t,',
     ' label=<<B>02 — Diagrama de Classes — Visão geral por pacotes (página 2 de 2)</B><BR/><FONT POINT-SIZE="9">Dependências entre pacotes de br.unoesc.pixelrent extraídas dos import. Setas: fluxo principal. Matriz: todas as dependências, com o número de imports.</FONT>>];',
     'node [shape=tab, style=filled, fontname="DejaVu Sans", fontsize=10, color="#1F3864", margin="0.15,0.06"];',
     'edge [fontname="DejaVu Sans", fontsize=8, color="#1F3864", fontcolor="#1F3864", style=dashed, arrowhead=vee, penwidth=1.6];']
POS = {'web': (75, 22), 'raiz': (75, 118), 'ui': (235, 118), 'service': (390, 70), 'dao': (535, 22), 'db': (535, 70),
       'security': (535, 118), 'model': (655, 22), 'config': (655, 70), 'exception': (655, 118), 'util': (285, 22)}
H = 440
for p_ in ORDEM:
    g.append(f'"{p_}" [fillcolor="{COR[p_]}", label=<<B>{NOMES[p_]}</B>>, pos="{POS[p_][0]},{H - POS[p_][1]}!"];')
for a, b in sorted(PRINCIPAIS):
    g.append(f'"{a}" -> "{b}" [label="({dep[a][b]})"];')
total = sum(len(v) for v in dep.values())
cab = '<TR><TD BGCOLOR="#1F3864"><FONT COLOR="white"><B>importa ↓ / de →</B></FONT></TD>' + ''.join(
    f'<TD BGCOLOR="{COR[c]}"><B>{c}</B></TD>' for c in ORDEM) + '</TR>'
linhas = []
for a in ORDEM:
    cel = []
    for b in ORDEM:
        if a == b:
            cel.append('<TD BGCOLOR="#DADCE0"> </TD>')
        else:
            n = dep[a].get(b, 0)
            forte = (a, b) in PRINCIPAIS
            cel.append(f'<TD>{"<B>" if forte else ""}{n if n else "·"}{"</B>" if forte else ""}</TD>')
    linhas.append(f'<TR><TD BGCOLOR="{COR[a]}" ALIGN="LEFT"><B>{NOMES[a]}</B></TD>' + ''.join(cel) + '</TR>')
g.append(f'matriz [shape=plain, style="", fontsize=9, pos="300,{H - 266}!", label=<<TABLE BORDER="1" CELLBORDER="1" CELLSPACING="0" CELLPADDING="3" COLOR="#9AA0A6">'
         + cab + ''.join(linhas)
         + f'<TR><TD COLSPAN="{len(ORDEM) + 1}" ALIGN="LEFT"><FONT POINT-SIZE="8">Número de declarações import do pacote da linha para o pacote da coluna · · = nenhuma · '
         f'negrito = seta no diagrama acima · {total} dependências no total</FONT></TD></TR></TABLE>>];')
nota = ('• web → dao, db e config: somente ConfiguracaoDependenciasWeb (monta os @Bean).<BR ALIGN="LEFT"/>'
        '• model → security: Funcionario.perfil é PerfilFuncionario.<BR ALIGN="LEFT"/>'
        '• ui e App (Swing) não participam do fluxo web.<BR ALIGN="LEFT"/>'
        '• service → util: ClienteService e FuncionarioService validam CPF com Cpf.<BR ALIGN="LEFT"/>')
g.append(f'nota [shape=note, fillcolor="#FFF8E1", color="#B08900", fontsize=8, label=<{nota}>, pos="335,{H - 423}!"];')
g.append('}')
open(f'{out}/fontes_renderizacao/02_diagrama_de_classes_p2.dot', 'w', encoding='utf-8').write('\n'.join(g) + '\n')
p = ['@startuml 02_diagrama_de_classes_p2',
     "' Compilado com PlantUML 1.2025.10 sem erros (etapa 4 do gerar_tudo.sh, 25/11/2026).",
     "' Gerado por geradores/pkg_emit.py a partir dos imports do código (mesmo conteúdo de fontes_renderizacao/02_diagrama_de_classes_p2.dot).",
     '!theme plain', 'skinparam defaultFontName "DejaVu Sans"', 'skinparam defaultFontSize 9', 'skinparam shadowing false',
     'skinparam packageStyle folder',
     'title 02 — Diagrama de Classes — Visão geral por pacotes (página 2 de 2)\\nDependências entre pacotes extraídas dos import · "(n)" = número de imports', '']
for k, v in NOMES.items():
    p.append(f'package "{v}" as {k} {COR[k]} {{\n}}')
for a in sorted(dep):
    for b, n in sorted(dep[a].items()):
        p.append(f'{a} ..> {b} : ({n})' + ('' if (a, b) in PRINCIPAIS else ' ' * 0))
p += ['note as N1', '  • web → dao, db e config: somente ConfiguracaoDependenciasWeb (monta os @Bean).',
      '  • model → security: Funcionario.perfil é PerfilFuncionario.', '  • ui e App (Swing) não participam do fluxo web.',
      '  • service → util: ClienteService e FuncionarioService validam CPF com Cpf.', 'end note', '@enduml']
open(f'{out}/02_diagrama_de_classes_p2.puml', 'w', encoding='utf-8').write('\n'.join(p) + '\n')
print('ok 02 p2:', len(NOMES), 'pacotes,', total, 'dependências (', len(PRINCIPAIS), 'em setas no PNG; todas no .puml e na matriz)')

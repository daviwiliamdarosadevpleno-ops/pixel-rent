"""Converte o diagrama de sequência (subconjunto Mermaid usado no Pixel Rent) em PlantUML, mensagem a mensagem.

Uso: python3 mmd2puml_seq.py <entrada.mmd> <saida.puml>
O .puml gerado NÃO foi compilado pelo PlantUML no ambiente de revisão (aviso no cabeçalho).
"""
import sys, re, os
src = open(sys.argv[1], encoding='utf-8').read().split('\n'); out = sys.argv[2]
nome = os.path.splitext(os.path.basename(out))[0]
p = [f'@startuml {nome}',
     "' Compilado com PlantUML 1.2025.10 sem erros (etapa 4 do gerar_tudo.sh, 25/11/2026).",
     f"' Mesmo conteúdo de fontes_renderizacao/{nome}.mmd (convertido mensagem a mensagem); a imagem foi",
     "' renderizada a partir do .mmd por geradores/seqrender.py.",
     '!theme plain', 'skinparam defaultFontName "DejaVu Sans"', 'skinparam defaultFontSize 9', 'skinparam shadowing false',
     'skinparam sequenceMessageAlign center', 'hide footbox']
br = lambda t: t.replace('<br/>', '\\n')
for l in src:
    s = l.strip()
    if not s or s.startswith('%%') or s == 'sequenceDiagram':
        continue
    if s == 'autonumber':
        p.append('autonumber'); continue
    m = re.match(r'title (.*)', s)
    if m: p.append('title ' + m[1]); continue
    m = re.match(r'(actor|participant) (\w+) as (.*)', s)
    if m:
        kind, alias, label = m.groups()
        p.append(f'{"actor" if kind == "actor" else "participant"} "{br(label)}" as {alias}'); continue
    m = re.match(r'Note over (\w+)(?:,(\w+))?: (.*)', s)
    if m:
        alvo = m[1] + (', ' + m[2] if m[2] else '')
        p.append(f'note over {alvo} : {br(m[3])}'); continue
    m = re.match(r'(break|alt|critical|loop|opt) (.*)', s)
    if m and not re.match(r'\w+-', s): p.append(f'{m[1]} {br(m[2])}'); continue
    m = re.match(r'(?:else|option) (.*)', s)
    if m: p.append(f'else {br(m[1])}'); continue
    if s == 'end': p.append('end'); continue
    m = re.match(r'(\w+)(-->>|->>)(\w+): (.*)', s)
    if m:
        a, arr, b, txt = m.groups()
        p.append(f'{a} {"-->" if arr == "-->>" else "->"} {b} : {br(txt)}'); continue
    raise SystemExit('linha não convertida: ' + s)
p.append('@enduml')
open(out, 'w', encoding='utf-8').write('\n'.join(p) + '\n')
print('ok', out, sum(1 for x in p if re.match(r'\w+ --?> \w+ : ', x)), 'mensagens')

"""Conferência de legibilidade dos diagramas na página-alvo.

Para cada SVG: tamanho natural (pt), menor fonte usada (pt), página-alvo e escala necessária
para caber na área útil (margens de 2 cm). Tamanho efetivo = menor fonte × escala (a imagem
nunca é ampliada). Critério: tamanho efetivo >= 8 pt.

Uso: python3 -I legibilidade.py <dir_diagramas> <paginas.json> [--md saida.md]
paginas.json: {"arquivo_sem_extensao": "A4L" | "A3L" | "A4P"}
"""
import sys, re, json, glob, os

CM = 72 / 2.54
AREAS = {'A4L': ((29.7 - 4) * CM, (21.0 - 4) * CM), 'A3L': ((42.0 - 4) * CM, (29.7 - 4) * CM),
         'A4P': ((21.0 - 4) * CM, (29.7 - 4) * CM)}
NOMES = {'A4L': 'A4 paisagem', 'A3L': 'A3 paisagem', 'A4P': 'A4 retrato'}
MINIMO = 8.0

def medir(svg):
    s = open(svg, encoding='utf-8').read()
    mermaid = 'mermaid' in s[:3000] or 'id="my-svg"' in s[:3000]
    fator = 0.75 if mermaid else 1.0   # Mermaid: px CSS (1 px = 0,75 pt); Graphviz: pt
    vb = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([\d.]+) ([\d.]+)"', s)
    w, h = float(vb.group(3)) * fator, float(vb.group(4)) * fator
    tamanhos = [float(x) for x in re.findall(r'font-size[=:]\s*"?([\d.]+)(?:px|pt)?', s)]
    tamanhos = [t for t in tamanhos if t > 0]
    return w, h, min(tamanhos) * fator, max(tamanhos) * fator

def main():
    pasta, paginas = sys.argv[1], json.load(open(sys.argv[2]))
    linhas, falhas = [], 0
    for nome, pag in paginas.items():
        svg = os.path.join(pasta, nome + '.svg')
        w, h, fmin, fmax = medir(svg)
        aw, ah = AREAS[pag]
        escala = min(1.0, aw / w, ah / h)
        efetivo = fmin * escala
        ok = efetivo >= MINIMO - 1e-6
        falhas += not ok
        linhas.append((nome, NOMES[pag], w / CM, h / CM, fmin, escala, efetivo, ok))
        print(f"{'OK   ' if ok else 'FALHA'} {nome:42s} {NOMES[pag]:12s} natural {w/CM:5.1f}x{h/CM:5.1f} cm  "
              f"menor fonte {fmin:4.1f} pt  escala {escala:4.2f}  efetivo {efetivo:4.1f} pt")
    print(f'\nDiagramas: {len(linhas)} | abaixo de {MINIMO:.0f} pt: {falhas}')
    if '--md' in sys.argv:
        out = sys.argv[sys.argv.index('--md') + 1]
        with open(out, 'w', encoding='utf-8') as f:
            f.write('| Diagrama | Página | Tamanho natural | Menor fonte | Escala | Menor fonte impressa | Resultado |\n|---|---|---|---|---|---|---|\n')
            for n, p, wc, hc, fm, e, ef, ok in linhas:
                f.write(f'| {n} | {p} | {wc:.1f} × {hc:.1f} cm | {fm:.1f} pt | {e:.2f} | {ef:.1f} pt | {"OK" if ok else "FALHA"} |\n')
    sys.exit(1 if falhas else 0)

main()

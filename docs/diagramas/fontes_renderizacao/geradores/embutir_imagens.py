"""Embute em base64 as imagens referenciadas pelos .svg gerados pelo Graphviz (ex.: ator.png do 01),
para que cada .svg abra sozinho. Uso: python3 -I embutir_imagens.py <dir_diagramas> <dir_imagens>"""
import base64, glob, os, re, sys
diag, imgs = sys.argv[1], sys.argv[2]
for svg in glob.glob(os.path.join(diag, '*.svg')):
    s = open(svg, encoding='utf-8').read()
    def troca(m):
        caminho = os.path.join(imgs, m.group(1))
        dados = base64.b64encode(open(caminho, 'rb').read()).decode()
        return f'xlink:href="data:image/png;base64,{dados}"'
    novo = re.sub(r'xlink:href="([^"#:]+\.png)"', troca, s)
    if novo != s:
        open(svg, 'w', encoding='utf-8').write(novo)
        print('ok imagem embutida em', os.path.basename(svg))

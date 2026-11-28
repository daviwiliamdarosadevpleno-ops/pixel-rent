#!/bin/bash
# Regenera fontes (.dot/.puml), imagens (.png 150 dpi e .svg) e as conferências dos diagramas do Pixel Rent.
# Uso (a partir de docs/diagramas):  bash fontes_renderizacao/geradores/gerar_tudo.sh <raiz_do_projeto>
# Requer: Python 3 com Pillow e SciPy, Graphviz (dot), rsvg-convert e Java.
# PlantUML: passe o caminho do plantuml.jar em PLANTUML_JAR para compilar os .puml (etapa 4); sem ele, a etapa é pulada e avisada.
set -e
RAIZ="$1"; G=fontes_renderizacao/geradores
SQL="$RAIZ/sql/estrutura/pixelrent_estrutura_completa.sql"; JAVA="$RAIZ/src/main/java/br/unoesc/pixelrent"
# 1) fontes geradas por script
TMP=$(mktemp -d)
python3 -I $G/der.py "$SQL" "$TMP"
python3 -I $G/der_emit.py "$SQL" "$TMP/der_extraido.json" .
python3 -I $G/views_emit.py "$SQL" .
python3 -I $G/uc_emit.py .
for m in cd_02_geral cd_02a cd_02b cd_02c; do python3 -I $G/class_layout.py $G/modelos/$m.py .; done
python3 -I $G/pkg_emit.py "$JAVA" .
python3 -I $G/layout_raias.py fontes_renderizacao/05_atividades_processo_locacao.dot $G/layouts/layout_05.json
python3 -I $G/layout_raias.py fontes_renderizacao/05b_atividades_validacao_banco.dot $G/layouts/layout_05b.json
for n in 03a_sequencia_formulario_locacao 03_sequencia_registro_locacao 03b_sequencia_execucao_banco 03c_sequencia_tratamento_falhas; do
  python3 -I $G/mmd2puml_seq.py fontes_renderizacao/$n.mmd $n.puml
done
# 2) imagens
for f in fontes_renderizacao/*.dot; do n=$(basename "$f" .dot)
  dot -Gimagepath=fontes_renderizacao -Tpng -Gdpi=150 "$f" -o "$n.png"; dot -Gimagepath=fontes_renderizacao -Tsvg "$f" -o "$n.svg"
done
for f in fontes_renderizacao/*.mmd; do n=$(basename "$f" .mmd)
  python3 -I $G/seqrender.py "$f" "$n.svg" && rsvg-convert -d 150 -p 150 "$n.svg" -o "$n.png"
done
python3 -I $G/embutir_imagens.py . fontes_renderizacao
# 3) conferências
python3 -I $G/legibilidade.py . $G/paginas.json
python3 -I $G/conferir.py "$JAVA" "$SQL" . $G/modelos "$RAIZ/src/main/resources/templates/fragments/layout.html"
# 4) compilação real dos .puml com PlantUML (sintaxe e renderização); imagens de conferência em plantuml_render/
if [ -n "$PLANTUML_JAR" ] && [ -f "$PLANTUML_JAR" ]; then
  mkdir -p plantuml_render
  java -Djava.awt.headless=true -jar "$PLANTUML_JAR" -failfast2 -checkonly *.puml
  java -Djava.awt.headless=true -jar "$PLANTUML_JAR" -tsvg -o plantuml_render *.puml
  if grep -l "Syntax Error" plantuml_render/*.svg; then echo "ERRO: algum .puml não compilou"; exit 1; fi
  echo "PlantUML: $(ls *.puml | wc -l) arquivos compilados sem erro"
else
  echo "AVISO: PLANTUML_JAR não informado; os .puml NÃO foram compilados nesta execução"
fi

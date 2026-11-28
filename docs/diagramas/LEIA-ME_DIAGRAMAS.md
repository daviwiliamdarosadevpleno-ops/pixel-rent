# Pixel Rent — Diagramas de Engenharia de Software I (versão 3)

Comece por `docs/diagramas/REVISAO_FINAL_DIAGRAMAS.md`. Ele traz o relatório desta revisão e a tabela de requisitos do enunciado.

Esta versão atualiza os diagramas da reauditoria v2 para o código revisado e validado em Programação II, que está em `Pixel_Rent_Validacao/pixel-rent-github`.

## O que colocar no projeto

| Deste pacote | Para o projeto | Observação |
|---|---|---|
| `docs/diagramas/` | `docs/diagramas/` (confirmar `docs` × `Docs`, item I-17) | Substitui a versão v2 desta pasta. Contém 20 diagramas (`.puml`, `.png`, `.svg`), `plantuml_render/` (imagens geradas pelo PlantUML), `fontes_renderizacao/` (fontes e geradores) e os documentos. |
| `historico/reauditoria_v2/` | Não é preciso copiar | Cópia integral e sem alterações dos diagramas da v2, para comparação ou recuperação. |

**Para impressão,** use os `.png`/`.svg` de `docs/diagramas/`. Eles têm a legibilidade medida (≥ 8 pt em A4 ou A3 paisagem, conforme `INVENTARIO_E_RASTREABILIDADE.md`). As imagens de `plantuml_render/` provam que os `.puml` compilam, mas usam o layout automático do PlantUML.

## Resumo

- **Diagramas sem mudança de conteúdo:** 01, 02a p2, 03a, 04, 05b (só sintaxe do `.puml`), 06 e 06b. As imagens são idênticas às da v2.
- **Diagramas atualizados:** 02 p1 e p2, 02a p1, 02b p2, 02c p1 a p3, 03, 03b, 03c e 05.
  - `Transacao` aparece no lugar de `OperacaoTransacional`.
  - A herança de Gênero/Plataforma (`CatalogoNomeDao`/`CatalogoNomeService`) está desenhada.
  - A mídia aparece como `Midia` ◆ `DetalheMidia` (`sealed`) ⊳ `MidiaFisica`/`MidiaDigital`.
  - `Permissao` tem 15 valores, e o `JogoService` ganhou `podeExcluir`/`podeAlterarPlataformas`.
  - `Cpf` está no novo pacote `util`.
- **Página nova:** `02c_classes_cadastros_p4` (Gênero e Plataforma). Agora são 20 `.puml`; antes eram 19.
- **PlantUML 1.2025.10:** 20 de 20 `.puml` compilam sem erro. Na v2, 05 e 05b tinham erros de sintaxe, já corrigidos.
- **Conferências:** consistência com 1.094 verificações e 0 falhas; legibilidade com 20 de 20 páginas ≥ 8 pt.

## O que não foi feito

- Nenhum código Java, script SQL, banco, configuração ou README foi alterado.
- Nenhum commit nem push foi feito.
- Os requisitos 6 (planejamento de atividades) e 7 (Git/GitHub) do enunciado de ES I não puderam ser verificados com o material recebido. A equipe precisa anexar as evidências.

## Como regenerar

```bash
cd docs/diagramas
PLANTUML_JAR=/caminho/plantuml.jar bash fontes_renderizacao/geradores/gerar_tudo.sh <raiz_do_projeto>
```

Detalhes em `docs/diagramas/INVENTARIO_E_RASTREABILIDADE.md`, seção 8.

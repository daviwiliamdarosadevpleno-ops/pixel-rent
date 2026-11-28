# Pixel Rent — Atualização e auditoria final dos diagramas de Engenharia de Software (versão 3)

Equipe Erro404 — UNOESC. Revisão de 25/11/2026, posterior à reauditoria v2 (`docs/historico/REVISAO_DIAGRAMAS_v2.md`) e à revisão de Programação II.

**Objetivo:** fazer os diagramas representarem o código revisado e validado de `Pixel_Rent_Validacao/pixel-rent-github`, que a equipe informou estar validado (`mvn clean verify`, 92 unitários, 22 + 7 ITs, testes manuais). O trabalho visual aprovado foi preservado, e os `.puml` passaram a compilar no PlantUML.

**Fonte de verdade:** o código atual. Também usados: o enunciado oficial, os diagramas, fontes e geradores da v2 e a documentação existente.

**Não foram alterados:** código Java, scripts SQL, banco de dados, credenciais, configurações e o README principal. Nenhum commit nem push foi feito. Os diagramas da v2 foram preservados integralmente em `historico/reauditoria_v2/` no pacote de entrega.

---

## 1. Diagramas que não precisaram de alterações

O conteúdo destes diagramas continua correto para o código atual. O banco não mudou, e os nomes de classes e métodos citados continuam existindo (conferido por script). Imagens `.png`/`.svg` e fontes `.dot`/`.mmd` são **idênticas byte a byte** às da v2. No `.puml`, mudou apenas a linha 2: o aviso "SINTAXE NÃO COMPILADA" foi trocado pelo registro da compilação.

| Diagrama | Por que continua correto |
|---|---|
| 01 — Casos de uso | Os casos "Excluir jogo" e "Alterar plataformas de jogo existente" continuam exclusivos do Administrador; só o mecanismo mudou (permissões `JOGOS_EXCLUIR` e `JOGOS_PLATAFORMAS` em vez de comparação de perfil), e o diagrama não depende dele. |
| 02a p2 — Conexões, configuração, exceções | Nenhuma classe da página mudou. |
| 03a — Sequência do formulário (GET) | `LocacaoController.nova`, `listarClientesAtivos`, `listarMidiasDisponiveis`, `abrirSomenteLeitura`: inalterados. |
| 04 — Estados da mídia | Regras do banco inalteradas; `MidiaDao.atualizarBaseDisponivel` e `excluirDisponivel` continuam públicos e iguais. |
| 05b — Validações do banco | Conteúdo inalterado. Só o `.puml` teve **correção de sintaxe** (seção 4); a imagem é a mesma. |
| 06 — DER | Banco inalterado (12 tabelas, 11 FKs, mesmas colunas). |
| 06b — Views | Banco inalterado (6 views). |

---

## 2. Diagramas modificados e justificativas

| Diagrama | O que mudou | Justificativa (código atual) |
|---|---|---|
| **02 p1** — visão geral | **90 tipos** (eram 83): + `Transacao` (db), `CatalogoNomeService`, `CatalogoNomeDao` (abstratas), `DetalheMidia` (interface `sealed`), `MidiaFisica`, `MidiaDigital`, `Cpf` (pacote novo `util`). Novas heranças (4) e realizações (2). Espaçamento vertical reduzido para manter ≥ 8 pt em A3. | Arquivos novos em `src/main/java`. |
| **02 p2** — pacotes | 11 pacotes (+ `util`), **32 dependências** (eram 30): novas `dao → db` (1) e `service → util` (2); contagens atualizadas (por exemplo `service → db` 10 → 14, `service → exception` 31 → 28, `dao → model` 17 → 19). Nota sobre `util`. | Contagem real dos `import`. |
| **02a p1** — segurança | `Permissao` com **15 valores** (+ `JOGOS_EXCLUIR`, `JOGOS_PLATAFORMAS`, na ordem do código). `PoliticaAcesso` com a sobrecarga `exigir(sessao, permissao, mensagemNegacao)` e a regra "FUNCIONARIO: 6 permissões · ADMINISTRADOR: as 15". | `security/Permissao.java`, `PoliticaAcesso.java`. |
| **02b p1** — controllers e services de operação | Só a renumeração de páginas; o conteúdo é o mesmo. | — |
| **02b p2** — DAOs de operação | **Removidos** `OperacaoDao::OperacaoTransacional` e a nota "interface duplicada em `FuncionarioService`". **Incluídos** `Transacao` (`final`, utilitária) com `+ executar(conexao: Connection, bloco: Bloco<T>): T {static}`, `- desfazer` e `- restaurar`; `Transacao::Bloco<T>` (⊕ aninhada, `FunctionalInterface`). Dependências `executar()` de `OperacaoDao`, `FuncionarioService`, `JogoService` e `MidiaService`. `executarComContextoAuditoria(…, operacao: Transacao.Bloco<T>)`. Nota de transação reescrita e nota nova sobre `Transacao` como único ponto de commit/rollback. Records reorganizados em colunas de 2 (legibilidade). | `db/Transacao.java`; `Transacao.executar` usado exatamente nessas 4 classes. |
| **02c p1** — controllers | `JogoController`: regra «model recebe podeExcluir e podeAlterarPlataformas do service». Gênero/Plataforma Service marcados `final`. Legenda: `#` protegido, itálico = abstrata/interface, triângulo (herança/realização), losango cheio (composição). | `web/JogoController.java`. |
| **02c p2** — services e DAOs | `JogoService`: `+ podeExcluir`, `+ podeAlterarPlataformas`, `atualizar «plataformas só com JOGOS_PLATAFORMAS»`, `excluir «exige JOGOS_EXCLUIR»`. `MidiaService.validar` cria `MidiaFisica`/`MidiaDigital`. `MidiaDao`: `+ inserirDetalhe` / `+ atualizarDetalhe` (`DetalheMidia`), e `inserirFisica`…`atualizarDigital` agora **privados**. `Cpf` e a referência a `Transacao`. Gênero/Plataforma saíram desta página (ver p4). | Código atual; a v2 mostrava os métodos do `MidiaDao` como públicos. |
| **02c p3** — records | `Midia` deixou de ter os campos físicos/digitais: componentes reais `(idMidia, idJogo, tituloJogo, idPlataforma, nomePlataforma, status, valorDiaria, detalhe: DetalheMidia)` e métodos que delegam (`tipo()`, `identificacao()`, `codigoBarras()`…). **Composição** `Midia ◆— DetalheMidia`; `DetalheMidia` «interface» «sealed»; `MidiaFisica` e `MidiaDigital` (records com `TIPO`, `tipo()`, `identificacao()`) **realizam** a interface. `MidiaDao → DetalheMidia «switch»`. Nota de polimorfismo. | `model/Midia.java`, `DetalheMidia.java`, `MidiaFisica.java`, `MidiaDigital.java`. |
| **02c p4** — **nova** | Hierarquia de Gênero/Plataforma: `CatalogoNomeService` (abstrata: campos, construtor protegido, os 5 métodos públicos) ⊲ `GeneroService`, `PlataformaService` (`final`, só construtor); `CatalogoNomeDao` (abstrata: SQL montada da tabela, métodos públicos `final`) ⊲ `GeneroDao`, `PlataformaDao`; associação `dao`; dependência «construtor»; nota da herança. A afirmação "não há superclasse comum" foi removida. | `dao/CatalogoNomeDao.java`, `service/CatalogoNomeService.java`. Página própria porque na p2 a herança ficava ilegível ou abaixo de 8 pt. |
| **03** — registro (POST) | Mensagens de transação atribuídas a `Transacao.executar` (autoCommit off + `set_config`; commit + autoCommit on). | Código atual. |
| **03b** — transação e banco | Participantes novos: `Transacao (db)` e `Connection JDBC (sessão PostgreSQL)`. Fluxo: `executarComContextoAuditoria (id > 0) → Transacao.executar(conexao, bloco)`; `autoCommit = true → setAutoCommit(false)`; frame `critical` com `bloco.executar()`, `SELECT set_config('app.id_funcionario', id, TRUE)`, `CALL sp_realizar_locacao`, validações, `INSERT … SELECT`, `break` do `uq_midia_locacao_aberta` (23505) **antes** da trigger, `break` da trigger, `UPDATE midia`, retorno do bloco e `commit()`; depois `setAutoCommit(true)` e retorno. Os `break` agora terminam em `Transacao`, que recebe a exceção. | `OperacaoDao.executarComContextoAuditoria` e `Transacao.executar` (ordem conferida linha a linha). A lógica SQL e a proteção 23505 foram preservadas. |
| **03c** — falhas | Participante `Transacao`: `rollback() · setAutoCommit(true)` (falhas desses passos viram suprimidas), erro original relançado ao `OperacaoDao` e daí ao service. | `Transacao.desfazer` / `restaurar`. |
| **05** — atividades | "Abrir conexão…; Transacao.executar: autoCommit = false, set_config, CALL"; "Transacao: commit, autoCommit = true"; "Transacao: rollback, autoCommit = true". Mais as **correções de sintaxe** PlantUML (seção 4). | Código atual. |

---

## 3. Classes e relações atualizadas

| Classe / relação | Antes (v2) | Agora |
|---|---|---|
| `Permissao` | 13 valores | 15 (+ `JOGOS_EXCLUIR`, `JOGOS_PLATAFORMAS`) |
| `PoliticaAcesso` | `exigir(sessao, permissao)` | + `exigir(sessao, permissao, mensagemNegacao)` |
| `OperacaoDao::OperacaoTransacional` | interface aninhada | **removida** |
| `Transacao` + `Transacao::Bloco<T>` | — | nova; `executar` estático; 4 dependências reais |
| `OperacaoDao.executarComContextoAuditoria` | «set_config + commit/rollback» | valida id e delega a `Transacao.executar` |
| `CatalogoNomeDao` ⊲ `GeneroDao`, `PlataformaDao` | DAOs independentes, duplicados | herança; métodos herdados (`final`) |
| `CatalogoNomeService` ⊲ `GeneroService`, `PlataformaService` | services independentes, duplicados | herança; subclasses só com construtor |
| `CatalogoNomeService → CatalogoNomeDao` | `GeneroService → GeneroDao` | associação na superclasse; «construtor» nas subclasses |
| `CatalogoNomeDao ⇢ RegistroCatalogo «cria»` | `GeneroDao`/`PlataformaDao ⇢ RegistroCatalogo` | na superclasse |
| `Midia` | 12 componentes (achatado) | 8 componentes + `detalhe: DetalheMidia`; acessores que delegam |
| `DetalheMidia`, `MidiaFisica`, `MidiaDigital` | — | interface `sealed` + 2 records que a realizam; composição em `Midia` |
| `MidiaDao` | `+ inserirFisica/inserirDigital/atualizarFisica/atualizarDigital` | `+ inserirDetalhe/atualizarDetalhe`; os quatro anteriores `-` (privados) |
| `MidiaService` | — | `- validar(…): Dados` cria o detalhe; `Transacao.executar` |
| `JogoService` | atualizar/excluir «só ADMINISTRADOR» | `+ podeExcluir`, `+ podeAlterarPlataformas`; regras por permissão; `Transacao.executar` |
| `JogoController` | — | regra: repassa `podeExcluir`/`podeAlterarPlataformas` ao model |
| `FuncionarioService` | interface `OperacaoTransacional` duplicada | `Transacao.executar`; `Cpf` |
| `ClienteService` | validava CPF internamente | `Cpf` |
| `Cpf` (pacote `util`) | — | nova; `somenteDigitos`, `valido` |
| Matriz de pacotes | 10 pacotes, 30 dependências | 11 pacotes, 32 dependências |

---

## 4. Resultado da compilação dos arquivos PlantUML

**O ambiente permitiu a compilação real.** Usei o `plantuml.jar` oficial (versão 1.2025.10, baixado do repositório do PlantUML no GitHub), com Java e Graphviz. Comandos: `java -jar plantuml.jar -checkonly` para a sintaxe e `-tsvg` para renderizar. A etapa agora faz parte do `gerar_tudo.sh` e para o processo se houver erro.

| Momento | Resultado |
|---|---|
| Linha de base: os 19 `.puml` da v2, como estavam | **17 OK, 2 com erro**: `05_atividades_processo_locacao.puml` (linha 31) e `05b_atividades_validacao_banco.puml` (linha 35) |
| Esta entrega: **20** `.puml` (19 + `02c_classes_cadastros_p4`) | **20 de 20 compilados sem erro**; 20 imagens de conferência em `plantuml_render/`, nenhuma com "Syntax Error" |

Erros encontrados e corrigidos (só sintaxe, conteúdo igual):

| Arquivo | Erro | Correção |
|---|---|---|
| 05 | Condições de `if` quebradas em várias linhas (3 casos) | Linhas unidas com `\n` dentro da condição |
| 05 | `repeat :` com rótulo em duas linhas | `\n` no rótulo |
| 05 | `;` usado como separador dentro do texto de ações ("…; autoCommit = false;"), que o PlantUML entende como fim da ação | Separadores trocados por vírgula. O texto foi atualizado para `Transacao` ao mesmo tempo. |
| 05b | Condições de `if` em várias linhas (2 casos) | `\n` |
| 05b | `;` dentro do texto de "INSERT item_locacao … SELECT (uma instrução; uma linha por mídia;" | Vírgulas |

O aviso "SINTAXE NÃO COMPILADA" foi removido de todos os `.puml` e dos geradores. No lugar, cada arquivo registra a compilação.

**Imagens × fontes.**
- As imagens principais (`.png`/`.svg`) saem dos `.dot`/`.mmd`. O `conferir.py` verifica que cada `.puml` tem as mesmas classes, relações, mensagens e fragmentos (seção 5).
- Conferi visualmente as renderizações do PlantUML de 03b e 02c p4: o conteúdo coincide com as imagens principais, com outro layout.
- O pipeline completo foi executado numa cópia limpa e reproduziu byte a byte todos os `.puml`, `.dot`, `.mmd`, `.png` e `.svg` entregues.

---

## 5. Resultado das verificações de consistência

`geradores/conferir.py` (saída completa em `RELATORIO_CONFERENCIA.txt`): **1.094 verificações, 0 falhas**, 1 informação. Na v2 eram 781.

O verificador foi **reforçado** nesta revisão:
- métodos herdados são procurados na cadeia de superclasses;
- a **visibilidade** (+ - # ~) de cada método desenhado é comparada à declaração no código;
- os **componentes de cada record** são comparados, em ordem;
- o enum `Permissao` é comparado valor a valor;
- seções novas para `Transacao` (usos reais, ordem dos passos no 03b, rollback no 03c, 05) e para a herança e o polimorfismo do 02c;
- as permissões exclusivas do Administrador passaram a incluir `JOGOS_EXCLUIR`/`JOGOS_PLATAFORMAS`;
- há uma checagem de que `JogoService`/`JogoController` não comparam o perfil diretamente.

**Prova de que o verificador detecta divergências.** Executado sobre os modelos da v2, ele acusa exatamente o que estava desatualizado:
- `OperacaoTransacional`;
- a ausência de `Transacao`;
- as 15 permissões;
- os componentes de `Midia`;
- os quatro métodos do `MidiaDao` desenhados como públicos;
- o fluxo de transação do 03b.

| Grupo | Verificações | Falhas |
|---|---|---|
| 06 DER × SQL | 22 | 0 |
| 02 classes × Java (inclui visibilidade e records) | 950 | 0 |
| 02 páginas: `.dot` × `.puml`; matriz de pacotes | 20 | 0 |
| 01 casos de uso × `PoliticaAcesso` | 12 | 0 |
| 03 sequências × código/SQL | 39 | 0 |
| Transacao × código e diagramas | 15 | 0 |
| 02c herança e polimorfismo × código | 11 | 0 |
| 04 estados × CHECK/trigger | 12 | 0 |
| 05/05b atividades | 13 | 0 (1 informação) |

**Limites.** A conferência é estática e baseada em nomes. A semântica de cada seta e fragmento foi revista manualmente, olhando as páginas renderizadas.

---

## 6. Resultado da verificação visual e de legibilidade

Método (`geradores/legibilidade.py`, inalterado):

1. Pega o tamanho natural de cada SVG e a menor fonte usada.
2. Calcula a escala para caber na área útil, com margens de 2 cm: A4 paisagem 25,7 × 17,0 cm; A3 paisagem 38,0 × 25,7 cm.
3. Fonte impressa = menor fonte × escala. Critério: ≥ 8 pt.

| Diagrama | Página | Tamanho natural | Menor fonte | Escala | Fonte impressa | Resultado |
|---|---|---|---|---|---|---|
| 01_casos_de_uso | A3 paisagem | 32.0 × 25.4 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02_diagrama_de_classes_p1 | A3 paisagem | 37.5 × 25.5 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02_diagrama_de_classes_p2 | A4 paisagem | 25.5 × 16.9 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02a_classes_seguranca_infraestrutura_p1 | A3 paisagem | 38.0 × 25.6 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02a_classes_seguranca_infraestrutura_p2 | A3 paisagem | 37.1 × 24.0 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02b_classes_operacoes_locacao_p1 | A3 paisagem | 35.9 × 24.3 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02b_classes_operacoes_locacao_p2 | A3 paisagem | 35.2 × 25.2 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02c_classes_cadastros_p1 | A3 paisagem | 34.3 × 20.3 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02c_classes_cadastros_p2 | A3 paisagem | 36.5 × 25.6 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02c_classes_cadastros_p3 | A3 paisagem | 36.5 × 20.8 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02c_classes_cadastros_p4 | A3 paisagem | 37.8 × 15.6 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 03_sequencia_registro_locacao | A3 paisagem | 39.6 × 27.2 cm | 8.5 pt | 0.95 | 8.0 pt | OK |
| 03a_sequencia_formulario_locacao | A3 paisagem | 39.7 × 27.3 cm | 8.5 pt | 0.94 | 8.0 pt | OK |
| 03b_sequencia_execucao_banco | A3 paisagem | 38.4 × 26.9 cm | 8.5 pt | 0.96 | 8.1 pt | OK |
| 03c_sequencia_tratamento_falhas | A3 paisagem | 38.3 × 19.6 cm | 8.5 pt | 0.99 | 8.4 pt | OK |
| 04_estados_ciclo_midia | A4 paisagem | 25.2 × 16.8 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 05_atividades_processo_locacao | A3 paisagem | 37.7 × 25.3 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 05b_atividades_validacao_banco | A4 paisagem | 25.6 × 17.0 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 06_der_pixelrent | A3 paisagem | 37.7 × 25.4 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 06b_views_dependencias | A4 paisagem | 24.0 × 12.9 cm | 8.0 pt | 1.00 | 8.0 pt | OK |

**20 de 20 páginas com texto ≥ 8 pt.** Na primeira geração, quatro páginas ficaram abaixo do limite: 02 p1, 02 p2, 02a p1 e 02b p2 (entre 7,6 e 7,9 pt). O 03b chegou a 44,9 cm de largura. Todas foram ajustadas sem reduzir fontes:
- espaçamentos menores;
- rótulos reescritos;
- records em colunas de 2;
- a herança de Gênero/Plataforma em página própria (02c p4).

**Verificação visual** das páginas alteradas, renderizadas e olhadas uma a uma (02 p1 e p2, 02a p1, 02b p1 e p2, 02c p1 a p4, 03, 03b, 03c e 05):
- sem sobreposição de caixas nem texto cortado;
- legendas presentes;
- setas de herança, realização e composição com a notação explicada na legenda.

O Graphviz não emite mais nenhum aviso de nós encostados. Os três avisos que apareceram no meio do trabalho (02 p1, 02 p2 e 05) foram eliminados, e o script `geradores/encostados.py` identifica os pares de nós.

**Atenção:**
- 02a p1 (38,0 × 25,6 cm) e 02c p2 (36,5 × 25,6 cm) estão **no limite** do A3.
- As sequências 03/03a/03b precisam de redução de 4 a 6% e ainda ficam com ≥ 8 pt.
- Imprimir em tamanho real, com margens de 2 cm. "Ajustar à página" com margens maiores reduz abaixo de 8 pt.

---

## 7. Divergências que ainda permanecem

| # | Divergência | Situação |
|---|---|---|
| I-03 | Código Swing legado (`App`, `ui/*`, `ContextoSessao`) fora do fluxo web | Decisão da equipe; diagramas mostram como legado |
| I-04 | `AtributosMenuWeb` e `PermissoesMenuWeb` publicam o mesmo atributo; `PaginaInicialController` calcula de novo | Pendente no código; nota no 02a p1 |
| I-06 | `OperacaoDao` replica o critério de `vw_catalogo_disponivel` (agora numa constante só) | Justificado pelos grants; documentado |
| I-07 | Grants das views: dump × `03_grants_views.sql` | 06b segue o `03` |
| I-08 | Status `ATRASADA` no CHECK de `locacao`, nunca gravado | Decisão da equipe |
| I-09 | `validade` NULL aceita no banco; a aplicação exige a data | Decisão da equipe |
| I-23 | `GeneroController` e `PlataformaController` praticamente iguais | Pendente no código |
| I-17 | `Docs/` × `docs/` no repositório | Confirmar antes de copiar |
| Ambiente | Banco conferido em PostgreSQL 16 descartável (equipe: PG18) | Sem diferença conhecida |
| Requisitos de processo | Planejamento de atividades e versionamento no GitHub não aparecem no material recebido (o ZIP não tem `.git`) | Evidências a anexar pela equipe |

Resolvidas nesta versão (detalhe no inventário, seção 6): I-05 e I-11 (pela PII), I-13 (pela PII), I-19 (compilação), I-21 (visibilidade do `MidiaDao`) e I-22 (`Cpf`). I-06 foi parcialmente resolvida.

---

## 8. Requisitos de Engenharia de Software I (enunciado) × evidências

| # | Exigência do enunciado | Evidência no pacote | Situação |
|---|---|---|---|
| 1 | Modelos de casos de uso, levando em conta os requisitos do sistema (1,0) | `01_casos_de_uso`: 2 atores com generalização, 20 casos, «include»/«extend» com ponto de extensão; casos amarrados às 15 permissões de `PoliticaAcesso` (12 verificações) | **Atendido** |
| 2 | Diagramas de sequência (1,0) | `03a` (formulário), `03` (registro), `03b` (transação e banco), `03c` (falhas), com `break`, `critical` e `alt`; 39 + 15 verificações contra código e SQL | **Atendido** |
| 3 | Diagramas de atividades (1,0) | `05` (raias Funcionário / Aplicação / PostgreSQL) e `05b` (decisões do banco); `.puml` agora compilando | **Atendido** |
| 4 | Diagramas de estado (1,0) | `04_estados_ciclo_midia`: estados do CHECK, guardas, transição interna; 12 verificações | **Atendido** |
| 5 | Diagrama de classes (1,0) | `02` (visão geral e pacotes), `02a`, `02b`, `02c` (4 páginas): 90 tipos, herança (`CatalogoNome*`, exceções), interface selada e realização (`DetalheMidia`), composição, agregação, aninhamento (`Transacao::Bloco`), visibilidades; 950 verificações | **Atendido** |
| 6 | Utilização de metodologia de planejamento de atividades (1,5) | Nenhum artefato de planejamento (quadro, cronograma, sprints) veio no material recebido | **Não foi possível verificar.** A equipe precisa anexar a evidência (por exemplo, quadro Kanban/Trello ou GitHub Projects com o histórico). |
| 7 | Versionamento usando Git e GitHub (1,0) | O projeto validado veio sem `.git`; um snapshot anterior tinha a branch `feature/migracao-web` | **Não foi possível verificar** neste pacote. Anexar o link do repositório e o histórico de commits. |
| 8 | Apresentação oral (individual) | — | Fora do escopo |

Os itens de ES I que dependem dos diagramas (1 a 5) estão atendidos e verificados. Os itens 6 e 7 dependem de evidências que não estavam no material.

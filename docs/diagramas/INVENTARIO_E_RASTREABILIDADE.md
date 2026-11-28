# Pixel Rent — Inventário e rastreabilidade dos diagramas

Trabalho Final Integrado (PII, ESI, BDII) — Equipe Erro404 — UNOESC, Campus São Miguel do Oeste.
**Versão 3, de 25/11/2026:** diagramas atualizados para o código revisado e validado em Programação II, com os `.puml` compilados no PlantUML.

**Fontes de verdade usadas:**
- o código Java validado em `Pixel_Rent_Validacao/pixel-rent-github/src/main/java/br/unoesc/pixelrent/` (90 tipos);
- os scripts SQL em `sql/` (principalmente `sql/estrutura/pixelrent_estrutura_completa.sql` e `sql/instalacao/03_grants_views.sql`);
- o enunciado oficial.

Os diagramas da reauditoria v2 foram a base visual. Onde contradiziam o código atual, valeu o código.

**O que foi alterado:** somente arquivos desta pasta, isto é, diagramas, fontes, geradores e documentação. Nenhum código Java, script SQL, banco, configuração ou README foi alterado. A versão anterior completa está preservada em `historico/reauditoria_v2/` no pacote de entrega.

---

## 1. Como os arquivos foram produzidos

| Formato | Como foi gerado | Situação |
|---|---|---|
| `.puml` (PlantUML, editável) | Gerado do mesmo modelo usado nas imagens. DER, views, classes e pacotes saem de script; as sequências são convertidas mensagem a mensagem do fonte `.mmd`. Casos de uso, estados e atividades foram escritos à mão a partir do `.dot` correspondente. | **Compilado com PlantUML 1.2025.10:** 20 de 20 sem erro (`RELATORIO_CONFERENCIA.txt`, parte 3). Imagens de conferência geradas pelo próprio PlantUML em `plantuml_render/`. |
| `.png` (150 dpi) e `.svg` | **Graphviz** para 01, 02*, 04, 05, 05b, 06 e 06b, com posições fixas calculadas por script. Para 03a, 03, 03b e 03c, o **renderizador próprio** `geradores/seqrender.py`. | São as imagens para impressão: todas com texto ≥ 8 pt na página indicada (seção 7). |

**Duas imagens por diagrama: qual usar.**
- As imagens principais (`.png`/`.svg` desta pasta) têm a legibilidade medida. São as que devem ir para o trabalho impresso.
- As de `plantuml_render/` provam que cada `.puml` compila e mostram o mesmo conteúdo, mas com o layout automático do PlantUML, sem medição de legibilidade.
- O conteúdo das duas versões é conferido por script: mesmas classes, relações e mensagens.

---

## 2. Arquivos entregues (`docs/diagramas/`)

Cada linha corresponde a três arquivos: `.puml`, `.png` e `.svg`. "Página" é o formato em que a imagem cabe com texto ≥ 8 pt (margens de 2 cm).

| Arquivo | Página | Conteúdo |
|---|---|---|
| `01_casos_de_uso` | A3 paisagem | Ator pai "Funcionário" (qualquer funcionário autenticado) e Administrador. 20 casos de uso, «include» e «extend» com ponto de extensão "mídia com defeito". |
| `02_diagrama_de_classes_p1` | A3 paisagem | Visão geral: os 90 tipos por pacote (sem membros), heranças e realizações, incluindo as hierarquias novas (`CatalogoNome*`, `DetalheMidia`), os pacotes `db` (com `Transacao`) e `util` (`Cpf`). |
| `02_diagrama_de_classes_p2` | A4 paisagem | Diagrama de pacotes: fluxo principal em setas e **todas** as 32 dependências entre os 11 pacotes numa matriz com o número de `import`s. |
| `02a_classes_seguranca_infraestrutura_p1` / `_p2` | A3 paisagem | p1: autenticação web, política de acesso (com `exigir` sobrecarregado), `Permissao` com 15 valores, sessão. p2: conexões, configuração, exceções e `TratamentoErrosWeb`. |
| `02b_classes_operacoes_locacao_p1` / `_p2` | A3 paisagem | p1: controllers e services de operação. p2: DAOs de operação, **`Transacao` e `Transacao::Bloco<T>`** com os quatro usos reais, e os records de consulta. |
| `02c_classes_cadastros_p1` a `_p4` | A3 paisagem | p1: controllers e formulários. p2: services e DAOs de clientes, jogos, mídias e funcionários, com `Cpf` e `Transacao`. p3: records, com a **hierarquia de mídia** (`Midia` ◆ `DetalheMidia` ⊳ `MidiaFisica`/`MidiaDigital`). **p4 (nova):** Gênero e Plataforma, com a **herança de `CatalogoNomeService` e `CatalogoNomeDao`**. |
| `03a_sequencia_formulario_locacao` | A3 paisagem | GET `/locacoes/nova`, com `break` da autorização recusada (filtro e serviço) e as duas conexões somente leitura. |
| `03_sequencia_registro_locacao` | A3 paisagem | POST `/locacoes`, caminho principal; a transação é atribuída a `Transacao.executar` (detalhe no 03b). |
| `03b_sequencia_execucao_banco` | A3 paisagem | **Transação** (`Transacao.executar`: autoCommit off, `set_config`, `CALL`, commit, autoCommit on) e a execução no banco: validações, um único `INSERT … SELECT`, `break` do índice `uq_midia_locacao_aberta` (23505) antes da trigger e `break` da trigger. |
| `03c_sequencia_tratamento_falhas` | A3 paisagem | `Transacao` faz rollback e religa o autoCommit e o erro original sobe. Tradução: 23505 da mídia vira mensagem amigável; outra 23505, mensagem genérica; P0001/23503/23514, a regra; qualquer outro erro, página 500 via `TratamentoErrosWeb`. |
| `04_estados_ciclo_midia` | A4 paisagem | Estados de `midia.status`; licença como **guarda** de DISPONIVEL → ALUGADA; edição como transição interna. |
| `05_atividades_processo_locacao` | A3 paisagem | Raias Funcionário / Aplicação web / PostgreSQL; commit e rollback feitos pela `Transacao`; caminho do 23505 até a mensagem amigável. |
| `05b_atividades_validacao_banco` | A4 paisagem | Detalhe da atividade do PostgreSQL: decisões da procedure, do índice único e da trigger. |
| `06_der_pixelrent` | A3 paisagem | DER físico das 12 tabelas, com DEFAULTs, CHECKs, nome e ação de cada FK e a especialização disjunta de `midia`. |
| `06b_views_dependencias` | A4 paisagem | As 6 views, com a dependência «lê» de cada view para as tabelas de origem. |

Também nesta pasta:
- `RELATORIO_CONFERENCIA.txt`: saída completa das três conferências (consistência, legibilidade, compilação PlantUML);
- `REVISAO_FINAL_DIAGRAMAS.md`: relatório desta revisão;
- `docs/historico/REVISAO_DIAGRAMAS_v2.md` e `docs/historico/REVISAO_DIAGRAMAS_v1.md`: revisões anteriores, mantidas como histórico;
- `plantuml_render/`: renderizações do PlantUML;
- `fontes_renderizacao/`: os fontes `.dot`/`.mmd`, o ícone do ator e os geradores (seção 8).

---

## 3. Contagem de referência dos objetos do banco

O banco não mudou na revisão de Programação II; os números são os mesmos da v2.

| Objeto | Encontrado | Observação |
|---|---|---|
| Tabelas | **12** | Iguais às do DBeaver, coluna por coluna |
| Views | **6** | |
| Funções próprias | **3** | `fn_atualizar_status_midia`, `fn_auditar_locacao`, `fn_autenticar_funcionario` |
| Procedures | **2** | `sp_realizar_locacao`, `sp_registrar_devolucao` |
| Triggers | **2 objetos** (5 linhas em `information_schema.triggers`, uma por evento) | I-01 |
| Chaves estrangeiras | 11 | Todas no DER |
| UNIQUE | 11 + 1 índice único parcial | `uq_midia_locacao_aberta` (`item_locacao.id_midia` WHERE `data_devolucao IS NULL`) |
| PK / CHECK | 12 / 14 | |

---

## 4. Rastreabilidade por diagrama

### 01 — Casos de uso

| Elemento | Fundamentação no código atual |
|---|---|
| Ator pai "Funcionário" e Administrador | `PoliticaAcesso.PERMISSOES_FUNCIONARIO` (6 permissões); `PERMISSOES_ADMINISTRADOR = EnumSet.allOf(Permissao.class)` (15). |
| Casos do Funcionário | CLIENTES, LOCACOES, DEVOLUCOES, CONSULTAS, JOGOS, RELATORIO_JOGOS_MAIS_ALUGADOS; rotas em `ConfiguracaoSegurancaWeb`. |
| Casos só do Administrador | GENEROS, PLATAFORMAS, MIDIAS, FUNCIONARIOS, MANUTENCAO, RELATORIO_FATURAMENTO_MENSAL, AUDITORIA, **JOGOS_EXCLUIR, JOGOS_PLATAFORMAS**. |
| "Excluir jogo" | `JogoService.excluir` exige `Permissao.JOGOS_EXCLUIR` ("Somente administradores podem excluir jogos."); `JogoService.podeExcluir` controla o botão. |
| "Alterar plataformas de jogo existente" | `JogoService.atualizar` só substitui as plataformas se `podeAlterarPlataformas` (permissão `JOGOS_PLATAFORMAS`). |
| Login/logout | `LoginController`, `formLogin`, `@{/logout}` em `fragments/layout.html`. |
| «include» / «extend» | `sp_realizar_locacao` + trigger; `sp_registrar_devolucao`; `comDefeito` de `DevolucaoController.devolver`. |

O desenho do 01 não precisou mudar: os mesmos casos continuam restritos ao Administrador, agora por permissão em vez de comparação de perfil.

### 02 — Classes (02 p1/p2, 02a p1/p2, 02b p1/p2, 02c p1–p4)

| Elemento | Fundamentação |
|---|---|
| 90 tipos por pacote; `App` no pacote raiz | Arquivos em `src/main/java/br/unoesc/pixelrent/**`. |
| Dependências entre pacotes (02 p2) | Contagem dos `import br.unoesc.pixelrent.*`, feita por `geradores/pkg_emit.py`. Novas: `dao → db` (1, `OperacaoDao` importa `Transacao`) e `service → util` (2, `Cpf`). |
| `Permissao` (15 valores, na ordem do código) e `PoliticaAcesso.exigir(sessao, permissao, mensagemNegacao)` | `security/Permissao.java`, `security/PoliticaAcesso.java`. |
| `Transacao` (`final`) com `executar(conexao, bloco)` estático e `Transacao::Bloco<T>` aninhada (⊕) | `db/Transacao.java`: commit, rollback (erro anexado como suprimido) e religação do autoCommit. |
| Usos de `Transacao.executar` | `OperacaoDao.executarComContextoAuditoria`, `FuncionarioService` (2), `JogoService` (3), `MidiaService` (2). |
| `CatalogoNomeDao` e `CatalogoNomeService` abstratas; `GeneroDao`, `PlataformaDao`, `GeneroService`, `PlataformaService` como subclasses `final` | `extends` reais. Os métodos públicos estão na superclasse (os do DAO são `final`); as subclasses só têm o construtor. |
| `DetalheMidia` (interface `sealed … permits MidiaFisica, MidiaDigital`), records que a implementam, `Midia` com componente `detalhe` | `model/*.java`. `Midia.tipo()`, `identificacao()`, `codigoBarras()`… delegam ao detalhe. |
| `MidiaDao.inserirDetalhe` / `atualizarDetalhe` públicos; `inserirFisica`… privados | `switch` com pattern matching; visibilidade conferida por script. |
| `JogoService.podeExcluir` / `podeAlterarPlataformas`; `JogoController` repassa ao model | `service/JogoService.java`, `web/JogoController.java`. |
| `Cpf` (pacote `util`) | `ClienteService` e `FuncionarioService` usam `Cpf.somenteDigitos` e `Cpf.valido`. |
| `OperacaoService` (02b p1) | Constantes e `~ traduzir` / `~ restricaoViolada` do tratamento do 23505. |
| Classes só na visão geral | `LoginController`, `PaginaInicialController`, `PixelRentWebApplication`, `App`, `JanelaPrincipal`, `LoginDialog` (dito na legenda do 02 p1). |

Caixas tracejadas nas páginas detalhadas são **referências** a classes detalhadas em outra página (o texto da caixa diz onde) ou tipos externos.

### 03 — Sequências (03a, 03, 03b, 03c)

| Passo | Fundamentação |
|---|---|
| Autorização no filtro e no serviço (`break`) | `/locacoes/**` exige `PERM_LOCACOES`; `PoliticaAcesso.exigir` lança `AcessoNegadoException`, que o `TratamentoErrosWeb` transforma em 403. |
| Dados inválidos (`break`) | Validações de `OperacaoService.criarLocacao`; `LocacaoController.criar` reexibe o formulário. |
| Início da transação | `OperacaoDao.executarComContextoAuditoria` exige `idFuncionario > 0` e chama `Transacao.executar`, que lê `getAutoCommit()` e, se estiver ligado, chama `setAutoCommit(false)`. |
| Contexto de auditoria | Dentro do bloco: `SELECT pg_catalog.set_config('app.id_funcionario', ?, TRUE)` na mesma transação da procedure. |
| Procedure, índice e trigger | Um único `INSERT … SELECT` em `sp_realizar_locacao`; `uq_midia_locacao_aberta` recusa antes da trigger AFTER ROW. Confirmado em PostgreSQL 16. |
| Commit / rollback / religação | `Transacao.executar`: `commit()` e `setAutoCommit(true)` no sucesso; `rollback()` e `setAutoCommit(true)` no erro, com falhas desses passos anexadas como suprimidas; relança o erro original. |
| Tradução (03c) | `OperacaoService.traduzir` e `restricaoViolada`. |

### 04 — Estados da mídia

Sem alteração de conteúdo (o banco não mudou). Fundamentação: CHECK `midia_status_check`; `fn_atualizar_status_midia`; `uq_midia_locacao_aberta`; `MidiaDao.atualizarBaseDisponivel` e `excluirDisponivel` (ainda públicos e com o mesmo comportamento).

### 05 e 05b — Atividades

| Decisão ou atividade | Fundamentação |
|---|---|
| PERM_LOCACOES, validação de entrada | `ConfiguracaoSegurancaWeb`, `PoliticaAcesso.exigir`, `OperacaoService.criarLocacao`. |
| Abertura, commit e rollback da transação | `Transacao.executar` (05 atualizado). |
| "erro de regra?" e "23505 em uq_midia_locacao_aberta?" | `OperacaoService.traduzir`. |
| Decisões do 05b | Mensagens `RAISE EXCEPTION` de `sp_realizar_locacao` e `fn_atualizar_status_midia`; índice único. |

### 06 — DER e 06b — Views

Sem alteração. Os elementos vêm do dump SQL: `CREATE TABLE`, `ALTER TABLE … ADD CONSTRAINT`, `CREATE VIEW` e `03_grants_views.sql`.

---

## 5. Views (documentadas fora do DER)

| View | Tabelas de origem | Filtro / agregação | SELECT (após `03_grants_views.sql`) |
|---|---|---|---|
| `vw_catalogo_disponivel` | midia, jogo, genero, plataforma, midia_fisica, midia_digital | status DISPONIVEL, subtipo coerente, licença não vencida | grp_admin |
| `vw_faturamento_mensal` | locacao | WHERE e GROUP BY | grp_admin |
| `vw_historico_cliente` | cliente, locacao, item_locacao, midia, jogo, plataforma | sem filtro | grp_admin, grp_atendente |
| `vw_jogos_mais_alugados` | item_locacao, midia, jogo, genero | GROUP BY | grp_admin, grp_atendente |
| `vw_locacoes_ativas` | locacao, cliente, funcionario, item_locacao, midia, jogo, plataforma | WHERE | grp_admin, grp_atendente |
| `vw_locacoes_atrasadas` | locacao, cliente, item_locacao, midia, jogo | WHERE | grp_admin, grp_atendente |

---

## 6. Inventário de divergências

Situação após a revisão de Programação II (PII) e esta atualização dos diagramas.

| # | Divergência | Situação |
|---|---|---|
| D-01 | 23505 de `uq_midia_locacao_aberta` virava página 500 | **Resolvida** (v2, validada pela equipe). |
| I-01 | "5 triggers" × 2 objetos | Verificado: 2 objetos; 5 linhas por evento. |
| I-02 | O GraphML do DBeaver não veio no material | Sem mudança. |
| I-03 | `ContextoSessao` e Swing fora do fluxo web | **Pendente** (decisão da equipe). Nota no 02a p1. |
| I-04 | `AtributosMenuWeb` e `PermissoesMenuWeb` publicam o mesmo atributo | **Pendente** no código. Nota no 02a p1. |
| I-05 | DAOs e services de Gênero/Plataforma duplicados; `OperacaoTransacional` duplicada | **Resolvida pela PII:** `CatalogoNomeDao`/`CatalogoNomeService` e `Transacao`. Diagramas 02, 02b, 02c, 03, 03b, 03c e 05 atualizados. Continua duplicado só `GeneroController`/`PlataformaController` (I-23). |
| I-06 | `OperacaoDao` repetia o filtro de `vw_catalogo_disponivel` | **Parcialmente resolvida pela PII:** o filtro está numa constante só (`FILTRO_MIDIA_LOCAVEL`), usada pela lista e pela contagem. Continua replicando o critério da view, porque o grupo do atendente não tem SELECT nela. |
| I-07 | Grants das views: dump × `03_grants_views.sql` | 06b mostra a política do `03`. Sem mudança. |
| I-08 | Status `ATRASADA` no CHECK de `locacao`, nunca gravado | Sem mudança. |
| I-09 | `midia_digital.validade` aceita NULL no banco; a aplicação exige a data | Sem mudança na regra. Desde a PII, o `MidiaDao` também grava NULL sem erro. |
| I-10 | `auditoria_locacao.id_locacao` sem FK | DER: rodapé e linha tracejada. |
| I-11 | `JogoService` testava o perfil diretamente | **Resolvida pela PII:** `JOGOS_EXCLUIR` e `JOGOS_PLATAFORMAS` na `PoliticaAcesso`. Diagramas 02a e 02c atualizados; checagem automática no `conferir.py`. |
| I-12 | `sp_realizar_locacao` aceita qualquer `p_id_funcionario` | Sem mudança (o service sempre passa o da sessão). |
| I-13 | Record `Midia` "achatado" × especialização no banco | **Resolvida pela PII:** `Midia` contém `DetalheMidia` (`MidiaFisica`/`MidiaDigital`). Diagramas 02 e 02c atualizados. |
| I-14 | `locacao` pode ter zero itens pelas constraints | Sem mudança. |
| I-15 | Devolução com defeito não altera `estado_conservacao` | Nota no 04. |
| I-16 | Diagramas antigos divergem do sistema | Mantidos em `Docs/` e em `historico/`, sem alteração. |
| I-17 | `Docs/` × `docs/` | Confirmar antes de mover. |
| I-18 | Templates Thymeleaf | Agora conferidos no projeto validado (`layout.html`). |
| I-19 | `.puml` nunca compilados (v2) | **Resolvida:** 20 de 20 compilados no PlantUML 1.2025.10. A compilação encontrou erros reais em 05 e 05b, que foram corrigidos. |
| I-20 | Tipos externos dentro do retângulo do pacote que os usa (02 p1) | Explicado na legenda. |
| I-21 | (nova) A v2 mostrava `MidiaDao.inserirFisica`/`inserirDigital`/`atualizarFisica`/`atualizarDigital` como públicos | **Resolvida:** agora privados no diagrama, como no código. O `conferir.py` passou a verificar a visibilidade (+, -, #, ~) de cada método. |
| I-22 | (nova) Validação de CPF duplicada em `ClienteService` e `FuncionarioService` | **Resolvida pela PII** (`util.Cpf`). Diagramas 02 e 02c atualizados. |
| I-23 | (nova) `GeneroController` e `PlataformaController` continuam praticamente iguais | **Pendente** no código; o 02c mostra os dois. |
| I-24 | (nova) O 02c passou de 3 para 4 páginas (20 `.puml` em vez de 19) | Decisão de legibilidade: a herança de Gênero/Plataforma não cabia na página 2 com texto ≥ 8 pt. |

---

## 7. Conferências

**Consistência** (`geradores/conferir.py`): **1.094 verificações, 0 falhas**, 1 informação.
**Legibilidade** (`geradores/legibilidade.py`): **20 páginas, todas com texto ≥ 8 pt** na página indicada.
**Compilação PlantUML**: **20 de 20 `.puml` sem erro.**
Saída completa em `RELATORIO_CONFERENCIA.txt`.

| Grupo | Verificações | Falhas |
|---|---|---|
| 06 DER × SQL | 22 | 0 |
| 02 classes × Java: classes, atributos, enums, métodos (inclusive herdados), **visibilidade**, **componentes de record**, heranças, associações | 950 | 0 |
| 02 páginas: mesmas classes e relações no `.dot` e no `.puml`; matriz × `.puml` | 20 | 0 |
| 01 casos de uso × `PoliticaAcesso` (inclusive as permissões novas) e PUML × DOT | 12 | 0 |
| 03 sequências × código/SQL; `.mmd` × `.puml`; ordem índice → trigger | 39 | 0 |
| **Transacao** × código e diagramas: usos reais, ordem autoCommit off → set_config → CALL → commit → autoCommit on, rollback no 03c, 05 | 15 | 0 |
| **02c herança e polimorfismo** × código: abstratas, `sealed`, relações no `.puml`, nota antiga removida | 11 | 0 |
| 04 estados × CHECK/trigger | 12 | 0 |
| 05/05b atividades × fontes | 13 | 0 |

**O que essas verificações não garantem:**
- A conferência é estática e baseada em nomes. A semântica de cada seta foi revista manualmente.
- A legibilidade vale para as imagens principais, não para as de `plantuml_render/`.
- O comportamento do banco foi verificado num PostgreSQL 16 descartável, não nos bancos da equipe (PG18).

---

## 8. Como regenerar

Pré-requisitos: Python 3 com Pillow e SciPy, Graphviz (`dot`), `rsvg-convert` e Java. Para compilar os `.puml`, também o `plantuml.jar` (o arquivo usado foi o oficial do GitHub, versão 1.2025.10).

```bash
cd docs/diagramas
PLANTUML_JAR=/caminho/plantuml.jar bash fontes_renderizacao/geradores/gerar_tudo.sh <raiz_do_projeto>
```

O script faz quatro etapas:
1. regenera os fontes gerados;
2. gera as imagens e embute em base64 o ícone do ator nos SVG;
3. roda as conferências;
4. compila todos os `.puml` com o PlantUML (`-checkonly` e `-tsvg` em `plantuml_render/`), parando se algum tiver erro.

Sem `PLANTUML_JAR`, a etapa 4 é pulada e o script avisa. Ele foi executado numa cópia limpa desta pasta e reproduziu byte a byte todos os `.puml`, `.dot`, `.mmd`, `.png` e `.svg` entregues, com 0 falhas.

Fontes escritos à mão:
- `01_casos_de_uso.puml`;
- `04_estados_ciclo_midia.dot`/`.puml`;
- `05*.dot`/`.puml`, com as posições em `geradores/layouts/`;
- os `.mmd` das sequências.

Os modelos das classes estão em `geradores/modelos/cd_02*.py`.

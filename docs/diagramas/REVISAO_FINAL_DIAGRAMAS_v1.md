# Pixel Rent — Revisão final dos diagramas

Trabalho Final Integrado (PII, ESI, BDII) — Equipe Erro404 — UNOESC, Campus São Miguel do Oeste.
Revisão realizada em 24/11/2026, sobre os diagramas entregues na mesma data (`docs/diagramas/`).

Nesta etapa **nenhum arquivo foi alterado**: diagramas, `.puml`, imagens, inventário, código Java, scripts SQL e README estão como foram entregues. Este relatório é o único arquivo novo.

---

## 1. Resumo executivo

| Diagrama | Situação | Problemas (alta / média / baixa) | Motivo principal |
|---|---|---|---|
| 01 — Casos de uso | **Aprovado com ressalvas** | 0 / 1 / 1 | Rótulo do ator pai confunde perfil e papel |
| 02 — Classes (visão geral) | **Aprovado com ressalvas** | 0 / 0 / 2 | Correto; ajustes de notação |
| 02a / 02b / 02c — Classes complementares | **Aprovado com ressalvas** | 0 / 0 / 5 | Correto; ajustes de notação |
| 03 — Sequência do registro de locação | **Reprovado** | 2 / 1 / 3 | Caminho da mídia já alugada está errado; blocos `alt` deixam o fluxo continuar depois de erros |
| 04 — Estados da mídia | **Aprovado com ressalvas** | 0 / 2 / 2 | Modelagem da licença como região ortogonal é discutível; sintaxe PUML incerta |
| 05 — Atividades da locação | **Reprovado** | 1 / 2 / 0 | Mesmo erro do 03 no caminho da mídia já alugada |
| 06 — DER | **Aprovado com ressalvas** | 0 / 1 / 3 | Estrutura e cardinalidades corretas; especialização pouco visível |
| 06b — Views | **Aprovado com ressalvas** | 0 / 1 / 0 | Direção das dependências invertida no `.puml` |
| Transversais | — | 2 / 1 / 1 | Legibilidade em A4; `.puml` nunca compilados; conferência automática superestimada |

**Conclusão:** nenhum relacionamento, cardinalidade, tabela, estado ou regra foi inventado, e o DER está correto. Mas **03 e 05 representam errado o que acontece quando se tenta alugar uma mídia já alugada**, e esse erro só apareceu num teste real no banco. A verificação automática anterior (730 sem falhas) não o detectou. Além disso, **nenhum diagrama está legível impresso em A4** no formato atual.

---

## 2. Método da revisão

1. **Releitura independente** de cada diagrama contra o código Java (`src/java/br/unoesc/pixelrent/`) e o SQL (`sql/`), item por item, sem usar o resultado da conferência automática como prova.
2. **Banco descartável real.** Foi criado um cluster PostgreSQL **16** temporário (porta 55432, diretório `/tmp`), isolado e sem ligação com os bancos da equipe. Nele foi instalado `00_roles_usuarios.sql` → estrutura → `03_grants_views.sql` → `04_dados_iniciais.sql`. Do dump, numa cópia, foram removidas só as linhas `\restrict`/`\unrestrict`, que o psql 16 não reconhece; nenhum objeto foi alterado. Os cenários de regra de negócio rodaram dentro de uma transação desfeita com ROLLBACK, e o cluster foi desligado no fim.
   - **Limite:** o banco de vocês é PostgreSQL 18. Os resultados valem para os scripts, mas não substituem um teste no 18.
3. **Legibilidade:** cálculo do tamanho efetivo da fonte de cada PNG quando encaixado na largura útil de uma página A4 (16,5 cm).
4. **PlantUML:** **não foi possível compilar nenhum `.puml`.** O ambiente não tem PlantUML, e a tentativa de baixar o `plantuml.jar` do Maven Central foi recusada pelo proxy (HTTP 403). Nada neste relatório declara a sintaxe validada.

### 2.1 Limites da conferência automática anterior

O script `conferir.py` (730 verificações, 0 falhas) verifica principalmente **existência de nomes**: classes, métodos e atributos aparecem no código; tabelas, FKs e estados aparecem no SQL. Ele **não** verifica:
- a ordem e a semântica das mensagens do 03;
- o que o banco realmente faz em cada caso de erro;
- a semântica dos fragmentos UML (`alt`, `loop`);
- tipos, multiplicidades e assinaturas completas;
- a legibilidade.

O item P-01 é a prova: estava errado e passou pela conferência. O próprio inventário (seção 7) dá peso demais a essa verificação (P-23).

---

## 3. Conferência do banco de dados (executada no banco descartável)

| Objeto | Consulta | Resultado | Diagramas |
|---|---|---|---|
| Tabelas físicas | `pg_tables` (public) | **12** | 06: 12 ✔ |
| Views | `pg_views` (public) | **6** | 06b: 6 ✔; DER sem views ✔ |
| Chaves primárias | `pg_constraint contype='p'` | **12** | 06: 12 ✔ |
| Chaves estrangeiras | `contype='f'` | **11** | 06: 11, nomes iguais ✔ |
| UNIQUE | `contype='u'` | **11** + índice único parcial `uq_midia_locacao_aberta` | 06: todos ✔ |
| CHECK | `contype='c'` | **14** | 06: todos os 14 ✔ |
| Funções próprias | `pg_proc prokind='f'` sem dependência de extensão | **3**: `fn_atualizar_status_midia`, `fn_auditar_locacao`, `fn_autenticar_funcionario` (as 36 do pgcrypto foram excluídas) | ✔ |
| Procedures | `prokind='p'` | **2**: `sp_realizar_locacao`, `sp_registrar_devolucao` | ✔ |
| ON DELETE | `confdeltype` | CASCADE em `fk_md_midia_tipo` e `fk_mf_midia_tipo`; SET NULL em `fk_auditoria_funcionario`; NO ACTION nas outras 8 | 06 rotula só CASCADE e SET NULL (P-21) |

### 3.1 Triggers: por que 2 e não 5

```
pg_trigger WHERE NOT tgisinternal           → 2 triggers
  trg_auditar_locacao            | locacao      | fn_auditar_locacao
  trg_item_locacao_status_midia  | item_locacao | fn_atualizar_status_midia

information_schema.triggers (schema public) → 5 linhas
  trg_auditar_locacao            DELETE / INSERT / UPDATE  (AFTER, ROW)
  trg_item_locacao_status_midia  INSERT / UPDATE           (AFTER, ROW)

pg_trigger com tgisinternal = true          → 44 (triggers internas que implementam as 11 FKs)
```

**Conclusão confirmada:** o projeto tem **2 triggers**. O `information_schema.triggers` lista **uma linha por evento**: 3 eventos + 2 eventos = 5. As 44 triggers internas são mecanismo do PostgreSQL para as FKs e não contam como triggers do projeto. Os diagramas (2 triggers) estão corretos. O inventário (I-01) diz que isso "não foi verificado com o banco" e deve ser atualizado (P-22).

**Recomendação para o artigo e o PDF de BD:** escrever "2 triggers (5 combinações trigger × evento)" e citar a consulta em `pg_trigger`.

### 3.2 Permissões das views (após `03_grants_views.sql`)

O banco descartável confirmou exatamente o que o 06b mostra: `grp_admin` com SELECT nas 6 views; `grp_atendente` só em `vw_historico_cliente`, `vw_jogos_mais_alugados`, `vw_locacoes_ativas` e `vw_locacoes_atrasadas`. ✔

---

## 4. Conferência das regras de negócio

Cenários executados no banco descartável (R = `regras.sql`, T = `r2.sql`), dentro de transação desfeita:

| Regra | Evidência (teste real) | Como os diagramas representam | Situação |
|---|---|---|---|
| Mídia nasce DISPONIVEL | R1: DISPONIVEL | 04 ✔ | Correto |
| Licença vencida **não** muda o status | R3: continua DISPONIVEL; R2: some do catálogo | 04 (região separada + nota) ✔ | Correto (modelagem discutível, P-12) |
| Locação muda mídias para ALUGADA e calcula o valor | R4: ALUGADA/ALUGADA, `valor_total = (5+3)×2 = 16` | 03, 04, 05 ✔ | Correto |
| Auditoria grava o funcionário da sessão | R5: `id_funcionario_acao = f` | 03 ✔ | Correto |
| Licença vencida recusada pela trigger | R7: P0001 "Licenca … esta vencida"; status continua DISPONIVEL | 03, 04, 05 ✔ | Correto |
| Mídia sem subtipo recusada | R8: P0001 "nao possui cadastro especializado" | 05 ✔ | Correto |
| Cliente inativo recusado | R9: P0001 "Cliente … esta inativo" | 03, 05 ✔ | Correto |
| Mídia em MANUTENCAO recusada | T1: **P0001** "nao esta disponivel (status atual: MANUTENCAO)" | 03, 05 ✔ | Correto |
| **Mídia já ALUGADA recusada** | T2 e R10: **SQLState 23505**, violação do índice `uq_midia_locacao_aberta`, **antes** da trigger AFTER ROW rodar | 03 e 05 dizem que a trigger recusa com "não está disponível" e que vira erro de regra | **Errado nos diagramas (P-01, P-02)**. E o código não trata 23505 (D-01) |
| Atomicidade (uma mídia inválida desfaz tudo) | R10: a outra mídia da lista continua DISPONIVEL | 05 (nota) ✔ | Correto |
| Devolução sem defeito → DISPONIVEL | R11 | 04 ✔ | Correto |
| Licença que vence durante a locação não impede a devolução | R11 (validade passada antes da devolução) | 04 (nota) ✔ | Correto |
| Devolução com defeito → MANUTENCAO, sem alterar o estado de conservação | R12: MANUTENCAO / `estado_conservacao` = BOM | 04 ✔ | Correto |
| Locação vira CONCLUIDA e gera auditoria UPDATE | R13 | (fora do escopo do 04) | — |
| Mídia com histórico não pode ser excluída | R14: violação de FK | 04 ✔ | Correto |
| Liberar manutenção → DISPONIVEL | R15 | 04 ✔ | Correto |
| Status fora do CHECK é recusado | R16 | 04 ✔ | Correto |
| Mídia física não pode virar digital | R17: 23503 (FK composta) | 06 (especialização disjunta) ✔ | Correto |
| DISPONIVEL → MANUTENCAO direta | R18: o banco **aceita** por UPDATE manual; a aplicação não oferece | 04: "não existe na aplicação" ✔ | Correto (a frase precisa ser exatamente essa) |
| Status ATRASADA | R19: nenhuma rotina grava | Inventário I-08 ✔ | Correto |

Os demais pontos de regra foram conferidos no código:

| Ponto | Implementação real | Diagramas | Situação |
|---|---|---|---|
| ADMINISTRADOR × FUNCIONARIO | `PoliticaAcesso`: admin = todas as 13 permissões; funcionário = 6 | 01 ✔ | Correto (rótulo, P-03) |
| Usuários PostgreSQL × funcionários | Funcionários são linhas de `funcionario`. A aplicação conecta com `usr_admin_teste` ou `usr_atendente_teste`, membros de `grp_admin` e `grp_atendente`, conforme `PerfilFuncionario.perfilConexao()`. O login sempre usa a conexão ATENDENTE somente leitura (`AutenticacaoService`) | 01 (nota), 02a ✔. O 03 diz "Connection (papel grp_admin ou grp_atendente)" (P-08) | Correto com imprecisão |
| Spring Security | `SecurityFilterChain` com `PERM_*` por rota, e `PoliticaAcesso.exigir` de novo no service | 02a, 03, 05 ✔ | Correto |
| `ContextoSessao` / Swing | Usado só por `App` e `JanelaPrincipal`; a web usa o principal do Spring Security | 02, 02a (nota); fora do 03 ✔ | Correto |
| Controle transacional | `executarComContextoAuditoria`: autoCommit off → `set_config` (local) → CALL → commit/rollback → autoCommit on | 02b, 03, 05 ✔ | Correto (forma de desenhar, P-07) |
| Manutenção | Só administrador (`MANUTENCAO`); `liberarDaManutencao` com `WHERE status='MANUTENCAO'` | 01, 04 ✔ | Correto |
| Disponibilidade no formulário | `listarMidiasDisponiveis` replica os critérios de `vw_catalogo_disponivel` (I-06) | 03, 05 ✔ | Correto |

### 4.1 Divergência real de código encontrada nesta revisão

**D-01 — Locação concorrente da mesma mídia resulta em página 500.** O formulário só lista mídias disponíveis, mas, se dois funcionários enviam a mesma mídia ao mesmo tempo (ou um formulário antigo é reenviado), o segundo INSERT viola o índice `uq_midia_locacao_aberta` (**23505**). `OperacaoService.traduzir` só trata P0001, 23503 e 23514 (linhas 160, 185 e 187). O 23505 vira `FalhaTecnicaException` e a página de falha técnica (500), em vez da mensagem amigável "mídia não está disponível".
- Isso é uma **decisão para PII**: tratar 23505 no `traduzir` ou documentar o comportamento.
- **Nesta etapa nada foi alterado.** Os diagramas precisam mostrar o comportamento real atual, ou o corrigido se a equipe aprovar a mudança no código.

---

## 5. Revisão individual

### 01 — Casos de uso · **Aprovado com ressalvas**

**Confirmado:** atores e permissões batem com `PoliticaAcesso` (6 permissões do funcionário, 7 só do administrador). "Excluir jogo" e "Alterar plataformas" exclusivos do administrador conforme `JogoService`. Sem casos inventados ("Backups" e "Configurações" do diagrama antigo foram removidos). Generalização na direção correta (Administrador → Funcionário).

| ID | Problema | Evidência | Gravidade | Correção recomendada |
|---|---|---|---|---|
| P-03 | O ator pai se chama "Funcionário (perfil FUNCIONARIO)", mas o Administrador herda dele. Ler "Administrador é um perfil FUNCIONARIO" contradiz o CHECK `perfil ∈ {ADMINISTRADOR, FUNCIONARIO}`. | `funcionario_perfil_check`; rótulo no `.puml` e no `.dot` | Média | Ator pai "Funcionário" (qualquer funcionário autenticado) e nota: "perfil FUNCIONARIO = só as permissões do ator pai". |
| P-04 | O «extend» não declara ponto de extensão. "Validar cliente e disponibilidade das mídias" e "Calcular multa" são passos internos do sistema, não objetivos do usuário; alguns professores não aceitam esse uso de «include». | Notação UML 2.5 (extension point) | Baixa | Declarar o ponto de extensão "mídia com defeito" em "Registrar devolução". Manter os includes com nota, ou trocá-los por notas. |

### 02 — Classes, visão geral · **Aprovado com ressalvas**

**Confirmado:** os 83 tipos estão presentes (28 web, 10 service, 10 dao, 5 security, 1 db, 5 config, 16 model, 5 exception, 3 ui/App). Heranças e realização reais. Dependências entre pacotes iguais aos `import`s.

| ID | Problema | Evidência | Gravidade | Correção recomendada |
|---|---|---|---|---|
| P-09 | `App` (pacote raiz `br.unoesc.pixelrent`) aparece dentro do agrupamento "ui + App", como se fosse do pacote `ui`. | `App.java` na raiz | Baixa | Separar o pacote raiz ou indicar `App` como "(pacote raiz)". |
| P-10 | Seis classes não aparecem em nenhuma visão detalhada: `LoginController`, `PaginaInicialController`, `PixelRentWebApplication`, `App`, `JanelaPrincipal`, `LoginDialog`. | Comparação 02 × 02a/02b/02c | Baixa | Dizer isso na legenda ("triviais ou legado Swing, só na visão geral"). |

### 02a / 02b / 02c — Classes complementares · **Aprovado com ressalvas**

**Confirmado:** atributos, métodos e associações existem (incluindo campos de `RelatorioService` e `List.copyOf` em `PainelConsultas`, o que sustenta a composição). As fontes SQL anotadas nos DAOs estão corretas: `vw_locacoes_ativas`, `vw_historico_cliente` e `vw_locacoes_atrasadas` no `OperacaoDao`; views de relatório no `RelatorioDao`; `auditoria_locacao ⟕ funcionario` no `AuditoriaDao`. Coerentes com o 02 (mesmos nomes, pacotes e heranças).

| ID | Problema | Evidência | Gravidade | Correção recomendada |
|---|---|---|---|---|
| P-11a | Componentes de record aparecem como atributos públicos (`+ idFuncionario: int`). Em Java, o componente é um campo `private final` com acessor público. | Semântica de `record` | Baixa | Nota na legenda: "record: componente = campo privado imutável + acessor público". |
| P-11b | Pseudo-operação «demais @Bean de DAOs e services» em `ConfiguracaoDependenciasWeb`: não é um método real. | `ConfiguracaoDependenciasWeb.java` | Baixa | Trocar por nota. |
| P-11c | `OperacaoTransacional` (interface privada aninhada) aparece como classe solta no pacote `dao`. | `OperacaoDao.java` | Baixa | Usar a notação de aninhamento (⊕) ou o nome `OperacaoDao::OperacaoTransacional`. |
| P-11d | No 02c, alguns atributos não têm tipo (`- connectionProvider`) e as assinaturas são abreviadas com `(…)`, sem legenda explicando. | `cd_02c.py` | Baixa | Padronizar com tipo em todos e explicar as abreviações na legenda. |
| P-11e | Em `PoliticaAcesso` (02a) faltam as dependências para `PerfilFuncionario` e `Sessao`, usadas nos parâmetros. | `PoliticaAcesso.java` | Baixa | Acrescentar as duas setas tracejadas. |

### 03 — Sequência do registro de locação · **Reprovado** (exige correção antes da entrega)

**Confirmado:** ordem Controller → Service → `PoliticaAcesso` → `ConnectionProvider` → DAO → `set_config` → `CALL sp_realizar_locacao` → triggers → commit ou rollback. Sem `ContextoSessao`. Tradução de erros conforme `traduzir`. As 54 mensagens são iguais no `.mmd` e no `.puml`.

| ID | Problema | Evidência | Gravidade | Correção recomendada |
|---|---|---|---|---|
| **P-01** | Mídia já ALUGADA: o diagrama diz que a trigger recusa ("verifica DISPONIVEL…") e que isso vira erro de regra com mensagem amigável. Na realidade, o índice único `uq_midia_locacao_aberta` recusa com **23505** antes da trigger, e o service transforma isso em `FalhaTecnicaException` → **página 500**. | Teste T2/R10; `OperacaoService.java` linhas 160–187; trigger AFTER ROW (T3) | **Alta** | Acrescentar ao `loop` uma alternativa "mídia já com item aberto → 23505 (índice uq_midia_locacao_aberta)" que leva ao ramo de falha técnica. Ou, se a equipe corrigir D-01, mostrar o comportamento corrigido. Deixar claro que a trigger trata MANUTENCAO, falta de subtipo e licença vencida. |
| **P-02** | Os fragmentos `alt [sem a permissão]`, `alt [perfil sem permissão]` e `alt [dados inválidos]` não têm `else`, e as mensagens seguintes ficam **fora** deles. Em UML, isso significa que o fluxo continua depois do 403 ou da `DadosInvalidosException`, o que é falso: a exceção interrompe o processamento. | Semântica UML do `alt` | **Alta** | Usar o fragmento **`break`** (encerra a interação) nos três casos, ou `alt [válido] … else [inválido]` envolvendo o restante. Mermaid e PlantUML têm `break`. |
| P-05 | O `loop` mostra um INSERT de `item_locacao` por mídia. Na procedure é **um único** `INSERT … SELECT … WHERE id_midia = ANY(p_midias)`, e a trigger roda uma vez por linha. | `sp_realizar_locacao` | Média | "INSERT item_locacao (uma linha por mídia, um único comando)" seguido de `loop [para cada linha]` só com a trigger. |
| P-06 | Na montagem do formulário só aparece um `abrirSomenteLeitura`, mas `listarMidiasDisponiveis` abre **outra** conexão. | `OperacaoService.java` (cada método abre a sua) | Baixa | Acrescentar a segunda abertura, ou uma nota "cada método do service abre e fecha a própria conexão". |
| P-07 | `setAutoCommit`, `commit` e `rollback` aparecem como mensagens para "Tabelas PostgreSQL"; são operações da `Connection` JDBC (o driver envia BEGIN/COMMIT/ROLLBACK). | API JDBC | Baixa | Mensagens do DAO para a própria conexão, ou um participante "Connection (JDBC)". |
| P-08 | "Connection (papel grp_admin ou grp_atendente)": a conexão é feita com o **usuário** configurado (`usr_admin_teste`/`usr_atendente_teste`), que herda os privilégios do grupo. As respostas de erro também saem do Service direto para o Funcionário, pulando o Controller e o `TratamentoErrosWeb`. | `ConfiguracaoBanco`, `00_roles_usuarios.sql`, `TratamentoErrosWeb` | Baixa | "Connection (usuário do perfil, membro de grp_*)". Incluir o participante `TratamentoErrosWeb` nos retornos de erro. |

### 04 — Estados da mídia · **Aprovado com ressalvas**

**Confirmado no banco** (R1, R3, R4, R7, R11, R12, R14–R18): os três estados são exatamente os do CHECK; as sete transições existem; não há DISPONIVEL → MANUTENCAO na aplicação; licença vencida não muda o status.

| ID | Problema | Evidência | Gravidade | Correção recomendada |
|---|---|---|---|---|
| P-12 | A licença é uma **região ortogonal** da máquina de estados da mídia. Regiões ortogonais valem para toda instância, mas licença só existe para mídia DIGITAL e é uma condição calculada, não um estado gravado. Uma professora pode interpretar como "toda mídia tem licença". | `midia_digital.validade`; semântica UML de regiões | Média | Alternativa A: máquina de estados separada para `MidiaDigital` (licença válida/vencida), com nota de que a mídia física não a tem. Alternativa B: manter só as guardas `[licença não vencida]` e uma nota. Decisão da equipe. |
| P-13 | Sintaxe do `.puml` não validada; a forma `state "X" as X #cor : descrição` numa única linha pode não ser aceita. | Não compilado (seção 2) | Média | Compilar. Se falhar, separar em `state X #cor` e `X : descrição`. |
| P-14 | "editar mídia" está desenhada como **autotransição** (sai e entra no estado). Como a edição não muda o estado, a notação correta é uma **transição interna**. | Semântica UML | Baixa | Mover para o compartimento interno do estado: "editar mídia / atualizarBaseDisponivel". |
| P-15 | A guarda da exclusão mistura condição e explicação: "[sem histórico em item_locacao: fk_il_midia impede]". | Rótulo | Baixa | Guarda "[sem histórico em item_locacao]" e nota "garantido pela FK fk_il_midia". |

### 05 — Atividades da locação · **Reprovado** (exige correção antes da entrega)

**Confirmado:** raias corretas; validações e ordem iguais às da procedure (R7–R9, T1); atomicidade (R10); tradução de erros conforme o código; ausência de fork/join justificada.

| ID | Problema | Evidência | Gravidade | Correção recomendada |
|---|---|---|---|---|
| **P-16** | Mesmo erro do P-01: "mídia DISPONIVEL e com subtipo? não → RAISE EXCEPTION → erro de regra". Para mídia **já ALUGADA**, quem recusa é o índice (23505) e o resultado é a página 500, não a mensagem. | T2/R10; D-01 | **Alta** | Acrescentar, antes da decisão da trigger, "item aberto para a mídia? sim → violação 23505 (uq_midia_locacao_aberta)" ligado a "erro de regra? não → página 500". Ou o comportamento corrigido, se D-01 for aprovada. |
| P-17 | "INSERT item_locacao da próxima mídia" sugere um comando por mídia (mesmo caso do P-05). | `sp_realizar_locacao` | Média | "INSERT de todos os itens (um comando); para cada linha, a trigger verifica…". |
| P-18 | O `.puml` difere estruturalmente do `.dot`: usa a decisão de junção "houve RAISE EXCEPTION?" e `break` dentro de `repeat`. A equivalência foi conferida só manualmente e por contagem de decisões, e a sintaxe não foi compilada. | `05_….puml`; seção 2 | Média | Compilar; se `break` não for aceito, reescrever o laço; registrar a diferença na legenda. |

### 06 — DER · **Aprovado com ressalvas**

**Confirmado no banco:** 12 tabelas, 12 PKs, 11 FKs com nomes e colunas iguais às de `pg_constraint`, 11 UNIQUE + 1 índice parcial, 14 CHECKs. Cardinalidades derivadas das constraints e conferidas uma a uma:
- FK NOT NULL → exatamente um;
- `id_funcionario_acao` NULL → zero ou um;
- subtipos com PK = FK → zero ou um;
- demais → zero ou muitos.

`midia` liga-se a `jogo_plataforma` (FK composta), não direto a `jogo` ou `plataforma`, igual ao DBeaver. Views fora do DER.

| ID | Problema | Evidência | Gravidade | Correção recomendada |
|---|---|---|---|---|
| P-19 | A especialização **disjunta** `midia → midia_fisica | midia_digital` só aparece no texto da legenda. Em BDII costuma-se esperar o símbolo de especialização ("d"/"disjunta" ou triângulo). | `ck_mf_tipo`, `ck_md_tipo`, `uq_midia_id_tipo`, FKs compostas; R17 | Média | Rótulo "{especialização disjunta, por tipo}" nas duas ligações, ou um nó de especialização. |
| P-20 | Os símbolos da legenda ("┼┼ … ○<") não reproduzem exatamente os glifos desenhados pelo Graphviz. | Comparação visual | Baixa | Legenda com mini-ligações desenhadas no próprio Graphviz. |
| P-21 | Valores DEFAULT não aparecem (`midia.status` = 'DISPONIVEL', `locacao.status` = 'ATIVA', `ativo` = true, datas), e ON DELETE NO ACTION não é rotulado. | `CREATE TABLE`; `confdeltype` | Baixa | Coluna "padrão" ou nota; legenda: "sem rótulo = ON DELETE NO ACTION". |

### 06b — Views · **Aprovado com ressalvas**

**Confirmado:** as 6 views, suas colunas e tabelas de origem (iguais ao SQL e ao DBeaver), filtros e agregações, e as permissões depois do `03` (confirmadas no banco).

| ID | Problema | Evidência | Gravidade | Correção recomendada |
|---|---|---|---|---|
| P-24 | No `.puml`, as setas são `tabela ..> view`. Em UML, a dependência aponta **do dependente para o fornecedor**: a view depende da tabela, então deveria ser `view ..> tabela`. No `.dot`, a seta tabela → view é de fluxo de dados, mas não há legenda dizendo isso. | `06b_views_dependencias.puml` | Média | `.puml`: `vw ..> tabela : lê`. `.dot`: legenda "seta = origem dos dados", ou inverter para o padrão UML. |

---

## 6. Problemas transversais

| ID | Problema | Evidência | Gravidade | Correção recomendada |
|---|---|---|---|---|
| **X-01** | **Legibilidade em documento A4.** Encaixadas na largura útil (16,5 cm), as imagens ficam com texto de **1,3 a 3,3 pt** (02b: 1,3 pt; 02, 02a, 02c, 04, 06: ~2 pt; 01, 03, 05: ~3 pt). O 06b (~6 pt) tem 28 cm de altura e não cabe numa página. O mínimo legível impresso fica em torno de 7–8 pt. | Cálculo sobre os PNG finais (tabela abaixo) | **Alta** | Páginas A4 **paisagem** ou A3 para 06 e 02; **dividir** o 02b (locação/devolução × consultas/relatórios/auditoria) e o 03 (03a formulário, 03b registro); reduzir rótulos longos; fonte base 12–14 pt nos fontes; para o artigo, versões resumidas com remissão às completas no repositório. |
| **X-02** | **Nenhum `.puml` foi compilado.** A equivalência com as imagens foi conferida por script (classes, DER, views e sequência gerados do mesmo modelo; casos de uso e estados por comparação de elementos) e, no 05, só manualmente. | Seção 2 | **Alta** | Compilar os 10 `.puml` (VS Code/IntelliJ com PlantUML ou `java -jar plantuml.jar`) antes de declarar a entrega. Corrigir os erros que aparecerem. |
| P-23 | O inventário (seção 7) apresenta "730 verificações, 0 falhas" como garantia ampla; a conferência só verifica existência de nomes (seção 2.1). | P-01 e P-02 passaram por ela | Média | Reescrever a seção 7 deixando claros os limites e citando esta revisão e os testes no banco. |
| P-22 | O inventário (I-01) diz que a explicação das triggers "não foi verificada com o banco". | Seção 3.1 | Baixa | Atualizar com o resultado de `pg_trigger` e `information_schema.triggers`. |

**Tamanho efetivo do texto em A4 retrato (16,5 cm):**

| Imagem | Pixels | Texto do corpo | Altura na página |
|---|---|---|---|
| 01 | 2931 × 3426 | ~3,3 pt | 19,3 cm |
| 02 | 5218 × 2467 | ~1,9 pt | 7,8 cm |
| 02a | 5349 × 2929 | ~1,8 pt | 9,0 cm |
| 02b | 7455 × 3803 | ~1,3 pt | 8,4 cm |
| 02c | 5594 × 2730 | ~1,7 pt | 8,1 cm |
| 03 | 3968 × 3834 | ~3,1 pt | 15,9 cm |
| 04 | 4778 × 1303 | ~2,0 pt | 4,5 cm |
| 05 | 3778 × 5318 | ~2,6 pt | 23,2 cm |
| 06 | 5058 × 2122 | ~1,9 pt | 6,9 cm |
| 06b | 1587 × 2705 | ~6,1 pt | 28,1 cm |

Em paisagem (24,7 cm úteis), os valores aumentam cerca de 1,5×: ainda insuficiente para 02, 02a, 02b, 02c e 06 sem dividir os diagramas.

---

## 7. Revisão dos arquivos-fonte

| Verificação | Resultado |
|---|---|
| Os seis diagramas têm `.puml` | ✔ 01–06, mais 02a, 02b, 02c e 06b (10 arquivos). Não compilados (X-02). |
| PNG e SVG com o mesmo conteúdo semântico dos fontes | ✔ 02*, 06 e 06b (gerados do mesmo modelo). ✔ 03 (conversão mensagem a mensagem, 54 = 54). ✔ 01 e 04 (mesmos casos de uso, associações e transições, comparados por script). ⚠ 05 só por revisão manual, com diferença estrutural registrada (P-18). |
| 02a, 02b e 02c coerentes com o 02 | ✔ Mesmos nomes, pacotes, heranças e realização. Seis classes só na visão geral (P-10). |
| 06b representa as seis views | ✔ Colunas, origens, filtros e permissões corretos. Direção das setas no `.puml` (P-24). |
| O inventário aponta para arquivos e elementos existentes | ✔ Todos os arquivos citados existem (`Docs/pixelrent_restore_validacao - … - public.png`, `RELATORIO_CONFERENCIA.txt`, geradores, modelos). ⚠ Precisa de atualização em I-01 (P-22), na seção 7 (P-23) e para registrar D-01. |

---

## 8. Qualidade acadêmica (ESI e BDII)

- **Notação UML:** em geral correta (atores, generalização, include/extend; classes com estereótipos, visibilidade e multiplicidade; estados com pseudoestado inicial, final, escolha e guardas; atividades com raias e decisões). Erros que precisam de correção: o uso de `alt` sem `else` no 03 (P-02). Ajustes de notação: P-04, P-11c, P-14, P-24.
- **Notação do DER:** pé de galinha consistente e cardinalidades corretas; falta a marcação da especialização (P-19).
- **Legendas e nomenclatura:** em português, com identificadores técnicos preservados (correto, porque são os nomes reais do código e do banco). As legendas existem, mas precisam explicar as abreviações (P-11d) e o significado das setas do 06b (P-24).
- **Clareza e excesso de elementos:** 02b, 03 e 05 concentram informação demais para uma página (X-01). A precisão foi priorizada sobre a síntese; para o artigo, convém ter versões resumidas que remetam às completas.
- **Prontidão para entrega:** depois de corrigir P-01, P-02, P-16 e X-01, e de compilar os `.puml` (X-02), os diagramas ficam adequados para as duas disciplinas.

---

## 9. Tabela consolidada

| ID | Diagrama | Problema | Gravidade | Correção recomendada |
|---|---|---|---|---|
| P-01 | 03 | Mídia já ALUGADA: recusa real é 23505 (índice), que vira página 500; o diagrama mostra trigger e mensagem amigável | **Alta** | Novo ramo no laço; refletir D-01 |
| P-02 | 03 | `alt` sem `else`: o fluxo continua depois do 403 e da `DadosInvalidosException` | **Alta** | Fragmento `break` |
| P-16 | 05 | Mesmo erro do P-01 | **Alta** | Decisão "item aberto?" → 23505 → 500 |
| X-01 | Todos | Texto de 1,3 a 6 pt em A4; 06b não cabe na página | **Alta** | Paisagem/A3, dividir 02b e 03, fonte maior |
| X-02 | Todos (.puml) | Nenhum `.puml` compilado | **Alta** | Compilar e corrigir |
| P-03 | 01 | Ator pai "Funcionário (perfil FUNCIONARIO)" contradiz a herança | Média | Ator "Funcionário" genérico |
| P-05 | 03 | INSERT de itens desenhado como N comandos | Média | Um comando, trigger por linha |
| P-12 | 04 | Licença como região ortogonal vale para toda mídia | Média | Máquina separada para MidiaDigital ou só guardas |
| P-13 | 04 | Sintaxe `state … #cor : descrição` não validada | Média | Compilar; separar se preciso |
| P-17 | 05 | "INSERT da próxima mídia" sugere N comandos | Média | Um comando, trigger por linha |
| P-18 | 05 | `.puml` estruturalmente diferente do `.dot`, sintaxe não validada | Média | Compilar; registrar a diferença |
| P-19 | 06 | Especialização disjunta só na legenda | Média | Marcar "{disjunta}" nas ligações |
| P-23 | Inventário | Conferência automática apresentada como garantia ampla | Média | Explicitar limites |
| P-24 | 06b | Dependência UML invertida no `.puml`; setas sem legenda no `.dot` | Média | `view ..> tabela`; legenda |
| P-04 | 01 | «extend» sem ponto de extensão; includes de passos internos | Baixa | Ponto de extensão; notas |
| P-06 | 03 | Segunda abertura de conexão omitida | Baixa | Acrescentar ou anotar |
| P-07 | 03 | Operações JDBC desenhadas como mensagens às tabelas | Baixa | Participante "Connection" |
| P-08 | 03 | "papel grp_*" em vez de usuário do perfil; erros pulam `TratamentoErrosWeb` | Baixa | Ajustar rótulos e participantes |
| P-09 | 02 | `App` dentro do pacote `ui` | Baixa | Indicar pacote raiz |
| P-10 | 02 | Seis classes sem visão detalhada | Baixa | Dizer na legenda |
| P-11a–e | 02a/02b/02c | Records com "+campo"; pseudo-método; classe aninhada solta; tipos ausentes; dependências faltando | Baixa | Ajustes de notação |
| P-14 | 04 | "editar mídia" como autotransição | Baixa | Transição interna |
| P-15 | 04 | Guarda mistura condição e explicação | Baixa | Separar guarda e nota |
| P-20 | 06 | Glifos da legenda diferentes dos desenhados | Baixa | Legenda desenhada |
| P-21 | 06 | DEFAULTs e ON DELETE NO ACTION não indicados | Baixa | Nota ou coluna "padrão" |
| P-22 | Inventário | I-01 diz "não verificado" | Baixa | Atualizar com `pg_trigger` |
| D-01 | Código (PII) | 23505 não tratado em `OperacaoService.traduzir` → página 500 em locação concorrente | — (decisão da equipe) | Tratar 23505 ou documentar |

Totais: **5 altos**, **9 médios**, **13 baixos** (P-11 contado uma vez), mais 1 divergência de código para decisão da equipe.

---

## 10. Decisões que dependem da equipe

1. **D-01:** corrigir o código para tratar 23505 (e então os diagramas mostram o comportamento corrigido) ou manter o código e mostrar a página 500 nos diagramas 03 e 05.
2. **P-12:** como representar a licença digital (máquina separada, só guardas ou manter a região ortogonal com nota).
3. **X-01:** formato de inserção no artigo e no PDF (paisagem, A3, diagramas divididos ou versões resumidas).
4. **X-02:** quem compila os `.puml` (a equipe, ou eu, se vocês disponibilizarem um ambiente com PlantUML).
5. Autorização para aplicar as correções P-01 a P-24 nos fontes e regenerar as imagens. Os diagramas antigos continuam preservados.

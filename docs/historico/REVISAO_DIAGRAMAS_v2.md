# Pixel Rent — Reauditoria após as correções aprovadas (versão 2)

Equipe Erro404 — UNOESC. Revisão de 25/11/2026, posterior à `REVISAO_FINAL_DIAGRAMAS_v1.md` (mantida para histórico).

Escopo aprovado pela equipe: (1) corrigir o tratamento do SQLState 23505 em `OperacaoService.traduzir`, com testes; (2) licença como condição nas transições do 04; (3) diagramas legíveis em A4/A3 paisagem com texto ≥ 8 pt, mantendo 02a/02b/02c; (4) entregar todos os `.puml`, marcados como não compilados; (5) `break` nos caminhos de falha; (6) esta reauditoria.

Não foram alterados: scripts SQL e regras do banco (a restrição `uq_midia_locacao_aberta` continua igual), configurações, README, testes existentes e diagramas antigos em `Docs/`. Nenhum commit foi feito.

---

## 1. Resumo

| Item | Resultado |
|---|---|
| Testes unitários do 23505 | **9 de 9 aprovados** (executor mínimo, ver 2.1) |
| Teste de mutação (correção desligada) | **7 dos 9 testes falham**, ou seja, os testes detectam a ausência da correção |
| Teste de integração com escrita | **Compila; não foi executado em Java** (sem driver JDBC no ambiente). Os comandos SQL que ele executa foram validados num PostgreSQL 16 descartável |
| Conferência de consistência | **781 verificações, 0 falhas** (1 informação) |
| Legibilidade | **19 de 19 páginas com texto ≥ 8 pt** na página indicada (antes: 10 de 10 abaixo de 5 pt em A3) |
| `.puml` | 19 arquivos, todos com o aviso `SINTAXE NÃO COMPILADA`; **nenhum foi compilado** |

---

## 2. Resultado dos testes do 23505

### 2.1 Testes unitários — `OperacaoServiceTraducaoTest` (novo)

Ambiente: o projeto usa Maven e JUnit 5, que não estavam disponíveis (rede bloqueada). Compilei o código com `javac` e executei os testes com um **executor mínimo** que implementa só a parte da API do JUnit 5 usada pelos testes (`@Test`, `assertEquals`, `assertTrue`, `assertFalse`, `assertNull`, `assertSame`, `assertThrows`). Os testes **não** foram executados pelo Maven/Surefire.

| Teste | O que verifica | Resultado |
|---|---|---|
| `midiaJaLocadaIdentificadaPeloDriverViraMensagemAmigavel` | 23505 com nome da restrição informado pelo driver (`getServerErrorMessage().getConstraint()`) → `DadosInvalidosException` com a mensagem de mídia indisponível; causa preservada | OK |
| `midiaJaLocadaIdentificadaPelaMensagemEmPortugues` | Driver sem o detalhe; nome da restrição na mensagem em português | OK |
| `midiaJaLocadaIdentificadaPelaMensagemEmIngles` | Idem, mensagem em inglês | OK |
| `violacaoNaCadeiaDeExcecoesTambemEIdentificada` | Restrição encontrada em `getNextException()` | OK |
| `outraRestricaoUnicaUsaMensagemGenericaSemExporNomesInternos` | Outra 23505 → mensagem genérica; o nome da restrição não aparece | OK |
| `violacaoDeUnicidadeSemRestricaoIdentificavelUsaMensagemGenerica` | 23505 sem nome identificável → mensagem genérica | OK |
| `nomeParecidoNaoEConfundidoComARestricaoDaMidia` | `uq_midia_locacao_aberta_old` não é confundida com a restrição real | OK |
| `traducoesExistentesDeRegraContinuamIguais` | P0001 continua com as mensagens de antes (regressão) | OK |
| `erroTecnicoContinuaComoFalhaTecnica` | 08006 continua virando `FalhaTecnicaException` | OK |

**Saída:** `Executados: 9 | aprovados: 9 | falhas: 0`.

**Mutação:** com o bloco do 23505 desligado (`if (false && "23505".equals(estado))`), o resultado foi `aprovados: 2 | falhas: 7`. Os dois que continuam passando são justamente os de regressão (P0001 e 08006), como esperado.

### 2.2 Teste de integração com escrita — `LocacaoMidiaIndisponivelEscritaIT` (novo)

| Aspecto | Como ficou |
|---|---|
| Habilitação | Só roda com `PIXELRENT_TESTES_ESCRITA=true` (ou `-Dpixelrent.testes.escrita=true`). Sem isso, `assumeTrue` o marca como ignorado e o `mvn verify` continua somente leitura. |
| Banco | Só `pixelrent_teste_escrita`. Antes de gravar, confere `current_database()` e aborta se for outro. **Não usa** `pixelrent_restore`, `pixelrent_instalacao_validacao`, `pixelrent_restore_validacao` nem `pixelrent_web_test`. |
| Testes existentes | Não estende `IntegracaoBase`; nenhum teste existente foi tocado. |
| Dados | Cria gênero, plataforma, jogo, cliente (CPF válido), funcionário e mídia com sufixo aleatório; apaga tudo no `@AfterEach`, menos os registros de `auditoria_locacao` (o perfil administrador só tem SELECT nela; eles ficam com `id_funcionario_acao` NULL por causa do SET NULL). Isso está no JavaDoc. |
| Casos | (1) Segunda locação da mesma mídia → `DadosInvalidosException` com a mensagem amigável, causa 23505, e nenhuma segunda locação/item gravado. (2) Depois da falha, a conexão do DAO volta com `autoCommit = true` e a transação foi desfeita. |
| Situação | **Compila** (`javac`, saída 0). **Não executado em Java.** |
| Validação parcial | Executei no PostgreSQL 16 descartável, com o usuário de teste do perfil administrador, a mesma sequência de comandos do teste: a segunda inserção gera **23505** antes da trigger; ficam 1 locação, 1 item aberto, 1 registro de auditoria e a mídia ALUGADA; a limpeza deixa 0 linhas de teste em todas as tabelas (exceto auditoria, como previsto). |

**Para a equipe executar** (não fiz, por falta de ambiente):

```bash
createdb pixelrent_teste_escrita
psql -d pixelrent_teste_escrita -f sql/instalacao/00_roles_usuarios.sql      # se os roles ainda não existirem no servidor
psql -d pixelrent_teste_escrita -f sql/estrutura/pixelrent_estrutura_completa.sql
psql -d pixelrent_teste_escrita -f sql/instalacao/03_grants_views.sql
psql -d pixelrent_teste_escrita -f sql/instalacao/04_dados_iniciais.sql
PIXELRENT_TESTES_ESCRITA=true mvn clean verify
```

O teste usa a configuração local já existente (credencial do perfil ADMINISTRADOR), trocando só o nome do banco. Resultado esperado: 37 + 9 testes unitários e 22 + 2 de integração. Sem a variável, os 2 novos aparecem como ignorados.

---

## 3. Alterações no código

Arquivo alterado: `src/java/br/unoesc/pixelrent/service/OperacaoService.java` (diff em `codigo/OperacaoService.diff`: 68 linhas acrescentadas, 1 removida). Arquivos novos: `src/test/java/br/unoesc/pixelrent/service/OperacaoServiceTraducaoTest.java` e `src/test/java/br/unoesc/pixelrent/integracao/LocacaoMidiaIndisponivelEscritaIT.java`.

| Mudança | Detalhe |
|---|---|
| Identificação da violação | Novo `restricaoViolada(SQLException)`: percorre a cadeia `getNextException()`; lê o nome da restrição pela API do driver (`getServerErrorMessage().getConstraint()`, por reflexão, porque o driver está no escopo `runtime`); se não houver, procura `"uq_midia_locacao_aberta"` entre aspas na mensagem; senão, `null`. |
| Tradução | Em `traduzir`, 23505 é tratado antes dos outros casos: `uq_midia_locacao_aberta` → `DadosInvalidosException("A mídia selecionada não está mais disponível: ela foi locada por outra operação. Atualize a lista e selecione outra mídia.")`; qualquer outra 23505 → `DadosInvalidosException("O banco recusou a operação porque já existe um registro com os mesmos dados.")`, sem o nome da restrição. A `SQLException` original fica como causa (`initCause`). |
| Rollback | Inalterado e garantido pelo `OperacaoDao.executarComContextoAuditoria` (rollback e `setAutoCommit(true)` antes de a exceção chegar ao service); coberto pelo segundo caso do teste de integração. |
| Sem página 500 | `LocacaoController.criar` já capturava `DadosInvalidosException` e reexibia o formulário com a mensagem; agora o 23505 cai nesse caminho. |
| Visibilidade | `traduzir` e `restricaoViolada` passaram de `private` para visibilidade de pacote, só para os testes; três constantes de pacote com o nome da restrição e as mensagens. |
| Outros SQLStates | P0001, 23503, 23514 e os demais continuam exatamente como antes (teste de regressão). |

---

## 4. Alterações por diagrama

| Diagrama | Antes | Agora |
|---|---|---|
| **01** | Ator pai "Funcionário (perfil FUNCIONARIO)"; «extend» sem ponto de extensão; 49,6 × 58 cm | Ator pai "Funcionário (qualquer funcionário autenticado)" com nota sobre o perfil (P-03); ponto de extensão "mídia com defeito" em "Registrar devolução" (P-04); layout em colunas, A3 paisagem |
| **02** | Uma imagem com 83 tipos e setas entre pacotes (88 × 42 cm) | **p1**: tipos por pacote, `App` no pacote raiz (P-09), legenda das classes só da visão geral (P-10). **p2**: diagrama de pacotes com o fluxo principal e matriz com as 30 dependências e o número de `import`s |
| **02a** | Uma imagem (91 × 50 cm) | **2 páginas**; pseudo-método «demais @Bean» virou nota (P-11b); dependências de `PoliticaAcesso` para `PerfilFuncionario` e `Sessao` (P-11e); legenda dos records (P-11a); bloco "tipos externos"; nota de conexões trazida do 02b |
| **02b** | Uma imagem (126 × 64 cm) | **2 páginas**; `OperacaoDao::OperacaoTransacional` com notação de aninhamento ⊕ (P-11c); membros novos de `OperacaoService` (`~ traduzir`, `~ restricaoViolada`, constantes); nota do 23505; legenda |
| **02c** | Uma imagem (95 × 46 cm) | **3 páginas**; tipo em todos os atributos (P-11d); legenda das abreviações `(…)`, `a / b`, `getters / setters` |
| **03** | Uma sequência (GET + POST); `alt` sem `else` nos erros (P-02); mídia já alugada pela trigger (P-01); um INSERT por mídia (P-05) | **4 páginas**: 03a (GET, com `break` 403 no filtro e no serviço e as duas conexões somente leitura, P-06); 03 (POST, `break` 403 ×2 e dados inválidos); 03b (banco: um `INSERT … SELECT`, índice único antes da trigger, `break` da mídia indisponível com 23505 e da trigger); 03c (tratamento: `TratamentoErrosWeb` como participante, cada ramo termina com a sua resposta, P-08). Operações JDBC no participante "OperacaoDao (Connection JDBC)" (P-07); conexão "usuário do perfil, membro de grp_*" (P-08) |
| **04** | Licença como região paralela (P-12); autotransição de edição (P-14); guarda da exclusão com explicação (P-15); PUML com `state … as X #cor : desc` (P-13) | Licença como **guarda** de DISPONIVEL → ALUGADA, com nota "impede nova locação, não muda o estado"; edição como transição interna; guarda `[sem histórico em item_locacao]` e explicação na nota; PUML com `state X #cor` e `X : desc` em linhas separadas; A4 paisagem |
| **05** | Mídia já alugada pela trigger (P-16); "INSERT da próxima mídia" (P-17); junção só no PUML (P-18) | Página do funcionário e da aplicação, com "erro de regra? (P0001, 23503, 23514 ou 23505)" → "23505 em uq_midia_locacao_aberta?" → mensagem amigável; mesmas 6 decisões no `.dot` e no `.puml` |
| **05b** (novo) | — | Detalhe do banco: validações da procedure, um `INSERT … SELECT`, decisão do índice único antes da trigger, laço da trigger por linha |
| **06** | Especialização só na legenda (P-19); legenda com glifos diferentes (P-20); sem DEFAULT e sem NO ACTION (P-21); 76 × 30 cm | Grade fixa A3; `{especialização disjunta de midia}` nas duas FKs de subtipo; nome e ação de cada FK no rodapé da tabela filha; DEFAULTs junto do tipo; legenda de cardinalidade com as pontas desenhadas pelo próprio Graphviz |
| **06b** | Dependência invertida no PUML (P-24) | `view ..> tabela : lê` no PUML e no desenho; A4 paisagem |

Para o P-18 e o X-02 da revisão anterior: a sintaxe continua **não compilada** (X-02 permanece aberto, item 6.1).

---

## 5. Conferência de legibilidade

Método (`geradores/legibilidade.py`): lê o SVG de cada página, toma o tamanho natural (pt) e a menor fonte usada, calcula a escala para caber na área útil (margens de 2 cm: A4 paisagem 25,7 × 17,0 cm; A3 paisagem 38,0 × 25,7 cm) sem ampliar, e multiplica: **menor fonte impressa = menor fonte × escala**. Critério: ≥ 8 pt. Na prática, o corpo do texto usa 8,5–9 pt e só rótulos secundários (estereótipos, notas, legendas) usam 8 pt.

| Diagrama | Página | Tamanho natural | Menor fonte | Escala | Menor fonte impressa | Resultado |
|---|---|---|---|---|---|---|
| 01_casos_de_uso | A3 paisagem | 32.0 × 25.4 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02_diagrama_de_classes_p1 | A3 paisagem | 36.3 × 25.4 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02_diagrama_de_classes_p2 | A4 paisagem | 25.5 × 16.6 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02a_classes_seguranca_infraestrutura_p1 | A3 paisagem | 38.0 × 23.7 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02a_classes_seguranca_infraestrutura_p2 | A3 paisagem | 37.1 × 24.0 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02b_classes_operacoes_locacao_p1 | A3 paisagem | 35.9 × 25.0 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02b_classes_operacoes_locacao_p2 | A3 paisagem | 35.2 × 25.1 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02c_classes_cadastros_p1 | A3 paisagem | 33.8 × 19.7 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02c_classes_cadastros_p2 | A3 paisagem | 35.7 × 22.8 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 02c_classes_cadastros_p3 | A3 paisagem | 33.2 × 16.5 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 03a_sequencia_formulario_locacao | A3 paisagem | 39.7 × 27.3 cm | 8.5 pt | 0.94 | 8.0 pt | OK |
| 03_sequencia_registro_locacao | A3 paisagem | 39.4 × 26.8 cm | 8.5 pt | 0.96 | 8.1 pt | OK |
| 03b_sequencia_execucao_banco | A3 paisagem | 28.4 × 23.6 cm | 8.5 pt | 1.00 | 8.5 pt | OK |
| 03c_sequencia_tratamento_falhas | A3 paisagem | 29.3 × 18.8 cm | 8.5 pt | 1.00 | 8.5 pt | OK |
| 04_estados_ciclo_midia | A4 paisagem | 25.2 × 16.8 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 05_atividades_processo_locacao | A3 paisagem | 37.7 × 25.3 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 05b_atividades_validacao_banco | A4 paisagem | 25.6 × 17.0 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 06_der_pixelrent | A3 paisagem | 37.7 × 25.4 cm | 8.0 pt | 1.00 | 8.0 pt | OK |
| 06b_views_dependencias | A4 paisagem | 24.0 × 12.9 cm | 8.0 pt | 1.00 | 8.0 pt | OK |

**Atenção:**
- Várias páginas estão **no limite** (8,0 pt; 02a p1 com 38,0 cm de largura). Imprimir com "tamanho real"/"100%" e margens de 2 cm; "ajustar à página" com margens maiores ou cabeçalho do editor pode reduzir abaixo de 8 pt.
- 03a e 03 precisam de redução de 4–6% (escala 0,94 e 0,96) e ainda ficam com ≥ 8 pt porque toda a sequência usa 8,5 pt.
- A medição vale para as imagens entregues, não para o que o PlantUML gerar.
- Para manter a legibilidade, 02, 02a e 02b ficaram com 2 páginas, 02c com 3 e 03 com 4 (aprovado: "diagramas detalhados em páginas separadas"). As divisões 02a, 02b e 02c foram mantidas.

---

## 6. Verificações executadas e divergências restantes

**Consistência** (`RELATORIO_CONFERENCIA.txt`): 781 verificações, 0 falhas — DER 22, classes 667, páginas das classes 18, casos de uso 10, sequências 39, estados 12, atividades 13. Uma informação: no 05b, o `.puml` tem 9 decisões e o `.dot` 8, porque o PlantUML exige a junção "a trigger recusou alguma linha?" após o `break` do laço. Limites: a conferência compara nomes e contagens; a semântica das setas e fragmentos foi revista manualmente.

Na própria conferência apareceram e foram corrigidos dois defeitos que eu tinha introduzido: três referências do 02a p1 desenhadas dentro de pacotes alheios e ausentes do `.puml` (o gerador agora recusa isso) e uma linha duplicada no `.puml` do 04. Também corrigi uma composição com a ponta invertida no 02b (virou a notação de aninhamento) e restaurei no DER a legenda de cardinalidade desenhada, que eu tinha perdido ao refazer o layout.

### 6.1 Divergências e pendências restantes

| # | Pendência | Quem resolve |
|---|---|---|
| R-01 | **Os 19 `.puml` não foram compilados.** Erros de sintaxe só aparecem no PlantUML. Pontos de maior risco: `critical`/`break` aninhados (03b), `break` dentro de `repeat` e `kill` (05b), `+--` com rótulo (02b p2), `package … as … #cor { }` vazio (02 p2), `legend`/`endlegend`. | Equipe: renderizar cada `.puml` e corrigir |
| R-02 | **Teste de integração de escrita não executado em Java.** Validado só o SQL que ele roda, e no PG16. | Equipe: seção 2.2 |
| R-03 | Testes unitários executados com executor mínimo, não pelo Maven/Surefire. | Equipe: `mvn clean verify` |
| R-04 | Comportamento verificado em PostgreSQL 16; os bancos da equipe são PG18. Não há diferença conhecida para índice único parcial e triggers AFTER ROW, mas não testei no 18. | Equipe |
| R-05 | Status `ATRASADA` existe no CHECK de `locacao` e nunca é gravado (I-08). | Decisão da equipe |
| R-06 | `midia_digital.validade` aceita NULL no banco, a aplicação exige a data e aceita data passada no cadastro (I-09). | Decisão da equipe |
| R-07 | Grants das views divergem entre o dump e o `03_grants_views.sql` (I-07). | Decisão da equipe |
| R-08 | Duplicações de código: Gênero/Plataforma, `OperacaoTransacional` em dois lugares, `AtributosMenuWeb`/`PermissoesMenuWeb` (I-04, I-05). | Decisão da equipe |
| R-09 | Código Swing legado (`App`, `JanelaPrincipal`, `LoginDialog`, `ContextoSessao`) fora do fluxo web (I-03). | Decisão da equipe |
| R-10 | Na visão geral (02 p1), os tipos externos aparecem dentro do retângulo do pacote que os usa (I-20, explicado na legenda). | Aceito por espaço |
| R-11 | Demais itens do inventário (I-02, I-06, I-10 a I-18) seguem registrados, sem alteração. | — |

---

## 7. Pacote entregue

- `docs/diagramas/`: 19 páginas (`.puml`, `.png`, `.svg`), `INVENTARIO_E_RASTREABILIDADE.md` (atualizado), `RELATORIO_CONFERENCIA.txt`, este relatório e a v1; `fontes_renderizacao/` com fontes, geradores, modelos e `gerar_tudo.sh` (testado numa cópia: reproduz os mesmos fontes, 0 falhas).
- `codigo/`: `OperacaoService.java` corrigido e os dois testes novos, na estrutura de pastas do projeto, mais `OperacaoService.diff`.

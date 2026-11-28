# Dicionário de Dados — Pixel Rent

> Gerado a partir de `sql/estrutura/pixelrent_estrutura_completa.sql` (PostgreSQL 18), instalado num banco de conferência.
> Tipos, nulidade, valores padrão e restrições foram lidos do catálogo do PostgreSQL; as descrições foram escritas a partir do
> código da aplicação e das procedures. Objetos programáveis e privilégios estão em [politicas-de-acesso.md](politicas-de-acesso.md).

**Resumo:** 12 tabelas · 12 chaves primárias · 11 chaves estrangeiras · 11 restrições UNIQUE · 14 CHECK · 12 índices declarados
(11 comuns e 1 único parcial) · 6 views · 3 funções · 2 procedures · 2 triggers. Chaves `SERIAL` usam `INTEGER` com sequence.

Legenda da coluna **Nulo**: `NÃO` = `NOT NULL`.

## Sumário

1. [`genero`](#tabela-genero)
2. [`plataforma`](#tabela-plataforma)
3. [`jogo`](#tabela-jogo)
4. [`jogo_plataforma`](#tabela-jogo_plataforma)
5. [`midia`](#tabela-midia)
6. [`midia_fisica`](#tabela-midia_fisica)
7. [`midia_digital`](#tabela-midia_digital)
8. [`cliente`](#tabela-cliente)
9. [`funcionario`](#tabela-funcionario)
10. [`locacao`](#tabela-locacao)
11. [`item_locacao`](#tabela-item_locacao)
12. [`auditoria_locacao`](#tabela-auditoria_locacao)

---

## Tabela: `genero`

Gêneros de jogos. Os dados iniciais (`04_dados_iniciais.sql`) cadastram Ação, Aventura, Corrida, Esporte e RPG. Mantida pelo administrador.

| Coluna | Tipo | Nulo | Restrições | Descrição |
|---|---|---|---|---|
| `id_genero` | SERIAL | NÃO | PK | Identificador do gênero |
| `nome` | VARCHAR(50) | NÃO | UNIQUE | Nome do gênero, único |

---

## Tabela: `plataforma`

Plataformas em que os jogos são oferecidos. Os dados iniciais cadastram Nintendo Switch, PC, PlayStation 5 e Xbox Series X. Mantida pelo administrador.

| Coluna | Tipo | Nulo | Restrições | Descrição |
|---|---|---|---|---|
| `id_plataforma` | SERIAL | NÃO | PK | Identificador da plataforma |
| `nome` | VARCHAR(50) | NÃO | UNIQUE | Nome da plataforma, único |

---

## Tabela: `jogo`

Títulos do catálogo, independentes da plataforma e do suporte físico ou digital.

| Coluna | Tipo | Nulo | Restrições | Descrição |
|---|---|---|---|---|
| `id_jogo` | SERIAL | NÃO | PK | Identificador do jogo |
| `titulo` | VARCHAR(150) | NÃO | — | Título do jogo (indexado para pesquisa) |
| `ano_lancamento` | SMALLINT | NÃO | CHECK (ano_lancamento >= 1970) AND (ano_lancamento <= 2100) | Ano de lançamento |
| `classificacao_indicativa` | VARCHAR(10) | NÃO | DEFAULT 'LIVRE' | Classificação indicativa (texto livre até 10 caracteres) |
| `id_genero` | INTEGER | NÃO | FK → genero(id_genero) | Gênero do jogo |

Índices: `idx_jogo_genero` (id_genero); `idx_jogo_titulo` (titulo).

---

## Tabela: `jogo_plataforma`

Associação N:N entre jogos e plataformas: em quais plataformas cada jogo é oferecido. É a referência obrigatória de toda mídia.

| Coluna | Tipo | Nulo | Restrições | Descrição |
|---|---|---|---|---|
| `id_jogo` | INTEGER | NÃO | PK (composta); FK → jogo(id_jogo) | Jogo associado |
| `id_plataforma` | INTEGER | NÃO | PK (composta); FK → plataforma(id_plataforma) | Plataforma associada |

Índices: `idx_jp_plataforma` (id_plataforma).

---

## Tabela: `midia`

Generalização das unidades locáveis: cada linha é um exemplar físico ou uma licença digital de um jogo numa plataforma. A especialização fica em `midia_fisica` ou `midia_digital`.

| Coluna | Tipo | Nulo | Restrições | Descrição |
|---|---|---|---|---|
| `id_midia` | SERIAL | NÃO | PK; UNIQUE (id_midia, tipo) | Identificador da mídia |
| `id_jogo` | INTEGER | NÃO | FK composta (id_jogo, id_plataforma) → jogo_plataforma(id_jogo, id_plataforma) | Jogo da mídia (par jogo + plataforma deve existir em `jogo_plataforma`) |
| `id_plataforma` | INTEGER | NÃO | FK composta (id_jogo, id_plataforma) → jogo_plataforma(id_jogo, id_plataforma) | Plataforma da mídia |
| `tipo` | VARCHAR(10) | NÃO | UNIQUE (id_midia, tipo); CHECK IN ('FISICA', 'DIGITAL') | Discriminador da especialização: `FISICA` ou `DIGITAL` |
| `status` | VARCHAR(15) | NÃO | CHECK IN ('DISPONIVEL', 'ALUGADA', 'MANUTENCAO'); DEFAULT 'DISPONIVEL' | `DISPONIVEL`, `ALUGADA` ou `MANUTENCAO`. A trigger `trg_item_locacao_status_midia` marca `ALUGADA` na locação e `DISPONIVEL` na devolução; `sp_registrar_devolucao` marca `MANUTENCAO` quando há defeito; a tela de manutenção devolve a `DISPONIVEL` |
| `valor_diaria` | NUMERIC(8,2) | NÃO | CHECK valor_diaria > 0 | Valor atual da diária, em R$ |

Índices: `idx_midia_jogo_plat` (id_jogo, id_plataforma); `idx_midia_status` (status).

---

## Tabela: `midia_fisica`

Especialização de `midia` para exemplares físicos (disco, cartucho).

| Coluna | Tipo | Nulo | Restrições | Descrição |
|---|---|---|---|---|
| `id_midia` | INTEGER | NÃO | PK; FK composta (id_midia, tipo) → midia(id_midia, tipo) ON DELETE CASCADE | Mídia generalizada (PK e parte da FK composta) |
| `codigo_barras` | VARCHAR(30) | NÃO | UNIQUE | Código de barras do exemplar, único |
| `estado_conservacao` | VARCHAR(10) | NÃO | CHECK IN ('NOVO', 'BOM', 'REGULAR', 'RUIM'); DEFAULT 'BOM' | `NOVO`, `BOM`, `REGULAR` ou `RUIM` |
| `tipo` | VARCHAR(10) | NÃO | FK composta (id_midia, tipo) → midia(id_midia, tipo) ON DELETE CASCADE; CHECK (tipo) = 'FISICA'; DEFAULT 'FISICA' | Sempre `FISICA`; existe para compor a FK com `midia(id_midia, tipo)` |

---

## Tabela: `midia_digital`

Especialização de `midia` para licenças digitais.

| Coluna | Tipo | Nulo | Restrições | Descrição |
|---|---|---|---|---|
| `id_midia` | INTEGER | NÃO | PK; FK composta (id_midia, tipo) → midia(id_midia, tipo) ON DELETE CASCADE | Mídia generalizada (PK e parte da FK composta) |
| `codigo_licenca` | VARCHAR(40) | NÃO | UNIQUE | Código da licença, único |
| `validade` | DATE | SIM | — | Fim da validade da licença; licença vencida não pode ser locada. O banco aceita nulo, mas a aplicação exige a data |
| `tipo` | VARCHAR(10) | NÃO | FK composta (id_midia, tipo) → midia(id_midia, tipo) ON DELETE CASCADE; CHECK (tipo) = 'DIGITAL'; DEFAULT 'DIGITAL' | Sempre `DIGITAL`; existe para compor a FK com `midia(id_midia, tipo)` |

---

## Tabela: `cliente`

Clientes da locadora. Não são excluídos: são inativados (`ativo = false`) para preservar o histórico.

| Coluna | Tipo | Nulo | Restrições | Descrição |
|---|---|---|---|---|
| `id_cliente` | SERIAL | NÃO | PK | Identificador do cliente |
| `nome` | VARCHAR(100) | NÃO | — | Nome completo |
| `cpf` | CHAR(11) | NÃO | UNIQUE | CPF somente com dígitos (a aplicação valida os dígitos verificadores) |
| `telefone` | VARCHAR(20) | SIM | — | Telefone de contato |
| `email` | VARCHAR(100) | SIM | UNIQUE | E-mail, único quando informado |
| `ativo` | BOOLEAN | NÃO | DEFAULT true | Cliente apto a locar; inativação substitui a exclusão |
| `data_cadastro` | DATE | NÃO | DEFAULT CURRENT_DATE | Data do cadastro |

---

## Tabela: `funcionario`

Funcionários que usam o sistema. O perfil define as permissões na aplicação e o papel de banco usado na conexão.

| Coluna | Tipo | Nulo | Restrições | Descrição |
|---|---|---|---|---|
| `id_funcionario` | SERIAL | NÃO | PK | Identificador do funcionário |
| `nome` | VARCHAR(100) | NÃO | — | Nome completo |
| `cpf` | CHAR(11) | NÃO | UNIQUE | CPF somente com dígitos |
| `telefone` | VARCHAR(20) | SIM | — | Telefone de contato |
| `email` | VARCHAR(100) | SIM | UNIQUE | E-mail, único quando informado |
| `login` | VARCHAR(50) | NÃO | UNIQUE | Login de acesso ao sistema, único |
| `senha_hash` | VARCHAR(255) | NÃO | — | Hash bcrypt da senha (`crypt` + `gen_salt('bf', 12)` da extensão pgcrypto); a senha em texto nunca é gravada |
| `perfil` | VARCHAR(15) | NÃO | CHECK IN ('ADMINISTRADOR', 'FUNCIONARIO') | `ADMINISTRADOR` ou `FUNCIONARIO` (atendente) |
| `ativo` | BOOLEAN | NÃO | DEFAULT true | Funcionário inativo não consegue autenticar |

---

## Tabela: `locacao`

Cabeçalho de cada locação: cliente, funcionário, datas, situação e valor consolidado. Na aplicação, é criada somente por `sp_realizar_locacao`.

| Coluna | Tipo | Nulo | Restrições | Descrição |
|---|---|---|---|---|
| `id_locacao` | SERIAL | NÃO | PK | Identificador da locação |
| `id_cliente` | INTEGER | NÃO | FK → cliente(id_cliente) | Cliente que levou as mídias |
| `id_funcionario` | INTEGER | NÃO | FK → funcionario(id_funcionario) | Funcionário que registrou a locação |
| `data_locacao` | DATE | NÃO | DEFAULT CURRENT_DATE | Data da locação |
| `prazo_devolucao` | DATE | NÃO | — | Data limite sem multa (data da locação + dias informados) |
| `status` | VARCHAR(15) | NÃO | CHECK IN ('ATIVA', 'ATRASADA', 'CONCLUIDA'); DEFAULT 'ATIVA' | `ATIVA` ou `CONCLUIDA` (quando todos os itens são devolvidos). `ATRASADA` é aceito pelo CHECK, mas não é gravado pelas procedures: o atraso é calculado pela view `vw_locacoes_atrasadas` |
| `valor_total` | NUMERIC(10,2) | NÃO | CHECK valor_total >= 0; DEFAULT 0 | Valor consolidado: soma das diárias × dias na criação, acrescida das multas quando a locação é concluída |

Restrições de tabela: `ck_locacao_prazo`: CHECK prazo_devolucao >= data_locacao.

Índices: `idx_locacao_cliente` (id_cliente); `idx_locacao_funcionario` (id_funcionario); `idx_locacao_status_prazo` (status, prazo_devolucao).

---

## Tabela: `item_locacao`

Mídias de cada locação, com o preço praticado e a devolução de cada uma. `sp_realizar_locacao` grava um item por mídia informada (ao menos uma); o banco, por si só, não impede uma locação sem itens.

| Coluna | Tipo | Nulo | Restrições | Descrição |
|---|---|---|---|---|
| `id_item_locacao` | SERIAL | NÃO | PK | Identificador do item |
| `id_locacao` | INTEGER | NÃO | FK → locacao(id_locacao); UNIQUE (id_locacao, id_midia) | Locação a que o item pertence |
| `id_midia` | INTEGER | NÃO | FK → midia(id_midia); UNIQUE (id_locacao, id_midia) | Mídia locada |
| `valor_diaria` | NUMERIC(8,2) | NÃO | CHECK valor_diaria > 0 | Diária praticada no momento da locação, copiada de `midia.valor_diaria` (preserva o preço histórico) |
| `data_devolucao` | DATE | SIM | — | Data da devolução; nula enquanto a mídia não foi devolvida |
| `multa` | NUMERIC(8,2) | NÃO | CHECK multa >= 0; DEFAULT 0 | Multa por atraso: dias de atraso × diária do item, calculada por `sp_registrar_devolucao` |

Índices: `idx_il_locacao` (id_locacao); `idx_il_midia` (id_midia); `uq_midia_locacao_aberta` (id_midia, **único parcial** `(data_devolucao IS NULL)`).

---

## Tabela: `auditoria_locacao`

Trilha de auditoria de `locacao`, preenchida exclusivamente pela trigger `trg_auditar_locacao` (INSERT, UPDATE e DELETE).

| Coluna | Tipo | Nulo | Restrições | Descrição |
|---|---|---|---|---|
| `id_auditoria` | SERIAL | NÃO | PK | Identificador do registro de auditoria |
| `id_locacao` | INTEGER | NÃO | — | Locação afetada (sem FK, para o registro sobreviver à exclusão da locação) |
| `operacao` | VARCHAR(10) | NÃO | CHECK IN ('INSERT', 'UPDATE', 'DELETE') | `INSERT`, `UPDATE` ou `DELETE` |
| `usuario_bd` | VARCHAR(50) | NÃO | DEFAULT CURRENT_USER | Papel PostgreSQL da sessão, por exemplo `usr_atendente_teste`. A trigger grava `SESSION_USER` explicitamente (o DEFAULT não é usado por ela) |
| `data_hora` | TIMESTAMP | NÃO | DEFAULT CURRENT_TIMESTAMP | Momento do registro |
| `dados_antigos` | JSONB | SIM | — | Linha anterior em JSON (nulo em INSERT) |
| `dados_novos` | JSONB | SIM | — | Linha nova em JSON (nulo em DELETE) |
| `id_funcionario_acao` | INTEGER | SIM | FK → funcionario(id_funcionario) ON DELETE SET NULL | Funcionário da aplicação que fez a operação, lido de `app.id_funcionario` na mesma transação; nulo quando não informado |

Índices: `idx_auditoria_locacao` (id_locacao).

---

## Views

As views consolidam junções usadas pelas telas e pelos relatórios (`sql/relatorios/consultas_relatorios.sql`). Quem pode lê-las está na
[matriz de privilégios](politicas-de-acesso.md#3-matriz-de-privilégios).

| View | Colunas | Finalidade | Tabelas de origem |
|---|---|---|---|
| `vw_catalogo_disponivel` | id_midia, titulo, genero, plataforma, tipo, valor_diaria, identificador | Mídias que podem ser locadas agora: status `DISPONIVEL`, especialização coerente com o tipo e licença digital não vencida | midia, jogo, genero, plataforma, midia_fisica, midia_digital |
| `vw_locacoes_ativas` | id_locacao, cliente, funcionario, titulo, plataforma, data_locacao, prazo_devolucao, status, id_item_locacao, id_midia, valor_diaria | Itens ainda não devolvidos de locações em andamento | locacao, cliente, funcionario, item_locacao, midia, jogo, plataforma |
| `vw_locacoes_atrasadas` | id_locacao, cliente, telefone, titulo, prazo_devolucao, dias_atraso, multa_estimada | Itens com prazo vencido, dias de atraso e multa estimada para hoje | locacao, cliente, item_locacao, midia, jogo |
| `vw_historico_cliente` | id_cliente, cliente, id_locacao, titulo, plataforma, data_locacao, data_devolucao, valor_diaria, multa, status | Histórico de locações por cliente, item a item | cliente, locacao, item_locacao, midia, jogo, plataforma |
| `vw_jogos_mais_alugados` | titulo, genero, vezes_alugado | Quantidade de locações por jogo | item_locacao, midia, jogo, genero |
| `vw_faturamento_mensal` | mes, qtd_locacoes, faturamento | Quantidade e faturamento das locações **concluídas**, agrupados pelo mês da data de locação | locacao |

---

## Decisões de modelagem

- **Especialização de mídia (generalização disjunta).** `midia` guarda o que é comum; `midia_fisica` e `midia_digital` guardam o que é específico. A coluna `tipo` existe nas três tabelas e participa da FK composta `(id_midia, tipo)`, com `CHECK` fixando o valor em cada especialização: assim uma mídia `FISICA` não pode ter linha em `midia_digital`, e vice-versa. O banco não obriga que a linha especializada exista; a aplicação grava as duas na mesma transação, e a view de catálogo e a trigger de locação ignoram ou recusam mídias sem especialização.
- **Jogo × plataforma (N:N).** `jogo_plataforma` registra em quais plataformas cada jogo é oferecido, e `midia` referencia esse par por FK composta: não é possível cadastrar uma mídia de um jogo numa plataforma não associada.
- **Uma locação, vários itens.** Cabeçalho (`locacao`) e itens (`item_locacao`) separados evitam repetir cliente, funcionário e datas por mídia. `uq_il_locacao_midia` impede a mesma mídia duas vezes na locação; o índice único parcial `uq_midia_locacao_aberta` impede dois itens em aberto para a mesma mídia, mesmo com operações concorrentes (erro 23505, tratado pela aplicação).
- **Redundâncias intencionais.** `item_locacao.valor_diaria` copia a diária da mídia no momento da locação para preservar o preço praticado, mesmo que `midia.valor_diaria` mude depois. `locacao.valor_total` é um valor consolidado mantido pelas procedures (diárias na criação, multas na conclusão), para não recalcular o histórico. A coluna `tipo` repetida nas especializações serve à integridade da FK composta.
- **Valores calculados, não armazenados.** O atraso e a multa estimada são calculados pela view `vw_locacoes_atrasadas`; por isso o status `ATRASADA`, embora aceito pelo CHECK, não é gravado.
- **Normalização (modelo operacional).** A análise vale para as 11 tabelas operacionais, isto é, todas menos `auditoria_locacao`. Nelas, os atributos são atômicos, e cada atributo não chave depende da chave da sua tabela, exceto nas redundâncias intencionais descritas acima. Dados de gênero, plataforma, cliente e funcionário ficam em tabelas próprias e são referenciados por chave estrangeira; os dados que variam por mídia locada ficam em `item_locacao`, e não repetidos no cabeçalho da locação. Essa conclusão não se estende à tabela de auditoria, explicada a seguir.
- **JSONB na auditoria (fora da análise de normalização).** `auditoria_locacao` não faz parte do modelo operacional: é um registro histórico, só gravado pela trigger e nunca alterado. As colunas `dados_antigos` e `dados_novos` guardam a linha inteira de `locacao` em JSONB (`to_jsonb(OLD)` / `to_jsonb(NEW)`), de propósito e de forma não atômica: o objetivo é registrar o estado da locação exatamente como estava no momento da operação, mesmo depois de a linha ser alterada ou excluída. Decompor esse conteúdo em colunas próprias duplicaria a estrutura de `locacao` dentro da auditoria e exigiria mudar a tabela de auditoria sempre que `locacao` mudasse. Nenhuma regra do sistema consulta esses campos para tomar decisões; eles servem para a consulta da auditoria.
- **Auditoria desacoplada.** `auditoria_locacao.id_locacao` não tem FK, para que o registro de uma exclusão sobreviva à própria exclusão; `id_funcionario_acao` tem FK com `ON DELETE SET NULL`.

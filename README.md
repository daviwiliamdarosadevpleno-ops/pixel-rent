# Pixel Rent — Sistema de Locação de Jogos

**Trabalho Final Integrado de Programação II, Engenharia de Software I e Banco de Dados II**

**Universidade do Oeste de Santa Catarina (UNOESC)** — Campus de São Miguel do Oeste  
**Curso:** Ciência da Computação · **Semestre:** 2026/02  
**Professores:** Franciele Carla Petry, Otilia Donato Barbosa e Roberson Junior Fernandes Alves  
**Equipe:** Erro404 — Davi Wiliam Da Rosa, João Carlos Andreolla, Luís Felipe Schuck Klunk e Tainá Regina da Rocha Fraga  
**Repositório:** [Pixel Rent — GitHub](https://github.com/daviwiliamdarosadevpleno-ops/pixel-rent)

---

## Resumo

Este artigo descreve o desenvolvimento do Pixel Rent, sistema web para a gestão de uma locadora de jogos com mídias físicas e
licenças digitais, elaborado como trabalho integrado das disciplinas de Programação II, Engenharia de Software I e Banco de Dados II.
O sistema cadastra clientes, funcionários, jogos, plataformas e mídias, registra locações com vários itens, controla devoluções
individuais com cálculo de multa por atraso, encaminha mídias com defeito para manutenção e emite relatórios de faturamento e de jogos
mais alugados. A aplicação foi construída em Java 21 com Spring Boot, Thymeleaf e Spring Security, e acessa o PostgreSQL por JDBC,
sem framework de mapeamento objeto-relacional. As regras críticas de negócio ficam no banco de dados, em procedimentos armazenados e
gatilhos, e o acesso é controlado em duas camadas: perfis de funcionário na aplicação e grupos com privilégios distintos no
PostgreSQL. A modelagem foi documentada com diagramas UML e com o modelo relacional normalizado, e o funcionamento foi verificado
por testes automatizados unitários e de integração executados sobre o banco real. O trabalho resultou em uma aplicação funcional de
ponta a ponta, com instalação reproduzível a partir dos scripts do repositório.

**Palavras-chave:** Sistema de locação. Java. Spring Boot. PostgreSQL. Engenharia de software.

---

## Sumário

1. [Introdução](#1-introdução)
2. [Modelo de negócio](#2-modelo-de-negócio)
3. [Requisitos](#3-requisitos)
4. [Tecnologias](#4-tecnologias)
5. [Estrutura do repositório](#5-estrutura-do-repositório)
6. [Instalação](#6-instalação)
7. [Execução e testes](#7-execução-e-testes)
8. [Banco de Dados II](#8-banco-de-dados-ii)
9. [Engenharia de Software I](#9-engenharia-de-software-i)
10. [Programação II](#10-programação-ii)
11. [Telas do sistema](#11-telas-do-sistema)
12. [Evidências](#12-evidências)
13. [Conclusões](#13-conclusões)
- [Abstract](#abstract)
- [Referências](#referências)
- [Anexo A — Declaração de uso de inteligência artificial](#anexo-a--declaração-de-uso-de-inteligência-artificial)

---

## 1. Introdução

O Pixel Rent é uma aplicação web para gerenciar uma locadora de jogos com mídias **físicas** (discos e cartuchos) e **digitais**
(licenças com validade). Ele cadastra clientes, jogos, plataformas e mídias, registra locações com uma ou mais mídias, controla as
devoluções com cálculo de multa por atraso, encaminha mídias defeituosas para manutenção e oferece consultas e relatórios gerenciais.

A aplicação foi escrita em Java com Spring Boot e acessa o PostgreSQL por JDBC. As regras críticas da locação ficam no banco, em
procedures e triggers, e a aplicação as chama em vez de reimplementá-las.

**Objetivo.** Desenvolver um sistema que integre os conteúdos das três disciplinas: orientação a objetos, persistência e
documentação de código (Programação II); levantamento de requisitos, modelagem UML e planejamento (Engenharia de Software I); e
modelagem relacional, programação no banco, políticas de acesso e backup (Banco de Dados II).

**Justificativa.** Uma locadora reúne, num domínio fácil de entender, problemas reais de sistemas de informação: itens que não podem
ser alugados duas vezes ao mesmo tempo, cálculo de valores e multas, histórico que não pode ser perdido e usuários com permissões
diferentes. Isso permite aplicar e demonstrar, num único projeto, as técnicas estudadas nas três disciplinas.

O artigo está organizado da seguinte forma: as seções 2 e 3 apresentam o modelo de negócio e os requisitos; as seções 4 a 7, as
tecnologias, a instalação e os testes; as seções 8, 9 e 10 reúnem o que foi desenvolvido em cada disciplina; a seção 11 mostra as
telas; a seção 12 lista as evidências; e a seção 13 apresenta as conclusões.

## 2. Modelo de negócio

A locadora aluga jogos por diária. Cada jogo do catálogo pode existir em várias plataformas, e cada combinação jogo + plataforma pode
ter várias **mídias**, que são as unidades efetivamente alugadas: um exemplar físico, identificado pelo código de barras e pelo estado
de conservação, ou uma licença digital, identificada pelo código da licença e pela data de validade.

Regras aplicadas pelo sistema:

* só clientes **ativos** podem locar; clientes não são excluídos, são inativados, para preservar o histórico;
* uma locação tem um ou mais itens; cada item guarda a **diária praticada** no momento da locação;
* só mídias com status `DISPONIVEL` podem ser locadas, e licenças digitais vencidas são recusadas;
* uma mídia não pode estar em duas locações abertas ao mesmo tempo, nem com operações simultâneas;
* o prazo de devolução é a data da locação mais o número de dias informado;
* a devolução é registrada **por item**; se houver atraso, a multa é `dias de atraso × diária do item`;
* uma mídia devolvida com defeito vai para `MANUTENCAO` e só volta a `DISPONIVEL` quando o administrador a libera;
* quando todos os itens são devolvidos, a locação passa a `CONCLUIDA` e as multas são somadas ao valor total;
* toda inclusão, alteração ou exclusão de locação é registrada na auditoria, com o usuário do banco e o funcionário da aplicação.

Há dois perfis de funcionário: o **atendente** (`FUNCIONARIO`), que atende clientes, registra locações e devoluções e consulta
informações operacionais, e o **administrador**, que também mantém os cadastros de apoio, funcionários e mídias, libera a manutenção e
acessa o faturamento e a auditoria.

## 3. Requisitos

### 3.1 Requisitos funcionais

Somente o que está implementado na versão web.

|ID|Requisito|Perfil|
|-|-|-|
|RF01|Autenticar o funcionário por login e senha, com senha armazenada em hash bcrypt|Todos|
|RF02|Cadastrar, editar, pesquisar e ativar/inativar clientes, validando o CPF|Atendente e administrador|
|RF03|Cadastrar, editar e pesquisar jogos, associando gênero e plataformas|Atendente e administrador|
|RF04|Excluir jogos e alterar as plataformas de um jogo já cadastrado|Administrador|
|RF05|Manter gêneros e plataformas|Administrador|
|RF06|Cadastrar mídias físicas e digitais vinculadas a um jogo e a uma plataforma|Administrador|
|RF07|Cadastrar funcionários, definir o perfil e ativar/inativar o acesso|Administrador|
|RF08|Registrar locação com uma ou mais mídias disponíveis e prazo em dias|Atendente e administrador|
|RF09|Registrar a devolução de cada mídia, informando se ela voltou com defeito, e mostrar a multa calculada|Atendente e administrador|
|RF10|Listar mídias em manutenção e liberá-las após o reparo|Administrador|
|RF11|Consultar locações ativas, locações atrasadas com multa estimada, disponibilidade e histórico por cliente|Atendente e administrador|
|RF12|Emitir o relatório de jogos mais alugados|Atendente e administrador|
|RF13|Emitir o relatório de faturamento mensal|Administrador|
|RF14|Consultar a auditoria de locações|Administrador|

### 3.2 Requisitos não funcionais

|ID|Requisito|Como foi atendido|
|-|-|-|
|RNF01|Controle de acesso por perfil|Permissões na aplicação (`PoliticaAcesso` + Spring Security) e grupos com privilégios distintos no PostgreSQL|
|RNF02|Senhas protegidas|bcrypt com custo 12 (`pgcrypto`); a senha e o hash nunca são enviados à interface|
|RNF03|Integridade dos dados|PK, FK, UNIQUE, CHECK, índice único parcial, procedures e triggers|
|RNF04|Credenciais fora do código|`config/pixelrent.properties` (ignorado pelo Git) ou variáveis `PIXELRENT_*`|
|RNF05|Mensagens claras ao usuário|Exceções da aplicação traduzidas para mensagens; erros de banco (como o 23505 de locação simultânea) viram avisos na tela|
|RNF06|Código documentado e testado|JavaDoc em todos os 356 itens públicos (ver seção 10); 135 testes automatizados, unitários e de integração com o banco, executados a cada envio ao GitHub|
|RNF07|Recuperação do banco|Backup e restauração validados e script de backup automático com retenção (ver [docs/backup-restore.md](docs/backup-restore.md))|

## 4. Tecnologias

|Tecnologia|Versão|Uso|
|-|-|-|
|Java|21|Linguagem da aplicação|
|Spring Boot|4.2.0|Aplicação web (Spring MVC, Spring Security)|
|Thymeleaf|(gerenciada pelo Spring Boot)|Páginas HTML|
|Tabler|1.7.5 (arquivos locais em `static/vendor/tabler`)|Interface visual|
|PostgreSQL|18 (validado em 18.6 e 18.7)|Banco de dados|
|pgcrypto|extensão do PostgreSQL|Hash bcrypt das senhas|
|Driver JDBC PostgreSQL|42.7.14|Acesso ao banco (JDBC puro, sem ORM)|
|JUnit|6.1.3 (gerenciada pelo Spring Boot)|Testes|
|Spring Security Test e MockMvc|(gerenciadas pelo Spring Boot)|Testes das rotas web por perfil|
|GitHub Actions|—|Execução automática dos testes a cada envio ao GitHub|
|Maven|3.x (a equipe usou 3.10.2)|Build, testes e JavaDoc|
|PlantUML|1.2025.10|Diagramas UML e relacional|

## 5. Estrutura do repositório

```text
pixel-rent-github/
├── README.md
├── pom.xml
├── .github/workflows/testes.yml          # testes automáticos no GitHub Actions (seção 7)
├── config/
│   └── pixelrent.properties.example     # modelo de configuração (sem senhas)
├── scripts/
│   ├── instalacao/
│   │   └── CriarAdministradorInicial.java   # cria o primeiro administrador (seção 6.4)
│   └── backup/
│       └── backup_pixelrent.cmd         # backup automático com retenção (seção 8.7)
├── sql/
│   ├── instalacao/
│   │   ├── 00_roles_usuarios.sql        # grupos e usuários
│   │   ├── 03_grants_views.sql          # política de acesso das views
│   │   └── 04_dados_iniciais.sql        # gêneros e plataformas
│   ├── estrutura/
│   │   └── pixelrent_estrutura_completa.sql   # tabelas, índices, views, funções, procedures, triggers e GRANTs
│   ├── relatorios/
│   │   └── consultas_relatorios.sql     # SELECTs dos relatórios
│   ├── testes/
│   │   ├── teste_funcional_pixelrent_revisado_restore_e_principal.sql
│   │   └── auditoria_integridade_pixel_rent.sql
│   └── migracao/                         # ajustes já aplicados ao banco original e a proposta 03 (seção 8.6)
├── docs/
│   ├── REVISAO_FINAL.md                  # problemas, correções e pendências da revisão final
│   ├── dicionario-de-dados.md
│   ├── politicas-de-acesso.md
│   ├── backup-restore.md
│   ├── ETAPA_2_AUTENTICACAO.md
│   ├── diagramas/                        # .puml (fonte), .png e .svg
│   ├── telas/                            # capturas das telas (seção 11)
│   ├── historico/                        # diagramas e notas de etapas anteriores
│   └── Evidencias/                       # capturas e registros por disciplina
└── src/
    ├── main/java/br/unoesc/pixelrent/
    │   ├── config/      # leitura da configuração e perfis de conexão
    │   ├── db/          # conexões e transações
    │   ├── dao/         # acesso a dados (JDBC)
    │   ├── model/       # entidades
    │   ├── service/     # regras da aplicação e verificação de permissões
    │   ├── security/    # perfis, permissões e sessão
    │   ├── exception/   # hierarquia de exceções da aplicação
    │   ├── web/         # controllers, formulários e segurança web
    │   ├── ui/          # interface Swing da primeira versão (mantida, não é a interface principal)
    │   └── util/
    ├── main/resources/
    │   ├── templates/   # páginas Thymeleaf
    │   └── static/      # CSS, JS e Tabler
    └── test/java/br/unoesc/pixelrent/   # testes unitários (*Test) e de integração (*IT)
```

## 6. Instalação

### 6.1 Pré-requisitos

* JDK 21
* Maven 3 (a equipe usou 3.10.2)
* PostgreSQL 18 com acesso a um usuário administrador (por exemplo, `postgres`)

### 6.2 Banco de dados

O projeto usa até três bancos com a mesma estrutura. Cada um tem uma finalidade, e os testes conferem o nome do banco antes de rodar:

|Banco|Finalidade|Usado por|
|-|-|-|
|`pixelrent`|Banco principal, para a demonstração|Aplicação (`db.name=pixelrent`)|
|`pixelrent_restore`|Desenvolvimento e testes de integração **de leitura**|Aplicação durante o desenvolvimento e todos os `*IT` de leitura (o nome é fixo nos testes)|
|`pixelrent_web_test`|Testes de integração **de escrita** (criam e apagam os próprios registros)|`*IT` de escrita, só quando habilitados (seção 7)|

Os papéis (passos 1 e 2) são do servidor e são criados uma vez só. Os passos 3 a 5 são executados **para cada banco** que for usar; o
exemplo abaixo mostra `pixelrent`. A equipe obteve o `pixelrent_restore` restaurando um backup do banco original
([docs/backup-restore.md](docs/backup-restore.md)); numa instalação nova ele pode ser criado com os mesmos passos 3 a 5.

```bash
# 1. Grupos e usuários (não define senhas)
psql -h localhost -p 5432 -U postgres -f sql/instalacao/00_roles_usuarios.sql

# 2. Senhas dos usuários de conexão — abra o psql e defina as suas (o comando pede a senha sem mostrá-la)
psql -h localhost -p 5432 -U postgres
#    postgres=# \password usr_admin_teste
#    postgres=# \password usr_atendente_teste
#    postgres=# \q

# 3. Banco e estrutura completa
createdb -h localhost -p 5432 -U postgres pixelrent
psql -h localhost -p 5432 -U postgres -d pixelrent -f sql/estrutura/pixelrent_estrutura_completa.sql

# 4. Política de acesso das views
psql -h localhost -p 5432 -U postgres -d pixelrent -f sql/instalacao/03_grants_views.sql

# 5. Dados iniciais (gêneros e plataformas)
psql -h localhost -p 5432 -U postgres -d pixelrent -f sql/instalacao/04_dados_iniciais.sql

# Repita os passos 3 a 5 trocando "pixelrent" por "pixelrent_restore" e por "pixelrent_web_test",
# conforme os testes que for executar.
```

Os scripts de `sql/migracao/` foram aplicados ao banco original da equipe e **não** fazem parte de uma instalação nova: a estrutura
completa já inclui essas correções.

### 6.3 Configuração da aplicação

1. Copie `config/pixelrent.properties.example` para `config/pixelrent.properties` (este arquivo é ignorado pelo Git).
2. Preencha `db.name`, `db.atendente.user`, `db.atendente.password`, `db.admin.user` e `db.admin.password`.
`db.host` e `db.port` têm como padrão `localhost` e `5432`.
3. Qualquer chave pode ser definida por variável de ambiente, que tem prioridade sobre o arquivo: prefixo `PIXELRENT_`, letras
maiúsculas e `.` trocado por `_` (por exemplo, `PIXELRENT_DB_NAME`). Para usar outro arquivo, defina `PIXELRENT_CONFIG` com o caminho.

### 6.4 Primeiro administrador

O banco é instalado sem funcionários. Para criar o primeiro administrador, execute o utilitário
`scripts/instalacao/CriarAdministradorInicial.java` num terminal interativo. Ele pede os dados e a senha sem mostrá-la na tela e
grava a senha com bcrypt. O Java 21 executa o arquivo `.java` diretamente, sem compilar antes; só é preciso o driver do PostgreSQL,
que o Maven baixa no primeiro build.

No Windows, no Prompt de Comando (cmd), a partir da raiz do repositório:

```cmd
java -cp "%USERPROFILE%\.m2\repository\org\postgresql\postgresql\42.7.14\postgresql-42.7.14.jar" ^
     scripts\instalacao\CriarAdministradorInicial.java localhost 5432 pixelrent postgres
```

No Linux/macOS, troque o caminho do `.jar` por `~/.m2/repository/org/postgresql/postgresql/42.7.14/postgresql-42.7.14.jar` e as
barras por `/`. Os demais funcionários são cadastrados pela própria aplicação, na tela de funcionários.

## 7. Execução e testes

```bash
# Compilar e rodar os testes unitários e os de integração de leitura (precisa de pixelrent_restore)
mvn clean verify

# Iniciar a aplicação
mvn spring-boot:run
```

Abra `http://localhost:8080/` e entre com um funcionário cadastrado.

**Testes.** Há duas formas de executar, e elas não cobrem os mesmos testes:

|Comando|Bancos necessários|O que roda|
|-|-|-|
|`mvn clean verify` (padrão)|`pixelrent_restore`|Testes unitários (`*Test`, Surefire) e testes de integração de leitura (`*IT`, Failsafe). Os testes de escrita aparecem como **ignorados**|
|`mvn clean verify -Dpixelrent.testes.escrita=true -Dpixelrent.testes.escrita.banco=pixelrent_web_test`|`pixelrent_restore` e `pixelrent_web_test`|Tudo do comando padrão **mais** os testes de escrita (locação, devolução, manutenção) em `pixelrent_web_test`|

* Os testes de leitura conectam somente em `pixelrent_restore`, em modo somente leitura, e abortam se estiverem em outro banco.
* Os testes de escrita só rodam com a opção acima. O nome do banco precisa conter `test` e nunca pode ser `pixelrent` nem
`pixelrent_restore`; nesses casos o teste falha de propósito. A configuração precisa ter as credenciais do perfil administrador.

**Testes automáticos no GitHub.** A cada envio ao repositório, o GitHub Actions ([.github/workflows/testes.yml](.github/workflows/testes.yml))
liga uma máquina temporária com Java 21 e PostgreSQL 18, cria `pixelrent_restore` e `pixelrent_web_test` **do zero, com os scripts da
seção 6**, e roda `mvn clean verify` com os testes de escrita habilitados. Isso comprova também que a instalação documentada funciona.
As senhas dos usuários do banco são sorteadas a cada execução e não ficam em nenhum arquivo. Resultado na revisão final (28/11/2026):

|Tipo|Quantidade|O que cobre|
|-|-|-|
|Unitários (`*Test`)|92|Configuração, conexão, transação, CPF, perfis e permissões, regras e tradução de erros dos services|
|Integração com o banco (`*IT`)|29|DAOs, conexão de cada perfil, views, locação, devolução parcial, multa, manutenção e concorrência (erro 23505)|
|Rotas web por perfil (`RotasPorPerfilIT`)|14|Visitante vai para o login; atendente recebe 403 em 7 telas do administrador; administrador acessa; login errado; POST sem token CSRF|
|**Total**|**135**|0 falhas, 0 ignorados, `BUILD SUCCESS`|

**Resultados registrados pela equipe** (`docs/Evidencias/Programação II/`):

* **121 testes aprovados** (92 unitários e 29 de integração, 0 falhas, BUILD SUCCESS em 25/11/2026 às 23:14) com o comando **que
habilita os testes de escrita** e usa `pixelrent_web_test` (`Evidencia_Build_Maven_Repositorio_Oficial.pdf`).
* Com o comando padrão, na execução de 25/11/2026 às 19:11, os 29 testes de integração foram listados e 7 deles (os de escrita) ficaram
ignorados (`Evidencia_Build_Maven_Testes_Unitarios_e_Integracao_Leitura.pdf`).

**JavaDoc.** A documentação HTML foi gerada no repositório oficial com `mvn javadoc:javadoc`, com resultado `BUILD SUCCESS` em 27/11/2026 às 17:09. O Maven gerou os arquivos em `target/reports/apidocs/`; foram identificados 227 arquivos HTML. As evidências da execução e dos arquivos gerados estão em `docs/Evidencias/Programação II/` (`Evidencia_Geracao_JavaDoc.txt` e `Evidencia_Arquivos_JavaDoc_Gerados.jpeg`). A cobertura dos comentários JavaDoc no código-fonte está descrita na seção 10.

## 8. Banco de Dados II

### 8.1 Modelo relacional

![Diagrama relacional do Pixel Rent](docs/diagramas/06_der_pixelrent.png)

*Fonte: `docs/diagramas/06_der_pixelrent.puml`.*

O modelo tem 12 tabelas. Os pontos centrais são a **especialização de mídia** (`midia` com `midia_fisica` e `midia_digital`, ligadas por
chave estrangeira composta com o discriminador `tipo`), a associação N:N `jogo_plataforma`, que toda mídia precisa referenciar, e a
separação entre `locacao` (cabeçalho) e `item_locacao` (mídias). As redundâncias existentes são intencionais e estão justificadas no
dicionário de dados.

### 8.2 Dicionário de dados

Tabelas, colunas, tipos, restrições, índices, views e decisões de modelagem: [**docs/dicionario-de-dados.md**](docs/dicionario-de-dados.md).

### 8.3 Scripts de criação

|Script|Conteúdo|
|-|-|
|[`sql/estrutura/pixelrent_estrutura_completa.sql`](sql/estrutura/pixelrent_estrutura_completa.sql)|12 tabelas, 12 PK, 11 FK, 11 UNIQUE, 14 CHECK, 12 índices, 6 views, 3 funções, 2 procedures, 2 triggers e os GRANTs|
|[`sql/instalacao/00_roles_usuarios.sql`](sql/instalacao/00_roles_usuarios.sql)|Grupos `grp_admin` e `grp_atendente` e os usuários de conexão|
|[`sql/instalacao/03_grants_views.sql`](sql/instalacao/03_grants_views.sql)|Política de acesso das views|
|[`sql/instalacao/04_dados_iniciais.sql`](sql/instalacao/04_dados_iniciais.sql)|Gêneros e plataformas iniciais|

### 8.4 Views e relatórios

|View|Finalidade|Acesso|
|-|-|-|
|`vw_catalogo_disponivel`|Mídias que podem ser locadas agora|Administrador|
|`vw_locacoes_ativas`|Itens ainda não devolvidos|Ambos|
|`vw_locacoes_atrasadas`|Itens vencidos, dias de atraso e multa estimada|Ambos|
|`vw_historico_cliente`|Histórico de locações por cliente|Ambos|
|`vw_jogos_mais_alugados`|Quantidade de locações por jogo|Ambos|
|`vw_faturamento_mensal`|Faturamento das locações concluídas por mês|Administrador|

Os SELECTs dos relatórios estão em [`sql/relatorios/consultas_relatorios.sql`](sql/relatorios/consultas_relatorios.sql). As junções ficam
dentro das views; o relatório 7 usa junção e agregação diretamente:

```sql
-- 1 a 6: relatórios sobre as views
SELECT * FROM public.vw_catalogo_disponivel;
SELECT * FROM public.vw_locacoes_ativas;
SELECT * FROM public.vw_locacoes_atrasadas;
SELECT * FROM public.vw_historico_cliente;
SELECT * FROM public.vw_jogos_mais_alugados;
SELECT * FROM public.vw_faturamento_mensal;

-- 7. Locações por cliente (JOIN e agregação)
SELECT c.id_cliente,
       c.nome AS cliente,
       COUNT(DISTINCT l.id_locacao)      AS total_locacoes,
       COALESCE(SUM(l.valor_total), 0)   AS valor_total_locado
  FROM public.cliente c
  LEFT JOIN public.locacao l ON l.id_cliente = c.id_cliente
 GROUP BY c.id_cliente, c.nome
 ORDER BY total_locacoes DESC, cliente;
```

O arquivo original também traz o `ORDER BY` de cada view. As dependências entre views e tabelas estão em
`docs/diagramas/06b_views_dependencias.png`.

### 8.5 Procedures e triggers

|Objeto|Tipo|Regra|
|-|-|-|
|`sp_realizar_locacao`|Procedure|Valida cliente ativo e mídias, cria a locação e os itens, calcula prazo e valor|
|`sp_registrar_devolucao`|Procedure|Registra a devolução de um item, calcula a multa, envia para manutenção quando há defeito e conclui a locação|
|`trg_item_locacao_status_midia` → `fn_atualizar_status_midia`|Trigger|Recusa mídia indisponível ou licença vencida e alterna o status da mídia entre `ALUGADA` e `DISPONIVEL`|
|`trg_auditar_locacao` → `fn_auditar_locacao`|Trigger|Grava INSERT, UPDATE e DELETE de `locacao` em `auditoria_locacao`|
|`fn_autenticar_funcionario`|Função|Confere login e senha (bcrypt) de funcionário ativo|

**Segurança das funções.** As três rotinas chamadas pela aplicação (`fn_autenticar_funcionario`, `sp_realizar_locacao` e
`sp_registrar_devolucao`) e as duas funções de trigger são `SECURITY DEFINER`: executam com os privilégios do dono (`postgres`), o que
permite ao atendente registrar locações sem ter acesso direto às tabelas `locacao` e `item_locacao`. Na revisão final foi conferido
que todas fixam o `search_path` (começando por `pg_catalog`, `public`), o que impede que alguém crie um objeto com o mesmo nome em outro
schema para ser executado no lugar do original, e que nas três rotinas o `EXECUTE` foi retirado de `PUBLIC` e concedido só aos dois
grupos (as funções de trigger não podem ser chamadas diretamente). Limitação conhecida: `sp_realizar_locacao` recebe o funcionário como parâmetro; a aplicação sempre envia o
funcionário da sessão, mas quem acessar o banco diretamente com um usuário dos grupos poderia informar outro.

O roteiro [`sql/testes/teste_funcional_pixelrent_revisado_restore_e_principal.sql`](sql/testes/teste_funcional_pixelrent_revisado_restore_e_principal.sql)
exercita essas regras em 9 etapas e termina com `ROLLBACK`.

### 8.6 Políticas de acesso

Grupos, usuários, matriz de privilégios e permissões da aplicação: [**docs/politicas-de-acesso.md**](docs/politicas-de-acesso.md).

**Proposta de ajuste (não aplicada aos bancos da equipe).** O dump concede `ALL` ao `grp_admin`, o que inclui `TRUNCATE`. O `TRUNCATE`
apaga todas as linhas sem disparar triggers de linha, então uma locação apagada assim não ficaria na auditoria. O script
[`sql/migracao/03_proposta_permissoes_admin.sql`](sql/migracao/03_proposta_permissoes_admin.sql) retira `TRUNCATE`, `REFERENCES` e
`TRIGGER` do administrador (a aplicação não usa nenhum deles) e cria o grupo opcional `grp_auditor`, que só lê `auditoria_locacao`. O
GitHub Actions aplica a proposta num banco descartável, confirma que o `TRUNCATE` passa a ser recusado e roda de novo os testes de
escrita, que continuam passando.

### 8.7 Backup e restauração

Procedimentos executados pela equipe, passo a passo e política recomendada (não implantada):
[**docs/backup-restore.md**](docs/backup-restore.md).

**Backup automático.** O script [`scripts/backup/backup_pixelrent.cmd`](scripts/backup/backup_pixelrent.cmd) gera o backup do banco
(`pg_dump`, formato custom) e dos papéis (sem senhas), confere o arquivo com `pg_restore -l`, apaga os backups com mais de 7 dias e
registra o resultado em `backup.log`. Ele é agendado uma vez pelo Agendador de Tarefas do Windows (`schtasks`) e lê a senha do
`pgpass.conf` do PostgreSQL, sem gravá-la no script.

## 9. Engenharia de Software I

Os diagramas foram feitos em PlantUML; cada um tem o arquivo-fonte `.puml` e as imagens `.png` e `.svg` em `docs/diagramas/`. Os
diagramas grandes foram divididos em partes (`_p1`, `_p2`…) para manter a leitura.

|Diagrama|Arquivos|
|-|-|
|Casos de uso|[01_casos_de_uso](docs/diagramas/01_casos_de_uso.png)|
|Classes — visão geral|[02 p1](docs/diagramas/02_diagrama_de_classes_p1.png), [02 p2](docs/diagramas/02_diagrama_de_classes_p2.png)|
|Classes — segurança e infraestrutura|[02a p1](docs/diagramas/02a_classes_seguranca_infraestrutura_p1.png), [02a p2](docs/diagramas/02a_classes_seguranca_infraestrutura_p2.png)|
|Classes — operações de locação|[02b p1](docs/diagramas/02b_classes_operacoes_locacao_p1.png), [02b p2](docs/diagramas/02b_classes_operacoes_locacao_p2.png)|
|Classes — cadastros|[02c p1](docs/diagramas/02c_classes_cadastros_p1.png) a [02c p4](docs/diagramas/02c_classes_cadastros_p4.png)|
|Sequência — registro de locação|[03](docs/diagramas/03_sequencia_registro_locacao.png), [03a formulário](docs/diagramas/03a_sequencia_formulario_locacao.png), [03b banco](docs/diagramas/03b_sequencia_execucao_banco.png), [03c falhas](docs/diagramas/03c_sequencia_tratamento_falhas.png)|
|Estados — ciclo da mídia|[04_estados_ciclo_midia](docs/diagramas/04_estados_ciclo_midia.png)|
|Atividades — processo de locação|[05](docs/diagramas/05_atividades_processo_locacao.png), [05b validação no banco](docs/diagramas/05b_atividades_validacao_banco.png)|
|Relacional e views|[06](docs/diagramas/06_der_pixelrent.png), [06b](docs/diagramas/06b_views_dependencias.png)|

### 9.1 Casos de uso

![Casos de uso](docs/diagramas/01_casos_de_uso.png)

### 9.2 Sequência — registro de locação

![Sequência do registro de locação](docs/diagramas/03_sequencia_registro_locacao.png)

### 9.3 Estados — ciclo de vida da mídia

![Estados da mídia](docs/diagramas/04_estados_ciclo_midia.png)

### 9.4 Atividades — processo de locação

![Atividades da locação](docs/diagramas/05_atividades_processo_locacao.png)

### 9.5 Classes

![Diagrama de classes, parte 1](docs/diagramas/02_diagrama_de_classes_p1.png)

![Diagrama de classes, parte 2](docs/diagramas/02_diagrama_de_classes_p2.png)

### 9.6 Planejamento, divisão de atividades e versionamento

**Organização do trabalho.** A equipe não adotou uma metodologia formal de gestão. Durante o desenvolvimento, não foram usados quadro
Kanban, GitHub Issues nem GitHub Projects, embora o README inicial, de 20/10/2026, previsse o GitHub Projects. O acompanhamento das
atividades foi informal, pelo grupo de WhatsApp da equipe: os integrantes compartilhavam o que tinham feito, perguntavam sobre o
andamento das tarefas e trocavam atualizações sobre o projeto.
Para documentar a organização real, as atividades foram reconstruídas **depois** da entrega técnica, em 27/11/2026, a partir do
histórico do Git, das datas dos arquivos, das evidências e do relato dos integrantes. O resultado está em
[docs/planejamento/quadro-retrospectivo.md](docs/planejamento/quadro-retrospectivo.md). Esse quadro Kanban é um registro retrospectivo
do estado do projeto em 27/11/2026, e não uma metodologia usada ao longo do desenvolvimento.

**Divisão de atividades por área.** Não há registro de uma divisão formal de tarefas no início do projeto. Segundo a equipe, as
atividades se organizaram por área, de forma colaborativa. A descrição abaixo foi revisada e confirmada pelos quatro integrantes:

| Integrante | Contribuição (relato da equipe) |
|---|---|
| Davi Wiliam Da Rosa | Criação do repositório, elaboração dos diagramas UML iniciais e colaboração na documentação do projeto |
| Tainá Regina da Rocha Fraga | Colaboração na programação e no desenvolvimento do sistema |
| João Carlos Andreolla | Colaboração nas atividades de Banco de Dados |
| Luís Felipe Schuck Klunk | Modelagem original do banco; execução, em 26/11, das consultas dos relatórios, do teste funcional, do backup, da restauração e das conferências; integração, consolidação e versionamento; elaboração e organização da documentação; preparação dos pacotes de atualização de 21 e 22/11, com auxílio de IA, e sua revisão e aplicação no projeto |

**Colaboração entre os integrantes.** Segundo a equipe, o trabalho foi coletivo: a programação contou com Tainá e Luís, o banco de
dados com João e Luís, e a documentação com Davi e Luís. Luís também reuniu e integrou o trabalho no repositório. As áreas não foram
divididas em tarefas individuais registradas. Só algumas atividades têm executor confirmado pela equipe: a elaboração dos diagramas UML
iniciais (Davi) e, no banco de dados, a modelagem original e as atividades técnicas de 26/11 (Luís). As demais contribuições aparecem
por área, e não como autoria exclusiva de cada tarefa.

**Reorganização durante o desenvolvimento.** As datas dos registros mostram esta sequência:

1. **Banco de dados primeiro:** o dump do banco original, modelado por Luís segundo a equipe, foi compartilhado em 17/11 e recebeu
   ajustes em 18/11.
2. **Aplicação Java:** começou em 20/11, com a estrutura do projeto e a conexão JDBC.
3. **Mudança para web:** em 21/11, a autenticação foi feita numa interface Swing e, no mesmo dia, a aplicação passou a usar Spring Boot.
4. **Módulos web:** entre 22 e 23/11 foram concluídos os módulos web, os relatórios, a auditoria e os scripts de instalação.
5. **Validação e documentação:** de 24 a 27/11 foram feitos a instalação em outro computador, a revisão do código, o build com 121 testes (135 após a revisão final),
   o backup e a restauração do banco, as telas e o JavaDoc.

Os diagramas UML de outubro foram refeitos a partir do código final; as versões anteriores estão em `docs/historico/diagramas_anteriores/`.

**Uso do Git e do GitHub.** O código está no [GitHub](https://github.com/daviwiliamdarosadevpleno-ops/pixel-rent). A implementação web
foi desenvolvida na branch `feature/migracao-web`; a `main` contém a versão anterior, com interface Swing. No histórico, os commits de
20/10 são de Davi, que criou o repositório e enviou os primeiros diagramas, e todos os commits de 16 a 23/11 são de Luís. Segundo a
equipe, o versionamento da implementação web foi centralizado em Luís.

**Limitação do histórico de commits.** O histórico do Git não é um registro completo da participação individual: um commit mostra quem
enviou as alterações ao repositório, não quem as produziu. Segundo a equipe, contribuições de outros integrantes em programação e banco
de dados chegaram ao repositório pelos commits de Luís, sem registro de coautoria; o Git não comprova nem contradiz esse relato. Além
disso, parte do código foi registrada em lote (5 commits em 16 minutos em 23/11), e as alterações posteriores ao último commit, de
23/11, ainda não estavam versionadas em 27/11.

**Uso de ferramentas de IA.** A equipe usou ferramentas de IA de três formas, descritas na seção 8 do [quadro retrospectivo](docs/planejamento/quadro-retrospectivo.md):

- **Documentação e artigo:** Claude e ChatGPT, para escrita e redação, revisão gramatical e de estilo, e apoio na interpretação e
  análise de materiais técnicos do projeto (diagramas UML, estrutura do banco de dados, consultas SQL, testes e organização das
  evidências). Esse uso está declarado no Anexo A do artigo.
- **Desenvolvimento:** apoio do Claude na revisão e correção do código de Programação II, na reconstrução dos diagramas UML e na redação
  dos documentos técnicos do banco de dados, com as correções validadas pela equipe com build e 121 testes automatizados (135 após a revisão final). Além disso,
  os pacotes de atualização de 21 e 22/11 (`INSTRUCOES_APLICAR_ETAPA2.txt` e `LEIA-ME*.txt`, hoje em `docs/historico/`), que trouxeram parte das
  funcionalidades, foram preparados por Luís Felipe com auxílio de IA, e revisados e aplicados por ele no projeto. Em todos os casos, a
  IA foi ferramenta de apoio; a autoria e a responsabilidade pelo que entrou no projeto são da equipe.
- **Quadro retrospectivo:** elaborado com apoio de IA em 27/11/2026, a partir dos registros do projeto e do relato da equipe.

![Quadro Kanban retrospectivo — estado em 27/11/2026](docs/planejamento/kanban-retrospectivo.png)

*Figura – Quadro Kanban retrospectivo, reconstruído em 27/11/2026 (não foi usado durante o desenvolvimento).*

![Linha do tempo do desenvolvimento](docs/planejamento/linha-do-tempo.png)

*Figura – Linha do tempo do desenvolvimento.*

**Revisão final (28/11/2026).** Depois do quadro, o trabalho que estava fora do Git foi versionado em commits separados por assunto
numa branch de revisão (`revisao/final`), junto com as correções descritas em [docs/REVISAO_FINAL.md](docs/REVISAO_FINAL.md): 135
testes executados automaticamente no GitHub Actions, camada visual, backup automático e proposta de permissões. A integração na `main`
é feita por Pull Request, com aprovação da equipe. As perguntas preparadas para a apresentação estão em
[docs/planejamento/perguntas-apresentacao.md](docs/planejamento/perguntas-apresentacao.md).

## 10. Programação II

* **Persistência:** JDBC puro sobre PostgreSQL, com DAOs por entidade, transações explícitas e as operações de locação delegadas às
procedures.
* **Encapsulamento:** atributos privados, validação nos services e objetos de sessão imutáveis, sem senha nem hash.

* **Herança:** `CatalogoNomeDao` e `CatalogoNomeService` reaproveitados pelos cadastros de gênero e plataforma; hierarquia de exceções a
partir de `PixelRentException` (`AcessoNegadoException`, `DadosInvalidosException`, `FalhaTecnicaException`, `ConfiguracaoException`).

* **Polimorfismo:** a interface selada `DetalheMidia`, implementada por `MidiaFisica` e `MidiaDigital`; `AutenticacaoWebProvider`
implementando `AuthenticationProvider` do Spring Security.

* **Recursos adicionais:** interface web com perfis de acesso, auditoria consultável, relatórios, tela de manutenção, tratamento amigável de
conflitos de concorrência, testes automatizados e, na revisão final, uma camada visual com transições suaves (seção 11.6).

* **JavaDoc:** os **356** itens públicos têm comentário JavaDoc. Os 20 que faltavam, todos métodos de fábrica `@Bean` de `ConfiguracaoDependenciasWeb`, foram documentados na revisão final. Os **57** getters e setters triviais dos formulários não entram nessa contagem. O HTML é gerado com `mvn javadoc:javadoc`, também executado a cada envio ao GitHub (seção 7).

## 11. Telas do sistema

As capturas a seguir apresentam as principais funcionalidades implementadas na interface web do Pixel Rent. Os arquivos originais estão disponíveis em `docs/telas/`.

### 11.1 Painéis e perfis de acesso

![Painel principal do atendente](docs/telas/08_painel_principal_atendente.jpg)

*Figura 1 – Painel principal do perfil atendente.*

![Painel complementar do atendente](docs/telas/Painel%20Atendente.png)

*Figura 2 – Captura complementar do painel do atendente.*

![Painel principal do administrador](docs/telas/09_painel_principal_administrador_parte_1.jpg)

*Figura 3 – Painel principal do administrador.*

![Continuação do painel do administrador](docs/telas/10_painel_principal_administrador_parte_2.png)

*Figura 4 – Operações e relatórios disponíveis ao administrador.*

![Painel complementar do administrador](docs/telas/Painel%20Administrador.png)

*Figura 5 – Captura complementar do painel do administrador.*

![Gerenciamento de funcionários](docs/telas/03_funcionarios_contas_e_perfis.jpg)

*Figura 6 – Cadastro de funcionários e definição de perfis.*

### 11.2 Cadastros e catálogo

![Gerenciamento de clientes](docs/telas/07_clientes_cadastro_e_consulta.jpg)

*Figura 7 – Pesquisa e gerenciamento de clientes.*

![Catálogo de jogos](docs/telas/05_jogos_catalogo.jpg)

*Figura 8 – Cadastro e consulta de jogos.*

![Plataformas](docs/telas/06_plataformas_catalogo.jpg)

*Figura 9 – Cadastro e consulta de plataformas.*

![Mídias](docs/telas/04_midias_cadastro_e_disponibilidade.jpg)

*Figura 10 – Gerenciamento de mídias físicas e digitais.*

### 11.3 Operações de locação e devolução

![Locações](docs/telas/02_locacoes_registro_e_acompanhamento.jpg)

*Figura 11 – Registro e acompanhamento de locações.*

![Devoluções](docs/telas/14_devolucoes_confirmacao_manutencao.jpg)

*Figura 12 – Confirmação de devolução, cálculo de multa e encaminhamento para manutenção.*

### 11.4 Consultas, auditoria e relatórios

![Consultas](docs/telas/01_consultas_disponibilidade_atrasos_historico.jpg)

*Figura 13 – Consulta de disponibilidade, atrasos e histórico de locações.*

![Auditoria](docs/telas/11_auditoria_historico_operacoes_locacao.jpg)

*Figura 14 – Histórico de operações de locação.*

![Faturamento mensal](docs/telas/12_relatorio_faturamento_mensal.jpg)

*Figura 15 – Relatório de faturamento mensal.*

![Jogos mais alugados](docs/telas/13_relatorio_jogos_mais_alugados.jpg)

*Figura 16 – Classificação dos jogos mais alugados.*

### 11.5 Tratamento de falhas

![Tratamento do erro 23505](docs/telas/Tratamento%2023505.png)

*Figura 17 – Tratamento de conflito de locação duplicada (SQLSTATE 23505).*

### 11.6 Visual final (revisão)

Na revisão final o visual recebeu uma camada de CSS por cima do Tabler, **sem mudar a estrutura das páginas**: mesmo menu, mesmas
telas e mesmos lugares. Fundo claro, menu lateral e barra do topo em vidro fosco, item da tela atual destacado no menu, títulos
maiores, cartões arredondados, tabelas mais limpas e botões em formato de pílula. O movimento inclui transição suave entre as telas
(View Transitions do navegador), entrada dos cartões em sequência e efeito de mola ao passar o mouse ou clicar; tudo é desligado para
quem configura o sistema operacional com menos movimento (`prefers-reduced-motion`). Os arquivos são
`src/main/resources/static/css/pixelrent.css` e `src/main/resources/static/js/pixelrent.js`. As capturas abaixo usam dados fictícios.

![Painel principal com o visual final](docs/telas/15_visual_final_painel.png)

*Figura 18 – Painel principal do administrador com o visual final.*

![Consultas com o visual final](docs/telas/16_visual_final_consultas.png)

*Figura 19 – Consultas com indicadores, locações atrasadas e histórico.*

![Login com o visual final](docs/telas/17_visual_final_login.png)

*Figura 20 – Tela de login.*

![Lista de jogos com o visual final](docs/telas/18_visual_final_jogos.png)

*Figura 21 – Listas: cada linha vira um cartão, com busca e ações mais leves.*

## 12. Evidências

|Pasta ou arquivo|Conteúdo|
|-|-|
|`docs/Evidencias/Programação II/`|Builds Maven, geração JavaDoc, tratamento do erro 23505 e telas do sistema|
|`docs/Evidencias/Banco_de_Dados_II/`|Consultas dos relatórios, triggers, procedures, permissões, teste funcional, backup e restauração|
|`docs/Evidencias/Validacao_notebook/`|Instalação e testes em outra máquina|
|Aba **Actions** do GitHub|Execução automática dos 135 testes e da validação da proposta de permissões a cada envio (seção 7)|
|[`docs/REVISAO_FINAL.md`](docs/REVISAO_FINAL.md)|Revisão final: problemas encontrados, correções, arquivos alterados e pendências|

## 13. Conclusões

O desenvolvimento do Pixel Rent permitiu integrar, num único sistema, os conhecimentos de Programação II, Engenharia de Software I e
Banco de Dados II. A construção do banco de dados, com as regras críticas em procedures e triggers, e a sua integração com a aplicação
Java foram as partes centrais do projeto. A migração da primeira versão, em Swing, para uma aplicação web ampliou as funcionalidades e
facilitou o acesso ao sistema, com telas separadas por perfil de funcionário.

Durante o desenvolvimento, a equipe enfrentou desafios na integração dos módulos, na implementação das regras de negócio, no controle
das permissões de acesso, tanto na aplicação quanto no banco, e na organização do código. Os testes automatizados e as validações
feitas no banco foram importantes para encontrar problemas e aumentar a confiabilidade do sistema: ao final, 135 testes unitários e de
integração passam sobre um banco criado do zero a partir dos scripts do repositório.

Além do resultado técnico, o projeto proporcionou aprendizado sobre desenvolvimento de sistemas, trabalho em equipe, modelagem e
programação de banco de dados, testes e documentação.

### 13.1 Trabalhos futuros

Itens identificados na revisão final e deixados, de propósito, para uma próxima versão:

* aplicar ao banco principal a proposta de permissões da seção 8.6, depois de aprovada pela equipe;
* encerrar a sessão de um funcionário assim que ele for desativado (hoje, quem já estava logado continua até a sessão expirar, embora a
  procedure de locação recuse funcionário inativo);
* unir as classes `AtributosMenuWeb` e `PermissoesMenuWeb`, que colocam o mesmo atributo no menu, e os controllers de gênero e
  plataforma, que são quase iguais (ambos já registrados nos diagramas como pendências);
* usar o status `ATRASADA` da locação, que existe no banco mas não é gravado (o atraso é calculado pela view `vw_locacoes_atrasadas`);
* usar um pool de conexões, em vez de abrir uma conexão nova a cada operação;
* fazer a cópia dos backups para outro disco ou para a nuvem.

---

## Abstract

This paper describes the development of Pixel Rent, a web system for managing a video game rental store with physical media and
digital licenses, built as an integrated project for the Programming II, Software Engineering I and Database II courses. The system
registers customers, employees, games, platforms and media, records rentals with several items, handles individual returns with late
fee calculation, sends defective media to maintenance and produces revenue and most-rented-games reports. The application was built
in Java 21 with Spring Boot, Thymeleaf and Spring Security, and accesses PostgreSQL through JDBC, without an object-relational mapping
framework. The critical business rules are kept in the database, in stored procedures and triggers, and access is controlled in two
layers: employee profiles in the application and groups with different privileges in PostgreSQL. The design was documented with UML
diagrams and a normalized relational model, and the behavior was verified by automated unit and integration tests run against the
real database. The work resulted in an end-to-end functional application whose installation can be reproduced from the repository
scripts.

**Keywords:** Rental system. Java. Spring Boot. PostgreSQL. Software engineering.

---

## Referências

ROVER, Ardinete; MELLO, Regina Oneda. **Normas da ABNT**: orientações para a produção científica. 2. ed. Joaçaba: Editora Unoesc, 2024.

POSTGRESQL GLOBAL DEVELOPMENT GROUP. **PostgreSQL 18 documentation**. [*S. l.*], 2025. Disponível em:
https://www.postgresql.org/docs/18/. Acesso em: 28 nov. 2026.

SPRING. **Spring Boot reference documentation**. [*S. l.*], 2026. Disponível em: https://docs.spring.io/spring-boot/.
Acesso em: 28 nov. 2026.

SPRING. **Spring Security reference**. [*S. l.*], 2026. Disponível em: https://docs.spring.io/spring-security/reference/.
Acesso em: 28 nov. 2026.

THYMELEAF. **Tutorial**: using Thymeleaf. [*S. l.*], 2026. Disponível em: https://www.thymeleaf.org/documentation.html.
Acesso em: 28 nov. 2026.

JUNIT. **JUnit user guide**. [*S. l.*], 2026. Disponível em: https://docs.junit.org/. Acesso em: 28 nov. 2026.

PLANTUML. **PlantUML language reference guide**. [*S. l.*], 2025. Disponível em: https://plantuml.com/. Acesso em: 28 nov. 2026.

---

## Anexo A — Declaração de uso de inteligência artificial

Conforme o modelo de artigo da UNOESC.

Informado pela equipe.

**1. IAs utilizadas**

- [ ] Gemini
- [ ] DeepSeek
- [x] Claude
- [ ] Grok
- [x] ChatGPT
- [ ] Outras

**2. Usos de IA**

|Uso|Categoria|Descrição|
|-|-|-|
|[ ]|Geração de ideias|Sugerir ou gerar o tema central|
|[ ]|Refinamento do tema|Aprimorar, delimitar ou aprofundar a ideia inicial|
|[ ]|Levantamento bibliográfico|Identificar referências, autores ou obras|
|[ ]|Síntese de literatura|Resumir ou sintetizar textos|
|[ ]|Fichamento/análise de textos|Analisar ou extrair informações de obras lidas|
|[x]|Escrita e redação|Elaboração e revisão de documentos, documentação técnica do banco e organização da documentação retrospectiva|
|[x]|Revisão gramatical ou de estilo|Revisão do texto do README|
|[x]|Tradução|Abstract|
|[x]|Formatação e normas|Adequação do README à estrutura do modelo de artigo e correção da formatação Markdown|
|[x]|Outro uso|**ChatGPT:** apoio na análise e resolução de problemas técnicos, consultas SQL, banco de dados, código Java, testes, diagramas e documentação. **Claude:** revisão e correção do código, análise dos diagramas UML, documentação técnica do banco, preparação de pacotes de atualização e, na revisão final, testes automatizados, script de backup, proposta de permissões e camada visual, conferidos pela execução automática dos testes|

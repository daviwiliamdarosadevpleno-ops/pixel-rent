# Pixel Rent — Sistema de Locação de Jogos

**Trabalho Final Integrado de Programação II, Engenharia de Software I e Banco de Dados II**

**Universidade do Oeste de Santa Catarina (UNOESC)** — Campus de São Miguel do Oeste  
**Curso:** Ciência da Computação · **Semestre:** 2026/02  
**Professores:** Franciele Carla Petry, Otilia Donato Barbosa e Roberson Junior Fernandes Alves  
**Equipe:** Erro404 — Davi Wiliam Da Rosa, João Carlos Andreolla, Luís Felipe Schuck Klunk e Tainá Regina da Rocha Fraga  
**Repositório:** [Pixel Rent — GitHub](https://github.com/daviwiliamdarosadevpleno-ops/pixel-rent)

\---

## Sumário

1. [Apresentação](#1-apresentação)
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

\---

## 1\. Apresentação

O Pixel Rent é uma aplicação web para gerenciar uma locadora de jogos com mídias **físicas** (discos e cartuchos) e **digitais**
(licenças com validade). Ele cadastra clientes, jogos, plataformas e mídias, registra locações com uma ou mais mídias, controla as
devoluções com cálculo de multa por atraso, encaminha mídias defeituosas para manutenção e oferece consultas e relatórios gerenciais.

A aplicação foi escrita em Java com Spring Boot e acessa o PostgreSQL por JDBC. As regras críticas da locação ficam no banco, em
procedures e triggers, e a aplicação as chama em vez de reimplementá-las.

## 2\. Modelo de negócio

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

## 3\. Requisitos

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
|RNF04|Credenciais fora do código|`config/pixelrent.properties` (ignorado pelo Git) ou variáveis `PIXELRENT\\\_\\\*`|
|RNF05|Mensagens claras ao usuário|Exceções da aplicação traduzidas para mensagens; erros de banco (como o 23505 de locação simultânea) viram avisos na tela|
|RNF06|Código documentado e testado|JavaDoc em 336 de 356 itens públicos (ver seção 10); testes unitários (JUnit 5) e de integração com o banco|
|RNF07|Recuperação do banco|Backup e restauração validados (ver [docs/backup-restore.md](docs/backup-restore.md))|

## 4\. Tecnologias

|Tecnologia|Versão|Uso|
|-|-|-|
|Java|21|Linguagem da aplicação|
|Spring Boot|4.2.0|Aplicação web (Spring MVC, Spring Security)|
|Thymeleaf|(gerenciada pelo Spring Boot)|Páginas HTML|
|Tabler|1.7.5 (arquivos locais em `static/vendor/tabler`)|Interface visual|
|PostgreSQL|18 (validado em 18.6 e 18.7)|Banco de dados|
|pgcrypto|extensão do PostgreSQL|Hash bcrypt das senhas|
|Driver JDBC PostgreSQL|42.7.14|Acesso ao banco (JDBC puro, sem ORM)|
|JUnit|5.14.4|Testes|
|Maven|3.x (a equipe usou 3.10.2)|Build, testes e JavaDoc|
|PlantUML|1.2025.10|Diagramas UML e relacional|

## 5\. Estrutura do repositório

```text
pixel-rent-github/
├── README.md
├── pom.xml
├── config/
│   └── pixelrent.properties.example     # modelo de configuração (sem senhas)
├── scripts/instalacao/
     CriarAdministradorInicial localhost 5432 pixelrent postgres
```
├── sql/
│   ├── instalacao/
│   │   ├── 00\\\_roles\\\_usuarios.sql        # grupos e usuários
│   │   ├── 03\\\_grants\\\_views.sql          # política de acesso das views
│   │   └── 04\\\_dados\\\_iniciais.sql        # gêneros e plataformas
│   ├── estrutura/
│   │   └── pixelrent\\\_estrutura\\\_completa.sql   # tabelas, índices, views, funções, procedures, triggers e GRANTs
│   ├── relatorios/
│   │   └── consultas\\\_relatorios.sql     # SELECTs dos relatórios
│   ├── testes/
│   │   ├── teste\\\_funcional\\\_pixelrent\\\_revisado\\\_restore\\\_e\\\_principal.sql
│   │   └── auditoria\\\_integridade\\\_pixel\\\_rent.sql
│   └── migracao/                         # ajustes aplicados ao banco original (não usar em instalação nova)
├── docs/
│   ├── dicionario-de-dados.md
│   ├── politicas-de-acesso.md
│   ├── backup-restore.md
│   ├── ETAPA\\\_2\\\_AUTENTICACAO.md
│   ├── diagramas/                        # .puml (fonte), .png e .svg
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
    └── test/java/br/unoesc/pixelrent/   # testes unitários (\\\*Test) e de integração (\\\*IT)
```

## 6\. Instalação

### 6.1 Pré-requisitos

* JDK 21
* Maven 3 (a equipe usou 3.10.2)
* PostgreSQL 18 com acesso a um usuário administrador (por exemplo, `postgres`)

### 6.2 Banco de dados

O projeto usa até três bancos com a mesma estrutura. Cada um tem uma finalidade, e os testes conferem o nome do banco antes de rodar:

|Banco|Finalidade|Usado por|
|-|-|-|
|`pixelrent`|Banco principal, para a demonstração|Aplicação (`db.name=pixelrent`)|
|`pixelrent\\\_restore`|Desenvolvimento e testes de integração **de leitura**|Aplicação durante o desenvolvimento e todos os `\\\*IT` de leitura (o nome é fixo nos testes)|
|`pixelrent\\\_web\\\_test`|Testes de integração **de escrita** (criam e apagam os próprios registros)|`\\\*IT` de escrita, só quando habilitados (seção 7)|

Os papéis (passos 1 e 2) são do servidor e são criados uma vez só. Os passos 3 a 5 são executados **para cada banco** que for usar; o
exemplo abaixo mostra `pixelrent`. A equipe obteve o `pixelrent\\\_restore` restaurando um backup do banco original
([docs/backup-restore.md](docs/backup-restore.md)); numa instalação nova ele pode ser criado com os mesmos passos 3 a 5.

```bash
# 1. Grupos e usuários (não define senhas)
psql -h localhost -p 5432 -U postgres -f sql/instalacao/00\\\_roles\\\_usuarios.sql

# 2. Senhas dos usuários de conexão — abra o psql e defina as suas (o comando pede a senha sem mostrá-la)
psql -h localhost -p 5432 -U postgres
#    postgres=# \\\\password usr\\\_admin\\\_teste
#    postgres=# \\\\password usr\\\_atendente\\\_teste
#    postgres=# \\\\q

# 3. Banco e estrutura completa
createdb -h localhost -p 5432 -U postgres pixelrent
psql -h localhost -p 5432 -U postgres -d pixelrent -f sql/estrutura/pixelrent\\\_estrutura\\\_completa.sql

# 4. Política de acesso das views
psql -h localhost -p 5432 -U postgres -d pixelrent -f sql/instalacao/03\\\_grants\\\_views.sql

# 5. Dados iniciais (gêneros e plataformas)
psql -h localhost -p 5432 -U postgres -d pixelrent -f sql/instalacao/04\\\_dados\\\_iniciais.sql

# Repita os passos 3 a 5 trocando "pixelrent" por "pixelrent\\\_restore" e por "pixelrent\\\_web\\\_test",
# conforme os testes que for executar.
```

Os scripts de `sql/migracao/` foram aplicados ao banco original da equipe e **não** fazem parte de uma instalação nova: a estrutura
completa já inclui essas correções.

### 6.3 Configuração da aplicação

1. Copie `config/pixelrent.properties.example` para `config/pixelrent.properties` (este arquivo é ignorado pelo Git).
2. Preencha `db.name`, `db.atendente.user`, `db.atendente.password`, `db.admin.user` e `db.admin.password`.
`db.host` e `db.port` têm como padrão `localhost` e `5432`.
3. Qualquer chave pode ser definida por variável de ambiente, que tem prioridade sobre o arquivo: prefixo `PIXELRENT\\\_`, letras
maiúsculas e `.` trocado por `\\\_` (por exemplo, `PIXELRENT\\\_DB\\\_NAME`). Para usar outro arquivo, defina `PIXELRENT\\\_CONFIG` com o caminho.

**6.4 Primeiro administrador**

No Windows, execute o comando abaixo no Prompt de Comando (cmd), a partir da raiz do repositório.



O banco é instalado sem funcionários. Para criar o primeiro administrador, execute o utilitário num terminal interativo, com o driver PostgreSQL no classpath; ele pede os dados e a senha sem mostrá-la na tela e grava a senha com bcrypt:



```cmd

REM O caminho do .jar é o do repositório local do Maven (gerado pelo primeiro build).



java -cp "scripts\\instalacao;%USERPROFILE%\\.m2\\repository\\org\\postgresql\\postgresql\\42.7.14\\postgresql-42.7.14.jar" ^
     CriarAdministradorInicial localhost 5432 pixelrent postgres
```



No Linux/macOS, use `:` como separador do classpath e `\~/.m2/...` como caminho. Os demais funcionários são cadastrados pela própria aplicação, na tela de funcionários.
## 7\\. Execução e testes

```bash
# Compilar e rodar os testes unitários e os de integração de leitura (precisa de pixelrent\\\_restore)
mvn clean verify

# Iniciar a aplicação
mvn spring-boot:run
```

Abra `http://localhost:8080/` e entre com um funcionário cadastrado.

**Testes.** Há duas formas de executar, e elas não cobrem os mesmos testes:

|Comando|Bancos necessários|O que roda|
|-|-|-|
|`mvn clean verify` (padrão)|`pixelrent\\\_restore`|Testes unitários (`\\\*Test`, Surefire) e testes de integração de leitura (`\\\*IT`, Failsafe). Os testes de escrita aparecem como **ignorados**|
|`mvn clean verify -Dpixelrent.testes.escrita=true -Dpixelrent.testes.escrita.banco=pixelrent\\\_web\\\_test`|`pixelrent\\\_restore` e `pixelrent\\\_web\\\_test`|Tudo do comando padrão **mais** os testes de escrita (locação, devolução, manutenção) em `pixelrent\\\_web\\\_test`|

* Os testes de leitura conectam somente em `pixelrent\\\_restore`, em modo somente leitura, e abortam se estiverem em outro banco.
* Os testes de escrita só rodam com a opção acima. O nome do banco precisa conter `test` e nunca pode ser `pixelrent` nem
`pixelrent\\\_restore`; nesses casos o teste falha de propósito. A configuração precisa ter as credenciais do perfil administrador.

**Resultados registrados** (`docs/Evidencias/Programação II/`):

* **121 testes aprovados** (92 unitários e 29 de integração, 0 falhas, BUILD SUCCESS em 25/11/2026 às 23:14) com o comando **que
habilita os testes de escrita** e usa `pixelrent\\\_web\\\_test` (`Evidencia\\\_Build\\\_Maven\\\_Repositorio\\\_Oficial.pdf`).
* Com o comando padrão, na execução de 25/11/2026 às 19:11, os 29 testes de integração foram listados e 7 deles (os de escrita) ficaram
ignorados (`Evidencia\\\_Build\\\_Maven\\\_Testes\\\_Unitarios\\\_e\\\_Integracao\\\_Leitura.pdf`).

**JavaDoc.** A documentação HTML foi gerada no repositório oficial com `mvn javadoc:javadoc`, com resultado `BUILD SUCCESS` em 27/11/2026 às 17:09. O Maven gerou os arquivos em `target/reports/apidocs/`; foram identificados 227 arquivos HTML. As evidências da execução e dos arquivos gerados estão em `docs/Evidencias/Programação II/` (`Evidencia_Geracao_JavaDoc.txt` e `Evidencia_Arquivos_JavaDoc_Gerados.jpeg`). A cobertura dos comentários JavaDoc no código-fonte está descrita na seção 10.

## 8\. Banco de Dados II

### 8.1 Modelo relacional

!\[Diagrama relacional do Pixel Rent](docs/diagramas/06\_der\_pixelrent.png)

*Fonte: `docs/diagramas/06\\\_der\\\_pixelrent.puml`.*

O modelo tem 12 tabelas. Os pontos centrais são a **especialização de mídia** (`midia` com `midia\\\_fisica` e `midia\\\_digital`, ligadas por
chave estrangeira composta com o discriminador `tipo`), a associação N:N `jogo\\\_plataforma`, que toda mídia precisa referenciar, e a
separação entre `locacao` (cabeçalho) e `item\\\_locacao` (mídias). As redundâncias existentes são intencionais e estão justificadas no
dicionário de dados.

### 8.2 Dicionário de dados

Tabelas, colunas, tipos, restrições, índices, views e decisões de modelagem: [**docs/dicionario-de-dados.md**](docs/dicionario-de-dados.md).

### 8.3 Scripts de criação

|Script|Conteúdo|
|-|-|
|[`sql/estrutura/pixelrent\\\_estrutura\\\_completa.sql`](sql/estrutura/pixelrent_estrutura_completa.sql)|12 tabelas, 12 PK, 11 FK, 11 UNIQUE, 14 CHECK, 12 índices, 6 views, 3 funções, 2 procedures, 2 triggers e os GRANTs|
|[`sql/instalacao/00\\\_roles\\\_usuarios.sql`](sql/instalacao/00_roles_usuarios.sql)|Grupos `grp\\\_admin` e `grp\\\_atendente` e os usuários de conexão|
|[`sql/instalacao/03\\\_grants\\\_views.sql`](sql/instalacao/03_grants_views.sql)|Política de acesso das views|
|[`sql/instalacao/04\\\_dados\\\_iniciais.sql`](sql/instalacao/04_dados_iniciais.sql)|Gêneros e plataformas iniciais|

### 8.4 Views e relatórios

|View|Finalidade|Acesso|
|-|-|-|
|`vw\\\_catalogo\\\_disponivel`|Mídias que podem ser locadas agora|Administrador|
|`vw\\\_locacoes\\\_ativas`|Itens ainda não devolvidos|Ambos|
|`vw\\\_locacoes\\\_atrasadas`|Itens vencidos, dias de atraso e multa estimada|Ambos|
|`vw\\\_historico\\\_cliente`|Histórico de locações por cliente|Ambos|
|`vw\\\_jogos\\\_mais\\\_alugados`|Quantidade de locações por jogo|Ambos|
|`vw\\\_faturamento\\\_mensal`|Faturamento das locações concluídas por mês|Administrador|

Os SELECTs dos relatórios estão em [`sql/relatorios/consultas\\\_relatorios.sql`](sql/relatorios/consultas_relatorios.sql). As junções ficam
dentro das views; o relatório 7 usa junção e agregação diretamente:

```sql
-- 1 a 6: relatórios sobre as views
SELECT \\\* FROM public.vw\\\_catalogo\\\_disponivel;
SELECT \\\* FROM public.vw\\\_locacoes\\\_ativas;
SELECT \\\* FROM public.vw\\\_locacoes\\\_atrasadas;
SELECT \\\* FROM public.vw\\\_historico\\\_cliente;
SELECT \\\* FROM public.vw\\\_jogos\\\_mais\\\_alugados;
SELECT \\\* FROM public.vw\\\_faturamento\\\_mensal;

-- 7. Locações por cliente (JOIN e agregação)
SELECT c.id\\\_cliente,
       c.nome AS cliente,
       COUNT(DISTINCT l.id\\\_locacao)      AS total\\\_locacoes,
       COALESCE(SUM(l.valor\\\_total), 0)   AS valor\\\_total\\\_locado
  FROM public.cliente c
  LEFT JOIN public.locacao l ON l.id\\\_cliente = c.id\\\_cliente
 GROUP BY c.id\\\_cliente, c.nome
 ORDER BY total\\\_locacoes DESC, cliente;
```

O arquivo original também traz o `ORDER BY` de cada view. As dependências entre views e tabelas estão em
`docs/diagramas/06b\\\_views\\\_dependencias.png`.

### 8.5 Procedures e triggers

|Objeto|Tipo|Regra|
|-|-|-|
|`sp\\\_realizar\\\_locacao`|Procedure|Valida cliente ativo e mídias, cria a locação e os itens, calcula prazo e valor|
|`sp\\\_registrar\\\_devolucao`|Procedure|Registra a devolução de um item, calcula a multa, envia para manutenção quando há defeito e conclui a locação|
|`trg\\\_item\\\_locacao\\\_status\\\_midia` → `fn\\\_atualizar\\\_status\\\_midia`|Trigger|Recusa mídia indisponível ou licença vencida e alterna o status da mídia entre `ALUGADA` e `DISPONIVEL`|
|`trg\\\_auditar\\\_locacao` → `fn\\\_auditar\\\_locacao`|Trigger|Grava INSERT, UPDATE e DELETE de `locacao` em `auditoria\\\_locacao`|
|`fn\\\_autenticar\\\_funcionario`|Função|Confere login e senha (bcrypt) de funcionário ativo|

O roteiro [`sql/testes/teste\\\_funcional\\\_pixelrent\\\_revisado\\\_restore\\\_e\\\_principal.sql`](sql/testes/teste_funcional_pixelrent_revisado_restore_e_principal.sql)
exercita essas regras em 9 etapas e termina com `ROLLBACK`.

### 8.6 Políticas de acesso

Grupos, usuários, matriz de privilégios e permissões da aplicação: [**docs/politicas-de-acesso.md**](docs/politicas-de-acesso.md).

### 8.7 Backup e restauração

Procedimentos executados pela equipe, passo a passo e política recomendada (não implantada):
[**docs/backup-restore.md**](docs/backup-restore.md).

## 9\. Engenharia de Software I

Os diagramas foram feitos em PlantUML; cada um tem o arquivo-fonte `.puml` e as imagens `.png` e `.svg` em `docs/diagramas/`. Os
diagramas grandes foram divididos em partes (`\\\_p1`, `\\\_p2`…) para manter a leitura.

|Diagrama|Arquivos|
|-|-|
|Casos de uso|[01\_casos\_de\_uso](docs/diagramas/01_casos_de_uso.png)|
|Classes — visão geral|[02 p1](docs/diagramas/02_diagrama_de_classes_p1.png), [02 p2](docs/diagramas/02_diagrama_de_classes_p2.png)|
|Classes — segurança e infraestrutura|[02a p1](docs/diagramas/02a_classes_seguranca_infraestrutura_p1.png), [02a p2](docs/diagramas/02a_classes_seguranca_infraestrutura_p2.png)|
|Classes — operações de locação|[02b p1](docs/diagramas/02b_classes_operacoes_locacao_p1.png), [02b p2](docs/diagramas/02b_classes_operacoes_locacao_p2.png)|
|Classes — cadastros|[02c p1](docs/diagramas/02c_classes_cadastros_p1.png) a [02c p4](docs/diagramas/02c_classes_cadastros_p4.png)|
|Sequência — registro de locação|[03](docs/diagramas/03_sequencia_registro_locacao.png), [03a formulário](docs/diagramas/03a_sequencia_formulario_locacao.png), [03b banco](docs/diagramas/03b_sequencia_execucao_banco.png), [03c falhas](docs/diagramas/03c_sequencia_tratamento_falhas.png)|
|Estados — ciclo da mídia|[04\_estados\_ciclo\_midia](docs/diagramas/04_estados_ciclo_midia.png)|
|Atividades — processo de locação|[05](docs/diagramas/05_atividades_processo_locacao.png), [05b validação no banco](docs/diagramas/05b_atividades_validacao_banco.png)|
|Relacional e views|[06](docs/diagramas/06_der_pixelrent.png), [06b](docs/diagramas/06b_views_dependencias.png)|

### 9.1 Casos de uso

!\[Casos de uso](docs/diagramas/01\_casos\_de\_uso.png)

### 9.2 Sequência — registro de locação

!\[Sequência do registro de locação](docs/diagramas/03\_sequencia\_registro\_locacao.png)

### 9.3 Estados — ciclo de vida da mídia

!\[Estados da mídia](docs/diagramas/04\_estados\_ciclo\_midia.png)

### 9.4 Atividades — processo de locação

!\[Atividades da locação](docs/diagramas/05\_atividades\_processo\_locacao.png)

### 9.5 Classes

!\[Diagrama de classes, parte 1](docs/diagramas/02\_diagrama\_de\_classes\_p1.png)

!\[Diagrama de classes, parte 2](docs/diagramas/02\_diagrama\_de\_classes\_p2.png)

### 9.6 Planejamento e versionamento

`\\\[PENDENTE: descrever como a equipe realmente organizou o trabalho — divisão inicial das tarefas, mudanças e reorganização durante o projeto. Não usar quadro Kanban, sprints ou reuniões que não tenham ocorrido.]`

O código é versionado no GitHub (`\\\[PENDENTE: URL]`); a evidência de build de 25/11/2026 registra a branch `feature/migracao-web`.

## 10\. Programação II

* **Persistência:** JDBC puro sobre PostgreSQL, com DAOs por entidade, transações explícitas e as operações de locação delegadas às
procedures.
* **Encapsulamento:** atributos privados, validação nos services e objetos de sessão imutáveis, sem senha nem hash.

* **Herança:** `CatalogoNomeDao` e `CatalogoNomeService` reaproveitados pelos cadastros de gênero e plataforma; hierarquia de exceções a
partir de `PixelRentException` (`AcessoNegadoException`, `DadosInvalidosException`, `FalhaTecnicaException`, `ConfiguracaoException`).

* **Polimorfismo:** a interface selada `DetalheMidia`, implementada por `MidiaFisica` e `MidiaDigital`; `AutenticacaoWebProvider`
implementando `AuthenticationProvider` do Spring Security.

* **Recursos adicionais:** interface web com perfis de acesso, auditoria consultável, relatórios, tela de manutenção, tratamento amigável de
conflitos de concorrência e testes automatizados.

* **JavaDoc:** a conferência manual dos arquivos-fonte identificou comentários JavaDoc em **336 de 356** itens públicos. Permanecem sem documentação **20** itens, todos métodos de fábrica `@Bean` das classes de configuração. Além disso, há **57** getters e setters triviais sem documentação, que não entram nessa contagem. A cobertura, portanto, não é integral. A geração do HTML foi executada com sucesso, conforme registrado na seção 7.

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

### 11.6 Tratamento de falhas

![Tratamento do erro 23505](docs/telas/Tratamento%2023505.png)

*Figura 17 – Tratamento de conflito de locação duplicada (SQLSTATE 23505).*

## 12\. Evidências

|Pasta|Conteúdo|
|-|-|
|`docs/Evidencias/Programação II/`|Builds Maven, geração JavaDoc, tratamento do erro 23505 e telas do sistema|
|`docs/Evidencias/Banco\\\_de\\\_Dados\\\_II/`|Consultas dos relatórios, triggers, procedures, permissões, teste funcional, backup e restauração|
|`docs/Evidencias/Validacao\\\_notebook/`|Instalação e testes em outra máquina|

## 13\. Conclusões

`\\\[PENDENTE: conclusões escritas pela equipe — o que foi alcançado, dificuldades reais e o que ficaria para uma próxima versão.]`


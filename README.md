# Pixel Rent: sistema web de locação de jogos

**Trabalho Final Integrado de Programação II, Engenharia de Software I e Banco de Dados II**

**Universidade do Oeste de Santa Catarina (UNOESC)** — Campus de São Miguel do Oeste  
**Curso:** Ciência da Computação · **Semestre:** 2026/02  
**Professores:** Franciele Carla Petry, Otilia Donato Barbosa e Roberson Junior Fernandes Alves  
**Equipe:** Erro404  
**Autores** (discentes do curso de Ciência da Computação, Unoesc — Campus de São Miguel do Oeste, Rua Oiapoc, 2011, São Miguel do Oeste – SC):  
Davi Wiliam Da Rosa — daviwiliamdarosadevpleno@gmail.com  
João Carlos Andreolla — joaocarlos.andreolla@gmail.com  
Luís Felipe Schuck Klunk — luisfelipeschuckklunk@gmail.com  
**Repositório:** [Pixel Rent — GitHub](https://github.com/daviwiliamdarosadevpleno-ops/pixel-rent)

---

## Resumo

Este artigo descreve o desenvolvimento do Pixel Rent, um sistema web para gerenciar uma locadora de jogos com mídias físicas e
digitais, elaborado como trabalho final integrado das disciplinas de Programação II, Engenharia de Software I e Banco de Dados II do
curso de Ciência da Computação da Unoesc. O problema tratado é o controle de locações, devoluções, multas e manutenção de mídias, com
acesso diferenciado para atendentes e administradores. O objetivo foi construir uma aplicação que integrasse os conteúdos das três
disciplinas. A metodologia combinou a modelagem de um banco de dados relacional em PostgreSQL, com as regras críticas implementadas em
*procedures*, *triggers* e *views*, a modelagem do sistema em UML e a implementação em Java com Spring Boot, JDBC e Spring Security, validada
por testes automatizados. Como resultado, o sistema atende aos requisitos levantados, com controle de acesso em três camadas, auditoria
das locações, relatórios gerenciais, 135 testes automatizados executados também no GitHub Actions e uma política de *backup* com execução
diária. Conclui-se que a integração das disciplinas exigiu alinhar o código, os diagramas e o banco de dados, e que o uso de uma
ferramenta de planejamento desde o início teria melhorado a organização da equipe.

**Palavras-chave:** Locadora de jogos. Spring Boot. PostgreSQL. UML. Controle de acesso.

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
13. [Conclusão](#13-conclusão)
14. [Abstract](#abstract)
15. [Referências](#referências)
16. [Anexo A — Declaração de uso de inteligência artificial](#anexo-a--declaração-de-uso-de-inteligência-artificial)

---

## 1 INTRODUÇÃO

O Pixel Rent é uma aplicação web para gerenciar uma locadora de jogos com mídias **físicas** (discos e cartuchos) e **digitais**
(licenças com validade). Ele cadastra clientes, jogos, plataformas e mídias, registra locações com uma ou mais mídias, controla as
devoluções com cálculo de multa por atraso, encaminha mídias defeituosas para manutenção e oferece consultas e relatórios gerenciais.

A aplicação foi escrita em Java com Spring Boot e acessa o PostgreSQL por JDBC. As regras críticas da locação ficam no banco, em
*procedures* e *triggers*, e a aplicação as chama em vez de reimplementá-las.

**Objetivo.** Desenvolver um sistema de locação de jogos que integre os conteúdos das três disciplinas: a implementação orientada a
objetos com persistência em banco de dados (Programação II), a modelagem e o planejamento do sistema (Engenharia de Software I) e um
banco de dados relacional normalizado, com regras de integridade, políticas de acesso e *backup* (Banco de Dados II).

**Justificativa.** Uma locadora com mídias físicas e digitais reúne regras que não podem falhar: a mesma mídia não pode ser alugada duas
vezes ao mesmo tempo, a multa precisa ser calculada corretamente e cada perfil de funcionário só pode fazer o que lhe cabe. Esse
cenário permite aplicar, num mesmo projeto, a modelagem de dados, as regras no banco, a orientação a objetos e a documentação UML, e
avaliar como as três partes se encaixam.

Este artigo segue o modelo de artigo da Unoesc e as normas da ABNT, conforme Rover e Mello (2024) e Trevisol (2009). As seções 2 a 5
apresentam o modelo de negócio, os requisitos, as tecnologias e a organização do repositório; as seções 6 e 7, a instalação e os
testes; as seções 8 a 10, o que foi desenvolvido em cada disciplina; a seção 11, as telas; e a seção 13, a conclusão.

## 2 MODELO DE NEGÓCIO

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

## 3 REQUISITOS

### 3.1 REQUISITOS FUNCIONAIS

O Quadro 1 lista os requisitos funcionais, somente os que estão implementados na versão web.

Quadro 1: Requisitos funcionais

|ID|Requisito|Perfil|
|-|-|-|
|RF01|Autenticar o funcionário por *login* e senha, com senha armazenada em *hash* bcrypt|Todos|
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

Fonte: os autores (2026).

Os requisitos RF04 a RF07, RF10, RF13 e RF14 são exclusivos do administrador; os demais também estão disponíveis ao atendente.

### 3.2 REQUISITOS NÃO FUNCIONAIS

O Quadro 2 apresenta os requisitos não funcionais e como cada um foi atendido.

Quadro 2: Requisitos não funcionais

|ID|Requisito|Como foi atendido|
|-|-|-|
|RNF01|Controle de acesso por perfil|Permissões na aplicação (`PoliticaAcesso` + Spring Security) e grupos com privilégios distintos no PostgreSQL|
|RNF02|Senhas protegidas|bcrypt com custo 12 (`pgcrypto`); a senha e o *hash* nunca são enviados à interface|
|RNF03|Integridade dos dados|PK, FK, UNIQUE, CHECK, índice único parcial, *procedures* e *triggers*|
|RNF04|Credenciais fora do código|`config/pixelrent.properties` (ignorado pelo Git) ou variáveis `PIXELRENT_*`|
|RNF05|Mensagens claras ao usuário|Exceções da aplicação traduzidas para mensagens; erros de banco (como o 23505 de locação simultânea) viram avisos na tela|
|RNF06|Código documentado e testado|JavaDoc em 356 de 356 itens públicos (ver seção 10); 135 testes automatizados (unitários, de integração com o banco e das rotas web), executados também no GitHub Actions a cada envio de código|
|RNF07|Recuperação do banco|*Backup* e restauração validados e *backup* automático diário com retenção de 7 dias (ver [docs/backup-restore.md](docs/backup-restore.md))|

Fonte: os autores (2026).

O atendimento desses requisitos é detalhado nas seções 7, 8 e 10.

## 4 TECNOLOGIAS

O Quadro 3 apresenta as tecnologias, usadas conforme as suas documentações oficiais (Spring, [2026]; PostgreSQL Global Development Group, [2026]).

Quadro 3: Tecnologias utilizadas

|Tecnologia|Versão|Uso|
|-|-|-|
|Java|21|Linguagem da aplicação|
|Spring Boot|4.2.0|Aplicação web (Spring MVC, Spring Security)|
|Thymeleaf|(gerenciada pelo Spring Boot)|Páginas HTML|
|Tabler|1.7.5 (arquivos locais em `static/vendor/tabler`)|Interface visual|
|PostgreSQL|18 (validado em 18.6 e 18.7)|Banco de dados|
|pgcrypto|extensão do PostgreSQL|Hash bcrypt das senhas|
|Driver JDBC PostgreSQL|42.7.14|Acesso ao banco (JDBC puro, sem ORM)|
|JUnit Jupiter|(gerenciada pelo Spring Boot)|Testes unitários e de integração|
|Spring Test, MockMvc e Spring Security Test|(gerenciadas pelo Spring Boot)|Testes das rotas web por perfil|
|Maven|3.x (a equipe usou 3.10.2)|Build, testes e JavaDoc|
|PlantUML|1.2025.10|Diagramas UML e relacional|
|GitHub Actions|—|Execução automática dos testes a cada envio de código (integração contínua)|

Fonte: os autores (2026).

As versões indicadas como gerenciadas pelo Spring Boot são definidas pelo `pom.xml` e não precisam ser instaladas separadamente.

## 5 ESTRUTURA DO REPOSITÓRIO

```text
pixel-rent/
├── README.md
├── pom.xml
├── .github/workflows/
│   └── testes.yml                       # testes automáticos no GitHub Actions
├── config/
│   └── pixelrent.properties.example     # modelo de configuração (sem senhas)
├── scripts/
│   ├── instalacao/
│   │   └── CriarAdministradorInicial.java   # cria o primeiro administrador
│   └── backup/
│       └── backup_pixelrent.cmd         # backup automático diário (Windows)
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
│   └── migracao/                         # ajustes aplicados ao banco original e a proposta 03 (não usar em instalação nova)
├── docs/
│   ├── dicionario-de-dados.md
│   ├── politicas-de-acesso.md
│   ├── backup-restore.md
│   ├── ETAPA_2_AUTENTICACAO.md
│   ├── diagramas/                        # .puml (fonte), .png e .svg
│   ├── planejamento/                     # quadro retrospectivo, Kanban e linha do tempo
│   ├── telas/                            # capturas das telas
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
    │   └── static/      # CSS, JS e Tabler (o visual próprio está em css/pixelrent.css e js/pixelrent.js)
    └── test/java/br/unoesc/pixelrent/   # testes unitários (*Test) e de integração (*IT)
```

## 6 INSTALAÇÃO

### 6.1 PRÉ-REQUISITOS

* JDK 21
* Maven 3 (a equipe usou 3.10.2)
* PostgreSQL 18 com acesso a um usuário administrador (por exemplo, `postgres`)

### 6.2 BANCO DE DADOS

O projeto usa até três bancos com a mesma estrutura. Cada um tem uma finalidade, e os testes conferem o nome do banco antes de rodar, conforme o Quadro 4.

Quadro 4: Bancos de dados do projeto

|Banco|Finalidade|Usado por|
|-|-|-|
|`pixelrent`|Banco principal, para a demonstração|Aplicação (`db.name=pixelrent`)|
|`pixelrent_restore`|Desenvolvimento e testes de integração **de leitura**|Aplicação durante o desenvolvimento e todos os `*IT` de leitura (o nome é fixo nos testes)|
|`pixelrent_web_test`|Testes de integração **de escrita** (criam e apagam os próprios registros)|`*IT` de escrita, só quando habilitados (seção 7)|

Fonte: os autores (2026).

Os papéis (passos 1 e 2) são do servidor e são criados uma vez só. Os passos 3 a 5 são executados **para cada banco** que for usar; o
exemplo a seguir mostra `pixelrent`. A equipe obteve o `pixelrent_restore` restaurando um *backup* do banco original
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

Os *scripts* `02_...` e `ajustes_...` de `sql/migracao/` foram aplicados ao banco original da equipe e **não** fazem parte de uma
instalação nova: a estrutura completa já inclui essas correções. O `03_proposta_permissoes_admin.sql` é uma proposta que **não** foi
aplicada aos bancos da equipe (seção 8.6).

### 6.3 CONFIGURAÇÃO DA APLICAÇÃO

1. Copie `config/pixelrent.properties.example` para `config/pixelrent.properties` (este arquivo é ignorado pelo Git).
2. Preencha `db.name`, `db.atendente.user`, `db.atendente.password`, `db.admin.user` e `db.admin.password`.
`db.host` e `db.port` têm como padrão `localhost` e `5432`.
3. Qualquer chave pode ser definida por variável de ambiente, que tem prioridade sobre o arquivo: prefixo `PIXELRENT_`, letras
maiúsculas e `.` trocado por `_` (por exemplo, `PIXELRENT_DB_NAME`). Para usar outro arquivo, defina `PIXELRENT_CONFIG` com o caminho.

### 6.4 PRIMEIRO ADMINISTRADOR

No Windows, execute o comando a seguir no Prompt de Comando (cmd), a partir da raiz do repositório.

O banco é instalado sem funcionários. Para criar o primeiro administrador, execute o utilitário num terminal interativo, com o driver PostgreSQL no classpath; ele pede os dados e a senha sem mostrá-la na tela e grava a senha com bcrypt. O Java 21 executa o arquivo `.java` diretamente, sem compilar antes (o `.class` não vai para o repositório):

```cmd
REM O caminho do .jar é o do repositório local do Maven (gerado pelo primeiro build).
java -cp "%USERPROFILE%\.m2\repository\org\postgresql\postgresql\42.7.14\postgresql-42.7.14.jar" ^
     scripts\instalacao\CriarAdministradorInicial.java localhost 5432 pixelrent postgres
```

No Linux/macOS, use `/` nos caminhos e `~/.m2/...` no lugar de `%USERPROFILE%\.m2\...`. Os demais funcionários são cadastrados pela própria aplicação, na tela de funcionários.

## 7 EXECUÇÃO E TESTES

```bash
# Compilar e rodar os testes unitários e os de integração de leitura (precisa de pixelrent_restore)
mvn clean verify

# Todos os testes, inclusive os de escrita (precisa também de pixelrent_web_test)
mvn clean verify -Dpixelrent.testes.escrita=true -Dpixelrent.testes.escrita.banco=pixelrent_web_test

# Iniciar a aplicação
mvn spring-boot:run
```

Abra `http://localhost:8080/` e entre com um funcionário cadastrado.

**Testes.** Há duas formas de executar, e elas não cobrem os mesmos testes, como mostra o Quadro 5.

Quadro 5: Formas de executar os testes

|Comando|Bancos necessários|O que roda|
|-|-|-|
|`mvn clean verify` (padrão)|`pixelrent_restore`|Testes unitários (`*Test`, Surefire) e testes de integração de leitura (`*IT`, Failsafe). Os testes de escrita aparecem como **ignorados**|
|`mvn clean verify -Dpixelrent.testes.escrita=true -Dpixelrent.testes.escrita.banco=pixelrent_web_test`|`pixelrent_restore` e `pixelrent_web_test`|Tudo do comando padrão **mais** os testes de escrita (locação, devolução, manutenção) em `pixelrent_web_test`|

Fonte: os autores (2026).

* Os testes de leitura conectam somente em `pixelrent_restore`, em modo somente leitura, e abortam se estiverem em outro banco.
* Os testes de escrita só rodam com a opção do segundo comando do Quadro 5. O nome do banco precisa conter `test` e nunca pode ser `pixelrent` nem
`pixelrent_restore`; nesses casos o teste falha de propósito. A configuração precisa ter as credenciais do perfil administrador.

**Testes das rotas web.** O `RotasPorPerfilIT` sobe a aplicação inteira e simula requisições com o MockMvc, sem navegador, usando só o
banco `pixelrent_restore` e sem gravar dados. Ele confere que o visitante é levado ao *login*, que o atendente recebe 403 em sete telas do
administrador, que o administrador abre as telas dele, que o *login* com senha errada volta para `/login?error` e que um formulário sem o
*token* CSRF é recusado.

**Integração contínua.** A cada envio de código ao GitHub, o *workflow* [`.github/workflows/testes.yml`](.github/workflows/testes.yml)
liga uma máquina temporária com Java 21 e PostgreSQL 18, cria os bancos `pixelrent_restore` e `pixelrent_web_test` com os mesmos *scripts*
da seção 6.2, sorteia senhas novas para os usuários do banco e executa todos os testes, inclusive os de escrita, e a geração do JavaDoc
(GitHub, [2026]). Assim, ele confirma a cada envio que o código passa nos testes e que a instalação descrita neste README funciona numa
máquina limpa. O resultado fica na aba **Actions** do repositório.

**Resultados registrados** (`docs/Evidencias/Programação II/` e aba Actions):

* **135 testes aprovados** (92 unitários e 43 de integração, BUILD SUCCESS em 28 e 29/11/2026) com o comando que habilita os testes de
escrita, depois da inclusão do `RotasPorPerfilIT`; o mesmo conjunto passa no GitHub Actions.
* Antes disso, **121 testes aprovados** (92 unitários e 29 de integração, 0 falhas, BUILD SUCCESS em 25/11/2026 às 23:14) com o comando **que
habilita os testes de escrita** e usa `pixelrent_web_test` (`Evidencia_Build_Maven_Repositorio_Oficial.pdf`).
* Com o comando padrão, na execução de 25/11/2026 às 19:11, os 29 testes de integração foram listados e 7 deles (os de escrita) ficaram
ignorados (`Evidencia_Build_Maven_Testes_Unitarios_e_Integracao_Leitura.pdf`).

**JavaDoc.** A documentação HTML foi gerada no repositório oficial com `mvn javadoc:javadoc`, com resultado `BUILD SUCCESS` em 27/11/2026 às 17:09. O Maven gerou os arquivos em `target/reports/apidocs/`; foram identificados 227 arquivos HTML. As evidências da execução e dos arquivos gerados estão em `docs/Evidencias/Programação II/` (`Evidencia_Geracao_JavaDoc.txt` e `Evidencia_Arquivos_JavaDoc_Gerados.jpeg`). A cobertura dos comentários JavaDoc no código-fonte está descrita na seção 10.

## 8 BANCO DE DADOS II

### 8.1 MODELO RELACIONAL

Diagrama 1: Modelo relacional do Pixel Rent

![Diagrama relacional do Pixel Rent](docs/diagramas/06_der_pixelrent.png)

Fonte: os autores (2026), a partir de `docs/diagramas/06_der_pixelrent.puml`.

O modelo, apresentado no Diagrama 1, tem 12 tabelas. Os pontos centrais são a **especialização de mídia** (`midia` com `midia_fisica` e `midia_digital`, ligadas por
chave estrangeira composta com o discriminador `tipo`), a associação N:N `jogo_plataforma`, que toda mídia precisa referenciar, e a
separação entre `locacao` (cabeçalho) e `item_locacao` (mídias). As redundâncias existentes são intencionais e estão justificadas no
dicionário de dados.

### 8.2 DICIONÁRIO DE DADOS

O dicionário completo, com as colunas, os tipos, as restrições e os índices de cada tabela, está em
[**docs/dicionario-de-dados.md**](docs/dicionario-de-dados.md). Em resumo: 12 tabelas, 12 chaves primárias, 11 chaves estrangeiras,
11 restrições UNIQUE, 14 CHECK, 12 índices (11 comuns e 1 único parcial), 6 *views*, 3 funções, 2 *procedures* e 2 *triggers*. O Quadro 6 resume o conteúdo das tabelas.

Quadro 6: Tabelas do banco de dados

|Tabela|Conteúdo|
|-|-|
|`genero`, `plataforma`|Cadastros de apoio do catálogo|
|`jogo`, `jogo_plataforma`|Jogos e as plataformas em que cada um é oferecido (N:N)|
|`midia`, `midia_fisica`, `midia_digital`|Unidades alugáveis, com a especialização física (código de barras, conservação) ou digital (licença, validade)|
|`cliente`, `funcionario`|Pessoas; o funcionário tem *login*, *hash* bcrypt da senha e perfil|
|`locacao`, `item_locacao`|Cabeçalho da locação e cada mídia locada, com diária praticada, devolução e multa|
|`auditoria_locacao`|Registro histórico das operações em `locacao`, gravado só pela *trigger*|

Fonte: os autores (2026).

**Normalização.** A análise vale para as 11 tabelas do modelo operacional, isto é, todas menos `auditoria_locacao`. Nelas, os atributos
são atômicos e cada atributo não chave depende da chave da sua tabela, exceto em redundâncias intencionais e justificadas: a diária
copiada para `item_locacao`, que preserva o preço praticado, o `valor_total` consolidado pelas *procedures* e a coluna `tipo` repetida nas
especializações para a chave estrangeira composta. A tabela de auditoria fica fora dessa análise de propósito: ela guarda a linha
inteira de `locacao` em JSONB, para registrar o estado exato no momento de cada operação.

### 8.3 SCRIPTS DE CRIAÇÃO

O Quadro 7 lista os *scripts* de criação do banco.

Quadro 7: Scripts de criação do banco

|Script|Conteúdo|
|-|-|
|[`sql/estrutura/pixelrent_estrutura_completa.sql`](sql/estrutura/pixelrent_estrutura_completa.sql)|12 tabelas, 12 PK, 11 FK, 11 UNIQUE, 14 CHECK, 12 índices, 6 *views*, 3 funções, 2 *procedures*, 2 *triggers* e os GRANTs|
|[`sql/instalacao/00_roles_usuarios.sql`](sql/instalacao/00_roles_usuarios.sql)|Grupos `grp_admin` e `grp_atendente` e os usuários de conexão|
|[`sql/instalacao/03_grants_views.sql`](sql/instalacao/03_grants_views.sql)|Política de acesso das *views*|
|[`sql/instalacao/04_dados_iniciais.sql`](sql/instalacao/04_dados_iniciais.sql)|Gêneros e plataformas iniciais|

Fonte: os autores (2026).

A instalação desses *scripts* segue a ordem descrita na seção 6.2.

Como exemplo das restrições e dos índices, o trecho a seguir, extraído do *script* de estrutura, mostra a tabela `item_locacao`: as
`CHECK` impedem multa negativa e diária zerada, a `UNIQUE` impede a mesma mídia duas vezes na mesma locação, as chaves estrangeiras
ligam o item à locação e à mídia, e o índice único parcial impede que uma mídia tenha dois itens em aberto ao mesmo tempo.

```sql
CREATE TABLE public.item_locacao (
    id_item_locacao integer NOT NULL,
    id_locacao integer NOT NULL,
    id_midia integer NOT NULL,
    valor_diaria numeric(8,2) NOT NULL,
    data_devolucao date,
    multa numeric(8,2) DEFAULT 0 NOT NULL,
    CONSTRAINT item_locacao_multa_check CHECK ((multa >= (0)::numeric)),
    CONSTRAINT item_locacao_valor_diaria_check CHECK ((valor_diaria > (0)::numeric))
);

ALTER TABLE ONLY public.item_locacao
    ADD CONSTRAINT item_locacao_pkey PRIMARY KEY (id_item_locacao);
ALTER TABLE ONLY public.item_locacao
    ADD CONSTRAINT uq_il_locacao_midia UNIQUE (id_locacao, id_midia);
ALTER TABLE ONLY public.item_locacao
    ADD CONSTRAINT fk_il_locacao FOREIGN KEY (id_locacao) REFERENCES public.locacao(id_locacao);
ALTER TABLE ONLY public.item_locacao
    ADD CONSTRAINT fk_il_midia FOREIGN KEY (id_midia) REFERENCES public.midia(id_midia);

CREATE UNIQUE INDEX uq_midia_locacao_aberta ON public.item_locacao
    USING btree (id_midia) WHERE (data_devolucao IS NULL);
```

As demais tabelas, com as suas restrições e índices, estão no *script* completo e no dicionário de dados (seção 8.2).

### 8.4 VIEWS E RELATÓRIOS

As *views* usadas pelos relatórios estão no Quadro 8.

Quadro 8: Views e relatórios

|View|Finalidade|Acesso|
|-|-|-|
|`vw_catalogo_disponivel`|Mídias que podem ser locadas agora|Administrador|
|`vw_locacoes_ativas`|Itens ainda não devolvidos|Ambos|
|`vw_locacoes_atrasadas`|Itens vencidos, dias de atraso e multa estimada|Ambos|
|`vw_historico_cliente`|Histórico de locações por cliente|Ambos|
|`vw_jogos_mais_alugados`|Quantidade de locações por jogo|Ambos|
|`vw_faturamento_mensal`|Faturamento das locações concluídas por mês|Administrador|

Fonte: os autores (2026).

Os SELECTs dos relatórios estão em [`sql/relatorios/consultas_relatorios.sql`](sql/relatorios/consultas_relatorios.sql). As junções ficam
dentro das *views*; o relatório 7 usa junção e agregação diretamente:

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

O arquivo original também traz o `ORDER BY` de cada *view*. As dependências entre *views* e tabelas estão em
[`docs/diagramas/06b_views_dependencias.png`](docs/diagramas/06b_views_dependencias.png).

### 8.5 PROCEDURES E TRIGGERS

O Quadro 9 apresenta as *procedures*, as *triggers* e a função de autenticação.

Quadro 9: Procedures, triggers e função de autenticação

|Objeto|Tipo|Regra|
|-|-|-|
|`sp_realizar_locacao`|Procedure|Valida cliente ativo e mídias, cria a locação e os itens, calcula prazo e valor|
|`sp_registrar_devolucao`|Procedure|Registra a devolução de um item, calcula a multa, envia para manutenção quando há defeito e conclui a locação|
|`trg_item_locacao_status_midia` → `fn_atualizar_status_midia`|Trigger|Recusa mídia indisponível ou licença vencida e alterna o status da mídia entre `ALUGADA` e `DISPONIVEL`|
|`trg_auditar_locacao` → `fn_auditar_locacao`|Trigger|Grava INSERT, UPDATE e DELETE de `locacao` em `auditoria_locacao`|
|`fn_autenticar_funcionario`|Função|Confere *login* e senha (bcrypt) de funcionário ativo|

Fonte: os autores (2026).

As duas *triggers* são criadas assim no *script* de estrutura; ambas são de linha (`FOR EACH ROW`) e disparam depois da operação:

```sql
CREATE TRIGGER trg_auditar_locacao AFTER INSERT OR DELETE OR UPDATE ON public.locacao
    FOR EACH ROW EXECUTE FUNCTION public.fn_auditar_locacao();

CREATE TRIGGER trg_item_locacao_status_midia AFTER INSERT OR UPDATE OF data_devolucao ON public.item_locacao
    FOR EACH ROW EXECUTE FUNCTION public.fn_atualizar_status_midia();
```

O início da *procedure* de locação mostra a assinatura e as primeiras validações. Ela roda como o dono (`SECURITY DEFINER`), com o
`search_path` fixado, o que permite ao atendente registrar locações sem ter acesso direto às tabelas (seção 8.6):

```sql
CREATE PROCEDURE public.sp_realizar_locacao(IN p_id_cliente integer, IN p_id_funcionario integer,
                                            IN p_midias integer[], IN p_dias integer, INOUT p_id_locacao integer)
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO 'pg_catalog', 'public', 'pg_temp'
    AS $$
DECLARE
    v_ativo boolean;
    v_qtd   integer;
    v_soma  numeric(10,2);
BEGIN
    IF p_dias IS NULL OR p_dias <= 0 THEN
        RAISE EXCEPTION 'Quantidade de dias invalida: %', p_dias;
    END IF;

    IF p_midias IS NULL OR cardinality(p_midias) = 0 THEN
        RAISE EXCEPTION 'Informe ao menos uma midia';
    END IF;
    -- (continua: cliente ativo, mídias disponíveis, criação da locação e dos itens)
```

O roteiro [`sql/testes/teste_funcional_pixelrent_revisado_restore_e_principal.sql`](sql/testes/teste_funcional_pixelrent_revisado_restore_e_principal.sql)
exercita essas regras em 9 etapas e termina com `ROLLBACK`.

### 8.6 POLÍTICAS DE ACESSO

Seguindo o princípio do menor privilégio, os privilégios são concedidos a dois **grupos** sem *login*, `grp_admin` e `grp_atendente`,
e os usuários que conectam (`usr_admin_teste` e `usr_atendente_teste`, no ambiente da equipe) apenas herdam os privilégios do seu grupo.
Nenhum desses papéis é superusuário, e o *script* `00_roles_usuarios.sql` não define senhas. A aplicação abre a conexão com o usuário
do perfil do funcionário logado; assim, mesmo que uma verificação da aplicação falhe, o banco continua limitando o que a conexão pode
fazer. O Quadro 10 resume os privilégios nas tabelas.

Quadro 10: Privilégios dos grupos nas tabelas

|Tabelas|`grp_admin`|`grp_atendente`|
|-|-|-|
|`genero`, `plataforma`, `midia`, `midia_fisica`, `midia_digital`|Consulta, inclusão, alteração e exclusão|Só consulta|
|`jogo`, `cliente`|Consulta, inclusão, alteração e exclusão|Consulta, inclusão e alteração (não exclui)|
|`jogo_plataforma`|Consulta, inclusão, alteração e exclusão|Consulta e inclusão|
|`funcionario`, `locacao`, `item_locacao`|Consulta, inclusão, alteração e exclusão|Nenhum acesso direto|
|`auditoria_locacao`|Só consulta|Nenhum acesso|

Fonte: os autores (2026).

O administrador também tem `TRUNCATE`, `REFERENCES` e `TRIGGER` nas tabelas, pelo `GRANT ALL`; o `TRUNCATE` é tratado na proposta de ajuste ao fim desta seção.

O atendente registra locações e devoluções sem acesso às tabelas `locacao` e `item_locacao`: ele só tem `EXECUTE` nas duas
*procedures*, que validam as regras e gravam os dados, e consulta pelas quatro *views* operacionais. O faturamento e o catálogo
completo ficam restritos ao administrador. A matriz completa, com *views*, sequências, funções e as permissões da aplicação, está em
[**docs/politicas-de-acesso.md**](docs/politicas-de-acesso.md).

**Proposta de ajuste (não aplicada).** O `grp_admin` recebeu `GRANT ALL` nas tabelas, o que inclui o `TRUNCATE`. Como o `TRUNCATE` não
dispara *triggers* de linha, uma locação apagada assim não seria registrada na auditoria. O *script*
[`sql/migracao/03_proposta_permissoes_admin.sql`](sql/migracao/03_proposta_permissoes_admin.sql) revoga do administrador o `TRUNCATE`,
o `REFERENCES` e o `TRIGGER`, que a aplicação não usa, mantém o `DELETE`, que passa pela auditoria, e cria um grupo opcional
`grp_auditor`, só com leitura da auditoria. A proposta **não** foi aplicada a `pixelrent` nem a `pixelrent_restore`, porque mudar as
permissões do banco em uso depende de decisão da equipe. Ela é validada no GitHub Actions, num banco descartável: o *workflow* aplica o
*script*, confirma que o `TRUNCATE` passa a ser recusado e roda de novo os testes de escrita.

### 8.7 BACKUP E RESTAURAÇÃO

**Política implantada.** O *script* [`scripts/backup/backup_pixelrent.cmd`](scripts/backup/backup_pixelrent.cmd), agendado no Windows
para rodar todo dia às 23h, faz o *backup* completo do banco com o `pg_dump` em formato *custom*, salva os grupos e usuários sem as
senhas, confere o arquivo gerado com o `pg_restore -l`, apaga os *backups* com mais de 7 dias e registra o resultado num arquivo de
*log*. A senha não fica no *script*: o PostgreSQL a lê do arquivo `pgpass.conf`, que existe só no computador.

**Restauração testada.** Em 24/11/2026, um *backup* foi restaurado no notebook de um integrante, com a conferência da estrutura e
das permissões no banco restaurado. Em 26/11/2026, o *backup* de `pixelrent_restore` foi restaurado no banco
`pixelrent_restore_final_validacao`, e a conferência mostrou as mesmas quantidades de registros nas 12 tabelas, as *triggers*
habilitadas, as *procedures* instaladas, as *views* executando e as permissões preservadas.

**Ainda não implantado.** Uma cópia fora do computador do servidor, a cifragem dos arquivos, o teste periódico de restauração e o
arquivamento de WAL. Os procedimentos completos, com os comandos e as evidências, estão em
[**docs/backup-restore.md**](docs/backup-restore.md).

## 9 ENGENHARIA DE SOFTWARE I

Os diagramas foram feitos em PlantUML; cada um tem o arquivo-fonte `.puml` e as imagens `.png` e `.svg` em [`docs/diagramas/`](docs/diagramas/). Os
diagramas grandes foram divididos em partes (`_p1`, `_p2`…) para manter a leitura. O Quadro 11 relaciona os diagramas e os arquivos de cada um.

Quadro 11: Diagramas UML e arquivos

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
|Relacional e *views*|[06](docs/diagramas/06_der_pixelrent.png), [06b](docs/diagramas/06b_views_dependencias.png)|

Fonte: os autores (2026).

As subseções a seguir apresentam os principais diagramas.

### 9.1 CASOS DE USO

Diagrama 2: Casos de uso do Pixel Rent

![Casos de uso](docs/diagramas/01_casos_de_uso.png)

Fonte: os autores (2026).

O Diagrama 2 mostra os casos de uso de cada perfil de funcionário, de acordo com os requisitos da seção 3.1.

### 9.2 SEQUÊNCIA — REGISTRO DE LOCAÇÃO

Diagrama 3: Sequência do registro de locação

![Sequência do registro de locação](docs/diagramas/03_sequencia_registro_locacao.png)

Fonte: os autores (2026).

O Diagrama 3 mostra o caminho de uma locação, da tela até a *procedure* `sp_realizar_locacao`, que valida e grava a locação no banco.

### 9.3 ESTADOS — CICLO DE VIDA DA MÍDIA

Diagrama 4: Estados do ciclo de vida da mídia

![Estados da mídia](docs/diagramas/04_estados_ciclo_midia.png)

Fonte: os autores (2026).

Como mostra o Diagrama 4, a mídia alterna entre `DISPONIVEL` e `ALUGADA` e vai para `MANUTENCAO` quando é devolvida com defeito, voltando a `DISPONIVEL` quando o administrador a libera.

### 9.4 ATIVIDADES — PROCESSO DE LOCAÇÃO

Diagrama 5: Atividades do processo de locação

![Atividades da locação](docs/diagramas/05_atividades_processo_locacao.png)

Fonte: os autores (2026).

O Diagrama 5 mostra o fluxo da escolha do cliente e das mídias até a gravação da locação, com as validações de cliente ativo e de mídia disponível.

### 9.5 CLASSES

Diagrama 6: Classes do Pixel Rent, parte 1

![Diagrama de classes, parte 1](docs/diagramas/02_diagrama_de_classes_p1.png)

Fonte: os autores (2026).

Diagrama 7: Classes do Pixel Rent, parte 2

![Diagrama de classes, parte 2](docs/diagramas/02_diagrama_de_classes_p2.png)

Fonte: os autores (2026).

Os Diagramas 6 e 7 mostram as classes organizadas nas camadas descritas na seção 5; os diagramas detalhados por módulo estão no Quadro 11.

### 9.6 PLANEJAMENTO, DIVISÃO DE ATIVIDADES E VERSIONAMENTO

**Organização do trabalho.** A equipe não adotou uma metodologia formal de gestão durante o desenvolvimento. Não foram usados quadro
Kanban, GitHub Issues nem GitHub Projects, embora o README inicial, de 20/10/2026, previsse o GitHub Projects. O acompanhamento das
atividades foi informal, pelo grupo de WhatsApp da equipe: os integrantes compartilhavam o que tinham feito, perguntavam sobre o
andamento das tarefas e trocavam atualizações sobre o projeto.

Para documentar a organização real, as atividades foram reconstruídas **depois** da entrega técnica, em 27/11/2026, a partir do
histórico do Git, das datas dos arquivos, das evidências e do relato dos integrantes. O resultado está em
[docs/planejamento/quadro-retrospectivo.md](docs/planejamento/quadro-retrospectivo.md). Esse quadro Kanban, apresentado no Diagrama 8, é um registro
retrospectivo do estado do projeto em 27/11/2026, e não uma metodologia usada ao longo do desenvolvimento.

Diagrama 8: Quadro Kanban retrospectivo, reconstruído em 27/11/2026

![Quadro Kanban retrospectivo](docs/planejamento/kanban-retrospectivo.png)

Fonte: os autores (2026).

A partir de 28/11/2026, as tarefas finais (revisão, testes automáticos, *backup*, documentação, Pull Request e ensaio da apresentação)
passaram a ser planejadas e acompanhadas num quadro do **GitHub Projects**, com as colunas A fazer, Em andamento e Concluído, disponível
em [github.com/lipefsk?tab=projects](https://github.com/lipefsk?tab=projects).

**Divisão de atividades por área.** Não há registro de uma divisão formal de tarefas no início do projeto. Segundo a equipe, as
atividades se organizaram por área, de forma colaborativa. A descrição do Quadro 12 foi revisada e confirmada pela equipe em 27/11/2026
e, com os acréscimos marcados com (29/11), confirmada novamente em 29/11/2026. Em 01/12/2026, a equipe corrigiu o quadro: Tainá Regina da
Rocha Fraga, que constava como integrante, deixou a equipe e não participou do desenvolvimento. As contribuições antes atribuídas a ela
foram feitas por Davi e João, com Luís, e passaram a constar em nome deles (marcadas com 01/12).

Quadro 12: Participação dos integrantes

| Integrante | Contribuição (relato da equipe) |
|---|---|
| Davi Wiliam Da Rosa | Criação do repositório, elaboração dos diagramas UML iniciais e colaboração na documentação do projeto; conferência final dos diagramas (29/11); colaboração na programação e conferência da versão final (01/12) |
| João Carlos Andreolla | Colaboração nas atividades de Banco de Dados; colaboração na programação (29/11); responsável pela produção da apresentação do trabalho (29/11); colaboração na documentação e conferência da versão final (01/12) |
| Luís Felipe Schuck Klunk | Modelagem original do banco; execução, em 26/11, das consultas dos relatórios, do teste funcional, do *backup*, da restauração e das conferências; integração, consolidação e versionamento; elaboração e organização da documentação; preparação dos pacotes de atualização de 21 e 22/11, com auxílio de IA, e sua revisão e aplicação no projeto; revisão final de 28 e 29/11 (Quadro 13) |

Fonte: os autores (2026).

**Colaboração entre os integrantes.** Segundo a equipe, o trabalho foi coletivo: a programação contou com Davi, João e Luís, o banco
de dados com João e Luís, e a documentação com Davi, João e Luís. Luís também reuniu e integrou o trabalho no repositório. As áreas não
foram divididas em tarefas individuais registradas. Só algumas atividades têm responsável indicado pela equipe: a elaboração dos
diagramas UML iniciais e a conferência final dos diagramas (Davi), a produção da apresentação (João) e, no banco de dados, a modelagem
original e as atividades técnicas de 26/11 (Luís). As demais contribuições aparecem por área, e não como autoria exclusiva de cada
tarefa.

**Reorganização durante o desenvolvimento.** As datas dos registros mostram esta sequência, resumida no Diagrama 9:

1. **Banco de dados primeiro:** o *dump* do banco original, modelado por Luís segundo a equipe, foi compartilhado em 17/11 e recebeu
   ajustes em 18/11.
2. **Aplicação Java:** começou em 20/11, com a estrutura do projeto e a conexão JDBC.
3. **Mudança para web:** em 21/11, a autenticação foi feita numa interface Swing e, no mesmo dia, a aplicação passou a usar Spring Boot.
4. **Módulos web:** entre 22 e 23/11 foram concluídos os módulos web, os relatórios, a auditoria e os *scripts* de instalação.
5. **Validação e documentação:** de 24 a 27/11 foram feitos a instalação em outro computador, a revisão do código, o *build* com 121 testes,
   o *backup* e a restauração do banco, as telas e o JavaDoc.
6. **Revisão final:** em 28 e 29/11, a revisão descrita no Quadro 13.

Os diagramas UML de outubro foram refeitos a partir do código final; as versões anteriores estão em
[`docs/historico/diagramas_anteriores/`](docs/historico/diagramas_anteriores/).

Diagrama 9: Linha do tempo das atividades até 27/11/2026

![Linha do tempo do projeto](docs/planejamento/linha-do-tempo.png)

Fonte: os autores (2026).

**Uso do Git e do GitHub.** O código está no [GitHub](https://github.com/daviwiliamdarosadevpleno-ops/pixel-rent). Os *commits* de 20/10
são de Davi, que criou o repositório e enviou os primeiros diagramas. A implementação web foi desenvolvida na *branch*
`feature/migracao-web`, com *commits* de Luís de 16 a 23/11 (o último é `47ecb0b`). As alterações feitas depois de 23/11 (código
revisado, testes, *scripts*, diagramas, documentação, telas e evidências) foram versionadas em sete *commits*, o último em 27/11 às 21:32
(`f70ff36`), e a `main` passou a conter a versão web, num histórico linear, sem *commits* de *merge*. Segundo a equipe, o versionamento
foi centralizado em Luís.

A revisão final foi feita na *branch* `revisao/final`, em um *commit* por etapa, para ser integrada à `main` por Pull Request revisado pela equipe.
Uma primeira versão dessa revisão, enviada em 28/11, foi desfeita com a autorização da equipe (a `main` voltou ao *commit* `f70ff36`), e
a revisão foi refeita etapa por etapa, conforme o Quadro 13.

Quadro 13: Etapas da revisão final

| Etapa | O que mudou |
|---|---|
| 1 | Formatação do README e *links* para as pastas do repositório |
| 2 e 3 | Comando do primeiro administrador sem depender do `.class` e idioma fixo em português (valores em R$) |
| 4 | JavaDoc nos 20 métodos `@Bean` (356 de 356) e aviso de exclusão de mídia |
| 5 | Teste das rotas por perfil (`RotasPorPerfilIT`), de 121 para 135 testes |
| 6 | Testes automáticos no GitHub Actions |
| 7 | Backup automático diário com retenção de 7 dias |
| 8 | Proposta de permissões do `grp_admin`, validada no GitHub Actions e não aplicada aos bancos da equipe |
| 9 | Visual mais leve, só com CSS, sem mudar a estrutura das telas |
| 10 | Este artigo: Resumo, Introdução, Conclusão, Abstract, Referências e Anexo A |

Fonte: os autores (2026).

Cada etapa foi aplicada por Luís depois de conferir as mudanças (`git diff`) e de rodar os testes.

**Limitação do histórico de *commits*.** O histórico do Git não é um registro completo da participação individual: um *commit* mostra quem
enviou as alterações ao repositório, não quem as produziu. Segundo a equipe, contribuições de outros integrantes em programação e banco
de dados chegaram ao repositório pelos *commits* de Luís, sem registro de coautoria; o Git não comprova nem contradiz esse relato. Além
disso, parte do código foi registrada em lote (5 *commits* em 16 minutos em 23/11).

**Uso de ferramentas de IA.** A equipe usou ferramentas de IA como apoio, e a autoria e a responsabilidade pelo que entrou no projeto
são da equipe:

- **Documentação e artigo:** Claude e ChatGPT, para escrita e redação, revisão gramatical e de estilo, e apoio na interpretação e
  análise de materiais técnicos do projeto (diagramas UML, estrutura do banco de dados, consultas SQL, testes e organização das
  evidências).
- **Desenvolvimento até 27/11:** apoio do Claude na revisão e correção do código de Programação II, na reconstrução dos diagramas UML e
  na redação dos documentos técnicos do banco de dados, com as correções validadas pela equipe com *build* e 121 testes automatizados. Os
  pacotes de atualização de 21 e 22/11 foram preparados por Luís com auxílio de IA, e revisados e aplicados por ele no projeto. O quadro
  retrospectivo também foi elaborado com apoio de IA, a partir dos registros do projeto e do relato da equipe.
- **Revisão final (28 e 29/11):** as etapas 1 a 10 foram preparadas com apoio do Claude; Luís revisou, testou e aplicou cada uma.

Esse uso está declarado no [Anexo A](#anexo-a--declaração-de-uso-de-inteligência-artificial).

## 10 PROGRAMAÇÃO II

A aplicação foi escrita em Java 21, organizada nas camadas descritas na seção 5 (controladores, *services*, DAOs e modelos), com os
conceitos de orientação a objetos aplicados como resumido a seguir.

* **Persistência:** JDBC puro sobre PostgreSQL, com DAOs por entidade, transações explícitas e as operações de locação delegadas às
*procedures*.
* **Encapsulamento:** atributos privados, validação nos services e objetos de sessão imutáveis, sem senha nem *hash*.

* **Herança:** `CatalogoNomeDao` e `CatalogoNomeService` reaproveitados pelos cadastros de gênero e plataforma; hierarquia de exceções a
partir de `PixelRentException` (`AcessoNegadoException`, `DadosInvalidosException`, `FalhaTecnicaException`, `ConfiguracaoException`).

* **Polimorfismo:** a interface selada `DetalheMidia`, implementada por `MidiaFisica` e `MidiaDigital`; `AutenticacaoWebProvider`
implementando `AuthenticationProvider` do Spring Security.

  O trecho a seguir mostra a interface selada e uma das implementações. Como só existem os dois tipos, o compilador verifica um
  `switch` sobre `DetalheMidia`, e cada tipo responde à sua maneira ao método `identificacao()`:

  ```java
  public sealed interface DetalheMidia permits MidiaFisica, MidiaDigital {
      String tipo();
      String identificacao();
  }

  public record MidiaFisica(String codigoBarras, String estadoConservacao) implements DetalheMidia {
      public static final String TIPO = "FISICA";

      @Override
      public String tipo() { return TIPO; }

      @Override
      public String identificacao() { return codigoBarras; }   // na MidiaDigital, devolve o código da licença
  }
  ```

* **Recursos adicionais:** interface web com perfis de acesso, auditoria consultável, relatórios, tela de manutenção, tratamento amigável de
conflitos de concorrência e testes automatizados.

* **Testes automatizados:** 135 testes (92 unitários e 43 de integração, incluindo as rotas web por perfil), executados também no
GitHub Actions a cada envio de código (seção 7).

* **JavaDoc:** seguindo as convenções da ferramenta (Oracle, [2026]), há comentários JavaDoc em **356 de 356** itens públicos. Os
**20** métodos de fábrica `@Bean` da `ConfiguracaoDependenciasWeb`, que antes não tinham documentação, foram documentados na revisão
final. Não entram nessa contagem **57** getters e setters triviais, que não têm comentário. A geração do HTML foi executada com
sucesso, conforme registrado na seção 7.

## 11 TELAS DO SISTEMA

As capturas a seguir apresentam as principais funcionalidades implementadas na interface web do Pixel Rent. Os arquivos originais estão disponíveis em [`docs/telas/`](docs/telas/).
As Figuras 1 a 17 foram capturadas antes do ajuste visual da revisão final; a Figura 18 mostra o visual atual, que muda só a aparência,
sem alterar o conteúdo nem a posição dos elementos.

### 11.1 PAINÉIS E PERFIS DE ACESSO

Figura 1: Painel principal do perfil atendente

![Painel principal do atendente](docs/telas/08_painel_principal_atendente.jpg)

Fonte: os autores (2026).

Figura 2: Captura complementar do painel do atendente

![Painel complementar do atendente](docs/telas/Painel%20Atendente.png)

Fonte: os autores (2026).

Figura 3: Painel principal do administrador

![Painel principal do administrador](docs/telas/09_painel_principal_administrador_parte_1.jpg)

Fonte: os autores (2026).

Figura 4: Operações e relatórios disponíveis ao administrador

![Continuação do painel do administrador](docs/telas/10_painel_principal_administrador_parte_2.png)

Fonte: os autores (2026).

Figura 5: Captura complementar do painel do administrador

![Painel complementar do administrador](docs/telas/Painel%20Administrador.png)

Fonte: os autores (2026).

Figura 6: Cadastro de funcionários e definição de perfis

![Gerenciamento de funcionários](docs/telas/03_funcionarios_contas_e_perfis.jpg)

Fonte: os autores (2026).

As Figuras 1 a 6 mostram que cada perfil vê no painel e no menu só as funções a que tem acesso.

### 11.2 CADASTROS E CATÁLOGO

Figura 7: Pesquisa e gerenciamento de clientes

![Gerenciamento de clientes](docs/telas/07_clientes_cadastro_e_consulta.jpg)

Fonte: os autores (2026).

Figura 8: Cadastro e consulta de jogos

![Catálogo de jogos](docs/telas/05_jogos_catalogo.jpg)

Fonte: os autores (2026).

Figura 9: Cadastro e consulta de plataformas

![Plataformas](docs/telas/06_plataformas_catalogo.jpg)

Fonte: os autores (2026).

Figura 10: Gerenciamento de mídias físicas e digitais

![Mídias](docs/telas/04_midias_cadastro_e_disponibilidade.jpg)

Fonte: os autores (2026).

Os cadastros seguem um padrão comum, com lista, pesquisa e ações de edição.

### 11.3 OPERAÇÕES DE LOCAÇÃO E DEVOLUÇÃO

Figura 11: Registro e acompanhamento de locações

![Locações](docs/telas/02_locacoes_registro_e_acompanhamento.jpg)

Fonte: os autores (2026).

Figura 12: Confirmação de devolução, cálculo de multa e encaminhamento para manutenção

![Devoluções](docs/telas/14_devolucoes_confirmacao_manutencao.jpg)

Fonte: os autores (2026).

A devolução é registrada por item, e o cálculo da multa e o envio para manutenção são feitos pela *procedure* `sp_registrar_devolucao`.

### 11.4 CONSULTAS, AUDITORIA E RELATÓRIOS

Figura 13: Consulta de disponibilidade, atrasos e histórico de locações

![Consultas](docs/telas/01_consultas_disponibilidade_atrasos_historico.jpg)

Fonte: os autores (2026).

Figura 14: Histórico de operações de locação

![Auditoria](docs/telas/11_auditoria_historico_operacoes_locacao.jpg)

Fonte: os autores (2026).

Figura 15: Relatório de faturamento mensal

![Faturamento mensal](docs/telas/12_relatorio_faturamento_mensal.jpg)

Fonte: os autores (2026).

Figura 16: Classificação dos jogos mais alugados

![Jogos mais alugados](docs/telas/13_relatorio_jogos_mais_alugados.jpg)

Fonte: os autores (2026).

As consultas e os relatórios usam as *views* descritas na seção 8.4, e a auditoria lê a tabela `auditoria_locacao`.

### 11.5 TRATAMENTO DE FALHAS

Figura 17: Tratamento de conflito de locação duplicada (SQLSTATE 23505)

![Tratamento do erro 23505](docs/telas/Tratamento%2023505.png)

Fonte: os autores (2026).

Em vez de um erro técnico, o usuário recebe um aviso claro quando duas operações tentam locar a mesma mídia ao mesmo tempo (RNF05).

### 11.6 VISUAL ATUAL

Figura 18: Painel principal do administrador com o visual atual: menu claro, item da tela aberta em destaque e cartões arredondados

![Painel principal do administrador com o visual atual](docs/telas/18_painel_administrador_visual_atual.png)

Fonte: os autores (2026).

O ajuste visual foi feito só com CSS e JavaScript próprios, sobre o Tabler, na Etapa 9 da revisão final (Quadro 13).

## 12 EVIDÊNCIAS

O Quadro 14 relaciona as pastas e os registros de evidências.

Quadro 14: Evidências do projeto

|Pasta|Conteúdo|
|-|-|
|[`docs/Evidencias/Programação II/`](docs/Evidencias/Programa%C3%A7%C3%A3o%20II/)|Builds Maven, geração JavaDoc, tratamento do erro 23505 e telas do sistema|
|[`docs/Evidencias/Banco_de_Dados_II/`](docs/Evidencias/Banco_de_Dados_II/)|Consultas dos relatórios, *triggers*, *procedures*, permissões, teste funcional, *backup* e restauração|
|[`docs/Evidencias/Validacao_notebook/`](docs/Evidencias/Validacao_notebook/)|Instalação e testes em outra máquina|
|[`docs/planejamento/`](docs/planejamento/)|Quadro retrospectivo, Kanban, linha do tempo e perguntas para a apresentação|
|[Aba Actions](https://github.com/daviwiliamdarosadevpleno-ops/pixel-rent/actions)|Execuções automáticas dos 135 testes e da validação da proposta de permissões|

Fonte: os autores (2026).

Essas evidências registram as execuções descritas nas seções 7 e 8.

## 13 CONCLUSÃO

O trabalho resultou no Pixel Rent, um sistema web de locação de jogos que integra os conteúdos das três disciplinas: a aplicação em
Java com Spring Boot e orientação a objetos (Programação II), a modelagem e a documentação em UML (Engenharia de Software I) e um banco
PostgreSQL que concentra as regras críticas em *procedures*, *triggers*, *views* e políticas de acesso (Banco de Dados II). Ao final, o
sistema tem 135 testes automatizados aprovados, que também rodam no GitHub Actions a cada envio de código, além de *backup* diário com
retenção e documentação técnica do banco.

**Aprendizados.** A equipe aprendeu a lidar melhor com prazos, a manter a atenção e o foco no trabalho e a colaborar: sempre que alguém
precisava de ajuda, os outros integrantes se dispunham a ajudar. Mesmo sem um quadro Kanban ou o GitHub Projects desde o início, o grupo
de WhatsApp manteve todos informados sobre o que estava a fazer, pendente e concluído. Por mais complexo que tenha sido o trabalho, a
colaboração de todos tornou o processo mais tranquilo. No aspecto técnico, o projeto mostrou na prática a vantagem de proteger as
regras de negócio em mais de uma camada (aplicação e banco) e de validar o sistema com testes automatizados, em vez de depender só de
conferências manuais.

**Dificuldades.** A maior dificuldade foi alinhar os conteúdos das três disciplinas, de modo que o código, os diagramas e o banco de
dados se encaixassem sem divergências. Essa dificuldade ficou mais visível com a mudança da interface Swing para a web, no meio do
desenvolvimento: os diagramas UML feitos no início precisaram ser refeitos a partir do código final. Outra dificuldade foi manter o
histórico do Git fiel ao trabalho: como o versionamento ficou concentrado em um integrante e parte do código foi registrada em lote, o
histórico de *commits* não mostra a participação de cada um.

**O que faríamos diferente.** A equipe usaria um quadro Kanban ou o GitHub Projects desde o início. A comunicação informal funcionou,
mas uma ferramenta de planejamento daria uma organização melhor. Por isso, o GitHub Projects passou a ser usado na reta final, para
acompanhar as pendências. Também faria *commits* menores e mais frequentes, feitos por cada integrante, com uma *branch* por funcionalidade
e Pull Requests revisados pelo grupo. Assim, o histórico mostraria quem fez cada parte. Por fim, ligaria os testes automáticos no GitHub
desde o começo, e não só no fim, para descobrir erros assim que aparecessem.

**Próximos passos.** Para uma próxima versão, ficam: aplicar no banco em uso a proposta de permissões validada (retirar o `TRUNCATE`
do administrador), guardar uma cópia do *backup* fora do computador do servidor e testar a restauração periodicamente.

## Abstract

**Pixel Rent: an integrated web system for game rental management**

This paper describes the development of Pixel Rent, a web system for managing a game rental store with physical and digital media,
built as the integrated final project of the Programming II, Software Engineering I and Database II courses of the Computer Science
program at Unoesc. The problem addressed is the control of rentals, returns, late fees and media maintenance, with different access
levels for clerks and administrators. The goal was to build an application that integrated the contents of the three courses. The
methodology combined the design of a relational database in PostgreSQL, with the critical rules implemented in stored procedures,
triggers and views, the modeling of the system in UML and the implementation in Java with Spring Boot, JDBC and Spring Security,
validated by automated tests. As a result, the system meets the specified requirements, with access control in three layers, auditing
of rentals, management reports, 135 automated tests that also run on GitHub Actions and a daily backup policy. The team concluded that
integrating the courses required aligning code, diagrams and database, and that using a planning tool from the beginning would have
improved the team's organization.

**Keywords:** Game rental. Spring Boot. PostgreSQL. UML. Access control.

## REFERÊNCIAS

GITHUB. **GitHub Actions documentation**. [S. l.]: GitHub, [2026]. Disponível em: https://docs.github.com/en/actions. Acesso em: 29 nov.
2026.

ORACLE. **How to write doc comments for the Javadoc tool**. [S. l.]: Oracle, [2026]. Disponível em:
https://www.oracle.com/technical-resources/articles/java/javadoc-tool.html. Acesso em: 29 nov. 2026.

POSTGRESQL GLOBAL DEVELOPMENT GROUP. **PostgreSQL 18 documentation**. [S. l.]: PostgreSQL Global Development Group, [2026]. Disponível
em: https://www.postgresql.org/docs/18/. Acesso em: 29 nov. 2026.

ROVER, Ardinete; MELLO, Regina Oneda. **Normas da ABNT**: orientações para a produção científica. 2. ed. Joaçaba: Editora Unoesc, 2024.

SPRING. **Spring Boot reference documentation**. [S. l.]: Broadcom, [2026]. Disponível em: https://docs.spring.io/spring-boot/.
Acesso em: 29 nov. 2026.

TREVISOL, Joviles Vitório. **Diretrizes para a elaboração de artigos científicos**. Joaçaba: Ed. Unoesc, 2009.

## ANEXO A — DECLARAÇÃO DE USO DE INTELIGÊNCIA ARTIFICIAL

### 1. IAs UTILIZADAS PARA A CONSTRUÇÃO DO ARTIGO

|Marcação|IA|
|-|-|
|☐|Gemini|
|☑|Claude|
|☑|ChatGPT|
|☐|DeepSeek|
|☐|Grok|
|☐|Outras|

### 2. USOS DE IA NO ARTIGO

|Marcação|Uso|Categoria|Descrição|
|-|-|-|-|
|☐|Concepção|Geração de ideias|Utilizei IA para sugerir ou gerar o tema central|
|☐|Concepção|Refinamento do tema|Utilizei IA para aprimorar, delimitar ou aprofundar a ideia inicial da pesquisa|
|☑|Revisão da literatura|Levantamento bibliográfico|Utilizei IA para identificar referências, autores ou obras relevantes para a área (as documentações oficiais citadas nas Referências)|
|☐|Revisão da literatura|Síntese de literatura|Utilizei IA para resumir ou sintetizar artigos, livros ou textos científicos|
|☐|Revisão da literatura|Fichamento/análise de textos|Utilizei IA para analisar, comentar ou extrair informações de obras lidas|
|☑|Escrita e revisão|Escrita e redação|Utilizei IA para redigir partes do texto, incluindo introdução, análise ou conclusão|
|☑|Escrita e revisão|Revisão gramatical ou de estilo|Utilizei IA para corrigir gramática, ortografia, pontuação ou estilo de escrita|
|☑|Escrita e revisão|Tradução|Utilizei IA para traduzir textos, resumos ou trechos de outra língua para o português (o Abstract foi traduzido do Resumo com apoio de IA)|
|☑|Escrita e revisão|Formatação e normas|Utilizei IA para adequar o texto às normas acadêmicas (ex.: ABNT) ou à formatação exigida (formatação das Referências)|
|☑|Outros|Outro uso não listado|Ver a descrição a seguir|

**Outro uso não listado.** Apoio na interpretação e análise de materiais técnicos do projeto para a elaboração da documentação,
incluindo diagramas UML, estrutura do banco de dados, consultas SQL, testes e organização das evidências. Na revisão final, de 28 e
29/11/2026, as etapas 1 a 10 (seção 9.6) foram preparadas com apoio do Claude; Luís Felipe Schuck Klunk revisou, testou e aplicou cada
uma no projeto. Em todos os casos, a IA foi ferramenta de apoio; a autoria e a responsabilidade pelo conteúdo são da equipe.

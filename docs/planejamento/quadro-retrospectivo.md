# Quadro Kanban retrospectivo — Pixel Rent

> **Correção (01/12/2026).** Tainá Regina da Rocha Fraga, que constava como integrante, deixou a equipe e não participou do
> desenvolvimento. As contribuições antes atribuídas a ela (programação, documentação e conferência da versão final) foram feitas por
> Davi e João, com Luís, e passaram a constar em nome deles. A confirmação de 27/11 registrada em nome dela foi retirada.

> **Nota de atualização (29/11/2026).** Este documento registra o estado do projeto em 27/11/2026, antes do commit `f70ff36`
> (27/11, 21:32), que levou a versão web para a `main`, e antes da revisão final de 28 e 29/11 (de 121 para 135 testes, GitHub
> Actions, backup automático e outras mudanças). O estado atual está na seção 9.6 do README.

**Trabalho Final Integrado de Programação II, Engenharia de Software I e Banco de Dados II — Equipe Erro404**  
**Período reconstruído:** 01/11/2026 a 27/11/2026 · **Reconstrução elaborada em:** 27/11/2026 · **Branch analisada:** `feature/migracao-web`  
**Situação:** versão final da reconstrução; participação revisada e confirmada pela equipe em 27/11/2026 e corrigida em 01/12/2026 (seção 10.1); sem pendências obrigatórias

> **Leia antes.** Este documento é uma **reconstrução retrospectiva**, feita em 27/11/2026, das atividades do projeto. A equipe
> **não usou** quadro Kanban, GitHub Issues nem GitHub Projects durante o desenvolvimento, e não adotou uma metodologia formal de gestão.
> Segundo a equipe, o acompanhamento foi informal, pelo grupo de WhatsApp (seção 7). O README de 20/10/2026 previa o uso do GitHub
> Projects, mas o recurso não foi usado. O quadro foi montado a partir do histórico do Git, das datas dos arquivos, do
> conteúdo das evidências e do relato da equipe, confirmado pela equipe. Ele organiza o que aconteceu e **não representa reuniões, sprints nem cerimônias**.
> Evidências documentais e relatos da equipe aparecem sempre separados; quando nenhum dos dois identifica a autoria, o campo indica
> "sem registro de autoria". Este documento foi elaborado com apoio de um assistente de IA (Claude), a partir desses registros e do
> relato; o uso de IA **durante o desenvolvimento** do projeto é tratado à parte, na seção 8.

### Legenda de confiabilidade

| Marca | Significado | Exemplo |
|---|---|---|
| **[C]** Comprovado | Data registrada no Git ou dentro do próprio conteúdo do arquivo | Commit `fb72da9`; "Finished at" de um build Maven; cabeçalho de um dump |
| **[I]** Indício | Data de modificação do arquivo ou metadados de documento (autor no Word, por exemplo) | `README-INSTALACAO.md` modificado em 22/11 10:34 |
| **[R]** Reconstrução | Inferência por dependência entre atividades, sem data própria | O banco original existia antes de ser exportado em 17/11 |
| **[E]** Relato da equipe | Informação dada por um integrante e confirmada pela equipe em 27/11/2026 (corrigida em 01/12/2026); continua sem registro em arquivo ou commit | "João colaborou nas atividades de Banco de Dados" |
| **[?]** Sem registro | Informação que não consta nos arquivos nem no relato da equipe | Colunas "A fazer" e "Em andamento" nos retratos da seção 4 |

Datas de modificação **[I]** mostram quando o arquivo foi alterado pela última vez na máquina de onde veio a cópia analisada. Elas
indicam que o trabalho existia naquela data, mas não quando começou nem quem o fez. Os commits de outubro foram registrados no fuso
+01:00; os horários abaixo foram mantidos como aparecem no Git.

---

## 1. Fontes analisadas

| Fonte | Conteúdo usado |
|---|---|
| Histórico Git (`git log --all`, clone do repositório público) | 24 commits: 8 de Davi Wiliam Da Rosa (20/10), 2 de "Luís Klunk" (16/11) e 14 de "lipefsk" (20 a 23/11). Os dois últimos nomes usam o mesmo e-mail de Luís Felipe Schuck Klunk |
| Branches | `main` termina em `4aee816` (21/11). O trabalho web está em `feature/migracao-web`, cujo último commit é `47ecb0b` (23/11 20:30). A branch não foi integrada à `main` |
| Árvore de trabalho (cópia "Pixel_Rent – Copia revisao 1") | Em relação ao último commit: **34 itens novos, 93 arquivos modificados e 1 removido**, ainda não versionados na cópia analisada |
| Conteúdo e metadados das evidências | Datas internas (builds, dumps, identificadores de execução) e autor dos documentos Word/PDF |
| Arquivos de instrução na raiz | `LEIA-ME*.txt`, `INSTRUCOES_APLICAR_ETAPA2.txt`, `README-INSTALACAO.md`, `pixelrent-log.txt` |

Segundo a equipe, GitHub Issues e GitHub Projects não foram usados. Não foram identificados commits de merge no histórico analisado.
Essa constatação, isoladamente, não permite afirmar se houve ou não integração de pull requests por outros métodos (por exemplo,
*squash and merge* ou *rebase and merge*, que não necessariamente geram commit de merge).

---

## 2. Linha do tempo

O repositório e os primeiros diagramas são de 20/10, antes do período; aparecem na tabela 2.1.

Versão em imagem: [linha-do-tempo.png](linha-do-tempo.png).

```mermaid
gantt
    title Pixel Rent — atividades registradas (reconstrução retrospectiva de 27/11/2026)
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    todayMarker off

    section Marcos
    Início da reconstrução                         :milestone, m1, 2026-11-01, 0d
    Último commit (23/11)                          :milestone, m2, 2026-11-23, 0d
    Data de referência                             :milestone, m3, 2026-11-27, 0d

    section Sem registros
    Nenhum commit ou arquivo datado                :crit, gap, 2026-11-01, 2026-11-16

    section Banco de Dados II
    Dump do banco original compartilhado           :milestone, bd1, 2026-11-17, 0d
    Ajustes e teste funcional revisado             :bd2, 2026-11-18, 1d
    Dump da estrutura e correção do search_path    :bd3, 2026-11-20, 1d
    Scripts de instalação e admin inicial          :bd4, 2026-11-22, 2d
    Validação em outro computador                  :bd5, 2026-11-24, 1d
    Consultas, teste funcional, backup e restauração :bd6, 2026-11-26, 1d

    section Programação II
    Estrutura Java e JDBC                          :p1, 2026-11-20, 1d
    Autenticação (versão Swing)                    :p2, 2026-11-21, 1d
    Migração para web (Spring Boot)                :p3, 2026-11-21, 1d
    Módulos web, Tabler, relatórios, auditoria     :p4, 2026-11-22, 2d
    Revisão do código e testes (não commitada)     :p5, 2026-11-24, 2d
    Build com 121 testes                           :p6, 2026-11-25, 1d
    Geração do JavaDoc                             :p7, 2026-11-27, 1d

    section Engenharia de Software I
    Reconstrução dos diagramas a partir do código  :e2, 2026-11-24, 1d
    Diagramas finais e ajuste do DER               :e3, 2026-11-25, 2d

    section Documentação e entrega
    Atualização dos integrantes no README          :d0, 2026-11-16, 1d
    Dicionário, políticas, backup e telas          :d1, 2026-11-26, 1d
    README final e evidências de JavaDoc           :d2, 2026-11-27, 1d
```

### 2.1 Cronologia detalhada

| Data | Hora | Atividade | Disciplina | Fonte | Conf. |
|---|---|---|---|---|---|
| 20/10 | 20:02–20:53 (+01:00) | Repositório criado, README com seções por disciplina e 5 diagramas UML em PNG | ESI | Commits `2446324` a `60145f3` (Davi) | [C] |
| 01/11 | — | **Marco inicial da reconstrução.** Não há commit nem arquivo datado neste dia | — | — | [R] |
| 01/11 a 15/11 | — | Nenhum commit ou arquivo datado. Segundo a equipe, o acompanhamento do projeto era informal, pelo WhatsApp (seção 7); as atividades desse período não estão detalhadas neste documento | — | — | [?] / [E] |
| 16/11 | 19:59 | Integrantes atualizados no README (inclusão de Tainá; ordem alfabética) | Doc. | `2106004`, `55cfc6a` (Luís Klunk) | [C] |
| 17/11 | — | Dump do banco original **compartilhado**; o script de ajustes declara ser "baseado no dump compartilhado em 17/11/2026" | BDII | Cabeçalho de `sql/migracao/ajustes_banco_pixelrent_migracao.sql` | [C] |
| 17/11 | 22:16 | Script de auditoria de integridade | BDII | `sql/testes/auditoria_integridade_pixel_rent.sql` | [I] |
| 18/11 | 16:00–16:29 | Ajustes consolidados do banco (6 seções) e teste funcional revisado | BDII | Arquivos em `sql/migracao/` e `sql/testes/` | [I] |
| 20/11 | 19:28 | Modelo de configuração `pixelrent.properties.example` | PII | Arquivo | [I] |
| 20/11 | 21:34 | Estrutura Java, configuração e conexão JDBC por perfil, com testes | PII | `fb72da9` | [C] |
| 20/11 | 21:56–22:02 | Dump da estrutura completa e versionamento dos scripts SQL | BDII | Cabeçalho do dump; `0db2798` | [C] |
| 20/11 | 23:55 | Correção de segurança do `search_path` da procedure de locação | BDII | `ccd253c` | [C] |
| 21/11 | 00:54 | Autenticação e sessão por perfil na interface **Swing** (Etapa 2) | PII | `4aee816`; `docs/ETAPA_2_AUTENTICACAO.md` | [C] |
| 21/11 | 16:19–17:28 | **Migração para web:** Spring Boot, estrutura web, login integrado ao PostgreSQL, painel e permissões por rota | PII | `3dc2519`, `39a341c`, `c0bda3b`, `09a5c15`, `61a1bf4` | [C] |
| 22/11 | 09:21–11:51 | Tela de login com Tabler, correção do carregamento do Tabler, gêneros e plataformas, relatórios, auditoria e funcionários | PII | `LEIA-ME*.txt` | [I] |
| 22/11 | 10:48 | Aplicação executada com `spring-boot:run` | PII | `pixelrent-log.txt` | [I] |
| 22/11 | 22:55–23:26 | Scripts de instalação (papéis, grants das views, dados iniciais) e utilitário do administrador inicial | BDII | Arquivos em `sql/instalacao/` e `scripts/` | [I] |
| 23/11 | 20:14–20:30 | Versionamento de instalação, modelos, DAOs, services, controllers, templates e testes de integração: **5 commits em 16 minutos** | PII / BDII | `1c2bc70`, `69a95dc`, `a25932b`, `af01c56`, `47ecb0b` | [C] |
| 24/11 | 19:27 | Backup da instalação de validação (PostgreSQL 18.7) em outro computador | BDII | `Inventario_Backup_PixelRent.txt` | [C] |
| 24/11 | 19:32–20:31 | Restauração, cópia dos papéis (`--globals-only`) e 22 testes de integração no notebook; documentos de evidência | BDII / PII | `Evidencia_Restauracao_e_Backup_de_Roles.pdf`, `Validacao_notebook/` | [C] |
| 24/11 | 23:01–23:30 | Reconstrução dos diagramas UML a partir do código e do SQL | ESI | Pasta "Revisão diagramas claude" | [I] |
| 24 e 25/11 | — | Revisão e correção do código (tratamento do 23505, novas classes, testes unitários e de escrita, JavaDoc) | PII | Árvore de trabalho; `REVISAO_FINAL_DIAGRAMAS_v2.md` | [I] |
| 25/11 | 19:11 | Build com o comando padrão: 29 testes de integração, 7 ignorados (escrita) | PII | `Evidencia_Build_Maven_Testes_Unitarios_e_Integracao_Leitura.pdf` | [C] |
| 25/11 | 19:29–19:35 | Capturas do tratamento do 23505 e dos painéis por perfil | PII | `docs/Telas/` | [I] |
| 25/11 | 21:31 | Diagramas finais (20 fontes PlantUML), relatório de conferência | ESI | `docs/diagramas/` | [I] |
| 25/11 | 23:14 | Build com testes de escrita em `pixelrent_web_test`: **121 testes, 0 falhas** | PII | `Evidencia_Build_Maven_Repositorio_Oficial.pdf` | [C] |
| 26/11 | 17:32 | Teste funcional de 9 etapas concluído | BDII | Identificador `20261126173233185` | [C] |
| 26/11 | 17:45–17:59 | Sete consultas dos relatórios, procedures e triggers conferidos | BDII | `sql/relatorios/`, capturas 01 a 07 | [I] |
| 26/11 | 18:01–18:22 | Backup final, restauração em `pixelrent_restore_final_validacao` e conferências | BDII | `Inventario_Backup_Restore_20261126.txt` e capturas | [C] |
| 26/11 | 18:47 | Ajuste do diagrama relacional | ESI / BDII | `06_der_pixelrent.puml` | [I] |
| 26/11 | 20:05–20:26 | Dicionário de dados, políticas de acesso e backup/restauração | Doc. | `docs/*.md` | [I] |
| 26/11 | 22:02–22:30 | 14 capturas organizadas e documentos de telas | PII / Doc. | `docs/Telas/`, `.docx` de evidências | [I] |
| 27/11 | 17:09–17:19 | `mvn javadoc:javadoc` com BUILD SUCCESS e captura dos arquivos gerados | PII | `Evidencia_Geracao_JavaDoc.txt` | [C] |
| 27/11 | 17:31 | README atualizado com URL, telas e JavaDoc | Doc. | `README.md` | [I] |

---

## 3. Quadro em 27/11/2026

> **Reconstrução retrospectiva.** Os cartões abaixo representam o **estado do projeto em 27/11/2026**, deduzido dos commits, arquivos e
> evidências. Não são registros de acompanhamento feitos durante o desenvolvimento: no período, a equipe não usou quadro de tarefas, e o
> acompanhamento foi informal, pelo WhatsApp (seção 7).

![Quadro Kanban retrospectivo — estado em 27/11/2026](kanban-retrospectivo.png)

*Figura 1 — Quadro Kanban retrospectivo, estado em 27/11/2026. Fonte: reconstrução a partir do histórico Git e das evidências do
repositório. A figura mostra só número, título, disciplina e datas; a participação está nas tabelas abaixo e na seção 5.*

Os cartões estão agrupados nas quatro colunas. Dentro de **Concluído**, estão em ordem cronológica.
Disciplinas: **ESI** (Engenharia de Software I), **BDII** (Banco de Dados II), **PII** (Programação II), **DOC** (documentação e entrega).

**Como ler a participação nos cartões.** Cada cartão traz duas informações de natureza diferente:

| Coluna | Natureza | O que significa |
|---|---|---|
| **Registro documental [C/I]** | Evidência | Quem aparece no commit ou nos metadados do arquivo. Mostra quem **registrou** o trabalho, não necessariamente quem o executou sozinho |
| **Área com participação relatada [E]** | Relato da equipe | Código da **área** em que a equipe relata colaboração. **Não indica quem executou o cartão**: os integrantes da área participaram do conjunto de atividades daquela disciplina, sem divisão por tarefa registrada |

| Código | Área | Integrantes com participação relatada na área [E] |
|---|---|---|
| **E-ESI** | Repositório e diagramas UML iniciais | Davi Wiliam Da Rosa |
| **E-BD** | Banco de Dados | João Carlos Andreolla; Luís Felipe Schuck Klunk |
| **E-PII** | Programação e desenvolvimento do sistema | Davi Wiliam Da Rosa; João Carlos Andreolla; Luís Felipe Schuck Klunk |
| **E-INT** | Integração, consolidação e versionamento | Luís Felipe Schuck Klunk |
| **E-DOC** | Documentação | Davi Wiliam Da Rosa; João Carlos Andreolla; Luís Felipe Schuck Klunk |
| **—** | Sem relato para a atividade | — |

Quando a equipe confirmou quem executou um cartão específico, a mesma coluna traz também **execução relatada [E]**. Isso
ocorre só em ES-02, BD-01, BD-08, BD-09 e BD-10 (seção 5.2); nos demais cartões, não há confirmação de quem executou a tarefa. A
seção 5.2 registra também a preparação dos pacotes de atualização por Luís, que cobre só partes dos cartões PII-02, PII-04, PII-05 e
PII-06 e, por isso, não aparece como execução do cartão inteiro.

### ✅ Concluído

| # | Atividade | Disc. | Início | Conclusão | Registro documental [C/I] | Área com participação relatada [E] | Resultado | Evidência |
|---|---|---|---|---|---|---|---|---|
| ES-01 | Repositório e estrutura do README | ESI / DOC | 20/10 [C] | 20/10 [C] | Commits de Davi | E-ESI | Repositório, `.gitignore` e README com uma seção por disciplina | `2446324`, `43566f6` |
| ES-02 | Primeira versão dos diagramas UML | ESI | — | 20/10 [C] | Commits de Davi (envio dos arquivos) | E-ESI · execução relatada: elaboração por Davi [E] | 5 PNG: casos de uso, classes, estados, sequência e fluxo de locação. Hoje preservados em `docs/historico/diagramas_anteriores/` | `fb8a706` a `60145f3` |
| DOC-01 | Composição da equipe no README | DOC | 16/11 [C] | 16/11 [C] | Commits de Luís | E-DOC · E-INT | Os quatro integrantes listados | `2106004`, `55cfc6a` |
| BD-01 | Banco original `pixelrent` | BDII | — | até 17/11 [C] | Sem registro de autoria | E-BD · execução relatada: modelagem por Luís [E] | Tabelas, views, procedures e triggers que deram origem ao dump compartilhado | Cabeçalho do script de ajustes |
| BD-02 | Ajustes consolidados do banco | BDII | — | 18/11 [I] | Commit de Luís (versionamento); elaboração sem registro | E-BD | Concorrência na devolução, view de locações ativas, subtipos de mídia, validade de licenças, autenticação e auditoria | `sql/migracao/ajustes_banco_pixelrent_migracao.sql`; `0db2798` |
| BD-03 | Roteiros de teste do banco | BDII | 17/11 [I] | 18/11 [I] | Commit de Luís (versionamento); elaboração sem registro | E-BD | Teste funcional controlado (termina em `ROLLBACK`) e auditoria de integridade | `sql/testes/`; `0db2798` |
| PII-01 | Estrutura Java e conexão JDBC | PII | 20/11 [I] | 20/11 [C] | Commit de Luís | E-PII | Pacotes, configuração externa, conexão por perfil e primeiros testes | `fb72da9` |
| BD-04 | Estrutura completa versionada | BDII | 20/11 [C] | 20/11 [C] | Commit de Luís | E-BD | Dump de 1.707 linhas exportado às 21:56 | `0db2798` |
| BD-05 | Correção do `search_path` | BDII | 20/11 [I] | 20/11 [C] | Commit de Luís | E-BD | `sp_realizar_locacao` protegida contra sequestro de objetos | `ccd253c` |
| PII-02 | Login e sessão na versão Swing | PII | 21/11 [I] | 21/11 [C] | Commit de Luís | E-PII | `LoginDialog`, `JanelaPrincipal`, perfis e `PoliticaAcesso` com testes | `4aee816` |
| PII-03 | Migração para aplicação web | PII | 21/11 [C] | 21/11 [C] | Commits de Luís | E-PII | Spring Boot, login web pelo PostgreSQL, painel e permissões por rota | `3dc2519` a `61a1bf4` |
| PII-04 | Interface com Tabler e correções | PII | 22/11 [I] | 23/11 [C] | Commit de Luís; caminho da máquina nas instruções | E-PII | Login e layout; liberação de `/vendor/**` no Spring Security | `LEIA-ME.txt`, `LEIA-ME-CORRECAO.txt`; `af01c56` |
| PII-05 | Cadastros web (clientes, jogos, mídias, gêneros, plataformas, funcionários) | PII | 22/11 [I] | 23/11 [C] | Commits de Luís | E-PII | CRUDs com validação e tratamento de duplicidade | `LEIA-ME-GENEROS-PLATAFORMAS.txt`; `69a95dc`, `a25932b`, `af01c56` |
| PII-06 | Locação, devolução, manutenção, relatórios e auditoria na web | PII | 22/11 [I] | 23/11 [C] | Commits de Luís | E-PII | Telas operacionais e gerenciais sobre as procedures e views | `LEIA-ME-ETAPA-FINAL.txt`; `af01c56` |
| BD-06 | Scripts de instalação e administrador inicial | BDII | 22/11 [I] | 23/11 [C] | Commit de Luís | E-BD | Papéis, política das views, dados iniciais e criação segura do 1º administrador | `1c2bc70` |
| PII-07 | Testes de integração dos módulos web | PII | — | 23/11 [C] | Commit de Luís | E-PII | Testes somente leitura em `pixelrent_restore` | `47ecb0b` |
| BD-07 | Validação em outro computador | BDII / PII | 24/11 [C] | 24/11 [C] | Metadados: autor "Luís Felipe" | E-BD · E-PII | Backup, restauração, cópia dos papéis e 22 testes de integração aprovados | `Evidencia_Restauracao_e_Backup_de_Roles.pdf`, `Validacao_notebook/` |
| ES-03 | Reconstrução dos diagramas a partir do código | ESI | 24/11 [I] | 24/11 [I] | Sem registro de autoria; indício de apoio de IA (seção 8.2) | — | Diagramas regerados com base no código e no SQL atuais | Pasta "Revisão diagramas claude" |
| PII-08 | Revisão e correção do código | PII | 24/11 [I] | 25/11 [C] | Evidências de validação com autor "Luís Felipe"; apoio de IA na revisão (seção 8.2) | E-PII | Tratamento do 23505, novas classes, testes unitários e de escrita, JavaDoc | Árvore de trabalho (não commitada) |
| PII-09 | Testes automatizados completos | PII | 25/11 [C] | 25/11 [C] | Metadados: autor "Luís Felipe" | E-PII | 92 unitários + 29 de integração, 0 falhas, com testes de escrita em `pixelrent_web_test` | `Evidencia_Build_Maven_Repositorio_Oficial.pdf` |
| ES-04 | Diagramas finais | ESI | 25/11 [I] | 26/11 [I] | Sem registro de autoria | — | 20 diagramas PlantUML com relatório de conferência; DER ajustado em 26/11 | `docs/diagramas/` |
| BD-08 | Consultas dos relatórios | BDII | 26/11 [I] | 26/11 [I] | Sem registro de autoria | E-BD · execução relatada: Luís [E] | Sete SELECTs e capturas dos resultados | `sql/relatorios/`; capturas 01 a 07 |
| BD-09 | Teste funcional de 9 etapas | BDII | 26/11 [C] | 26/11 [C] | Sem registro de autoria | E-BD · execução relatada: Luís [E] | Todas as etapas aprovadas. A captura não mostra o banco; segundo a equipe, `pixelrent_restore` | `Evidencia_Teste_Funcional_Completo.png` |
| BD-10 | Backup final e restauração | BDII | 26/11 [C] | 26/11 [C] | Sem registro de autoria | E-BD · execução relatada: backup, restauração e conferências por Luís [E] | Contagens iguais nas 12 tabelas; objetos e permissões preservados | `Inventario_Backup_Restore_20261126.txt` e capturas |
| DOC-02 | Dicionário de dados, políticas de acesso e backup/restauração | DOC / BDII | 26/11 [I] | 26/11 [I] | Sem registro de autoria; apoio de IA (seção 8.2) | E-DOC | Três documentos em `docs/` | `docs/*.md` |
| DOC-03 | Telas do sistema | PII / DOC | 25/11 [I] | 26/11 [I] | Metadados: 2 de 3 `.docx` com autor "Luís Felipe"; demais sem registro | E-PII · E-DOC | 14 capturas nomeadas e índice | `docs/Telas/`; `.docx` de evidências |
| PII-10 | Geração do JavaDoc | PII | 27/11 [C] | 27/11 [C] | Sem registro de autoria | E-PII | BUILD SUCCESS e captura dos arquivos gerados | `Evidencia_Geracao_JavaDoc.txt`, `Evidencia_Arquivos_JavaDoc_Gerados.jpeg` |
| DOC-08 | Revisão da participação pela equipe | DOC | — | 27/11 [E] | Sem registro documental | — | Os integrantes revisaram as seções sobre participação e concordaram com o relato, sem correções | Seção 10.1 |
| DOC-09 | Esclarecer a origem dos pacotes de atualização de 21 e 22/11 | DOC | — | 27/11 [E] | Sem registro documental | — | Origem informada pela equipe: pacotes preparados por Luís com auxílio de IA, revisados e aplicados por ele | Seção 8.4 |
| DOC-04 | README da entrega | DOC | — | 27/11 [I] | Sem registro de autoria | E-DOC | Apresentação, requisitos, instalação, testes, telas e índice da documentação | `README.md` |

### 🔄 Em andamento

| # | Atividade | Disc. | Início | Registro documental | Situação em 27/11 | Evidência |
|---|---|---|---|---|---|---|
| DOC-05 | Artigo científico integrado | DOC | — | Sem registro de autoria | Inventário de materiais concluído; texto do artigo em elaboração | Inventário do artigo (fora do repositório) |
| DOC-06 | Seção 9.6 do README e este quadro | DOC / ESI | 27/11 [I] | Sem registro de autoria | Proposta da seção 9.6 e quadro concluídos e confirmados pela equipe; falta incorporar a seção 9.6 ao README | Este arquivo |

### 📋 A fazer

| # | Atividade | Disc. | Motivo |
|---|---|---|---|
| GIT-01 | Versionar as alterações posteriores ao último commit (34 itens novos, 93 modificados, 1 removido na cópia analisada) | Todas | O histórico para em 23/11; código revisado, testes, diagramas, evidências e documentos não estão no Git |
| GIT-02 | Decidir a integração de `feature/migracao-web` na `main` | PII | A `main` ainda está na versão Swing (`4aee816`) |
| DOC-07 | Escrever as conclusões (seção 13 do README) | DOC | Pendência marcada no README |
| DOC-10 | Corrigir a formatação do README | DOC | Após a última edição apareceram escapes (`\---`, `\\\[PENDENTE`) que aparecem como texto no GitHub |
| DOC-11 | Organizar arquivos soltos da raiz | DOC | `LEIA-ME*.txt`, `INSTRUCOES_APLICAR_ETAPA2.txt`, `pixelrent-log.txt` e arquivos do Eclipse (`.project`, `.classpath`, `.settings/`) |
| IND-01 | Apresentação oral, autoavaliação e avaliação dos colegas | — | Atividades **individuais**, não substituídas pelo artigo nem por este quadro |

### 🗂️ Backlog (melhorias identificadas, fora do escopo entregue)

| # | Atividade | Disc. | Origem |
|---|---|---|---|
| BL-01 | Automatizar backup, definir retenção e cópia externa | BDII | "Política recomendada" em `docs/backup-restore.md` |
| BL-02 | Retirar `DELETE`/`TRUNCATE` do administrador nas tabelas de locação | BDII | Limitações em `docs/politicas-de-acesso.md` |
| BL-03 | Dono dedicado, sem superusuário, para as rotinas `SECURITY DEFINER` | BDII | Idem |
| BL-04 | Perfil exclusivo de consulta à auditoria | BDII | Idem |
| BL-05 | Remover ou arquivar a interface Swing | PII | Pacote `ui/` mantido após a migração |
| BL-06 | Documentar os 20 métodos `@Bean` e os 57 getters/setters sem JavaDoc | PII | Seção 10 do README |

---

## 4. Evolução do quadro

Retratos reconstruídos do quadro em datas-chave, com os números dos cartões da seção 3. **Todos são reconstruções [R]**: mostram o estado
deduzido das evidências, não um quadro que existiu. Um cartão só aparece em **Em andamento** quando as datas registradas mostram
que ele começou antes e terminou depois da data do retrato. A coluna **A fazer** fica sem registro porque não há documento que mostre o que a
equipe tinha planejado em cada data; a coluna **Backlog** lista só o que o README de 20/10 deixava em aberto.

| Data | Backlog | A fazer | Em andamento | Concluído |
|---|---|---|---|---|
| **01/11** | Banco de dados; aplicação Java (o README previa interface **Swing**); telas; dicionário; conclusões — conforme os espaços vazios do README de 20/10 | **[?]** sem registro | **[?]** sem registro | ES-01, ES-02 |
| **18/11** | Aplicação Java, telas, documentação | **[?]** sem registro | **[?]** sem registro | ES-01, ES-02, DOC-01, BD-01, BD-02, BD-03 |
| **21/11** | Telas, documentação de BD | **[?]** sem registro | **[?]** sem registro | + PII-01, BD-04, BD-05, PII-02 (Swing), PII-03 (web) |
| **23/11** | Diagramas atualizados, documentação de BD | **[?]** sem registro | — | + PII-04 a PII-07, BD-06 |
| **25/11** | Documentação de BD | **[?]** sem registro | ES-04, DOC-03 | + BD-07, ES-03, PII-08, PII-09 |
| **27/11** | BL-01 a BL-06 | GIT-01, GIT-02, DOC-07, DOC-10, DOC-11, IND-01 | DOC-05, DOC-06 | 30 cartões (seção 3) |

---

## 5. Participação da equipe

O Pixel Rent foi desenvolvido em equipe. Esta seção apresenta a participação dos integrantes em três camadas, sem atribuir cada
cartão a uma pessoa:

- **5.1 Descrição geral:** as contribuições de cada integrante, conforme o relato da equipe **[E]**.
- **5.2 Atividades com autoria individual confirmada:** as poucas atividades em que a equipe confirmou quem executou.
- **5.3 Evidências documentais:** o que os commits e os metadados dos arquivos mostram **[C/I]**.

O relato foi dado por um integrante e **revisado e confirmado pela equipe** em 27/11/2026 (corrigido em 01/12/2026). Mesmo confirmado, continua
sendo relato: não é comprovado pelos arquivos. Não há registro de uma divisão formal de tarefas no início do projeto, nem em 01/11 nem
em outra data; a descrição abaixo mostra a colaboração **como ocorreu, segundo a equipe**, e não um plano definido previamente.

### 5.1 Descrição geral da participação [E]

| Integrante | Contribuição |
|---|---|
| **Davi Wiliam Da Rosa** | Criação do repositório, elaboração dos diagramas UML iniciais e colaboração na documentação do projeto; colaboração na programação (01/12) |
| **João Carlos Andreolla** | Colaboração nas atividades de Banco de Dados; colaboração na programação e na documentação (01/12) |
| **Luís Felipe Schuck Klunk** | Modelagem original do banco; atividades técnicas de Banco de Dados com execução confirmada (5.2); integração, consolidação e versionamento; elaboração e organização da documentação; preparação dos pacotes de atualização de 21 e 22/11, com auxílio de IA, e sua revisão e aplicação no projeto |

**Colaboração por área [E].** As áreas foram trabalhadas de forma coletiva. Uma área com mais de um integrante significa que todos
colaboraram nela, não que cada um executou todos os cartões dela.

| Área | Integrantes que colaboraram [E] | Cartões da área (seção 3) |
|---|---|---|
| **ESI — repositório e diagramas** | Davi | ES-01 e ES-02 (ES-03 e ES-04 sem relato de participação) |
| **BDII — banco de dados** | João; Luís | BD-01 a BD-10 |
| **PII — programação** | Davi; João; Luís | PII-01 a PII-10 |
| **Integração, consolidação e versionamento** | Luís | Commits de 16 a 23/11 e consolidação dos entregáveis |
| **Documentação** | Davi; João; Luís | DOC-01 a DOC-04 |

### 5.2 Atividades com autoria individual confirmada [E]

Só estas atividades têm executor confirmado pela equipe. Nas demais, a participação fica registrada por área.

| Atividade | Cartão | Executor confirmado | Observação |
|---|---|---|---|
| Elaboração dos diagramas UML iniciais | ES-02 | Davi | Também há evidência documental do envio (commits de 20/10) |
| Modelagem do banco original | BD-01 | Luís | Sem registro documental de autoria |
| Execução das sete consultas dos relatórios | BD-08 | Luís | Em 26/11; sem registro documental de autoria |
| Execução do teste funcional de 9 etapas | BD-09 | Luís | Em 26/11; sem registro documental de autoria |
| Backup, restauração e conferências | BD-10 | Luís | Em 26/11; sem registro documental de autoria |
| Preparação dos pacotes de atualização (com auxílio de IA), revisão e aplicação no projeto | Partes de PII-02, PII-04, PII-05 e PII-06 | Luís | 21 e 22/11; ver seção 8.4 |

João não é apontado como executor das consultas, do teste funcional nem do backup de 26/11. Uma eventual revisão técnica dessas
consultas por ele tem espaço reservado na seção 10.4 e só deve ser registrada depois de realizada.

### 5.3 Evidências documentais por integrante [C/I]

| Integrante | O que os registros mostram |
|---|---|
| **Davi Wiliam Da Rosa** | 8 commits em 20/10: criação do repositório, README inicial e envio de 5 diagramas UML (`2446324` a `60145f3`). Dono do repositório no GitHub |
| **João Carlos Andreolla** | Nenhum commit nem documento com autoria identificável |
| **Luís Felipe Schuck Klunk** | 16 commits de 16 a 23/11 (2 como "Luís Klunk" e 14 como "lipefsk", mesmo e-mail); autor nos metadados das evidências de 24 a 26/11 e de 2 dos 3 `.docx` de telas; caminhos e logs da máquina "Luís Felipe" |

Segundo a equipe, a ausência de registros de João no Git, e de Davi depois de 20/10, decorre da centralização do versionamento (seção 6); por si só, ela
**não** indica ausência de participação. Pelo mesmo motivo, os commits de Luís mostram o versionamento, e não a autoria exclusiva do
conteúdo versionado.

## 6. Versionamento e autoria dos commits

### 6.1 O que o Git mostra [C]

- O repositório foi criado por Davi em 20/10/2026. Os 8 commits daquele dia trazem o README inicial e os diagramas UML.
- De 16/11 a 23/11, os 16 commits são de Luís Felipe Schuck Klunk, registrados com dois nomes ("Luís Klunk" e "lipefsk") e o mesmo
  e-mail.
- A implementação web está na branch `feature/migracao-web`; a `main` ficou na versão Swing (`4aee816`).
- Em 23/11, 5 commits foram feitos em 16 minutos, cobrindo modelos, DAOs, services, controllers, templates e testes. O volume
  sugere que o trabalho foi **registrado em lote depois de pronto**, e não produzido nesse intervalo (inferência, não registro).
- As alterações posteriores ao último commit (23/11, 20:30) não estão no Git: na cópia analisada, 34 itens novos, 93 arquivos
  modificados e 1 removido.

### 6.2 O que a equipe relata [E]

Segundo a equipe, o versionamento da implementação web foi **centralizado em Luís Felipe**, enquanto as atividades de programação e
banco de dados tiveram a colaboração de outros integrantes: Davi e João em programação e João em banco de dados. Segundo esse relato,
confirmado pela equipe, o trabalho de outros integrantes chegou ao repositório pelos commits de Luís.

### 6.3 Limites dessa explicação

Essa explicação **não é comprovada pelo Git**: o histórico não registra coautoria (por exemplo, `Co-authored-by`), pull requests nem
commits de outros integrantes no período. Também não é contrariada por ele, porque um commit registra quem enviou as alterações, não
quem as produziu. Por isso, este documento:

- não atribui a João nem a Davi cartões, datas ou proporções específicas além dos da seção 5.2;
- não trata Luís como autor exclusivo do conteúdo que versionou;
- registra a autoria dos commits como **evidência de versionamento** e a colaboração por área como **relato da equipe**.

## 7. Análise do desenvolvimento

**Planejamento e acompanhamento.** Não houve planejamento formal registrado. O único plano escrito é o README de 20/10, que previa um
quadro no GitHub Projects e uma interface Swing; nenhum dos dois se manteve. Entre 21/10 e 15/11 não há nenhum registro no repositório.
O trabalho registrado se concentra em **12 dias (16 a 27/11)**, a maior parte entre 20 e 27/11.

| Aspecto | Como foi | Natureza da informação |
|---|---|---|
| Acompanhamento durante o desenvolvimento | Informal, pelo grupo de WhatsApp da equipe: os integrantes compartilhavam o que tinham feito, perguntavam sobre o andamento das tarefas e trocavam atualizações sobre o projeto | Relato da equipe **[E]**. As mensagens não fazem parte deste levantamento, e nenhuma data ou conteúdo específico foi registrado aqui |
| Quadro Kanban, GitHub Issues e GitHub Projects | Não foram usados durante o desenvolvimento | Relato da equipe **[E]**. O README de outubro previa o GitHub Projects, mas o recurso não foi adotado |
| Este quadro Kanban | Reconstrução retrospectiva elaborada em 27/11/2026, com apoio de assistente de IA, a partir de commits, arquivos, evidências e relato | Documento de registro, não ferramenta usada na época |

**Mudanças de direção.**

- **Swing → web.** A autenticação foi feita primeiro em Swing (21/11, 00:54) e, no mesmo dia (16:19), a aplicação passou a usar Spring
  Boot. A migração ficou na branch `feature/migracao-web`, que não foi integrada à `main` até 27/11.
- **Banco antes do código.** O banco existia antes da aplicação (dump de 17/11) e passou por ajustes (18/11) e por uma correção de
  segurança (20/11) quando a aplicação começou a usá-lo.

**Atividades refeitas ou revisadas.**

| Atividade | Versão inicial | Revisão | Descrição e fonte |
|---|---|---|---|
| Diagramas UML | 5 PNG de 20/10 | Reconstruídos em 24/11; versão final em 25/11; DER ajustado em 26/11 | Reconstrução a partir do código e do SQL atuais; os antigos ficaram só como referência histórica (`INVENTARIO_E_RASTREABILIDADE.md`) |
| Banco de dados | Dump de 17/11 | Ajustes em 18/11; `search_path` em 20/11 | Concorrência, integridade de subtipos, validade de licenças, segurança (cabeçalhos dos scripts) |
| Interface | Swing (21/11) | Web com Spring Boot (21/11) e Tabler (22/11) | Substituição da interface desktop pela web (commits `4aee816` e `3dc2519` a `61a1bf4`) |
| Layout Tabler | 1ª atualização visual | Correção em 22/11 | CSS e JS bloqueados pelo Spring Security; conteúdo duplicado (`LEIA-ME-CORRECAO.txt`) |
| Código da aplicação | Versão commitada em 23/11 | Revisão em 24 e 25/11 | Tratamento do 23505, testes, JavaDoc (`REVISAO_FINAL_DIAGRAMAS_v2.md`) |

**Dificuldades de integração registradas.**

- Segurança de procedures `SECURITY DEFINER`: correção do `search_path`.
- Arquivos estáticos bloqueados pelo Spring Security após a adoção do Tabler.
- Concorrência: devoluções simultâneas da mesma locação e locação da mesma mídia em duas operações (erro 23505).
- Testes que não podem gravar no banco principal: proteções por nome de banco e testes de escrita separados em `pixelrent_web_test`.
- Instalação em outro computador: validada em 24/11, com backup, restauração e papéis.

**Concentração do registro.** Os commits a partir de 16/11 e os metadados das evidências de 24 a 26/11 são de Luís Felipe Schuck
Klunk. Conforme o relato da equipe **[E]**, essa concentração é do **versionamento e da consolidação**, não da execução de todas as
atividades: Davi e João colaboraram em Programação, e João em Banco de Dados. A seção 6 explica essa diferença.

**Como o trabalho foi reorganizado.** Sem quadro nem sprints, com acompanhamento informal pelo WhatsApp e sem divisão formal
registrada, os registros mostram o trabalho em **etapas sequenciais**: banco → estrutura Java → autenticação → web → módulos →
instalação → validação → revisão → evidências → documentação. A partir de 21/11, parte das funcionalidades foi aplicada como pacotes de
atualização com instruções (`LEIA-ME*`, `INSTRUCOES_APLICAR_ETAPA2.txt`), preparados por Luís com auxílio de IA, segundo a equipe
(seção 8.4), e versionada depois em lote: 5 commits em 16 minutos em 23/11. Depois de 23/11 o versionamento parou e o foco foi validação e evidências: build com 121 testes,
backup e restauração, telas e JavaDoc.

---

## 8. Uso de ferramentas de IA

Esta seção separa três usos diferentes, que não devem ser confundidos:

| Uso | Onde está | Natureza da informação |
|---|---|---|
| Elaboração do artigo e da documentação | 8.1 — Declaração do Anexo A do artigo | Declaração da equipe **[E]** |
| Apoio durante o desenvolvimento do sistema | 8.2 e 8.4 | Registros das sessões com o assistente, indício no repositório e relato da equipe **[E]** |
| Elaboração deste quadro retrospectivo | 8.3 | Fato: o quadro foi feito com apoio de IA em 27/11/2026 |

### 8.1 Declaração de uso de IA no artigo — Anexo A

O Anexo A trata do uso de IA **na construção do artigo**. Ele não cobre o eventual apoio de IA durante o desenvolvimento do sistema
(seção 8.2). Texto para transcrever no formulário do Anexo A:

**Ferramentas utilizadas**

- [x] Claude
- [x] ChatGPT

**Categorias de uso**

- [ ] Refinamento do tema — não marcado: uso não confirmado
- [ ] Fichamento/análise de textos — não marcado: não houve análise de obras acadêmicas confirmada
- [x] Escrita e redação — auxílio na elaboração de textos e seções da documentação
- [x] Revisão gramatical ou de estilo — auxílio na revisão e na reformulação dos textos
- [x] Outro uso não listado: "Apoio na interpretação e análise de materiais técnicos do projeto para elaboração da documentação,
  incluindo diagramas UML, estrutura do banco de dados, consultas SQL, testes e organização das evidências."

Se o formulário oficial listar outras ferramentas ou categorias além destas, elas ficam desmarcadas.

### 8.2 Apoio de IA durante o desenvolvimento

Cada atividade abaixo está registrada separadamente. A coluna "Registro" indica de onde vem a informação.

| Atividade | O que houve | Registro |
|---|---|---|
| Revisão do código de Programação II | O assistente (Claude) analisou o código e propôs um pacote de correções, que inclui o tratamento do erro 23505 e testes adicionais. A equipe validou as correções com build e 121 testes automatizados antes de mantê-las no projeto | Sessões com o assistente; resultado na árvore de trabalho (cartão PII-08), ainda não commitado |
| Diagramas UML | O assistente apoiou a reconstrução dos diagramas a partir do código e do SQL (24/11) e a versão final (25/11) | Pasta "Revisão diagramas claude" (indício no repositório) e sessões com o assistente (cartões ES-03 e ES-04) |
| Documentos técnicos de banco de dados | O assistente redigiu `dicionario-de-dados.md`, `politicas-de-acesso.md` e `backup-restore.md` a partir do catálogo do banco instalado e das evidências da equipe | Sessões com o assistente (cartão DOC-02) |

**Limites desta informação.**

- A tabela acima cobre revisão e correção, diagramas e documentação técnica.
- Segundo a equipe, os pacotes de atualização de 21 e 22/11, que trouxeram parte das funcionalidades, foram preparados por Luís com
  auxílio de IA, e revisados e aplicados por ele (seção 8.4).
- A IA é registrada como **ferramenta de apoio**. A autoria e a responsabilidade pelas funcionalidades e pelos pacotes são da equipe,
  na pessoa de quem os preparou, revisou e aplicou.
- Não há registro de quais trechos de código vieram de sugestões da IA nem de qual ferramenta foi usada nos pacotes.

### 8.3 Elaboração deste quadro

O quadro retrospectivo, a linha do tempo, a figura do Kanban, a proposta da seção 9.6 e as perguntas para a apresentação foram
elaborados em 27/11/2026 com apoio de um assistente de IA (Claude), a partir do histórico do Git, dos arquivos, das evidências e do
relato da equipe. A participação descrita foi revisada e confirmada pela equipe (seção 10.1).

### 8.4 Arquivos de atualização (`LEIA-ME*` e `INSTRUCOES_APLICAR_ETAPA2.txt`)

**Localização e versionamento.**

| Arquivo | Local | Data [I] | No Git? |
|---|---|---|---|
| `INSTRUCOES_APLICAR_ETAPA2.txt` | Raiz do repositório | 21/11 00:03 | Sim: commit `4aee816` (21/11 00:54, lipefsk), junto com `docs/ETAPA_2_AUTENTICACAO.md` |
| `LEIA-ME.txt` | Raiz | 22/11 09:25 | Não (árvore de trabalho) |
| `LEIA-ME-CORRECAO.txt` | Raiz | 22/11 09:21 | Não |
| `LEIA-ME-GENEROS-PLATAFORMAS.txt` | Raiz | 22/11 09:41 | Não |
| `LEIA-ME-ETAPA-FINAL.txt` | Raiz | 22/11 11:51 | Não |

**Finalidade.** São instruções de aplicação de pacotes ZIP sobre o projeto ("extraia este ZIP na raiz do repositório"):

- `INSTRUCOES_APLICAR_ETAPA2.txt`: Etapa 2, com login, sessão e menus da versão Swing.
- `LEIA-ME.txt`: tela de login com Tabler.
- `LEIA-ME-CORRECAO.txt`: correção do carregamento do Tabler e do layout.
- `LEIA-ME-GENEROS-PLATAFORMAS.txt`: módulos de gêneros e plataformas.
- `LEIA-ME-ETAPA-FINAL.txt`: relatórios, auditoria e funcionários.

**O que os arquivos mostram [C/I].**

- São arquivos de texto simples, sem autor, assinatura ou metadados de origem, e nenhum cita ferramenta de IA.
- `INSTRUCOES_APLICAR_ETAPA2.txt` cita o caminho `C:\Users\Luís Felipe\Documents\pixel-rent-github` como destino da extração, e foi
  versionado no commit `4aee816`, de Luís.
- `LEIA-ME-ETAPA-FINAL.txt` afirma que o pacote foi preparado num ambiente **sem Maven**, compilado com `javac 21` e *stubs* das anotações
  Spring, e que os testes "ainda precisam ser executados no computador do projeto". O pacote foi preparado fora do computador em
  que o projeto era executado.

**Origem, segundo a equipe [E].**

| Etapa | Quem | Papel da IA |
|---|---|---|
| Preparação dos pacotes | Luís Felipe Schuck Klunk | Auxílio na preparação (ferramenta não especificada no relato) |
| Revisão dos pacotes | Luís Felipe Schuck Klunk | — |
| Aplicação no projeto | Luís Felipe Schuck Klunk | — |

A IA aparece como **auxílio** na preparação. A autoria e a responsabilidade pelos pacotes são de Luís, que os preparou, revisou e
aplicou, e não da ferramenta. Essa origem é relato da equipe: os arquivos não a registram. Ela é coerente com os registros, porque as
instruções apontam para a pasta de Luís e os commits que versionaram o resultado são dele.

**Cartões relacionados.** Os pacotes cobrem partes destes cartões, sem esgotá-los:

| Pacote | Cartão |
|---|---|
| Etapa 2 (login, sessão e menus na versão Swing) | PII-02 |
| Login com Tabler e correção do layout | PII-04 |
| Gêneros e plataformas | PII-05 |
| Etapa final (relatórios, auditoria e funcionários) | PII-05 e PII-06 |

---

## 9. Possíveis questionamentos da avaliação

Respostas preparadas a partir das evidências e do relato da equipe. Cada integrante deve conseguir explicar, com as próprias palavras,
o que fez na sua área.

**1. Por que Luís aparece como autor dos commits da implementação web?**  
O Git mostra que todos os commits a partir de 16/11 são de Luís. Segundo a equipe, isso acontece porque o versionamento da
implementação web foi centralizado nele, enquanto outros integrantes colaboraram em programação e banco de dados. O Git não comprova
nem contradiz essa explicação: ele registra quem enviou as alterações, não quem as produziu. Em 23/11, cinco commits em 16 minutos
sugerem que o código foi registrado em lote, depois de pronto. Por isso, o histórico não serve como registro completo da participação
individual.

**2. Como ocorreu a divisão das atividades entre os integrantes?**  
Não há registro de uma divisão formal no início. Segundo a equipe, o trabalho se organizou por área: Davi, João e Luís em programação,
João e Luís em banco de dados, Davi no repositório e nos diagramas iniciais, e Davi, João e Luís na documentação. As datas dos registros
mostram uma sequência: banco de dados primeiro (dump compartilhado em 17/11), depois a aplicação Java (a partir de 20/11), e validação e documentação (24 a 27/11).
O acompanhamento das atividades foi informal, pelo grupo de WhatsApp da equipe.

**3. Qual foi a contribuição de cada integrante?**  
| Integrante | Relatado pela equipe [E] | Comprovado por registros [C/I] |
|---|---|---|
| **Davi** | Criação do repositório, elaboração dos diagramas UML iniciais, colaboração na documentação e na programação | Commits de 20/10: repositório, README inicial e envio dos 5 diagramas |
| **João** | Colaboração nas atividades de Banco de Dados, na programação e na documentação | Nenhum registro identificável; segundo a equipe, pelo versionamento centralizado |
| **Luís** | Modelagem original do banco; execução das consultas, do teste funcional, do backup, da restauração e das conferências de 26/11; integração, consolidação e versionamento; elaboração e organização da documentação; preparação dos pacotes de atualização de 21 e 22/11, com auxílio de IA, e sua revisão e aplicação no projeto | Todos os commits de 16 a 23/11; autor nos metadados das evidências de 24 a 26/11 |

O projeto foi um trabalho coletivo: programação, banco de dados e documentação tiveram mais de um integrante colaborando. Além das
atividades listadas na seção 5.2, as tarefas específicas de cada um dentro das áreas não foram registradas, e este documento não as
detalha.

**4. Por que o quadro Kanban foi reconstruído retrospectivamente?**  
Porque a equipe não usou quadro Kanban, GitHub Issues nem GitHub Projects durante o desenvolvimento, embora o README de outubro
previsse o GitHub Projects. Segundo a equipe, o acompanhamento foi informal, pelo grupo de WhatsApp: os integrantes contavam o que
tinham feito, perguntavam sobre o andamento das tarefas e trocavam atualizações. Como esse acompanhamento não ficou registrado no
repositório, a equipe reconstruiu as atividades em 27/11/2026, com apoio de um assistente de IA, a partir de commits, datas de arquivos,
evidências e do relato dos integrantes, marcando o grau de comprovação de cada informação. O quadro documenta o que aconteceu; não é
uma ferramenta usada na época.

**5. Como as três disciplinas foram integradas?**  
Pelo mesmo sistema. O banco (BDII) concentra as regras críticas em procedures, triggers e permissões por perfil. A aplicação (PII) chama
essas procedures em vez de reimplementar as regras, e usa um usuário de banco por perfil de funcionário. Os diagramas (ESI) foram
refeitos a partir do código e do SQL finais, para descrever o sistema que existe. Exemplo: a locação aparece no caso de uso, no
diagrama de sequência, no `OperacaoService`, na procedure `sp_realizar_locacao` e na trigger que muda o status da mídia.

**6. Houve uso de inteligência artificial?**  
Sim, e a equipe separa três usos:

- **No artigo e na documentação:** Claude e ChatGPT, para escrita e redação, revisão gramatical e de estilo, e apoio na interpretação de
  materiais técnicos (diagramas, banco de dados, consultas, testes e evidências). Está declarado no Anexo A do artigo.
- **No desenvolvimento:**
  - apoio do Claude na revisão e correção do código de Programação II, na reconstrução dos diagramas UML e na redação dos documentos
    técnicos do banco, com as correções validadas pela equipe com build e 121 testes automatizados;
  - os pacotes de atualização de 21 e 22/11, que trouxeram parte das funcionalidades, foram preparados por Luís com auxílio de IA, e
    revisados e aplicados por ele no projeto.

  A IA foi usada como ferramenta de apoio; a autoria e a responsabilidade pelo que entrou no projeto são da equipe.
- **No quadro retrospectivo:** elaborado com apoio de IA em 27/11/2026, a partir dos registros e do relato da equipe.

## 10. Confirmação pela equipe

### 10.1 Revisão da participação pelos integrantes

O relato usado nas seções 3, 5, 6 e 9 foi dado por um integrante. Em 27/11/2026, os integrantes Davi, João e Luís revisaram as descrições das
próprias participações e concordaram com elas, sem correções. A confirmação foi informada pela equipe **[E]**; não há documento
assinado nem outro registro dela no repositório.

| Integrante | Revisou e confirmou | Data | Correções |
|---|---|---|---|
| Davi Wiliam Da Rosa | [x] | 27/11/2026 | Nenhuma |
| João Carlos Andreolla | [x] | 27/11/2026 | Nenhuma |
| Luís Felipe Schuck Klunk | [x] | 27/11/2026 | Nenhuma |
| Tainá Regina da Rocha Fraga | — | — | Não participou do trabalho; registro anterior retirado em 01/12/2026 |

A confirmação valida o relato como **declaração da equipe**. Ela não o transforma em evidência documental: as colunas
"Registro documental [C/I]" e "Área com participação relatada [E]" continuam separadas.

### 10.2 Informações relatadas e confirmadas pela equipe [E]

- Descrição geral da participação dos integrantes (seção 5.1).
- Atividades com autoria individual confirmada (seção 5.2): elaboração dos diagramas UML iniciais (Davi); modelagem do banco original e
  execução, em 26/11, das consultas, do teste funcional, do backup, da restauração e das conferências (Luís).
- Acompanhamento informal pelo grupo de WhatsApp durante o desenvolvimento; GitHub Issues, GitHub Projects e quadro Kanban não foram
  usados.
- João não é apontado como executor das consultas, do teste funcional nem do backup de 26/11.
- Uso de IA no artigo, conforme o Anexo A (seção 8.1): Claude e ChatGPT, para escrita e redação, revisão gramatical e de estilo, e apoio
  na interpretação de materiais técnicos.
- Apoio de IA durante o desenvolvimento na revisão do código, nos diagramas e nos documentos técnicos do banco (seção 8.2).
- Origem dos pacotes de atualização de 21 e 22/11: preparados por Luís com auxílio de IA, revisados e aplicados por ele (seção 8.4).

### 10.3 Situação da reconstrução

**Não há pendências obrigatórias.** Algumas informações não foram registradas nem detalhadas e não são necessárias à entrega:

- tarefas específicas de cada integrante dentro das áreas, além das listadas na seção 5.2;
- como as contribuições dos colegas chegavam ao versionamento;
- como a divisão por área foi combinada;
- atividades de 01/11 a 15/11.

Essas lacunas estão indicadas como ausência de registro nas seções 2, 5 e 6. Elas não impedem a publicação e não foram preenchidas
com suposições.

As tarefas que continuam no quadro (colunas "Em andamento" e "A fazer" da seção 3) são atividades do projeto, como versionar as
alterações e escrever as conclusões do README. Elas não são pendências da reconstrução.

### 10.4 Registro reservado: revisão técnica das consultas por João Carlos Andreolla

Espaço reservado para uma **eventual** revisão técnica, por João, das consultas dos relatórios e dos resultados obtidos em 26/11.
**Até 27/11/2026, essa revisão não ocorreu e não deve ser registrada.** Se acontecer, preencha a tabela abaixo com a data real e
acrescente um cartão novo em **Concluído** (por exemplo, BD-11 "Revisão técnica das consultas"). Ela deve aparecer como **revisão**,
sem alterar os cartões BD-08 a BD-10, cuja execução original continua atribuída a Luís.

| Campo | Registro |
|---|---|
| Revisor | João Carlos Andreolla |
| Data da revisão | **[preencher somente após a revisão]** |
| Objeto revisado | **[por exemplo: as sete consultas de `sql/relatorios/consultas_relatorios.sql` e as capturas 01 a 07]** |
| Resultado | **[sem alterações / alterações sugeridas]** |
| Evidência | **[por exemplo: comentário, commit ou documento da revisão]** |
| Natureza da informação | Evidência documental [C/I], se houver registro; caso contrário, relato da equipe [E] |

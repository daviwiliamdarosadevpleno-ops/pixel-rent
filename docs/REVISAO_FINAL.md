# Revisão final do Pixel Rent

Revisão de 27 e 28/11/2026, feita sobre o estado local da equipe (que ainda não estava no GitHub) antes da apresentação. Todo o trabalho
está na branch `revisao/final`, em commits separados por assunto. Os bancos `pixelrent` e `pixelrent_restore` da equipe **não foram
acessados nem alterados**.

## 1. Resultado dos testes

Os testes rodam no GitHub Actions a cada envio, num PostgreSQL 18.7 criado do zero com os scripts de `sql/` (seção 7 do README).

| Momento | Unitários | Integração | Total | Resultado |
|---|---|---|---|---|
| Estado recebido da equipe, sem nenhuma alteração | 92 | 29 | **121** | 0 falhas, 0 ignorados, `BUILD SUCCESS` |
| Depois da revisão | 92 | 43 | **135** | 0 falhas, 0 ignorados, `BUILD SUCCESS` |

A primeira linha confirma, num banco montado só pelos scripts do repositório, o resultado que a equipe já tinha registrado. Os 14 testes
novos são do `RotasPorPerfilIT` (seção 3). O JavaDoc também é gerado a cada execução, sem erros.

## 2. Problemas encontrados e o que foi feito

| # | Problema | O que foi feito |
|---|---|---|
| 1 | README com a formatação Markdown "escapada" por um editor (`!\[`, `\\\_`): os diagramas do DER e da UML não apareciam no GitHub e a árvore da seção 5 estava desmontada | Formatação corrigida; o mesmo problema foi corrigido em `docs/politicas-de-acesso.md` |
| 2 | O comando da seção 6.4 (primeiro administrador) só funcionava com o `.class` compilado, que o `.gitignore` não deixa ir para o GitHub | O comando agora executa o `.java` direto, recurso do Java 21 |
| 3 | README sem a estrutura do modelo de artigo da UNOESC | Acrescentados Resumo, Introdução com objetivo e justificativa, Abstract, Referências e o Anexo A (declaração de uso de IA) |
| 4 | Trabalho dos últimos dias só nos computadores da equipe | Versionado em 7 commits por assunto, mais os commits da revisão |
| 5 | Nenhum teste da camada web: não havia prova de que o atendente é barrado nas telas do administrador pela URL | Novo `RotasPorPerfilIT` com 14 casos |
| 6 | O JUnit fixo em 5.14.4 não é compatível com o Spring Test do Spring Boot 4 | A versão passa a ser a gerenciada pelo Spring Boot (6.1.3); os 121 testes antigos continuaram passando |
| 7 | 20 métodos `@Bean` sem JavaDoc | Documentados: agora 356 de 356 itens públicos |
| 8 | O aviso de exclusão de mídia dizia que "o histórico é preservado", mas o banco recusa excluir mídia com histórico | Texto corrigido |
| 9 | Backup sem automação nem retenção (a documentação dizia "não implantada") | Novo `scripts/backup/backup_pixelrent.cmd` (seção 8.7 do README) |
| 10 | `grp_admin` com `TRUNCATE` nas tabelas, que apaga locações sem passar pela auditoria | **Proposta** em `sql/migracao/03_proposta_permissoes_admin.sql`, validada no CI, **não aplicada** aos bancos da equipe |
| 11 | Notas de pacotes de atualização e revisões antigas soltas na raiz e em `docs/diagramas`; diagramas antigos duplicados em `docs/` | Movidos para `docs/historico/`; as cópias duplicadas foram removidas (o original continua em `docs/historico/diagramas_anteriores/`) |
| 12 | Arquivo `config/pixelrent.properties` com as senhas reais dentro do zip enviado | **Não** foi para o GitHub (o `.gitignore` já o protegia). Recomendação: trocar essas senhas no PostgreSQL local e não enviar o projeto zipado com esse arquivo |
| 13 | Valores aparecendo como "¤9.00" em vez de "R$ 9,00" quando o computador que roda o sistema não está em português | `application.properties` fixa o idioma em português do Brasil; conferido com a JVM em inglês |
| 14 | Título "Bem-vindo,Nome" sem espaço (o layout flex do Tabler descartava o espaço) e menu sem indicar a tela atual | Camada visual em `pixelrent.css` e `pixelrent.js`, sem mudar a estrutura (ver seção 2.1) |
| 15 | Listas com cara de planilha | Linhas viram cartões flutuantes, busca com lupa e ações mais leves (só CSS) |

### 2.1 Camada visual

Por cima do Tabler, sem mudar a estrutura das páginas: fundo claro, menu e barra do topo em vidro fosco, item da tela atual destacado,
títulos maiores, cartões arredondados, tabelas limpas, botões em pílula, transição suave entre telas, entrada dos cartões em sequência
e efeito de mola ao passar o mouse, tudo desligado com `prefers-reduced-motion`. As telas reais foram geradas no GitHub Actions com
dados fictícios (branch `ferramentas/telas`), a proposta foi medida (nenhum texto abaixo de 12 px, nenhum contraste abaixo do mínimo,
alvos de toque de 44 px no celular) e as telas aplicadas foram comparadas com a proposta: 0 pixels diferentes nas 5 capturas. Os 135
testes continuaram passando.

## 3. O que os testes novos verificam

`RotasPorPerfilIT` sobe a aplicação inteira e simula requisições HTTP com o `MockMvc`, sem navegador:

- visitante sem login que abre `/clientes` é mandado para `/login`;
- atendente recebe **403** em `/funcionarios`, `/auditoria`, `/relatorios/faturamento-mensal`, `/manutencao`, `/midias`, `/generos` e
  `/plataformas`, mesmo digitando a URL;
- administrador abre funcionários, auditoria e faturamento (status 200);
- atendente abre clientes;
- login com senha errada volta para `/login?error`;
- formulário enviado sem o token CSRF é recusado.

Ele usa somente o banco `pixelrent_restore` e só faz consultas.

## 4. Avaliação do banco de dados e da segurança

**Pontos fortes confirmados:** senhas com bcrypt (custo 12) comparadas dentro do banco; todas as consultas com `PreparedStatement`
(sem SQL montado com dados do usuário, portanto sem SQL Injection); controle de acesso nas rotas (Spring Security), nos services
(`PoliticaAcesso`) e no banco (grupos); funções `SECURITY DEFINER` com `search_path` fixo e `EXECUTE` revogado de `PUBLIC`; índice
único parcial que impede a mesma mídia em duas locações abertas, com o erro 23505 tratado na tela; transações explícitas com rollback;
credenciais fora do código.

**Limitações, deixadas como trabalho futuro (seção 13.1 do README):**

- `sp_realizar_locacao` recebe o funcionário como parâmetro; pela aplicação é sempre o da sessão, mas um acesso direto ao banco
  poderia informar outro;
- funcionário desativado continua logado até a sessão expirar (a procedure de locação já recusa funcionário inativo);
- `AtributosMenuWeb` e `PermissoesMenuWeb` fazem a mesma coisa. Não foram unidas para não deixar os diagramas de classes diferentes do
  código; a duplicação já está registrada nos próprios diagramas;
- conexão nova a cada operação, sem pool;
- a pesquisa com `%` ou `_` funciona como curinga (não é falha de segurança, os valores são passados como parâmetro).

## 5. Arquivos alterados e adicionados na revisão

| Situação | Arquivo |
|---|---|
| Adicionado | `.github/workflows/testes.yml` |
| Adicionado | `.gitattributes` |
| Adicionado | `docs/REVISAO_FINAL.md` (este arquivo) |
| Adicionado | `docs/planejamento/` (quadro retrospectivo, Kanban, linha do tempo e perguntas da apresentação, enviados pela equipe) |
| Adicionado | `docs/historico/LEIA-ME*.txt` (pacotes de atualização de 22/11, citados no quadro como evidência) |
| Adicionado | `scripts/backup/backup_pixelrent.cmd` |
| Adicionado | `sql/migracao/03_proposta_permissoes_admin.sql` |
| Adicionado | `src/test/java/br/unoesc/pixelrent/integracao/RotasPorPerfilIT.java` |
| Alterado | `README.md` |
| Alterado | `pom.xml` |
| Alterado | `docs/backup-restore.md` |
| Alterado | `docs/politicas-de-acesso.md` |
| Alterado | `docs/diagramas/INVENTARIO_E_RASTREABILIDADE.md` e `docs/diagramas/REVISAO_FINAL_DIAGRAMAS.md` (só os caminhos dos arquivos movidos) |
| Alterado | `src/main/java/br/unoesc/pixelrent/web/ConfiguracaoDependenciasWeb.java` (só JavaDoc) |
| Alterado | `src/main/resources/templates/midias/lista.html` (só o texto do aviso) |
| Alterado | `src/main/resources/static/css/pixelrent.css` (camada visual) |
| Alterado | `src/main/resources/templates/fragments/layout.html` (uma linha: carrega o `pixelrent.js`) |
| Alterado | `src/main/resources/templates/login.html` (uma linha: carrega o `pixelrent.css`) |
| Adicionado | `src/main/resources/static/js/pixelrent.js` (destaca no menu a tela atual) |
| Adicionado | `src/main/resources/application.properties` (idioma fixo em português do Brasil) |
| Adicionado | `docs/telas/15_visual_final_painel.png`, `16_visual_final_consultas.png`, `17_visual_final_login.png` |
| Movido | `INSTRUCOES_APLICAR_ETAPA2.txt` → `docs/historico/` |
| Movido | `README-INSTALACAO.md` → `docs/historico/NOTA_PACOTE_BLOCO_OPERACIONAL.md` |
| Movido | `docs/diagramas/REVISAO_FINAL_DIAGRAMAS_v1.md` e `_v2.md` → `docs/historico/` |
| Removido | 5 imagens de diagramas antigos em `docs/` (cópias idênticas às de `docs/historico/diagramas_anteriores/`) |

Fora do Git, de propósito: `config/pixelrent.properties` (senhas), arquivos do Eclipse, `pixelrent-log.txt` (tem caminho do computador
de um integrante) e os `LEIA-ME*.txt` dos pacotes de atualização. Continuam no computador da equipe.

## 6. Proposta para integrar à `main`

A `main` é ancestral direta da `feature/migracao-web` (nenhum commit divergiu), e a `revisao/final` parte da `feature/migracao-web`.
Por isso a integração é um *fast-forward*, sem conflito:

1. A equipe revisa a `revisao/final` (commits separados por assunto).
2. Envia a branch para o repositório oficial e abre um Pull Request de `revisao/final` para `main`.
3. Faz o merge. A versão Swing continua no histórico (commits antigos da `main`) e o código Swing permanece no pacote `ui`, marcado
   como legado.

Nada foi enviado ao repositório oficial: isso depende da autorização da equipe.

## 7. Pendências e por quê

| Pendência | Por quê |
|---|---|
| Seção 9.6, Conclusões e Anexo A | **Concluídos** com o texto e as informações enviados pela equipe em 28/11/2026 |
| Aplicar a proposta de permissões | Depende de autorização; não se altera o banco original por iniciativa própria |
| Testar o backup com o PostgreSQL real | A lógica foi testada com comandos simulados; falta rodar uma vez no computador da demonstração |
| Pasta `docs/Evidencias/Engenharia_de_Software/` vazia | O material de planejamento ficou em `docs/planejamento/` (quadro, Kanban, linha do tempo e perguntas) |

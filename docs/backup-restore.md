# Backup e Restauração — Pixel Rent

Este documento separa duas coisas:

- **Seção 2 — o que foi executado:** backups e restaurações feitos pela equipe durante a validação do projeto, com as evidências
  guardadas em `docs/Evidencias/Banco_de_Dados_II/`.
- **Seção 4 — política de backup:** o script de backup automático (`scripts/backup/backup_pixelrent.cmd`), com retenção de 7 dias,
  conferência e registro do resultado, e as recomendações que ainda **não** estão implantadas (cópia externa, cifragem, teste periódico
  de restauração e arquivamento de WAL).

## 1. O que precisa ser copiado

| Parte | Ferramenta | Conteúdo | Observação |
|---|---|---|---|
| Banco `pixelrent` (ou o banco em uso) | `pg_dump` | Estrutura, dados, views, funções, procedures, triggers, extensão `pgcrypto` e os `GRANT`s | Não inclui papéis (roles) |
| Papéis do servidor | `pg_dumpall --globals-only` | `grp_admin`, `grp_atendente`, `usr_admin_teste`, `usr_atendente_teste` e as associações entre eles | Inclui os hashes de senha dos papéis com login; **não deve ir para o Git** |
| Configuração local | cópia manual | `config/pixelrent.properties` | Contém credenciais; fica fora do Git e fora deste procedimento |

Os `GRANT`s gravados no dump fazem referência aos grupos. Por isso, ao restaurar num servidor novo, os papéis precisam existir **antes**
da restauração: pelo arquivo de globais ou executando `sql/instalacao/00_roles_usuarios.sql`.

## 2. Procedimentos executados

### 2.1 Backup e restauração no notebook de um integrante (24/11/2026)

Objetivo: comprovar que o banco pode ser reinstalado em outra máquina e que a aplicação funciona sobre ele.

| Passo | O que as evidências mostram |
|---|---|
| Backup do banco | Arquivo em formato **custom**, compressão **gzip**, gerado às 19:27 do banco `pixelrent_instalacao_validacao` (PostgreSQL 18.7), com 155 entradas no índice (TOC). Fonte: `Inventario_Backup_PixelRent.txt`, que é a listagem do arquivo (`pg_restore -l`). |
| Restauração | Saída do `pg_restore` criando as ACLs de tabelas, sequências e views, encerrada com código de saída `0`. Fonte: `Evidencia_Restauracao_e_Backup_de_Roles.pdf`, quadro "restauração_banco_notebook". |
| Conferência da estrutura | No banco restaurado: 12 tabelas, 6 views, 3 funções, 2 procedures e 5 linhas de trigger (o `information_schema` mostra uma linha por evento: 3 de `trg_auditar_locacao` e 2 de `trg_item_locacao_status_midia`). Quadro "conferencia_estrutura_restaurada". |
| Permissões das views | `has_table_privilege` confirma que o administrador lê as seis views e o atendente só as quatro operacionais. Quadro "permissões bd". |
| Backup dos papéis | `pg_dumpall -h localhost -p 5432 -U postgres --globals-only -f "%USERPROFILE%\Downloads\Evidencias_PixelRent_Notebook\pixelrent_roles_globals.sql"`; arquivo de 1.857 bytes criado às 19:34. Quadro "backup_papeis_globais". |
| Papéis em outra instância | Login de `usr_admin_teste` e `usr_atendente_teste` numa instância na porta 5433, com `pg_has_role` confirmando o grupo de cada um. Quadro "restauracao_papeis_globais". O comando que carregou os papéis nessa instância não aparece na captura. |
| Aplicação sobre o banco restaurado | 22 testes de integração executados contra `pixelrent_restore` no notebook, sem falhas (BUILD SUCCESS às 19:32). Quadro "testes_integracao_notebook". |

Ambiente registrado: Windows 11, psql 18.7, Java 21.0.13 (Temurin), Maven 3.10.2.

### 2.2 Backup e restauração de validação final (26/11/2026)

Esta validação tem duas fases, em bancos diferentes:

- **Antes do backup, em `pixelrent_restore`:** teste funcional das regras de negócio.
- **Depois da restauração, em `pixelrent_restore_final_validacao`:** conferência de dados, objetos e permissões.

**Fase 1 — antes do backup (banco `pixelrent_restore`)**

| Passo | O que as evidências mostram |
|---|---|
| Teste funcional | O roteiro `sql/testes/teste_funcional_pixelrent_revisado_restore_e_principal.sql` foi executado em `pixelrent_restore` e concluiu as 9 etapas: subtipos e catálogo, licença vencida recusada, locação criada, segunda locação da mesma mídia recusada, devolução parcial com multa de R$ 20,00, devolução duplicada recusada, devolução final com multa de R$ 30,00 e mídia em manutenção, locação concluída com total de R$ 75,00 e auditoria (1 INSERT e 2 UPDATE), e DELETE registrado na auditoria com o funcionário da ação. Fonte: `Evidencia_Teste_Funcional_Completo.png`. O identificador da execução (`20261126173233185`) indica 26/11/2026 às 17:32, antes do backup das 18:01. A captura não mostra o nome do banco; a execução em `pixelrent_restore` é informação da equipe, coerente com a proteção do roteiro, que só aceita `pixelrent_restore` ou `pixelrent`. O roteiro termina com `ROLLBACK`, então os registros criados por ele não ficaram no banco nem no backup. |

**Fase 2 — backup e verificações após a restauração (banco `pixelrent_restore_final_validacao`)**

| Passo | O que as evidências mostram |
|---|---|
| Backup do banco | Arquivo custom com gzip, gerado às 18:01 do banco `pixelrent_restore` (PostgreSQL 18.6), 155 entradas no TOC, incluindo 23 restrições, 11 chaves estrangeiras, 12 índices, 2 triggers e 6 views. Fonte: `Inventario_Backup_Restore_20261126.txt`. |
| Restauração | Banco `pixelrent_restore_final_validacao`. |
| Contagem de registros | Mesmas quantidades nas 12 tabelas, antes e depois: `auditoria_locacao` 4, `cliente` 4, `funcionario` 2, `genero` 5, `item_locacao` 6, `jogo` 5, `jogo_plataforma` 10, `locacao` 5, `midia` 8, `midia_digital` 2, `midia_fisica` 6, `plataforma` 4. Fontes: `Evidencia_Contagem_Dados_Originais.png` e `Evidencia_Contagem_Dados_Restaurados.png`. |
| Objetos programáveis | Triggers habilitados, procedures instaladas e views executando no banco restaurado. Fontes: `Evidencia_Triggers_Habilitados.png`, `Evidencia_Procedures_Instaladas.png`, `Evidencia_Views_Executadas_Apos_Restauracao.png`. |
| Permissões | Administrador e atendente com `EXECUTE` nas duas procedures; atendente sem acesso ao catálogo e ao faturamento. Fontes: `Evidencia_Permissoes_Procedures_Restauracao.png` e `Evidencia_Politica_Acesso_Views_Restore.png`. |

O teste funcional de 9 etapas **não** foi executado em `pixelrent_restore_final_validacao`. O roteiro verifica o nome do banco e só
roda em `pixelrent_restore` ou `pixelrent`; em qualquer outro banco ele para com erro antes da primeira etapa. A comprovação no banco
restaurado é a da fase 2: mesmas contagens, objetos instalados e habilitados, views executando e permissões preservadas.

### 2.3 O que não foi registrado

- A linha de comando exata do `pg_dump` não aparece nas evidências; o formato e a compressão foram lidos do próprio arquivo de backup.
- Não há registro de restauração de um backup sobre o banco principal `pixelrent`: as restaurações foram feitas em bancos separados.
- Não há execução do teste funcional sobre um banco restaurado com nome diferente de `pixelrent_restore` ou `pixelrent`, pela proteção
  de nome descrita na seção 2.2.
- Os arquivos de backup (`.backup`/`.dump`) não fazem parte do repositório; só as listagens de conteúdo estão versionadas.

## 3. Como fazer (passo a passo)

Os comandos abaixo usam as ferramentas do PostgreSQL 18. No Windows, use o caminho completo
(`"C:\Program Files\PostgreSQL\18\bin\pg_dump.exe"`) ou inclua a pasta `bin` no `PATH`. As senhas são pedidas pelo próprio
cliente; não as escreva na linha de comando.

### 3.1 Gerar o backup

```bash
# Banco: formato custom (já sai compactado)
pg_dump -h localhost -p 5432 -U postgres -F c -f pixelrent_AAAAMMDD.backup pixelrent

# Papéis (grupos, usuários e associações). Guardar fora do repositório.
pg_dumpall -h localhost -p 5432 -U postgres --globals-only -f pixelrent_roles_globals.sql

# Conferir o conteúdo do backup sem restaurar
pg_restore -l pixelrent_AAAAMMDD.backup > inventario_backup.txt
```

### 3.2 Restaurar

```bash
# 1. Papéis — use UMA das opções:
psql -h localhost -p 5432 -U postgres -f pixelrent_roles_globals.sql          # papéis do backup, com as senhas
psql -h localhost -p 5432 -U postgres -f sql/instalacao/00_roles_usuarios.sql  # papéis sem senha; definir depois

# 2. Banco vazio e restauração
createdb -h localhost -p 5432 -U postgres pixelrent_restore
pg_restore -h localhost -p 5432 -U postgres -d pixelrent_restore pixelrent_AAAAMMDD.backup

# 3. Reaplicar a política das views (garante o estado documentado)
psql -h localhost -p 5432 -U postgres -d pixelrent_restore -f sql/instalacao/03_grants_views.sql
```

Em servidor que já tem os papéis, o `psql -f pixelrent_roles_globals.sql` informa que eles já existem; isso não impede a restauração.
Se a restauração for feita para testes, configure `db.name=pixelrent_restore` em `config/pixelrent.properties`.

### 3.3 Conferir a restauração

```sql
-- Objetos (compare com: 12 tabelas, 6 views, 3 funções, 2 procedures, 2 triggers)
SELECT 'tabelas', count(*) FROM pg_tables WHERE schemaname = 'public'
UNION ALL SELECT 'views', count(*) FROM pg_views WHERE schemaname = 'public'
UNION ALL SELECT 'funcoes', count(*) FROM pg_proc p
  WHERE p.pronamespace = 'public'::regnamespace AND p.prokind = 'f'
    AND NOT EXISTS (SELECT 1 FROM pg_depend d WHERE d.classid = 'pg_proc'::regclass AND d.objid = p.oid AND d.deptype = 'e')
UNION ALL SELECT 'procedures', count(*) FROM pg_proc WHERE pronamespace = 'public'::regnamespace AND prokind = 'p'
UNION ALL SELECT 'triggers', count(*) FROM pg_trigger WHERE NOT tgisinternal;

-- Registros: compare cada tabela com o banco de origem
SELECT 'cliente', count(*) FROM cliente
UNION ALL SELECT 'locacao', count(*) FROM locacao
UNION ALL SELECT 'item_locacao', count(*) FROM item_locacao;   -- repetir para as 12 tabelas
```

Para testar também as regras de negócio, use o roteiro `sql/testes/teste_funcional_pixelrent_revisado_restore_e_principal.sql`. Ele
percorre locação, devolução, multa e auditoria e termina com `ROLLBACK`, sem deixar alterações. **Atenção:** por proteção, o roteiro só
roda em bancos chamados `pixelrent_restore` ou `pixelrent`. Num banco restaurado com outro nome (como `pixelrent_restore_final_validacao`),
ele para com erro; nesse caso, a verificação fica restrita às consultas acima.

Da mesma forma, `mvn verify` só executa os testes de integração de leitura em `pixelrent_restore`, que é o nome fixado nos testes.

## 4. Política de backup

### 4.1 Backup automático (implantado)

O script [`scripts/backup/backup_pixelrent.cmd`](../scripts/backup/backup_pixelrent.cmd) faz, a cada execução:

| Passo | Comando | Para quê |
|---|---|---|
| 1. Banco | `pg_dump -F c` | Backup completo em formato custom, já compactado, com data e hora no nome (`pixelrent_AAAA-MM-DD_HHMM.backup`) |
| 2. Papéis | `pg_dumpall --roles-only --no-role-passwords` | Grupos, usuários e associações, **sem** os hashes de senha |
| 3. Conferência | `pg_restore -l` | Confirma que o arquivo gerado tem um índice legível |
| 4. Retenção | `forfiles /d -7` | Apaga os backups com mais de 7 dias |
| 5. Registro | `backup.log` | Uma linha `OK` ou `FALHA` por execução, com a data |

Os arquivos ficam em `%USERPROFILE%\Backups\PixelRent`, fora do repositório. O backup só **lê** o banco.

**Senha.** O script não contém senha. Ele usa a opção `-w` (nunca perguntar) e lê a senha do arquivo
`%APPDATA%\postgresql\pgpass.conf`, do próprio PostgreSQL, que fica só no computador e não vai para o Git. Cada linha do arquivo
segue o formato `host:porta:banco:usuario:senha`; para este script, basta uma linha começando por `localhost:5432:*:postgres:`
seguida da senha.

**Agendamento.** Feito uma vez em cada computador onde o banco roda, no `cmd`, dentro da pasta do projeto:

```cmd
schtasks /Create /TN "PixelRent Backup" /SC DAILY /ST 23:00 /TR "\"%CD%\scripts\backup\backup_pixelrent.cmd\""
```

Para conferir o agendamento: `schtasks /Query /TN "PixelRent Backup"`. Para remover: `schtasks /Delete /TN "PixelRent Backup"`.

A restauração de um backup gerado pelo script segue a seção 3.2.

### 4.2 Recomendações ainda não implantadas

Para uso numa locadora real, a política deve ser completada com os itens abaixo. **Eles não existem hoje no projeto.**

| Item | Recomendação | Motivo |
|---|---|---|
| Backup extra | Um backup manual antes de qualquer alteração de estrutura | O backup diário pode ter até um dia de diferença |
| Retenção semanal | Guardar, além dos 7 diários, 4 backups semanais | Permite voltar a um ponto anterior a um erro descoberto dias depois |
| Local | Ao menos uma cópia fora do computador do servidor (outro disco ou armazenamento externo) | Uma falha de disco não pode levar o banco e o backup juntos |
| Proteção | Cifrar ou restringir o acesso aos arquivos de backup | Contêm dados de clientes |
| Teste | Restaurar periodicamente num banco separado e repetir a conferência da seção 3.3 | Backup que nunca foi restaurado não está comprovado |
| Recuperação a um ponto no tempo | Avaliar arquivamento de WAL (`archive_mode`) se a perda de um dia de movimento for inaceitável | O `pg_dump` só recupera até o momento do último backup |

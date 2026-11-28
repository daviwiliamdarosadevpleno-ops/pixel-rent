# Políticas de Acesso — Pixel Rent

> Os privilégios abaixo foram lidos do catálogo do PostgreSQL (`has_table_privilege`, `has_sequence_privilege`, `pg_proc.proacl`)
> depois de instalar o banco na ordem oficial: `00_roles_usuarios.sql` → `pixelrent_estrutura_completa.sql` → `03_grants_views.sql`
> → `04_dados_iniciais.sql`. As regras da aplicação vêm de `PoliticaAcesso.java` e `ConfiguracaoSegurancaWeb.java`.

## 1. Visão geral

O controle de acesso do Pixel Rent tem duas camadas que se complementam:

|Camada|Quem é identificado|Onde está definida|O que controla|
|-|-|-|-|
|**Banco de dados**|O papel (role) PostgreSQL usado na conexão|`sql/instalacao/00_roles_usuarios.sql`, GRANTs do dump e `sql/instalacao/03_grants_views.sql`|Quais tabelas, views, sequências e rotinas podem ser usadas|
|**Aplicação**|O funcionário autenticado (tabela `funcionario`)|`security/PoliticaAcesso.java`, `security/Permissao.java`, `web/ConfiguracaoSegurancaWeb.java`|Quais telas e ações o funcionário vê e executa|

A ligação entre as duas é o **perfil do funcionário**: quem tem perfil `FUNCIONARIO` (atendente) trabalha numa conexão aberta com o
usuário de banco configurado em `db.atendente.user`, membro de `grp_atendente`; quem tem perfil `ADMINISTRADOR` usa `db.admin.user`,
membro de `grp_admin`. Assim, mesmo que uma verificação da aplicação falhe, o banco continua limitando o que a conexão pode fazer.

O próprio login é feito pela função `fn_autenticar_funcionario`, chamada numa conexão **somente leitura** com o usuário do atendente
(o perfil de menor privilégio). A senha é comparada com o hash bcrypt dentro do banco; a aplicação nunca lê `senha_hash`.

## 2. Papéis do banco

Seguindo o princípio do menor privilégio, os privilégios são concedidos a **grupos** sem login, e os usuários que conectam apenas
herdam os privilégios do seu grupo.

|Papel|Tipo|Login|Membro de|Finalidade|
|-|-|-|-|-|
|`grp_admin`|Grupo|Não (`NOLOGIN`)|—|Privilégios do perfil administrador|
|`grp_atendente`|Grupo|Não (`NOLOGIN`)|—|Privilégios do perfil atendente|
|`usr_admin_teste`|Usuário|Sim (`LOGIN INHERIT`)|`grp_admin`|Conexão da aplicação para administradores (ambiente da equipe)|
|`usr_atendente_teste`|Usuário|Sim (`LOGIN INHERIT`)|`grp_atendente`|Conexão da aplicação para atendentes e para o login|

* Nenhum dos quatro papéis é superusuário, nem pode criar bancos ou papéis.
* `00_roles_usuarios.sql` **não define senhas**: elas são definidas pelo administrador do PostgreSQL no próprio servidor
(`ALTER ROLE ... PASSWORD ...`) e informadas à aplicação em `config/pixelrent.properties`, que é ignorado pelo Git.
* Os nomes `usr_*_teste` são os do ambiente de desenvolvimento e validação da equipe. Em outra instalação podem ser criados usuários
com outros nomes, desde que sejam membros dos grupos e estejam configurados em `db.admin.user` e `db.atendente.user`.

## 3. Matriz de privilégios

Legenda: **S** = SELECT, **I** = INSERT, **U** = UPDATE, **D** = DELETE, **T** = TRUNCATE, **—** = nenhum privilégio.

### 3.1 Tabelas

|Tabela|`grp_admin`|`grp_atendente`|Observação|
|-|-|-|-|
|`genero`|S I U D T|S|Atendente só consulta|
|`plataforma`|S I U D T|S|Atendente só consulta|
|`jogo`|S I U D T|S I U|Atendente cadastra e edita, mas não exclui|
|`jogo_plataforma`|S I U D T|S I|Atendente associa plataformas ao cadastrar o jogo|
|`midia`|S I U D T|S|Cadastro de mídias é administrativo|
|`midia_fisica`|S I U D T|S|Idem|
|`midia_digital`|S I U D T|S|Idem|
|`cliente`|S I U D T|S I U|Atendente cadastra, edita e inativa; não exclui|
|`funcionario`|S I U D T|—|Atendente não lê funcionários nem hashes|
|`locacao`|S I U D T|—|Atendente só opera pelas procedures (seção 4)|
|`item_locacao`|S I U D T|—|Idem|
|`auditoria_locacao`|**S**|—|Ninguém altera a auditoria pela aplicação; só a trigger grava|

O `grp_admin` também tem `REFERENCES` e `TRIGGER` nas tabelas em que tem os demais privilégios (concedidos pelo `GRANT ALL` do dump).

### 3.2 Views

|View|`grp_admin`|`grp_atendente`|
|-|-|-|
|`vw_catalogo_disponivel`|S|—|
|`vw_faturamento_mensal`|S|—|
|`vw_historico_cliente`|S|S|
|`vw_jogos_mais_alugados`|S|S|
|`vw_locacoes_ativas`|S|S|
|`vw_locacoes_atrasadas`|S|S|

`03_grants_views.sql` remove qualquer concessão anterior nas seis views e concede de novo somente o que está acima. O faturamento é
informação gerencial; por isso fica restrito ao administrador. A tela de nova locação do atendente lista as mídias disponíveis
consultando `midia`, `midia_fisica` e `midia_digital` com o mesmo critério da view (`OperacaoDao`), sem acesso direto à
`vw_catalogo_disponivel`.

### 3.3 Sequências

|Sequência|`grp_admin`|`grp_atendente`|
|-|-|-|
|`cliente_id_cliente_seq`|USAGE, SELECT, UPDATE|USAGE|
|`jogo_id_jogo_seq`|USAGE, SELECT, UPDATE|USAGE|
|`funcionario_…`, `genero_…`, `plataforma_…`, `midia_…`, `locacao_…`, `item_locacao_…` (`_seq`)|USAGE, SELECT, UPDATE|—|
|`auditoria_locacao_id_auditoria_seq`|—|—|

O atendente só precisa gerar chaves nas tabelas em que insere diretamente (`cliente` e `jogo`); `jogo_plataforma` não tem sequência.
Ninguém além do dono usa a sequência da auditoria, porque só a trigger (`SECURITY DEFINER`) insere nessa tabela.

### 3.4 Funções e procedures

|Rotina|Tipo|EXECUTE|`SECURITY DEFINER`|`search_path` fixado|
|-|-|-|-|-|
|`fn_autenticar_funcionario(login, senha)`|Função|`grp_admin`, `grp_atendente`|Sim|`pg_catalog, public`|
|`sp_realizar_locacao(...)`|Procedure|`grp_admin`, `grp_atendente`|Sim|`pg_catalog, public, pg_temp`|
|`sp_registrar_devolucao(...)`|Procedure|`grp_admin`, `grp_atendente`|Sim|`pg_catalog, public`|
|`fn_atualizar_status_midia()`|Função de trigger|Padrão (`PUBLIC`)|Sim|`pg_catalog, public`|
|`fn_auditar_locacao()`|Função de trigger|Padrão (`PUBLIC`)|Sim|`pg_catalog, public`|

* As três rotinas chamadas pela aplicação tiveram o `EXECUTE` de `PUBLIC` revogado e concedido apenas aos grupos.
* As funções de trigger mantêm o padrão do PostgreSQL, mas não podem ser chamadas diretamente: só são executadas pelas triggers.
* Por serem `SECURITY DEFINER`, as rotinas rodam com os privilégios do dono (`postgres`). O `search_path` fixado impede que um
objeto com o mesmo nome criado em outro schema seja usado no lugar do original. Esse ajuste em `sp_realizar_locacao` foi feito pelo
script `sql/migracao/02_correcao_security_search_path_sp_realizar_locacao_pixelrent.sql` e já está incorporado ao dump de estrutura.

### 3.5 Schema

|Schema|`grp_admin`|`grp_atendente`|Demais usuários|
|-|-|-|-|
|`public`|USAGE|USAGE|USAGE (padrão `PUBLIC`); `CREATE` apenas para o dono do banco|

## 4. Como o atendente opera locações sem acesso às tabelas

O atendente não tem nenhum privilégio em `locacao`, `item_locacao` nem `auditoria_locacao`. Mesmo assim, consegue registrar locações e
devoluções, porque:

1. a aplicação chama `sp_realizar_locacao` e `sp_registrar_devolucao`, que têm `EXECUTE` para o grupo e rodam como o dono;
2. as procedures aplicam as regras (cliente ativo, mídia disponível, licença válida, prazo, multa, conclusão da locação);
3. as triggers `trg_item_locacao_status_midia` e `trg_auditar_locacao` atualizam o status da mídia e gravam a auditoria;
4. para consultar, o atendente usa as quatro views operacionais.

Assim, a única forma de o atendente alterar dados de locação é pelo caminho que valida as regras. Na mesma transação, a aplicação
informa o funcionário logado com `set_config('app.id_funcionario', ..., true)`, e a auditoria grava tanto o papel PostgreSQL
(`usuario_bd`) quanto o funcionário da aplicação (`id_funcionario_acao`).

## 5. Permissões da aplicação

O perfil do funcionário define as permissões (`PoliticaAcesso`). O Spring Security exige a autoridade `PERM_<permissão>` em cada rota, e os
services verificam a permissão novamente antes de executar a ação, para que esconder um item do menu não seja a única proteção.

|Permissão|Rota protegida|Atendente (`FUNCIONARIO`)|Administrador|
|-|-|-|-|
|`CLIENTES`|`/clientes/**`|✔|✔|
|`JOGOS`|`/jogos/**`|✔|✔|
|`JOGOS_EXCLUIR`|exclusão de jogo (verificada no service)|—|✔|
|`JOGOS_PLATAFORMAS`|alteração de plataformas de jogo existente (verificada no service)|—|✔|
|`LOCACOES`|`/locacoes/**`|✔|✔|
|`DEVOLUCOES`|`/devolucoes/**`|✔|✔|
|`CONSULTAS`|`/consultas/**`|✔|✔|
|`RELATORIO_JOGOS_MAIS_ALUGADOS`|`/relatorios/jogos-mais-alugados/**`|✔|✔|
|`GENEROS`|`/generos/**`|—|✔|
|`PLATAFORMAS`|`/plataformas/**`|—|✔|
|`MIDIAS`|`/midias/**`|—|✔|
|`FUNCIONARIOS`|`/funcionarios/**`|—|✔|
|`MANUTENCAO`|`/manutencao/**`|—|✔|
|`RELATORIO_FATURAMENTO_MENSAL`|`/relatorios/faturamento-mensal/**`|—|✔|
|`AUDITORIA`|`/auditoria/**`|—|✔|

O atendente tem 6 das 15 permissões; o administrador tem todas. Qualquer outra rota exige apenas estar autenticado; a tela de login e
os arquivos estáticos são públicos.

## 6. Como verificar

Consulta para conferir a matriz de tabelas e views num banco instalado (executar como administrador do PostgreSQL):

```sql
SELECT c.relname AS objeto,
       CASE c.relkind WHEN 'v' THEN 'view' ELSE 'tabela' END AS tipo,
       (SELECT string_agg(p, ',') FROM unnest(ARRAY['SELECT','INSERT','UPDATE','DELETE','TRUNCATE']) p
         WHERE has_table_privilege('grp_admin', c.oid, p))     AS grp_admin,
       (SELECT string_agg(p, ',') FROM unnest(ARRAY['SELECT','INSERT','UPDATE','DELETE','TRUNCATE']) p
         WHERE has_table_privilege('grp_atendente', c.oid, p)) AS grp_atendente
  FROM pg_class c
 WHERE c.relnamespace = 'public'::regnamespace AND c.relkind IN ('r', 'v')
 ORDER BY c.relkind, c.relname;
```

Evidências já registradas pela equipe (`docs/Evidencias/Banco_de_Dados_II/`):

* `Evidencia_Politica_Acesso_Views_Restore.png`: o atendente não lê `vw_catalogo_disponivel` nem `vw_faturamento_mensal`.
* `Evidencia_Permissoes_Procedures_Restauracao.png`: `usr_admin_teste` e `usr_atendente_teste` têm `EXECUTE` nas duas procedures
(banco `pixelrent_restore_final_validacao`, 26/11/2026).
* `Evidencia_Restauracao_e_Backup_de_Roles.pdf`: permissões das views e login dos dois usuários em outra instância após restaurar os papéis.

Testes automatizados (`src/test/java/.../integracao/`): `ConexaoPerfisIT` confere que cada usuário configurado pertence somente ao
grupo do seu perfil; `OperacaoLeituraIT` confere o acesso às views operacionais e o `EXECUTE` nas procedures. `PoliticaAcessoTest`
confere as permissões de cada perfil na aplicação.

## 7. Limitações conhecidas

- **Privilégios amplos do administrador nas tabelas operacionais.** `grp_admin` possui `DELETE` e `TRUNCATE` nas tabelas operacionais, inclusive `locacao` e `item_locacao`. A tabela `auditoria_locacao` é exceção: o grupo possui somente `SELECT`. Embora a aplicação não ofereça exclusão de locações, o privilégio existe diretamente no banco. Uma política mais restrita poderia revogar esses privilégios das tabelas transacionais. A exclusão de uma locação, se ocorrer, fica registrada na auditoria (`DELETE`), como demonstrado no teste funcional.


- **Proposta de ajuste (revisão final, não aplicada aos bancos da equipe).** O script `sql/migracao/03_proposta_permissoes_admin.sql` retira do `grp_admin` os privilégios `TRUNCATE`, `REFERENCES` e `TRIGGER`, que a aplicação não usa, e cria o grupo opcional `grp_auditor`, com `SELECT` somente em `auditoria_locacao`. O `DELETE` é mantido porque toda exclusão em `locacao` fica na auditoria e os testes de escrita apagam os próprios registros. O GitHub Actions aplica a proposta num banco descartável, confirma que o `TRUNCATE` é recusado e roda novamente os testes de escrita.

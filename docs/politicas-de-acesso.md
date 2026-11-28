# Políticas de Acesso — Pixel Rent

> Os privilégios abaixo foram lidos do catálogo do PostgreSQL (`has\\\\\\\\\\\\\\\_table\\\\\\\\\\\\\\\_privilege`, `has\\\\\\\\\\\\\\\_sequence\\\\\\\\\\\\\\\_privilege`, `pg\\\\\\\\\\\\\\\_proc.proacl`)
> depois de instalar o banco na ordem oficial: `00\\\\\\\\\\\\\\\_roles\\\\\\\\\\\\\\\_usuarios.sql` → `pixelrent\\\\\\\\\\\\\\\_estrutura\\\\\\\\\\\\\\\_completa.sql` → `03\\\\\\\\\\\\\\\_grants\\\\\\\\\\\\\\\_views.sql`
> → `04\\\\\\\\\\\\\\\_dados\\\\\\\\\\\\\\\_iniciais.sql`. As regras da aplicação vêm de `PoliticaAcesso.java` e `ConfiguracaoSegurancaWeb.java`.

## 1\. Visão geral

O controle de acesso do Pixel Rent tem duas camadas que se complementam:

|Camada|Quem é identificado|Onde está definida|O que controla|
|-|-|-|-|
|**Banco de dados**|O papel (role) PostgreSQL usado na conexão|`sql/instalacao/00\\\\\\\\\\\\\\\_roles\\\\\\\\\\\\\\\_usuarios.sql`, GRANTs do dump e `sql/instalacao/03\\\\\\\\\\\\\\\_grants\\\\\\\\\\\\\\\_views.sql`|Quais tabelas, views, sequências e rotinas podem ser usadas|
|**Aplicação**|O funcionário autenticado (tabela `funcionario`)|`security/PoliticaAcesso.java`, `security/Permissao.java`, `web/ConfiguracaoSegurancaWeb.java`|Quais telas e ações o funcionário vê e executa|

A ligação entre as duas é o **perfil do funcionário**: quem tem perfil `FUNCIONARIO` (atendente) trabalha numa conexão aberta com o
usuário de banco configurado em `db.atendente.user`, membro de `grp\\\\\\\\\\\\\\\_atendente`; quem tem perfil `ADMINISTRADOR` usa `db.admin.user`,
membro de `grp\\\\\\\\\\\\\\\_admin`. Assim, mesmo que uma verificação da aplicação falhe, o banco continua limitando o que a conexão pode fazer.

O próprio login é feito pela função `fn\\\\\\\\\\\\\\\_autenticar\\\\\\\\\\\\\\\_funcionario`, chamada numa conexão **somente leitura** com o usuário do atendente
(o perfil de menor privilégio). A senha é comparada com o hash bcrypt dentro do banco; a aplicação nunca lê `senha\\\\\\\\\\\\\\\_hash`.

## 2\. Papéis do banco

Seguindo o princípio do menor privilégio, os privilégios são concedidos a **grupos** sem login, e os usuários que conectam apenas
herdam os privilégios do seu grupo.

|Papel|Tipo|Login|Membro de|Finalidade|
|-|-|-|-|-|
|`grp\\\\\\\\\\\\\\\_admin`|Grupo|Não (`NOLOGIN`)|—|Privilégios do perfil administrador|
|`grp\\\\\\\\\\\\\\\_atendente`|Grupo|Não (`NOLOGIN`)|—|Privilégios do perfil atendente|
|`usr\\\\\\\\\\\\\\\_admin\\\\\\\\\\\\\\\_teste`|Usuário|Sim (`LOGIN INHERIT`)|`grp\\\\\\\\\\\\\\\_admin`|Conexão da aplicação para administradores (ambiente da equipe)|
|`usr\\\\\\\\\\\\\\\_atendente\\\\\\\\\\\\\\\_teste`|Usuário|Sim (`LOGIN INHERIT`)|`grp\\\\\\\\\\\\\\\_atendente`|Conexão da aplicação para atendentes e para o login|

* Nenhum dos quatro papéis é superusuário, nem pode criar bancos ou papéis.
* `00\\\\\\\\\\\\\\\_roles\\\\\\\\\\\\\\\_usuarios.sql` **não define senhas**: elas são definidas pelo administrador do PostgreSQL no próprio servidor
(`ALTER ROLE ... PASSWORD ...`) e informadas à aplicação em `config/pixelrent.properties`, que é ignorado pelo Git.
* Os nomes `usr\\\\\\\\\\\\\\\_\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\_teste` são os do ambiente de desenvolvimento e validação da equipe. Em outra instalação podem ser criados usuários
com outros nomes, desde que sejam membros dos grupos e estejam configurados em `db.admin.user` e `db.atendente.user`.

## 3\. Matriz de privilégios

Legenda: **S** = SELECT, **I** = INSERT, **U** = UPDATE, **D** = DELETE, **T** = TRUNCATE, **—** = nenhum privilégio.

### 3.1 Tabelas

|Tabela|`grp\\\\\\\\\\\\\\\_admin`|`grp\\\\\\\\\\\\\\\_atendente`|Observação|
|-|-|-|-|
|`genero`|S I U D T|S|Atendente só consulta|
|`plataforma`|S I U D T|S|Atendente só consulta|
|`jogo`|S I U D T|S I U|Atendente cadastra e edita, mas não exclui|
|`jogo\\\\\\\\\\\\\\\_plataforma`|S I U D T|S I|Atendente associa plataformas ao cadastrar o jogo|
|`midia`|S I U D T|S|Cadastro de mídias é administrativo|
|`midia\\\\\\\\\\\\\\\_fisica`|S I U D T|S|Idem|
|`midia\\\\\\\\\\\\\\\_digital`|S I U D T|S|Idem|
|`cliente`|S I U D T|S I U|Atendente cadastra, edita e inativa; não exclui|
|`funcionario`|S I U D T|—|Atendente não lê funcionários nem hashes|
|`locacao`|S I U D T|—|Atendente só opera pelas procedures (seção 4)|
|`item\\\\\\\\\\\\\\\_locacao`|S I U D T|—|Idem|
|`auditoria\\\\\\\\\\\\\\\_locacao`|**S**|—|Ninguém altera a auditoria pela aplicação; só a trigger grava|

O `grp\\\\\\\\\\\\\\\_admin` também tem `REFERENCES` e `TRIGGER` nas tabelas em que tem os demais privilégios (concedidos pelo `GRANT ALL` do dump).

### 3.2 Views

|View|`grp\\\\\\\\\\\\\\\_admin`|`grp\\\\\\\\\\\\\\\_atendente`|
|-|-|-|
|`vw\\\\\\\\\\\\\\\_catalogo\\\\\\\\\\\\\\\_disponivel`|S|—|
|`vw\\\\\\\\\\\\\\\_faturamento\\\\\\\\\\\\\\\_mensal`|S|—|
|`vw\\\\\\\\\\\\\\\_historico\\\\\\\\\\\\\\\_cliente`|S|S|
|`vw\\\\\\\\\\\\\\\_jogos\\\\\\\\\\\\\\\_mais\\\\\\\\\\\\\\\_alugados`|S|S|
|`vw\\\\\\\\\\\\\\\_locacoes\\\\\\\\\\\\\\\_ativas`|S|S|
|`vw\\\\\\\\\\\\\\\_locacoes\\\\\\\\\\\\\\\_atrasadas`|S|S|

`03\\\\\\\\\\\\\\\_grants\\\\\\\\\\\\\\\_views.sql` remove qualquer concessão anterior nas seis views e concede de novo somente o que está acima. O faturamento é
informação gerencial; por isso fica restrito ao administrador. A tela de nova locação do atendente lista as mídias disponíveis
consultando `midia`, `midia\\\\\\\\\\\\\\\_fisica` e `midia\\\\\\\\\\\\\\\_digital` com o mesmo critério da view (`OperacaoDao`), sem acesso direto à
`vw\\\\\\\\\\\\\\\_catalogo\\\\\\\\\\\\\\\_disponivel`.

### 3.3 Sequências

|Sequência|`grp\\\\\\\\\\\\\\\_admin`|`grp\\\\\\\\\\\\\\\_atendente`|
|-|-|-|
|`cliente\\\\\\\\\\\\\\\_id\\\\\\\\\\\\\\\_cliente\\\\\\\\\\\\\\\_seq`|USAGE, SELECT, UPDATE|USAGE|
|`jogo\\\\\\\\\\\\\\\_id\\\\\\\\\\\\\\\_jogo\\\\\\\\\\\\\\\_seq`|USAGE, SELECT, UPDATE|USAGE|
|`funcionario\\\\\\\\\\\\\\\_…`, `genero\\\\\\\\\\\\\\\_…`, `plataforma\\\\\\\\\\\\\\\_…`, `midia\\\\\\\\\\\\\\\_…`, `locacao\\\\\\\\\\\\\\\_…`, `item\\\\\\\\\\\\\\\_locacao\\\\\\\\\\\\\\\_…` (`\\\\\\\\\\\\\\\_seq`)|USAGE, SELECT, UPDATE|—|
|`auditoria\\\\\\\\\\\\\\\_locacao\\\\\\\\\\\\\\\_id\\\\\\\\\\\\\\\_auditoria\\\\\\\\\\\\\\\_seq`|—|—|

O atendente só precisa gerar chaves nas tabelas em que insere diretamente (`cliente` e `jogo`); `jogo\\\\\\\\\\\\\\\_plataforma` não tem sequência.
Ninguém além do dono usa a sequência da auditoria, porque só a trigger (`SECURITY DEFINER`) insere nessa tabela.

### 3.4 Funções e procedures

|Rotina|Tipo|EXECUTE|`SECURITY DEFINER`|`search\\\\\\\\\\\\\\\_path` fixado|
|-|-|-|-|-|
|`fn\\\\\\\\\\\\\\\_autenticar\\\\\\\\\\\\\\\_funcionario(login, senha)`|Função|`grp\\\\\\\\\\\\\\\_admin`, `grp\\\\\\\\\\\\\\\_atendente`|Sim|`pg\\\\\\\\\\\\\\\_catalog, public`|
|`sp\\\\\\\\\\\\\\\_realizar\\\\\\\\\\\\\\\_locacao(...)`|Procedure|`grp\\\\\\\\\\\\\\\_admin`, `grp\\\\\\\\\\\\\\\_atendente`|Sim|`pg\\\\\\\\\\\\\\\_catalog, public, pg\\\\\\\\\\\\\\\_temp`|
|`sp\\\\\\\\\\\\\\\_registrar\\\\\\\\\\\\\\\_devolucao(...)`|Procedure|`grp\\\\\\\\\\\\\\\_admin`, `grp\\\\\\\\\\\\\\\_atendente`|Sim|`pg\\\\\\\\\\\\\\\_catalog, public`|
|`fn\\\\\\\\\\\\\\\_atualizar\\\\\\\\\\\\\\\_status\\\\\\\\\\\\\\\_midia()`|Função de trigger|Padrão (`PUBLIC`)|Sim|`pg\\\\\\\\\\\\\\\_catalog, public`|
|`fn\\\\\\\\\\\\\\\_auditar\\\\\\\\\\\\\\\_locacao()`|Função de trigger|Padrão (`PUBLIC`)|Sim|`pg\\\\\\\\\\\\\\\_catalog, public`|

* As três rotinas chamadas pela aplicação tiveram o `EXECUTE` de `PUBLIC` revogado e concedido apenas aos grupos.
* As funções de trigger mantêm o padrão do PostgreSQL, mas não podem ser chamadas diretamente: só são executadas pelas triggers.
* Por serem `SECURITY DEFINER`, as rotinas rodam com os privilégios do dono (`postgres`). O `search\\\\\\\\\\\\\\\_path` fixado impede que um
objeto com o mesmo nome criado em outro schema seja usado no lugar do original. Esse ajuste em `sp\\\\\\\\\\\\\\\_realizar\\\\\\\\\\\\\\\_locacao` foi feito pelo
script `sql/migracao/02\\\\\\\\\\\\\\\_correcao\\\\\\\\\\\\\\\_security\\\\\\\\\\\\\\\_search\\\\\\\\\\\\\\\_path\\\\\\\\\\\\\\\_sp\\\\\\\\\\\\\\\_realizar\\\\\\\\\\\\\\\_locacao\\\\\\\\\\\\\\\_pixelrent.sql` e já está incorporado ao dump de estrutura.

### 3.5 Schema

|Schema|`grp\\\\\\\\\\\\\\\_admin`|`grp\\\\\\\\\\\\\\\_atendente`|Demais usuários|
|-|-|-|-|
|`public`|USAGE|USAGE|USAGE (padrão `PUBLIC`); `CREATE` apenas para o dono do banco|

## 4\. Como o atendente opera locações sem acesso às tabelas

O atendente não tem nenhum privilégio em `locacao`, `item\\\\\\\\\\\\\\\_locacao` nem `auditoria\\\\\\\\\\\\\\\_locacao`. Mesmo assim, consegue registrar locações e
devoluções, porque:

1. a aplicação chama `sp\\\\\\\\\\\\\\\_realizar\\\\\\\\\\\\\\\_locacao` e `sp\\\\\\\\\\\\\\\_registrar\\\\\\\\\\\\\\\_devolucao`, que têm `EXECUTE` para o grupo e rodam como o dono;
2. as procedures aplicam as regras (cliente ativo, mídia disponível, licença válida, prazo, multa, conclusão da locação);
3. as triggers `trg\\\\\\\\\\\\\\\_item\\\\\\\\\\\\\\\_locacao\\\\\\\\\\\\\\\_status\\\\\\\\\\\\\\\_midia` e `trg\\\\\\\\\\\\\\\_auditar\\\\\\\\\\\\\\\_locacao` atualizam o status da mídia e gravam a auditoria;
4. para consultar, o atendente usa as quatro views operacionais.

Assim, a única forma de o atendente alterar dados de locação é pelo caminho que valida as regras. Na mesma transação, a aplicação
informa o funcionário logado com `set\\\\\\\\\\\\\\\_config('app.id\\\\\\\\\\\\\\\_funcionario', ..., true)`, e a auditoria grava tanto o papel PostgreSQL
(`usuario\\\\\\\\\\\\\\\_bd`) quanto o funcionário da aplicação (`id\\\\\\\\\\\\\\\_funcionario\\\\\\\\\\\\\\\_acao`).

## 5\. Permissões da aplicação

O perfil do funcionário define as permissões (`PoliticaAcesso`). O Spring Security exige a autoridade `PERM\\\\\\\\\\\\\\\_<permissão>` em cada rota, e os
services verificam a permissão novamente antes de executar a ação, para que esconder um item do menu não seja a única proteção.

|Permissão|Rota protegida|Atendente (`FUNCIONARIO`)|Administrador|
|-|-|-|-|
|`CLIENTES`|`/clientes/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|✔|✔|
|`JOGOS`|`/jogos/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|✔|✔|
|`JOGOS\\\\\\\\\\\\\\\_EXCLUIR`|exclusão de jogo (verificada no service)|—|✔|
|`JOGOS\\\\\\\\\\\\\\\_PLATAFORMAS`|alteração de plataformas de jogo existente (verificada no service)|—|✔|
|`LOCACOES`|`/locacoes/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|✔|✔|
|`DEVOLUCOES`|`/devolucoes/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|✔|✔|
|`CONSULTAS`|`/consultas/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|✔|✔|
|`RELATORIO\\\\\\\\\\\\\\\_JOGOS\\\\\\\\\\\\\\\_MAIS\\\\\\\\\\\\\\\_ALUGADOS`|`/relatorios/jogos-mais-alugados/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|✔|✔|
|`GENEROS`|`/generos/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|—|✔|
|`PLATAFORMAS`|`/plataformas/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|—|✔|
|`MIDIAS`|`/midias/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|—|✔|
|`FUNCIONARIOS`|`/funcionarios/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|—|✔|
|`MANUTENCAO`|`/manutencao/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|—|✔|
|`RELATORIO\\\\\\\\\\\\\\\_FATURAMENTO\\\\\\\\\\\\\\\_MENSAL`|`/relatorios/faturamento-mensal/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|—|✔|
|`AUDITORIA`|`/auditoria/\\\\\\\\\\\\\\\*\\\\\\\\\\\\\\\*`|—|✔|

O atendente tem 6 das 15 permissões; o administrador tem todas. Qualquer outra rota exige apenas estar autenticado; a tela de login e
os arquivos estáticos são públicos.

## 6\. Como verificar

Consulta para conferir a matriz de tabelas e views num banco instalado (executar como administrador do PostgreSQL):

```sql
SELECT c.relname AS objeto,
       CASE c.relkind WHEN 'v' THEN 'view' ELSE 'tabela' END AS tipo,
       (SELECT string\\\\\\\\\\\\\\\_agg(p, ',') FROM unnest(ARRAY\\\\\\\\\\\\\\\['SELECT','INSERT','UPDATE','DELETE','TRUNCATE']) p
         WHERE has\\\\\\\\\\\\\\\_table\\\\\\\\\\\\\\\_privilege('grp\\\\\\\\\\\\\\\_admin', c.oid, p))     AS grp\\\\\\\\\\\\\\\_admin,
       (SELECT string\\\\\\\\\\\\\\\_agg(p, ',') FROM unnest(ARRAY\\\\\\\\\\\\\\\['SELECT','INSERT','UPDATE','DELETE','TRUNCATE']) p
         WHERE has\\\\\\\\\\\\\\\_table\\\\\\\\\\\\\\\_privilege('grp\\\\\\\\\\\\\\\_atendente', c.oid, p)) AS grp\\\\\\\\\\\\\\\_atendente
  FROM pg\\\\\\\\\\\\\\\_class c
 WHERE c.relnamespace = 'public'::regnamespace AND c.relkind IN ('r', 'v')
 ORDER BY c.relkind, c.relname;
```

Evidências já registradas pela equipe (`docs/Evidencias/Banco\\\\\\\\\\\\\\\_de\\\\\\\\\\\\\\\_Dados\\\\\\\\\\\\\\\_II/`):

* `Evidencia\\\\\\\\\\\\\\\_Politica\\\\\\\\\\\\\\\_Acesso\\\\\\\\\\\\\\\_Views\\\\\\\\\\\\\\\_Restore.png`: o atendente não lê `vw\\\\\\\\\\\\\\\_catalogo\\\\\\\\\\\\\\\_disponivel` nem `vw\\\\\\\\\\\\\\\_faturamento\\\\\\\\\\\\\\\_mensal`.
* `Evidencia\\\\\\\\\\\\\\\_Permissoes\\\\\\\\\\\\\\\_Procedures\\\\\\\\\\\\\\\_Restauracao.png`: `usr\\\\\\\\\\\\\\\_admin\\\\\\\\\\\\\\\_teste` e `usr\\\\\\\\\\\\\\\_atendente\\\\\\\\\\\\\\\_teste` têm `EXECUTE` nas duas procedures
(banco `pixelrent\\\\\\\\\\\\\\\_restore\\\\\\\\\\\\\\\_final\\\\\\\\\\\\\\\_validacao`, 26/11/2026).
* `Evidencia\\\\\\\\\\\\\\\_Restauracao\\\\\\\\\\\\\\\_e\\\\\\\\\\\\\\\_Backup\\\\\\\\\\\\\\\_de\\\\\\\\\\\\\\\_Roles.pdf`: permissões das views e login dos dois usuários em outra instância após restaurar os papéis.

Testes automatizados (`src/test/java/.../integracao/`): `ConexaoPerfisIT` confere que cada usuário configurado pertence somente ao
grupo do seu perfil; `OperacaoLeituraIT` confere o acesso às views operacionais e o `EXECUTE` nas procedures. `PoliticaAcessoTest`
confere as permissões de cada perfil na aplicação.

## 7\. Limitações conhecidas

\- \*\*Privilégios amplos do administrador nas tabelas operacionais.\*\* `grp\_admin` possui `DELETE` e `TRUNCATE` nas tabelas operacionais, inclusive `locacao` e `item\_locacao`. A tabela `auditoria\_locacao` é exceção: o grupo possui somente `SELECT`. Embora a aplicação não ofereça exclusão de locações, o privilégio existe diretamente no banco. Uma política mais restrita poderia revogar esses privilégios das tabelas transacionais. A exclusão de uma locação, se ocorrer, fica registrada na auditoria (`DELETE`), como demonstrado no teste funcional.


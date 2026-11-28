# Pixel Rent — Bloco Operacional (Locações, Devoluções, Manutenção e Consultas)

## O que este pacote adiciona

- Registro de locações com um ou mais itens, cliente ativo e prazo em dias.
- Acompanhamento das mídias ainda pendentes de devolução.
- Devolução individual com opção de marcar a mídia como defeituosa.
- Tela administrativa de manutenção, com liberação após reparo.
- Painel de consultas com atrasos, multas estimadas, disponibilidade e histórico.
- Links no menu lateral e cards no painel principal.
- Testes de integração de leitura para views e permissões das procedures.

## Regras preservadas

- O registro da locação chama `public.sp_realizar_locacao`.
- A devolução chama `public.sp_registrar_devolucao`.
- O valor total, o prazo, a multa e as transições de status continuam sob responsabilidade das procedures/triggers existentes.
- Funcionário utiliza `LOCACOES`, `DEVOLUCOES` e `CONSULTAS`, conforme a política de acesso atual.
- Manutenção exige `MANUTENCAO` (administrador na política apresentada).
- A tela de manutenção só libera mídias com status `MANUTENCAO`. Licenças digitais vencidas continuam fora da view de catálogo disponível até que a validade seja renovada no cadastro da mídia.
- Nenhuma tabela, view, procedure, trigger ou permissão do banco é criada/alterada por este ZIP.

## Instalação

1. Pare o servidor com `Ctrl + C`.
2. Faça backup da pasta do projeto ou confirme que o estado atual está salvo no Git.
3. Extraia o ZIP na raiz de `pixel-rent-github`, preservando os caminhos e aceitando substituir os arquivos indicados.
4. Execute:

   ```bat
   mvn clean verify
   ```

5. Se o build passar, inicie usando o banco de testes:

   ```bat
   set PIXELRENT_DB_NAME=pixelrent_web_test
   mvn org.springframework.boot:spring-boot-maven-plugin:4.2.0:run
   ```

6. Abra `http://localhost:8080/`.

## Banco e testes

O `IntegracaoBase` já fixa os testes de integração em `pixelrent_restore` e abre conexões somente leitura. O novo `OperacaoLeituraIT` também é somente leitura: verifica acesso às views e `EXECUTE` nas duas procedures para os perfis configurados. O teste não cria locação nem registra devolução.

A aplicação precisa ter `SELECT` nas views `vw_locacoes_ativas`, `vw_locacoes_atrasadas` e `vw_historico_cliente` para os perfis que acessam as telas. Se o teste de view falhar por privilégio, não conceda permissões às tabelas `locacao`/`item_locacao` ao atendente; verifique os `GRANT SELECT` nas views já existentes, mantendo o encapsulamento previsto no banco.

As rotas já previstas em `ConfiguracaoSegurancaWeb` (`/locacoes/**`, `/devolucoes/**`, `/consultas/**`, `/manutencao/**`) são mantidas. A autorização dos services usa `PoliticaAcesso` também, não apenas a visibilidade do menu.

## Testes manuais recomendados (somente em `pixelrent_web_test`)

1. Entre como administrador e como atendente e confira o menu de acordo com as permissões.
2. Crie uma locação com um cliente de teste ativo, uma mídia disponível e um prazo pequeno (por exemplo, 2 dias).
3. Confirme que a mídia passa a `ALUGADA` e deixa de aparecer na lista de disponíveis.
4. Registre a devolução sem defeito e confira a multa calculada e o retorno a `DISPONIVEL`.
5. Faça outro teste com uma mídia de teste marcada como defeituosa e confira que ela aparece em Manutenção; libere-a após o reparo.
6. Confira o histórico e as consultas.

As etapas manuais alteram os dados do banco de teste. Não execute esse roteiro no banco original/de produção.

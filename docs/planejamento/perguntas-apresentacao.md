# Possíveis questionamentos da avaliação — Pixel Rent

> **Correção (01/12/2026).** Tainá Regina da Rocha Fraga, que constava como integrante, deixou a equipe e não participou do
> desenvolvimento. As contribuições antes atribuídas a ela (programação, documentação e conferência da versão final) foram feitas por
> Davi e João, com Luís, e passaram a constar em nome deles. A confirmação de 27/11 registrada em nome dela foi retirada.

> **Nota de atualização (29/11/2026).** Este documento registra o estado do projeto em 27/11/2026, antes do commit `f70ff36`
> (27/11, 21:32), que levou a versão web para a `main`, e antes da revisão final de 28 e 29/11 (de 121 para 135 testes, GitHub
> Actions, backup automático e outras mudanças). O estado atual está na seção 9.6 do README.

> Material de preparação para a apresentação oral, com o mesmo conteúdo da seção 9 de [quadro-retrospectivo.md](quadro-retrospectivo.md).
> Elaborado em 27/11/2026 com apoio de assistente de IA. As respostas separam o que é comprovado pelos registros do que é relato da
> equipe. O relato foi revisado e confirmado pela equipe em 27/11/2026 (corrigido em 01/12/2026), mas continua sendo relato, não evidência
> documental. As referências a seções (5.2, 8.4 etc.) apontam para o quadro retrospectivo.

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

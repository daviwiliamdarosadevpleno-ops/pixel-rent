package br.unoesc.pixelrent.service;

import br.unoesc.pixelrent.dao.OperacaoDao;
import br.unoesc.pixelrent.db.ConnectionProvider;
import br.unoesc.pixelrent.exception.AcessoNegadoException;
import br.unoesc.pixelrent.exception.ConfiguracaoException;
import br.unoesc.pixelrent.exception.DadosInvalidosException;
import br.unoesc.pixelrent.exception.FalhaTecnicaException;
import br.unoesc.pixelrent.model.ClienteOpcaoLocacao;
import br.unoesc.pixelrent.model.ItemHistoricoLocacao;
import br.unoesc.pixelrent.model.ItemLocacaoAtiva;
import br.unoesc.pixelrent.model.LocacaoAtrasada;
import br.unoesc.pixelrent.model.MidiaManutencao;
import br.unoesc.pixelrent.model.MidiaOpcaoLocacao;
import br.unoesc.pixelrent.model.PainelConsultas;
import br.unoesc.pixelrent.security.Permissao;
import br.unoesc.pixelrent.security.PoliticaAcesso;
import br.unoesc.pixelrent.security.Sessao;

import java.math.BigDecimal;
import java.sql.Connection;
import java.sql.SQLException;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Objects;

/**
 * Operações do atendimento que dependem das procedures do banco: locação, devolução,
 * liberação da manutenção e consultas operacionais.
 *
 * <p>Cada método exige a permissão correspondente na {@link PoliticaAcesso}, valida o que a tela
 * pode validar e delega a regra ao banco ({@code sp_realizar_locacao}, {@code sp_registrar_devolucao}
 * e as triggers). Os erros do banco são convertidos por {@link #traduzir(SQLException, String)}:
 * violações de regra viram {@link DadosInvalidosException}, com mensagem para o usuário, e as
 * demais viram {@link FalhaTecnicaException}.</p>
 */
public final class OperacaoService {

    /** Índice único parcial que impede dois itens de locação abertos para a mesma mídia. */
    static final String RESTRICAO_MIDIA_LOCACAO_ABERTA = "uq_midia_locacao_aberta";

    /** Mensagem exibida quando a mídia foi locada por outra operação antes da confirmação. */
    static final String MENSAGEM_MIDIA_INDISPONIVEL =
            "A mídia selecionada não está mais disponível: ela foi locada por outra operação. "
            + "Atualize a lista e selecione outra mídia.";

    /** Mensagem para as demais violações de unicidade, sem expor nomes internos do banco. */
    static final String MENSAGEM_UNICIDADE_GENERICA =
            "O banco recusou a operação porque já existe um registro com os mesmos dados.";

    private final ConnectionProvider provider;
    private final OperacaoDao dao;
    private final PoliticaAcesso politica;

    /**
     * Cria o service.
     *
     * @param provider fornece conexões com o papel do perfil
     * @param dao acesso às procedures e consultas operacionais
     * @param politica política de acesso por perfil
     */
    public OperacaoService(ConnectionProvider provider, OperacaoDao dao, PoliticaAcesso politica) {
        this.provider = Objects.requireNonNull(provider, "provider");
        this.dao = Objects.requireNonNull(dao, "dao");
        this.politica = Objects.requireNonNull(politica, "politica");
    }

    /**
     * Lista os itens de locações ainda não concluídas (view {@code vw_locacoes_ativas}).
     *
     * @param sessao funcionário autenticado
     * @return itens em aberto, ordenados pelo prazo de devolução (os que vencem antes primeiro)
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão LOCACOES
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public List<ItemLocacaoAtiva> listarLocacoesAtivas(Sessao sessao) {
        exigir(sessao, Permissao.LOCACOES);
        try (Connection c = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.listarLocacoesAtivas(c);
        } catch (SQLException e) {
            throw traduzir(e, "consultar as locações");
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso às locações.", e);
        }
    }

    /**
     * Lista os clientes ativos que podem ser escolhidos no formulário de locação.
     *
     * @param sessao funcionário autenticado
     * @return clientes ativos em ordem alfabética
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão LOCACOES
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public List<ClienteOpcaoLocacao> listarClientesAtivos(Sessao sessao) {
        exigir(sessao, Permissao.LOCACOES);
        try (Connection c = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.listarClientesAtivos(c);
        } catch (SQLException e) {
            throw traduzir(e, "consultar os clientes ativos");
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso aos clientes.", e);
        }
    }

    /**
     * Lista as mídias que podem ser locadas agora: status DISPONIVEL, com a linha especializada
     * cadastrada e, se digitais, com licença não vencida.
     *
     * <p>A lista é só uma sugestão para o formulário: o banco valida tudo de novo na confirmação,
     * porque outra operação pode locar a mesma mídia nesse meio tempo.</p>
     *
     * @param sessao funcionário autenticado
     * @return mídias disponíveis
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão LOCACOES
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public List<MidiaOpcaoLocacao> listarMidiasDisponiveis(Sessao sessao) {
        exigir(sessao, Permissao.LOCACOES);
        try (Connection c = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.listarMidiasDisponiveis(c);
        } catch (SQLException e) {
            throw traduzir(e, "consultar as mídias disponíveis");
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso às mídias.", e);
        }
    }

    /**
     * Registra uma locação com uma ou mais mídias para o cliente.
     *
     * <p>Valida a entrada (cliente informado, dias maior que zero, ao menos uma mídia, identificadores
     * positivos e sem repetição) e chama {@code sp_realizar_locacao} numa transação em que o
     * funcionário da sessão fica registrado para a auditoria. A procedure confere cliente e
     * funcionário ativos e calcula prazo e valor total; a trigger {@code trg_item_locacao_status_midia}
     * confere, para cada mídia, status DISPONIVEL, cadastro especializado e licença não vencida, e
     * marca a mídia como ALUGADA; o índice {@code uq_midia_locacao_aberta} impede dois itens abertos
     * para a mesma mídia. Qualquer recusa desfaz a locação inteira.</p>
     *
     * @param sessao funcionário autenticado; é ele quem fica registrado na locação e na auditoria
     * @param idCliente cliente que leva as mídias
     * @param idsMidias mídias escolhidas (pelo menos uma, sem repetição)
     * @param dias quantidade de dias até o prazo de devolução
     * @return identificador da locação criada
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão LOCACOES
     * @throws DadosInvalidosException se a entrada for inválida ou o banco recusar a locação
     *     (cliente inativo, mídia indisponível ou com licença vencida, mídia locada por outra
     *     operação etc.)
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public int criarLocacao(Sessao sessao, Integer idCliente, List<Integer> idsMidias, Integer dias) {
        exigir(sessao, Permissao.LOCACOES);
        if (idCliente == null || idCliente <= 0) throw new DadosInvalidosException("Selecione um cliente.");
        if (dias == null || dias <= 0) throw new DadosInvalidosException("Informe uma quantidade de dias maior que zero.");
        if (idsMidias == null || idsMidias.isEmpty()) throw new DadosInvalidosException("Selecione ao menos uma mídia.");
        LinkedHashSet<Integer> unicos = new LinkedHashSet<>();
        for (Integer id : idsMidias) {
            if (id == null || id <= 0) throw new DadosInvalidosException("A seleção contém uma mídia inválida.");
            unicos.add(id);
        }
        if (unicos.size() != idsMidias.size()) throw new DadosInvalidosException("Não selecione a mesma mídia mais de uma vez.");
        try (Connection c = provider.abrir(sessao.perfilConexao())) {
            return dao.realizarLocacao(c, idCliente, sessao.idFuncionario(), List.copyOf(unicos), dias);
        } catch (SQLException e) {
            throw traduzir(e, "registrar a locação");
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso às locações.", e);
        }
    }

    /**
     * Lista os itens ainda não devolvidos, para a tela de devoluções.
     *
     * @param sessao funcionário autenticado
     * @return itens pendentes de devolução
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão DEVOLUCOES
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public List<ItemLocacaoAtiva> listarItensPendentes(Sessao sessao) {
        exigir(sessao, Permissao.DEVOLUCOES);
        try (Connection c = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.listarItensPendentes(c);
        } catch (SQLException e) {
            throw traduzir(e, "consultar mídias pendentes de devolução");
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso às devoluções.", e);
        }
    }

    /**
     * Registra a devolução de uma mídia de uma locação.
     *
     * <p>Chama {@code sp_registrar_devolucao}, que grava a data, calcula a multa (dias de atraso ×
     * valor da diária do item), devolve a mídia para DISPONIVEL ou, se {@code comDefeito}, para
     * MANUTENCAO, e conclui a locação quando o último item é devolvido, somando as multas ao total.</p>
     *
     * @param sessao funcionário autenticado; fica registrado na auditoria
     * @param idLocacao locação do item
     * @param idMidia mídia devolvida
     * @param comDefeito {@code true} para encaminhar a mídia para manutenção
     * @return multa cobrada pelo atraso; zero se devolvida no prazo
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão DEVOLUCOES
     * @throws DadosInvalidosException se os identificadores forem inválidos ou o banco recusar
     *     (locação ou item inexistente, mídia já devolvida)
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public BigDecimal registrarDevolucao(Sessao sessao, int idLocacao, int idMidia, boolean comDefeito) {
        exigir(sessao, Permissao.DEVOLUCOES);
        if (idLocacao <= 0 || idMidia <= 0) throw new DadosInvalidosException("Identificador da devolução inválido.");
        try (Connection c = provider.abrir(sessao.perfilConexao())) {
            return dao.registrarDevolucao(c, idLocacao, idMidia, comDefeito, sessao.idFuncionario());
        } catch (SQLException e) {
            throw traduzir(e, "registrar a devolução");
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso às devoluções.", e);
        }
    }

    /**
     * Lista as mídias em manutenção.
     *
     * @param sessao funcionário autenticado
     * @return mídias com status MANUTENCAO
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão MANUTENCAO
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public List<MidiaManutencao> listarManutencao(Sessao sessao) {
        exigir(sessao, Permissao.MANUTENCAO);
        try (Connection c = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.listarMidiasManutencao(c);
        } catch (SQLException e) {
            throw traduzir(e, "consultar mídias em manutenção");
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso à manutenção.", e);
        }
    }

    /**
     * Devolve ao catálogo uma mídia que estava em manutenção.
     *
     * @param sessao funcionário autenticado
     * @param idMidia mídia reparada
     * @return {@code true} se a mídia estava em MANUTENCAO e passou para DISPONIVEL;
     *     {@code false} se ela não existe ou não estava em manutenção
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão MANUTENCAO
     * @throws DadosInvalidosException se o identificador não for positivo
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public boolean liberarManutencao(Sessao sessao, int idMidia) {
        exigir(sessao, Permissao.MANUTENCAO);
        if (idMidia <= 0) throw new DadosInvalidosException("Identificador de mídia inválido.");
        try (Connection c = provider.abrir(sessao.perfilConexao())) {
            return dao.liberarDaManutencao(c, idMidia);
        } catch (SQLException e) {
            throw traduzir(e, "liberar a mídia da manutenção");
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso à manutenção.", e);
        }
    }

    /**
     * Reúne as consultas operacionais numa única conexão somente leitura: locações ativas,
     * locações atrasadas, histórico e quantidade de mídias disponíveis.
     *
     * @param sessao funcionário autenticado
     * @return dados do painel de consultas
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão CONSULTAS
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public PainelConsultas consultarPainel(Sessao sessao) {
        exigir(sessao, Permissao.CONSULTAS);
        try (Connection c = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            List<ItemLocacaoAtiva> ativas = dao.listarLocacoesAtivas(c);
            List<LocacaoAtrasada> atrasadas = dao.listarAtrasadas(c);
            List<ItemHistoricoLocacao> historico = dao.listarHistorico(c);
            int disponiveis = dao.contarMidiasDisponiveis(c);
            return new PainelConsultas(ativas, atrasadas, historico, disponiveis);
        } catch (SQLException e) {
            throw traduzir(e, "consultar os indicadores e históricos");
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso às consultas.", e);
        }
    }

    private void exigir(Sessao sessao, Permissao permissao) {
        politica.exigir(sessao, permissao);
    }

    /**
     * Converte uma {@link SQLException} das operações em um erro de domínio.
     *
     * <p>Visibilidade de pacote para permitir testes unitários da tradução sem banco.</p>
     *
     * <p>SQLState {@code 23505} (violação de unicidade):</p>
     * <ul>
     *   <li>restrição {@value #RESTRICAO_MIDIA_LOCACAO_ABERTA}: a mídia já possui um item de locação
     *       sem devolução, normalmente porque outra operação a locou depois que o formulário foi
     *       aberto. Vira {@link DadosInvalidosException} com {@link #MENSAGEM_MIDIA_INDISPONIVEL};</li>
     *   <li>qualquer outra restrição única: vira {@link DadosInvalidosException} com
     *       {@link #MENSAGEM_UNICIDADE_GENERICA}, sem expor nomes internos ao usuário.</li>
     * </ul>
     * <p>Nos dois casos a {@link SQLException} original é mantida como causa. O rollback da
     * transação já foi feito pelo DAO antes de a exceção chegar aqui.</p>
     *
     * @param e        exceção recebida do banco
     * @param operacao descrição da operação, usada na mensagem de falha técnica
     * @return exceção de domínio correspondente
     */
    static RuntimeException traduzir(SQLException e, String operacao) {
        String mensagem = mensagemCompleta(e).toLowerCase();
        String estado = e.getSQLState();
        if ("23505".equals(estado)) {
            String restricao = restricaoViolada(e);
            DadosInvalidosException erro = RESTRICAO_MIDIA_LOCACAO_ABERTA.equals(restricao)
                    ? new DadosInvalidosException(MENSAGEM_MIDIA_INDISPONIVEL)
                    : new DadosInvalidosException(MENSAGEM_UNICIDADE_GENERICA);
            erro.initCause(e);
            return erro;
        }
        if ("P0001".equals(estado)) {
            if (mensagem.contains("cliente") && mensagem.contains("inativo"))
                return new DadosInvalidosException("O cliente selecionado está inativo.");
            if (mensagem.contains("cliente") && mensagem.contains("nao encontrado"))
                return new DadosInvalidosException("O cliente selecionado não foi encontrado.");
            if (mensagem.contains("funcionario") && mensagem.contains("inativo"))
                return new DadosInvalidosException("Seu usuário está inativo e não pode realizar a operação.");
            if (mensagem.contains("funcionario") && mensagem.contains("nao encontrado"))
                return new DadosInvalidosException("O funcionário da sessão não foi encontrado.");
            if (mensagem.contains("ja foi devolvida"))
                return new DadosInvalidosException("Esta mídia já foi devolvida.");
            if (mensagem.contains("item nao encontrado") || mensagem.contains("locacao") && mensagem.contains("nao encontrada"))
                return new DadosInvalidosException("A locação ou o item selecionado não foi encontrado.");
            if (mensagem.contains("licenca") && mensagem.contains("vencida"))
                return new DadosInvalidosException("Uma das licenças digitais está vencida.");
            if (mensagem.contains("nao esta disponivel") || mensagem.contains("lista de midias invalida"))
                return new DadosInvalidosException("Uma das mídias não está disponível ou a seleção é inválida.");
            if (mensagem.contains("quantidade de dias invalida"))
                return new DadosInvalidosException("Informe uma quantidade de dias maior que zero.");
            if (mensagem.contains("informe ao menos uma midia"))
                return new DadosInvalidosException("Selecione ao menos uma mídia.");
            if (mensagem.contains("nao possui cadastro especializado") || mensagem.contains("nao possui cadastro de licenca"))
                return new DadosInvalidosException("Uma das mídias possui cadastro especializado incompleto.");
            return new DadosInvalidosException("O banco recusou a operação. Confira cliente, mídias e disponibilidade.");
        }
        if ("23503".equals(estado))
            return new DadosInvalidosException("Um dos registros relacionados não existe mais.");
        if ("23514".equals(estado))
            return new DadosInvalidosException("Um dos valores informados não atende às regras do banco.");
        return new FalhaTecnicaException("Não foi possível " + operacao + ".", e);
    }

    /**
     * Descobre o nome da restrição violada.
     *
     * <p>Primeiro consulta {@code getServerErrorMessage().getConstraint()} do driver PostgreSQL
     * por reflexão, porque o driver está no escopo {@code runtime} do Maven e não pode ser
     * importado. Se esse dado não estiver disponível, procura o nome da restrição conhecida entre
     * aspas na mensagem, o que funciona também com mensagens do servidor em português.</p>
     *
     * @param e exceção recebida do banco (a cadeia {@code getNextException()} também é examinada)
     * @return nome da restrição, ou {@code null} se não for possível identificá-la
     */
    static String restricaoViolada(SQLException e) {
        for (SQLException atual = e; atual != null; atual = atual.getNextException()) {
            try {
                Object detalhe = atual.getClass().getMethod("getServerErrorMessage").invoke(atual);
                if (detalhe != null) {
                    Object nome = detalhe.getClass().getMethod("getConstraint").invoke(detalhe);
                    if (nome instanceof String texto && !texto.isBlank()) {
                        return texto;
                    }
                }
            } catch (ReflectiveOperationException | RuntimeException ignorada) {
                // Driver sem essa API: segue para a análise da mensagem.
            }
        }
        if (mensagemCompleta(e).contains("\"" + RESTRICAO_MIDIA_LOCACAO_ABERTA + "\"")) {
            return RESTRICAO_MIDIA_LOCACAO_ABERTA;
        }
        return null;
    }

    private static String mensagemCompleta(SQLException e) {
        StringBuilder sb = new StringBuilder();
        for (SQLException atual = e; atual != null; atual = atual.getNextException()) {
            if (atual.getMessage() != null) sb.append(' ').append(atual.getMessage());
        }
        return sb.toString();
    }
}

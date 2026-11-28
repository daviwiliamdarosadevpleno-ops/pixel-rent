package br.unoesc.pixelrent.service;

import br.unoesc.pixelrent.dao.JogoDao;
import br.unoesc.pixelrent.db.ConnectionProvider;
import br.unoesc.pixelrent.db.Transacao;
import br.unoesc.pixelrent.exception.ConfiguracaoException;
import br.unoesc.pixelrent.exception.DadosInvalidosException;
import br.unoesc.pixelrent.exception.FalhaTecnicaException;
import br.unoesc.pixelrent.model.Jogo;
import br.unoesc.pixelrent.model.RegistroCatalogo;
import br.unoesc.pixelrent.security.Permissao;
import br.unoesc.pixelrent.security.PoliticaAcesso;
import br.unoesc.pixelrent.security.Sessao;

import java.sql.Connection;
import java.sql.SQLException;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Objects;
import java.util.Optional;

/** Regras de negócio e autorização do catálogo de jogos. */
public final class JogoService {
    private final ConnectionProvider provider;
    private final JogoDao dao;
    private final PoliticaAcesso politica;

    /**
     * Cria o service.
     *
     * @param provider fornece conexões com o papel do perfil
     * @param dao acesso aos jogos
     * @param politica política de acesso por perfil
     */
    public JogoService(ConnectionProvider provider, JogoDao dao, PoliticaAcesso politica) {
        this.provider = Objects.requireNonNull(provider, "provider");
        this.dao = Objects.requireNonNull(dao, "dao");
        this.politica = Objects.requireNonNull(politica, "politica");
    }

    /**
     * Lista os jogos com gênero e plataformas.
     *
     * @param sessao funcionário autenticado
     * @param pesquisa trecho do título, do gênero ou de uma plataforma; vazio ou {@code null} não filtra
     * @return jogos encontrados
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão JOGOS
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public List<Jogo> listar(Sessao sessao, String pesquisa) {
        exigir(sessao);
        try (Connection conexao = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.listar(conexao, pesquisa);
        } catch (SQLException e) {
            throw traduzir(e, "consultar jogos", false);
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso aos jogos.", e);
        }
    }

    /**
     * Busca um jogo.
     *
     * @param sessao funcionário autenticado
     * @param id identificador, maior que zero
     * @return o jogo, ou vazio se não existir
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão JOGOS
     * @throws DadosInvalidosException se o identificador for inválido
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public Optional<Jogo> buscarPorId(Sessao sessao, int id) {
        exigir(sessao);
        validarId(id);
        try (Connection conexao = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.buscarPorId(conexao, id);
        } catch (SQLException e) {
            throw traduzir(e, "consultar o jogo", false);
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso aos jogos.", e);
        }
    }

    /**
     * Lista os gêneros para o formulário de jogo.
     *
     * @param sessao funcionário autenticado
     * @return gêneros cadastrados
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão JOGOS
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public List<RegistroCatalogo> listarGeneros(Sessao sessao) {
        exigir(sessao);
        try (Connection conexao = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.listarGeneros(conexao);
        } catch (SQLException e) {
            throw traduzir(e, "consultar gêneros", false);
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso aos gêneros.", e);
        }
    }

    /**
     * Lista as plataformas para o formulário de jogo.
     *
     * @param sessao funcionário autenticado
     * @return plataformas cadastradas
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão JOGOS
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public List<RegistroCatalogo> listarPlataformas(Sessao sessao) {
        exigir(sessao);
        try (Connection conexao = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.listarPlataformas(conexao);
        } catch (SQLException e) {
            throw traduzir(e, "consultar plataformas", false);
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso às plataformas.", e);
        }
    }

    /**
     * Cadastra um jogo com suas plataformas, numa transação.
     *
     * @param sessao funcionário autenticado
     * @param titulo título, obrigatório, até 150 caracteres
     * @param ano ano de lançamento, de 1970 a 2100
     * @param classificacao classificação indicativa, até 10 caracteres
     * @param idGenero gênero do jogo
     * @param plataformas plataformas do jogo; pelo menos uma
     * @return identificador do jogo cadastrado
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão JOGOS
     * @throws DadosInvalidosException se algum campo for inválido ou o banco recusar o cadastro
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public int cadastrar(Sessao sessao, String titulo, Integer ano,
                         String classificacao, Integer idGenero, List<Integer> plataformas) {
        exigir(sessao);
        Dados dados = validar(titulo, ano, classificacao, idGenero, plataformas, true);
        try (Connection conexao = provider.abrir(sessao.perfilConexao())) {
            return Transacao.executar(conexao, () -> {
                int id = dao.inserir(conexao, dados.titulo(), dados.ano(),
                        dados.classificacao(), dados.idGenero());
                dao.adicionarPlataformas(conexao, id, dados.plataformas());
                return id;
            });
        } catch (SQLException e) {
            throw traduzir(e, "cadastrar o jogo", false);
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso aos jogos.", e);
        }
    }

    /**
     * Atualiza um jogo. As plataformas só são substituídas se o perfil tiver JOGOS_PLATAFORMAS
     * (administrador); para o atendente, a lista recebida é ignorada e as associações não mudam.
     *
     * @param sessao funcionário autenticado
     * @param id jogo a alterar
     * @param titulo título, obrigatório, até 150 caracteres
     * @param ano ano de lançamento, de 1970 a 2100
     * @param classificacao classificação indicativa, até 10 caracteres
     * @param idGenero gênero do jogo
     * @param plataformas plataformas desejadas; obrigatórias só quando o perfil pode alterá-las
     * @return {@code true} se o jogo existe
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão JOGOS
     * @throws DadosInvalidosException se algum campo for inválido ou o banco recusar (por exemplo,
     *     retirar uma plataforma que tem mídias do jogo)
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public boolean atualizar(Sessao sessao, int id, String titulo, Integer ano,
                             String classificacao, Integer idGenero, List<Integer> plataformas) {
        exigir(sessao);
        validarId(id);
        boolean alteraPlataformas = podeAlterarPlataformas(sessao);
        Dados dados = validar(titulo, ano, classificacao, idGenero, plataformas, alteraPlataformas);
        try (Connection conexao = provider.abrir(sessao.perfilConexao())) {
            return Transacao.executar(conexao, () -> {
                boolean atualizado = dao.atualizar(conexao, id, dados.titulo(), dados.ano(),
                        dados.classificacao(), dados.idGenero());
                if (atualizado && alteraPlataformas) {
                    dao.substituirPlataformas(conexao, id, dados.plataformas());
                }
                return atualizado;
            });
        } catch (SQLException e) {
            throw traduzir(e, "atualizar o jogo", false);
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso aos jogos.", e);
        }
    }

    /**
     * Exclui um jogo e suas associações com plataformas (somente administrador).
     *
     * @param sessao funcionário autenticado
     * @param id jogo a excluir
     * @return {@code true} se o jogo existia
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão JOGOS_EXCLUIR
     * @throws DadosInvalidosException se o identificador for inválido ou o jogo tiver mídias
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public boolean excluir(Sessao sessao, int id) {
        exigir(sessao);
        politica.exigir(sessao, Permissao.JOGOS_EXCLUIR, "Somente administradores podem excluir jogos.");
        validarId(id);
        try (Connection conexao = provider.abrir(sessao.perfilConexao())) {
            return Transacao.executar(conexao, () -> {
                boolean excluido = dao.excluir(conexao, id);
                return excluido;
            });
        } catch (SQLException e) {
            throw traduzir(e, "excluir o jogo", true);
        } catch (ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível configurar o acesso aos jogos.", e);
        }
    }

    /**
     * Informa se o perfil pode excluir jogos (usado pela tela para mostrar o botão).
     *
     * @param sessao funcionário autenticado
     * @return {@code true} se o perfil tem {@link Permissao#JOGOS_EXCLUIR}
     */
    public boolean podeExcluir(Sessao sessao) {
        return sessao != null && politica.podeAcessar(sessao.perfil(), Permissao.JOGOS_EXCLUIR);
    }

    /**
     * Informa se o perfil pode alterar as plataformas de um jogo já cadastrado. Sem essa permissão,
     * a edição grava os demais dados e mantém as plataformas atuais.
     *
     * @param sessao funcionário autenticado
     * @return {@code true} se o perfil tem {@link Permissao#JOGOS_PLATAFORMAS}
     */
    public boolean podeAlterarPlataformas(Sessao sessao) {
        return sessao != null && politica.podeAcessar(sessao.perfil(), Permissao.JOGOS_PLATAFORMAS);
    }

    private void exigir(Sessao sessao) { politica.exigir(sessao, Permissao.JOGOS); }

    private static void validarId(int id) {
        if (id <= 0) throw new DadosInvalidosException("Identificador de jogo inválido.");
    }

    private static Dados validar(String titulo, Integer ano, String classificacao,
                                 Integer idGenero, List<Integer> plataformas,
                                 boolean exigirPlataformas) {
        if (titulo == null || titulo.isBlank()) throw new DadosInvalidosException("Informe o título do jogo.");
        String tituloOk = titulo.trim();
        if (tituloOk.length() > 150) throw new DadosInvalidosException("O título deve possuir no máximo 150 caracteres.");
        if (ano == null || ano < 1970 || ano > 2100) throw new DadosInvalidosException("Informe um ano entre 1970 e 2100.");
        String classificacaoOk = classificacao == null || classificacao.isBlank()
                ? "LIVRE" : classificacao.trim().toUpperCase();
        if (classificacaoOk.length() > 10) throw new DadosInvalidosException("A classificação indicativa deve possuir no máximo 10 caracteres.");
        if (idGenero == null || idGenero <= 0) throw new DadosInvalidosException("Selecione um gênero.");
        if (exigirPlataformas && (plataformas == null || plataformas.isEmpty())) {
            throw new DadosInvalidosException("Selecione ao menos uma plataforma.");
        }
        LinkedHashSet<Integer> unicas = new LinkedHashSet<>();
        if (plataformas != null) {
            for (Integer id : plataformas) {
                if (id == null || id <= 0) throw new DadosInvalidosException("Selecione plataformas válidas.");
                unicas.add(id);
            }
        }
        return new Dados(tituloOk, ano, classificacaoOk, idGenero, List.copyOf(unicas));
    }

    private static RuntimeException traduzir(SQLException e, String operacao, boolean exclusao) {
        if ("23503".equals(e.getSQLState())) {
            return new DadosInvalidosException(exclusao
                    ? "Não é possível excluir este jogo porque existem mídias ou registros associados."
                    : "O gênero ou uma das plataformas selecionadas não existe ou não está disponível.");
        }
        if ("23505".equals(e.getSQLState())) return new DadosInvalidosException("Já existe um registro com os dados informados.");
        return new FalhaTecnicaException("Não foi possível " + operacao + ".", e);
    }


    private record Dados(String titulo, int ano, String classificacao,
                         int idGenero, List<Integer> plataformas) { }
}

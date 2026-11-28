package br.unoesc.pixelrent.service;

import br.unoesc.pixelrent.dao.CatalogoNomeDao;
import br.unoesc.pixelrent.db.ConnectionProvider;
import br.unoesc.pixelrent.exception.ConfiguracaoException;
import br.unoesc.pixelrent.exception.DadosInvalidosException;
import br.unoesc.pixelrent.exception.FalhaTecnicaException;
import br.unoesc.pixelrent.model.RegistroCatalogo;
import br.unoesc.pixelrent.security.Permissao;
import br.unoesc.pixelrent.security.PoliticaAcesso;
import br.unoesc.pixelrent.security.Sessao;

import java.sql.Connection;
import java.sql.SQLException;
import java.util.List;
import java.util.Objects;
import java.util.Optional;

/**
 * Regras de negócio e autorização comuns aos cadastros auxiliares formados só por nome
 * (gêneros e plataformas).
 *
 * <p>Toda operação exige a permissão do cadastro, informada pela subclasse. As regras são:</p>
 * <ul>
 *   <li>o identificador precisa ser positivo;</li>
 *   <li>o nome é obrigatório, sem espaços nas pontas e com no máximo 50 caracteres
 *       (mesmo limite da coluna {@code nome} no banco);</li>
 *   <li>nome repetido (SQLState {@code 23505}) e exclusão de registro usado por um jogo
 *       (SQLState {@code 23503}) viram {@link DadosInvalidosException} com mensagem para o usuário;
 *       os demais erros de banco viram {@link FalhaTecnicaException}.</li>
 * </ul>
 * <p>Consultas usam conexão somente leitura; inclusão, alteração e exclusão usam conexão de
 * escrita, sempre com o papel do banco correspondente ao perfil da sessão.</p>
 */
public abstract class CatalogoNomeService {

    /** Tamanho máximo do nome, igual ao da coluna {@code nome} das tabelas. */
    static final int TAMANHO_MAXIMO_NOME = 50;

    private final ConnectionProvider provider;
    private final CatalogoNomeDao dao;
    private final PoliticaAcesso politica;
    private final Permissao permissao;
    private final Termo termo;

    /**
     * Como o registro é escrito nas mensagens: substantivo no singular e no plural e se é
     * feminino, para a concordância ("o gênero" / "a plataforma").
     *
     * @param singular substantivo no singular, em minúsculas
     * @param plural substantivo no plural, em minúsculas
     * @param feminino {@code true} para substantivo feminino
     */
    protected record Termo(String singular, String plural, boolean feminino) {

        /** Valida os campos. */
        public Termo {
            Objects.requireNonNull(singular, "singular");
            Objects.requireNonNull(plural, "plural");
        }

        String comArtigo() { return (feminino ? "a " : "o ") + singular; }
        String contracaoDe() { return (feminino ? "da " : "do ") + singular; }
        String contracaoAPlural() { return (feminino ? "às " : "aos ") + plural; }
        String indefinido() { return (feminino ? "uma " : "um ") + singular; }
        String demonstrativo() { return (feminino ? "esta " : "este ") + singular; }
        String pronome() { return feminino ? "ela" : "ele"; }
        String associado() { return feminino ? "associada" : "associado"; }
    }

    /**
     * Cria o service.
     *
     * @param provider fornece conexões com o papel do perfil
     * @param dao acesso à tabela do cadastro
     * @param politica política de acesso por perfil
     * @param permissao permissão exigida em todas as operações
     * @param termo como o registro é escrito nas mensagens
     */
    protected CatalogoNomeService(ConnectionProvider provider, CatalogoNomeDao dao, PoliticaAcesso politica,
            Permissao permissao, Termo termo) {
        this.provider = Objects.requireNonNull(provider, "provider");
        this.dao = Objects.requireNonNull(dao, "dao");
        this.politica = Objects.requireNonNull(politica, "politica");
        this.permissao = Objects.requireNonNull(permissao, "permissao");
        this.termo = Objects.requireNonNull(termo, "termo");
    }

    /**
     * Lista os registros, opcionalmente filtrando pelo nome.
     *
     * @param sessao funcionário autenticado
     * @param pesquisa trecho do nome; {@code null} ou em branco lista todos
     * @return registros em ordem alfabética
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão
     * @throws FalhaTecnicaException se o banco falhar
     */
    public List<RegistroCatalogo> listar(Sessao sessao, String pesquisa) {
        exigirPermissao(sessao);
        try (Connection conexao = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.listar(conexao, normalizarPesquisa(pesquisa));
        } catch (SQLException e) {
            throw traduzir(e, "consultar " + termo.plural(), false);
        } catch (ConfiguracaoException e) {
            throw falhaDeConfiguracao(e);
        }
    }

    /**
     * Busca um registro pelo identificador.
     *
     * @param sessao funcionário autenticado
     * @param id identificador positivo
     * @return o registro, ou vazio se não existir
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão
     * @throws DadosInvalidosException se o identificador não for positivo
     * @throws FalhaTecnicaException se o banco falhar
     */
    public Optional<RegistroCatalogo> buscarPorId(Sessao sessao, int id) {
        exigirPermissao(sessao);
        validarId(id);
        try (Connection conexao = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.buscarPorId(conexao, id);
        } catch (SQLException e) {
            throw traduzir(e, "consultar " + termo.comArtigo(), false);
        } catch (ConfiguracaoException e) {
            throw falhaDeConfiguracao(e);
        }
    }

    /**
     * Cadastra um registro.
     *
     * @param sessao funcionário autenticado
     * @param nome nome informado no formulário
     * @return o registro gravado, com o identificador gerado
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão
     * @throws DadosInvalidosException se o nome for inválido ou já existir
     * @throws FalhaTecnicaException se o banco falhar
     */
    public RegistroCatalogo cadastrar(Sessao sessao, String nome) {
        exigirPermissao(sessao);
        String validado = validarNome(nome);
        try (Connection conexao = provider.abrir(sessao.perfilConexao())) {
            return dao.inserir(conexao, validado);
        } catch (SQLException e) {
            throw traduzir(e, "cadastrar " + termo.comArtigo(), false);
        } catch (ConfiguracaoException e) {
            throw falhaDeConfiguracao(e);
        }
    }

    /**
     * Altera o nome de um registro.
     *
     * @param sessao funcionário autenticado
     * @param id identificador positivo
     * @param nome novo nome
     * @return o registro alterado, ou vazio se o identificador não existir
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão
     * @throws DadosInvalidosException se o identificador ou o nome forem inválidos, ou se o nome já existir
     * @throws FalhaTecnicaException se o banco falhar
     */
    public Optional<RegistroCatalogo> atualizar(Sessao sessao, int id, String nome) {
        exigirPermissao(sessao);
        validarId(id);
        String validado = validarNome(nome);
        try (Connection conexao = provider.abrir(sessao.perfilConexao())) {
            return dao.atualizar(conexao, id, validado);
        } catch (SQLException e) {
            throw traduzir(e, "atualizar " + termo.comArtigo(), false);
        } catch (ConfiguracaoException e) {
            throw falhaDeConfiguracao(e);
        }
    }

    /**
     * Exclui um registro que não esteja associado a nenhum jogo.
     *
     * @param sessao funcionário autenticado
     * @param id identificador positivo
     * @return {@code true} se foi excluído; {@code false} se não existia
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão
     * @throws DadosInvalidosException se o identificador for inválido ou se o registro estiver em uso
     * @throws FalhaTecnicaException se o banco falhar
     */
    public boolean excluir(Sessao sessao, int id) {
        exigirPermissao(sessao);
        validarId(id);
        try (Connection conexao = provider.abrir(sessao.perfilConexao())) {
            return dao.excluir(conexao, id);
        } catch (SQLException e) {
            throw traduzir(e, "excluir " + termo.comArtigo(), true);
        } catch (ConfiguracaoException e) {
            throw falhaDeConfiguracao(e);
        }
    }

    private void exigirPermissao(Sessao sessao) {
        politica.exigir(sessao, permissao);
    }

    /** Recusa identificador não positivo (visível no pacote para os testes). */
    void validarId(int id) {
        if (id <= 0) {
            throw new DadosInvalidosException("Identificador de " + termo.singular() + " inválido.");
        }
    }

    /** Valida e normaliza o nome (visível no pacote para os testes). */
    String validarNome(String nome) {
        if (nome == null || nome.isBlank()) {
            throw new DadosInvalidosException("Informe o nome " + termo.contracaoDe() + ".");
        }
        String valor = nome.trim();
        if (valor.length() > TAMANHO_MAXIMO_NOME) {
            throw new DadosInvalidosException("O nome " + termo.contracaoDe() + " deve possuir no máximo "
                    + TAMANHO_MAXIMO_NOME + " caracteres.");
        }
        return valor;
    }

    private static String normalizarPesquisa(String pesquisa) {
        return pesquisa == null || pesquisa.isBlank() ? null : pesquisa.trim();
    }

    private FalhaTecnicaException falhaDeConfiguracao(ConfiguracaoException e) {
        return new FalhaTecnicaException("Não foi possível configurar o acesso " + termo.contracaoAPlural() + ".", e);
    }

    /** Converte o erro do banco na exceção mostrada ao usuário (visível no pacote para os testes). */
    RuntimeException traduzir(SQLException erro, String operacao, boolean exclusao) {
        if ("23505".equals(erro.getSQLState())) {
            return new DadosInvalidosException("Já existe " + termo.indefinido() + " com esse nome.");
        }
        if (exclusao && "23503".equals(erro.getSQLState())) {
            return new DadosInvalidosException("Não é possível excluir " + termo.demonstrativo() + " porque "
                    + termo.pronome() + " está " + termo.associado() + " a um ou mais jogos.");
        }
        return new FalhaTecnicaException("Não foi possível " + operacao + ".", erro);
    }
}

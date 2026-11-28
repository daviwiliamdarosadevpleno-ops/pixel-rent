package br.unoesc.pixelrent.dao;

import br.unoesc.pixelrent.model.RegistroCatalogo;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Types;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.regex.Pattern;

/**
 * Acesso JDBC comum aos cadastros auxiliares formados apenas por identificador e nome
 * (tabelas {@code public.genero} e {@code public.plataforma}).
 *
 * <p>As duas tabelas têm a mesma estrutura: chave primária gerada por sequência e coluna
 * {@code nome} única, com até 50 caracteres. Esta classe concentra as consultas e o mapeamento
 * para {@link RegistroCatalogo}; cada subclasse informa apenas a tabela, a coluna de
 * identificação e como o registro é citado nas mensagens de erro.</p>
 *
 * <p>Os nomes de tabela e coluna entram no SQL por concatenação, por isso são aceitos somente
 * identificadores simples, fixados no código das subclasses (nunca dados do usuário). Os valores
 * informados pelo usuário continuam indo sempre por parâmetros do {@link PreparedStatement}.</p>
 */
public abstract class CatalogoNomeDao {

    /** Identificadores SQL aceitos: letras minúsculas, dígitos e sublinhado. */
    private static final Pattern IDENTIFICADOR = Pattern.compile("[a-z_][a-z0-9_]*");

    private final String sqlListar;
    private final String sqlBuscar;
    private final String sqlInserir;
    private final String sqlAtualizar;
    private final String sqlExcluir;
    private final String colunaId;
    private final String registroCadastrado;

    /**
     * Monta as instruções SQL do cadastro.
     *
     * @param tabela nome da tabela no schema {@code public}, por exemplo {@code genero}
     * @param colunaId nome da coluna de chave primária, por exemplo {@code id_genero}
     * @param registroCadastrado como o registro é citado na mensagem de erro de inclusão,
     *     por exemplo {@code "o gênero cadastrado"}
     * @throws IllegalArgumentException se a tabela ou a coluna não forem identificadores simples
     */
    protected CatalogoNomeDao(String tabela, String colunaId, String registroCadastrado) {
        this.colunaId = validarIdentificador(colunaId);
        this.registroCadastrado = Objects.requireNonNull(registroCadastrado, "registroCadastrado");
        String nomeTabela = "public." + validarIdentificador(tabela);
        this.sqlListar = """
                SELECT %1$s, nome
                  FROM %2$s
                 WHERE (? = TRUE OR nome ILIKE ?)
                 ORDER BY nome, %1$s
                """.formatted(colunaId, nomeTabela);
        this.sqlBuscar = """
                SELECT %1$s, nome
                  FROM %2$s
                 WHERE %1$s = ?
                """.formatted(colunaId, nomeTabela);
        this.sqlInserir = """
                INSERT INTO %2$s (nome)
                VALUES (?)
                RETURNING %1$s, nome
                """.formatted(colunaId, nomeTabela);
        this.sqlAtualizar = """
                UPDATE %2$s
                   SET nome = ?
                 WHERE %1$s = ?
                RETURNING %1$s, nome
                """.formatted(colunaId, nomeTabela);
        this.sqlExcluir = "DELETE FROM %2$s WHERE %1$s = ?".formatted(colunaId, nomeTabela);
    }

    /**
     * Lista os registros em ordem alfabética, opcionalmente filtrando pelo nome.
     *
     * @param conexao conexão aberta (pode ser somente leitura)
     * @param pesquisa trecho do nome, sem diferenciar maiúsculas de minúsculas;
     *     {@code null} ou em branco lista todos
     * @return lista imutável, vazia quando nada for encontrado
     * @throws SQLException se a consulta falhar
     */
    public final List<RegistroCatalogo> listar(Connection conexao, String pesquisa) throws SQLException {
        Objects.requireNonNull(conexao, "conexao");
        String termo = pesquisa == null ? null : pesquisa.trim();
        boolean pesquisar = termo != null && !termo.isEmpty();

        try (PreparedStatement comando = conexao.prepareStatement(sqlListar)) {
            comando.setBoolean(1, !pesquisar);
            if (pesquisar) {
                comando.setString(2, "%" + termo + "%");
            } else {
                comando.setNull(2, Types.VARCHAR);
            }
            try (ResultSet resultado = comando.executeQuery()) {
                List<RegistroCatalogo> registros = new ArrayList<>();
                while (resultado.next()) {
                    registros.add(mapear(resultado));
                }
                return List.copyOf(registros);
            }
        }
    }

    /**
     * Busca um registro pelo identificador.
     *
     * @param conexao conexão aberta (pode ser somente leitura)
     * @param id identificador do registro
     * @return o registro, ou vazio se não existir
     * @throws SQLException se a consulta falhar
     */
    public final Optional<RegistroCatalogo> buscarPorId(Connection conexao, int id) throws SQLException {
        Objects.requireNonNull(conexao, "conexao");
        try (PreparedStatement comando = conexao.prepareStatement(sqlBuscar)) {
            comando.setInt(1, id);
            try (ResultSet resultado = comando.executeQuery()) {
                return resultado.next() ? Optional.of(mapear(resultado)) : Optional.empty();
            }
        }
    }

    /**
     * Insere um registro. O nome é gravado sem espaços nas pontas.
     *
     * @param conexao conexão aberta para escrita
     * @param nome nome já validado pelo service
     * @return o registro gravado, com o identificador gerado pelo banco
     * @throws SQLException se a inclusão falhar; nome repetido gera SQLState {@code 23505}
     */
    public final RegistroCatalogo inserir(Connection conexao, String nome) throws SQLException {
        Objects.requireNonNull(conexao, "conexao");
        try (PreparedStatement comando = conexao.prepareStatement(sqlInserir)) {
            comando.setString(1, nome.trim());
            try (ResultSet resultado = comando.executeQuery()) {
                if (!resultado.next()) {
                    throw new SQLException("O banco não retornou " + registroCadastrado + ".");
                }
                return mapear(resultado);
            }
        }
    }

    /**
     * Altera o nome de um registro.
     *
     * @param conexao conexão aberta para escrita
     * @param id identificador do registro
     * @param nome novo nome, já validado pelo service
     * @return o registro alterado, ou vazio se o identificador não existir
     * @throws SQLException se a alteração falhar; nome repetido gera SQLState {@code 23505}
     */
    public final Optional<RegistroCatalogo> atualizar(Connection conexao, int id, String nome) throws SQLException {
        Objects.requireNonNull(conexao, "conexao");
        try (PreparedStatement comando = conexao.prepareStatement(sqlAtualizar)) {
            comando.setString(1, nome.trim());
            comando.setInt(2, id);
            try (ResultSet resultado = comando.executeQuery()) {
                return resultado.next() ? Optional.of(mapear(resultado)) : Optional.empty();
            }
        }
    }

    /**
     * Exclui um registro.
     *
     * @param conexao conexão aberta para escrita
     * @param id identificador do registro
     * @return {@code true} se um registro foi excluído; {@code false} se ele não existia
     * @throws SQLException se a exclusão falhar; registro ainda usado por um jogo gera SQLState {@code 23503}
     */
    public final boolean excluir(Connection conexao, int id) throws SQLException {
        Objects.requireNonNull(conexao, "conexao");
        try (PreparedStatement comando = conexao.prepareStatement(sqlExcluir)) {
            comando.setInt(1, id);
            return comando.executeUpdate() > 0;
        }
    }

    /** Instruções SQL geradas, na ordem listar, buscar, inserir, atualizar e excluir (usado nos testes). */
    final List<String> instrucoesSql() {
        return List.of(sqlListar, sqlBuscar, sqlInserir, sqlAtualizar, sqlExcluir);
    }

    private RegistroCatalogo mapear(ResultSet resultado) throws SQLException {
        return new RegistroCatalogo(resultado.getInt(colunaId), resultado.getString("nome"));
    }

    private static String validarIdentificador(String identificador) {
        if (identificador == null || !IDENTIFICADOR.matcher(identificador).matches()) {
            throw new IllegalArgumentException("Identificador SQL inválido: " + identificador);
        }
        return identificador;
    }
}

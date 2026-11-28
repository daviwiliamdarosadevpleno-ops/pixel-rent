package br.unoesc.pixelrent.db;

import java.sql.Connection;
import java.sql.SQLException;
import java.util.Objects;

/**
 * Executa um bloco de comandos JDBC como uma única transação.
 *
 * <p>Regra usada em todo o projeto:</p>
 * <ul>
 *   <li>se a conexão estiver em <em>autoCommit</em> (conexão recém-aberta), esta classe controla a
 *       transação: desliga o autoCommit, faz {@code commit} quando o bloco termina sem erro e
 *       {@code rollback} quando ele lança {@link SQLException} ou {@link RuntimeException};
 *       no fim, sempre religa o autoCommit;</li>
 *   <li>se a conexão já estiver numa transação aberta pelo chamador, o bloco só é executado:
 *       commit e rollback continuam sendo responsabilidade de quem abriu a transação.</li>
 * </ul>
 * <p>Se o próprio rollback falhar, o erro dele é anexado como suprimido ao erro original, que é o
 * relançado. Assim a causa real nunca se perde.</p>
 */
public final class Transacao {

    /**
     * Bloco de comandos executado dentro da transação.
     *
     * @param <T> tipo do resultado do bloco
     */
    @FunctionalInterface
    public interface Bloco<T> {

        /**
         * Executa os comandos.
         *
         * @return resultado do bloco
         * @throws SQLException se algum comando falhar
         */
        T executar() throws SQLException;
    }

    private Transacao() {
    }

    /**
     * Executa o bloco numa transação, conforme a regra descrita na classe.
     *
     * @param <T> tipo do resultado
     * @param conexao conexão em que os comandos do bloco serão executados
     * @param bloco comandos da transação
     * @return o valor retornado pelo bloco
     * @throws SQLException o erro do bloco (depois do rollback) ou do commit
     */
    public static <T> T executar(Connection conexao, Bloco<T> bloco) throws SQLException {
        Objects.requireNonNull(conexao, "conexao");
        Objects.requireNonNull(bloco, "bloco");
        boolean controlaTransacao = conexao.getAutoCommit();
        if (controlaTransacao) {
            conexao.setAutoCommit(false);
        }
        T resultado;
        try {
            resultado = bloco.executar();
            if (controlaTransacao) {
                conexao.commit();
            }
        } catch (SQLException | RuntimeException erro) {
            if (controlaTransacao) {
                desfazer(conexao, erro);
                restaurar(conexao, erro);
            }
            throw erro;
        }
        if (controlaTransacao) {
            conexao.setAutoCommit(true);
        }
        return resultado;
    }

    /** Religa o autoCommit depois de um erro; se também falhar, fica como suprimido do erro original. */
    private static void restaurar(Connection conexao, Exception causa) {
        try {
            conexao.setAutoCommit(true);
        } catch (SQLException erroRestauracao) {
            causa.addSuppressed(erroRestauracao);
        }
    }

    private static void desfazer(Connection conexao, Exception causa) {
        try {
            conexao.rollback();
        } catch (SQLException erroRollback) {
            causa.addSuppressed(erroRollback);
        }
    }
}

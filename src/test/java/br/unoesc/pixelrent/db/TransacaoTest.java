package br.unoesc.pixelrent.db;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.lang.reflect.Proxy;
import java.sql.Connection;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * Testes de {@link Transacao} com uma conexão simulada que registra as chamadas de controle de
 * transação, sem banco de dados.
 */
class TransacaoTest {

    /** Conexão falsa: guarda a sequência de chamadas e pode falhar no commit ou no rollback. */
    private static final class ConexaoFalsa {
        final List<String> chamadas = new ArrayList<>();
        boolean autoCommit;
        boolean falharCommit;
        boolean falharRollback;
        boolean falharReligarAutoCommit;

        ConexaoFalsa(boolean autoCommit) {
            this.autoCommit = autoCommit;
        }

        Connection proxy() {
            return (Connection) Proxy.newProxyInstance(Connection.class.getClassLoader(),
                    new Class<?>[] {Connection.class}, (p, metodo, args) -> {
                        switch (metodo.getName()) {
                            case "getAutoCommit":
                                return autoCommit;
                            case "setAutoCommit":
                                if (falharReligarAutoCommit && (Boolean) args[0]) {
                                    throw new SQLException("conexão fechada", "08003");
                                }
                                autoCommit = (Boolean) args[0];
                                chamadas.add("autoCommit=" + autoCommit);
                                return null;
                            case "commit":
                                chamadas.add("commit");
                                if (falharCommit) throw new SQLException("commit falhou", "40001");
                                return null;
                            case "rollback":
                                chamadas.add("rollback");
                                if (falharRollback) throw new SQLException("rollback falhou", "08006");
                                return null;
                            default:
                                throw new UnsupportedOperationException(metodo.getName());
                        }
                    });
        }
    }

    @Test
    void sucessoFazCommitERestauraOAutoCommit() throws SQLException {
        ConexaoFalsa c = new ConexaoFalsa(true);
        int resultado = Transacao.executar(c.proxy(), () -> {
            c.chamadas.add("bloco");
            return 42;
        });
        assertEquals(42, resultado);
        assertEquals(List.of("autoCommit=false", "bloco", "commit", "autoCommit=true"), c.chamadas);
    }

    @Test
    void sqlExceptionFazRollbackRelancaOMesmoErroERestauraOAutoCommit() {
        ConexaoFalsa c = new ConexaoFalsa(true);
        SQLException original = new SQLException("violou", "23505");
        SQLException lancada = assertThrows(SQLException.class,
                () -> Transacao.executar(c.proxy(), () -> { throw original; }));
        assertSame(original, lancada);
        assertEquals(List.of("autoCommit=false", "rollback", "autoCommit=true"), c.chamadas);
    }

    @Test
    void runtimeExceptionTambemFazRollback() {
        ConexaoFalsa c = new ConexaoFalsa(true);
        IllegalStateException original = new IllegalStateException("regra");
        assertSame(original, assertThrows(IllegalStateException.class,
                () -> Transacao.executar(c.proxy(), () -> { throw original; })));
        assertEquals(List.of("autoCommit=false", "rollback", "autoCommit=true"), c.chamadas);
    }

    @Test
    void falhaNoRollbackFicaComoSuprimidaDoErroOriginal() {
        ConexaoFalsa c = new ConexaoFalsa(true);
        c.falharRollback = true;
        SQLException original = new SQLException("erro do bloco", "P0001");
        SQLException lancada = assertThrows(SQLException.class,
                () -> Transacao.executar(c.proxy(), () -> { throw original; }));
        assertSame(original, lancada);
        assertEquals(1, lancada.getSuppressed().length);
        assertEquals("rollback falhou", lancada.getSuppressed()[0].getMessage());
        assertEquals(List.of("autoCommit=false", "rollback", "autoCommit=true"), c.chamadas);
    }

    @Test
    void conexaoCaidaNaoEscondeOErroOriginal() {
        ConexaoFalsa c = new ConexaoFalsa(true);
        c.falharRollback = true;
        c.falharReligarAutoCommit = true;
        SQLException original = new SQLException("erro do bloco", "08006");
        SQLException lancada = assertThrows(SQLException.class,
                () -> Transacao.executar(c.proxy(), () -> { throw original; }));
        assertSame(original, lancada);
        assertEquals(2, lancada.getSuppressed().length);
        assertEquals("08003", ((SQLException) lancada.getSuppressed()[1]).getSQLState());
    }

    @Test
    void falhaNoCommitDesfazERestauraOAutoCommit() {
        ConexaoFalsa c = new ConexaoFalsa(true);
        c.falharCommit = true;
        SQLException lancada = assertThrows(SQLException.class, () -> Transacao.executar(c.proxy(), () -> 1));
        assertEquals("40001", lancada.getSQLState());
        assertEquals(List.of("autoCommit=false", "commit", "rollback", "autoCommit=true"), c.chamadas);
    }

    @Test
    void transacaoJaAbertaPeloChamadorNaoECommitadaNemDesfeita() throws SQLException {
        ConexaoFalsa c = new ConexaoFalsa(false);
        assertEquals("ok", Transacao.executar(c.proxy(), () -> "ok"));
        assertThrows(SQLException.class, () -> Transacao.executar(c.proxy(), () -> { throw new SQLException("x"); }));
        assertEquals(List.of(), c.chamadas);
    }
}

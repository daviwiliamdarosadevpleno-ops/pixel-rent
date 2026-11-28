package br.unoesc.pixelrent.integracao;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import br.unoesc.pixelrent.config.PerfilConexao;
import br.unoesc.pixelrent.exception.DadosInvalidosException;

import java.sql.Connection;
import java.sql.SQLException;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * Locação de uma mídia que já está locada: a segunda tentativa viola {@code uq_midia_locacao_aberta}
 * (SQLState 23505) e o usuário recebe uma mensagem amigável. Grava dados: ver {@link EscritaIntegracaoBase}.
 */
class LocacaoMidiaIndisponivelEscritaIT extends EscritaIntegracaoBase {

    @Test
    void midiaLocadaPorOutraOperacaoGeraMensagemAmigavelSemGravarNada() throws SQLException {
        int idMidia = criarMidiaFisica("5.00");
        int primeira = service.criarLocacao(sessao, idCliente, List.of(idMidia), 1);
        assertTrue(primeira > 0);

        // Mesma mídia, como num formulário aberto antes da primeira locação.
        DadosInvalidosException erro = assertThrows(DadosInvalidosException.class,
                () -> service.criarLocacao(sessao, idCliente, List.of(idMidia), 1));

        assertTrue(erro.getMessage().contains("não está mais disponível"), erro.getMessage());
        assertTrue(erro.getCause() instanceof SQLException);
        assertEquals("23505", ((SQLException) erro.getCause()).getSQLState());

        try (Connection c = provider.abrirSomenteLeitura(PerfilConexao.ADMINISTRADOR)) {
            assertEquals(1, contar(c, "SELECT count(*) FROM public.locacao WHERE id_cliente = " + idCliente),
                    "a segunda locação não pode ter sido gravada");
            assertEquals(1, contar(c, "SELECT count(*) FROM public.item_locacao WHERE id_midia = " + idMidia
                    + " AND data_devolucao IS NULL"));
            assertEquals(1, contar(c, "SELECT count(*) FROM public.auditoria_locacao a JOIN public.locacao l"
                    + " ON l.id_locacao = a.id_locacao WHERE l.id_cliente = " + idCliente + " AND a.operacao = 'INSERT'"),
                    "a auditoria da tentativa recusada também deve ter sido desfeita");
            assertEquals("ALUGADA", texto(c, "SELECT status FROM public.midia WHERE id_midia = " + idMidia));
        }
    }

    @Test
    void daoDesfazATransacaoERestauraOAutoCommit() throws SQLException {
        int idMidia = criarMidiaFisica("5.00");
        service.criarLocacao(sessao, idCliente, List.of(idMidia), 1);

        try (Connection c = provider.abrir(PerfilConexao.ADMINISTRADOR)) {
            assertTrue(c.getAutoCommit());
            SQLException erro = assertThrows(SQLException.class,
                    () -> dao.realizarLocacao(c, idCliente, idFuncionario, List.of(idMidia), 1));

            assertEquals("23505", erro.getSQLState());
            assertTrue(c.getAutoCommit(), "o DAO deve restaurar o autoCommit");
            // Se a transação tivesse ficado aberta e abortada, esta consulta falharia (25P02).
            assertEquals(1, contar(c, "SELECT count(*) FROM public.locacao WHERE id_cliente = " + idCliente));
        }
    }
}

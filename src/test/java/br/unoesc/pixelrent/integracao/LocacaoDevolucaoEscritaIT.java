package br.unoesc.pixelrent.integracao;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import br.unoesc.pixelrent.config.PerfilConexao;
import br.unoesc.pixelrent.exception.DadosInvalidosException;

import java.math.BigDecimal;
import java.sql.Connection;
import java.sql.SQLException;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * Ciclo de locação e devolução pelo {@link br.unoesc.pixelrent.service.OperacaoService}, com as
 * procedures e triggers reais: disponibilidade, valor, multa por atraso, defeito, conclusão e
 * liberação da manutenção. Grava dados: ver {@link EscritaIntegracaoBase}.
 *
 * <p>Os valores esperados foram conferidos em PostgreSQL 16, com {@code SET ROLE grp_admin},
 * executando os mesmos comandos.</p>
 */
class LocacaoDevolucaoEscritaIT extends EscritaIntegracaoBase {

    @Test
    void locacaoCalculaValorEMarcaMidiasComoAlugadas() throws SQLException {
        int m1 = criarMidiaFisica("5.00");
        int m2 = criarMidiaFisica("4.00");
        int idLocacao = service.criarLocacao(sessao, idCliente, List.of(m1, m2), 2);

        try (Connection c = provider.abrirSomenteLeitura(PerfilConexao.ADMINISTRADOR)) {
            assertEquals(new BigDecimal("18.00"), valor(c, "SELECT valor_total FROM public.locacao WHERE id_locacao = " + idLocacao));
            assertEquals("ATIVA", texto(c, "SELECT status FROM public.locacao WHERE id_locacao = " + idLocacao));
            assertEquals(2, contar(c, "SELECT count(*) FROM public.midia WHERE status = 'ALUGADA' AND id_midia IN (" + m1 + ", " + m2 + ")"));
        }
        assertFalse(service.listarMidiasDisponiveis(sessao).stream().anyMatch(m -> m.idMidia() == m1),
                "mídia locada não pode aparecer como disponível");
    }

    @Test
    void devolucaoNoPrazoNaoTemMultaEConcluiALocacao() throws SQLException {
        int m1 = criarMidiaFisica("5.00");
        int idLocacao = service.criarLocacao(sessao, idCliente, List.of(m1), 3);

        assertEquals(0, BigDecimal.ZERO.compareTo(service.registrarDevolucao(sessao, idLocacao, m1, false)));

        try (Connection c = provider.abrirSomenteLeitura(PerfilConexao.ADMINISTRADOR)) {
            assertEquals("CONCLUIDA", texto(c, "SELECT status FROM public.locacao WHERE id_locacao = " + idLocacao));
            assertEquals(new BigDecimal("15.00"), valor(c, "SELECT valor_total FROM public.locacao WHERE id_locacao = " + idLocacao));
            assertEquals("DISPONIVEL", texto(c, "SELECT status FROM public.midia WHERE id_midia = " + m1));
        }
    }

    @Test
    void atrasoGeraMultaDefeitoVaiParaManutencaoELocacaoSoConcluiNoUltimoItem() throws SQLException {
        int m1 = criarMidiaFisica("5.00");
        int m2 = criarMidiaFisica("4.00");
        int idLocacao = service.criarLocacao(sessao, idCliente, List.of(m1, m2), 2);
        atrasar(idLocacao, 3);

        assertEquals(new BigDecimal("15.00"), service.registrarDevolucao(sessao, idLocacao, m1, true));
        try (Connection c = provider.abrirSomenteLeitura(PerfilConexao.ADMINISTRADOR)) {
            assertEquals("ATIVA", texto(c, "SELECT status FROM public.locacao WHERE id_locacao = " + idLocacao),
                    "ainda falta devolver uma mídia");
            assertEquals("MANUTENCAO", texto(c, "SELECT status FROM public.midia WHERE id_midia = " + m1));
        }
        assertTrue(service.listarManutencao(sessao).stream().anyMatch(m -> m.idMidia() == m1));

        assertEquals(new BigDecimal("12.00"), service.registrarDevolucao(sessao, idLocacao, m2, false));
        try (Connection c = provider.abrirSomenteLeitura(PerfilConexao.ADMINISTRADOR)) {
            assertEquals("CONCLUIDA", texto(c, "SELECT status FROM public.locacao WHERE id_locacao = " + idLocacao));
            assertEquals(new BigDecimal("45.00"), valor(c, "SELECT valor_total FROM public.locacao WHERE id_locacao = " + idLocacao),
                    "18,00 da locação + 27,00 de multas");
            assertEquals("DISPONIVEL", texto(c, "SELECT status FROM public.midia WHERE id_midia = " + m2));
        }

        assertTrue(service.liberarManutencao(sessao, m1));
        assertFalse(service.liberarManutencao(sessao, m1), "já não está em manutenção");
        assertTrue(service.listarMidiasDisponiveis(sessao).stream().anyMatch(m -> m.idMidia() == m1));
    }

    @Test
    void devolverDuasVezesERecusadoComMensagemAmigavel() throws SQLException {
        int m1 = criarMidiaFisica("5.00");
        int idLocacao = service.criarLocacao(sessao, idCliente, List.of(m1), 1);
        service.registrarDevolucao(sessao, idLocacao, m1, false);

        DadosInvalidosException erro = assertThrows(DadosInvalidosException.class,
                () -> service.registrarDevolucao(sessao, idLocacao, m1, false));
        assertEquals("Esta mídia já foi devolvida.", erro.getMessage());
    }

    @Test
    void midiaEmManutencaoNaoPodeSerLocada() throws SQLException {
        int m1 = criarMidiaFisica("5.00");
        int idLocacao = service.criarLocacao(sessao, idCliente, List.of(m1), 1);
        service.registrarDevolucao(sessao, idLocacao, m1, true);

        DadosInvalidosException erro = assertThrows(DadosInvalidosException.class,
                () -> service.criarLocacao(sessao, idCliente, List.of(m1), 1));
        assertEquals("Uma das mídias não está disponível ou a seleção é inválida.", erro.getMessage());
    }
}

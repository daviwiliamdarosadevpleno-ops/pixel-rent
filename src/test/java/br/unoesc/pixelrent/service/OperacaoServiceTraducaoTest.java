package br.unoesc.pixelrent.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import br.unoesc.pixelrent.exception.DadosInvalidosException;
import br.unoesc.pixelrent.exception.FalhaTecnicaException;
import java.sql.SQLException;
import org.junit.jupiter.api.Test;

/**
 * Testes unitários da tradução de {@link SQLException} em erros de domínio
 * ({@link OperacaoService#traduzir(SQLException, String)}). Não usam banco de dados.
 */
class OperacaoServiceTraducaoTest {

    private static final String MSG_EN =
            "ERROR: duplicate key value violates unique constraint \"uq_midia_locacao_aberta\"\n"
            + "  Detail: Key (id_midia)=(6) already exists.";
    private static final String MSG_PT =
            "ERRO: duplicar valor da chave viola a restrição de unicidade \"uq_midia_locacao_aberta\"\n"
            + "  Detalhe: Chave (id_midia)=(6) já existe.";

    @Test
    void midiaJaLocadaIdentificadaPeloDriverViraMensagemAmigavel() {
        SQLException erro = new ExcecaoComDetalhe("violação", "23505", "uq_midia_locacao_aberta");

        RuntimeException traduzida = OperacaoService.traduzir(erro, "registrar a locação");

        assertTrue(traduzida instanceof DadosInvalidosException);
        assertEquals(OperacaoService.MENSAGEM_MIDIA_INDISPONIVEL, traduzida.getMessage());
        assertSame(erro, traduzida.getCause());
    }

    @Test
    void midiaJaLocadaIdentificadaPelaMensagemEmPortugues() {
        RuntimeException traduzida = OperacaoService.traduzir(new SQLException(MSG_PT, "23505"), "registrar a locação");

        assertTrue(traduzida instanceof DadosInvalidosException);
        assertEquals(OperacaoService.MENSAGEM_MIDIA_INDISPONIVEL, traduzida.getMessage());
    }

    @Test
    void midiaJaLocadaIdentificadaPelaMensagemEmIngles() {
        RuntimeException traduzida = OperacaoService.traduzir(new SQLException(MSG_EN, "23505"), "registrar a locação");

        assertEquals(OperacaoService.MENSAGEM_MIDIA_INDISPONIVEL, traduzida.getMessage());
    }

    @Test
    void violacaoNaCadeiaDeExcecoesTambemEIdentificada() {
        SQLException externa = new SQLException("Batch entry 0 was aborted", "23505");
        externa.setNextException(new SQLException(MSG_PT, "23505"));

        RuntimeException traduzida = OperacaoService.traduzir(externa, "registrar a locação");

        assertEquals(OperacaoService.MENSAGEM_MIDIA_INDISPONIVEL, traduzida.getMessage());
    }

    @Test
    void outraRestricaoUnicaUsaMensagemGenericaSemExporNomesInternos() {
        SQLException erro = new ExcecaoComDetalhe(
                "ERROR: duplicate key value violates unique constraint \"cliente_cpf_key\"", "23505", "cliente_cpf_key");

        RuntimeException traduzida = OperacaoService.traduzir(erro, "registrar a locação");

        assertTrue(traduzida instanceof DadosInvalidosException);
        assertEquals(OperacaoService.MENSAGEM_UNICIDADE_GENERICA, traduzida.getMessage());
        assertFalse(traduzida.getMessage().contains("cliente_cpf_key"));
        assertFalse(traduzida.getMessage().toLowerCase().contains("mídia"));
        assertSame(erro, traduzida.getCause());
    }

    @Test
    void violacaoDeUnicidadeSemRestricaoIdentificavelUsaMensagemGenerica() {
        RuntimeException traduzida = OperacaoService.traduzir(
                new SQLException("duplicate key value", "23505"), "registrar a locação");

        assertTrue(traduzida instanceof DadosInvalidosException);
        assertEquals(OperacaoService.MENSAGEM_UNICIDADE_GENERICA, traduzida.getMessage());
    }

    @Test
    void nomeParecidoNaoEConfundidoComARestricaoDaMidia() {
        SQLException erro = new SQLException(
                "ERROR: duplicate key value violates unique constraint \"uq_midia_locacao_aberta_old\"", "23505");

        assertNull(OperacaoService.restricaoViolada(erro));
        assertEquals(OperacaoService.MENSAGEM_UNICIDADE_GENERICA,
                OperacaoService.traduzir(erro, "registrar a locação").getMessage());
    }

    @Test
    void traducoesExistentesDeRegraContinuamIguais() {
        RuntimeException licenca = OperacaoService.traduzir(
                new SQLException("ERROR: Licenca da midia 3 esta vencida", "P0001"), "registrar a locação");
        RuntimeException manutencao = OperacaoService.traduzir(
                new SQLException("ERROR: Midia 6 nao esta disponivel (status atual: MANUTENCAO)", "P0001"), "registrar a locação");

        assertEquals("Uma das licenças digitais está vencida.", licenca.getMessage());
        assertEquals("Uma das mídias não está disponível ou a seleção é inválida.", manutencao.getMessage());
    }

    @Test
    void erroTecnicoContinuaComoFalhaTecnica() {
        RuntimeException traduzida = OperacaoService.traduzir(
                new SQLException("connection lost", "08006"), "registrar a locação");

        assertTrue(traduzida instanceof FalhaTecnicaException);
    }

    /** Simula a {@code PSQLException}, que expõe {@code getServerErrorMessage().getConstraint()}. */
    public static final class ExcecaoComDetalhe extends SQLException {
        private static final long serialVersionUID = 1L;
        private final transient DetalheServidor detalhe;

        ExcecaoComDetalhe(String mensagem, String estado, String restricao) {
            super(mensagem, estado);
            this.detalhe = new DetalheServidor(restricao);
        }

        public DetalheServidor getServerErrorMessage() {
            return detalhe;
        }
    }

    /** Simula a {@code ServerErrorMessage} do driver PostgreSQL. */
    public static final class DetalheServidor {
        private final String restricao;

        DetalheServidor(String restricao) {
            this.restricao = restricao;
        }

        public String getConstraint() {
            return restricao;
        }
    }
}

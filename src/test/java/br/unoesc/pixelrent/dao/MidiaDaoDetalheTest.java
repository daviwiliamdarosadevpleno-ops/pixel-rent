package br.unoesc.pixelrent.dao;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import br.unoesc.pixelrent.model.MidiaDigital;
import br.unoesc.pixelrent.model.MidiaFisica;

import java.sql.SQLException;
import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * Verifica, sem banco, que {@link MidiaDao} grava cada tipo de mídia na tabela especializada
 * certa, com os mesmos comandos SQL de antes da hierarquia {@code DetalheMidia}.
 */
class MidiaDaoDetalheTest {

    private final MidiaDao dao = new MidiaDao();

    @Test
    void midiaFisicaVaiParaMidiaFisica() throws SQLException {
        JdbcFalso jdbc = new JdbcFalso();
        dao.inserirDetalhe(jdbc.conexao(), 7, new MidiaFisica("789000", "BOM"));
        assertEquals(1, jdbc.comandos.size());
        assertTrue(jdbc.comandos.get(0).sql().contains("INSERT INTO public.midia_fisica (id_midia, codigo_barras, estado_conservacao, tipo)"));
        assertTrue(jdbc.comandos.get(0).sql().contains("VALUES (?, ?, ?, 'FISICA')"));
        assertEquals(List.of("1=7", "2=789000", "3=BOM"), jdbc.comandos.get(0).parametros());
    }

    @Test
    void midiaDigitalVaiParaMidiaDigital() throws SQLException {
        JdbcFalso jdbc = new JdbcFalso();
        dao.inserirDetalhe(jdbc.conexao(), 8, new MidiaDigital("LIC-9", LocalDate.of(2027, 5, 1)));
        assertTrue(jdbc.comandos.get(0).sql().contains("INSERT INTO public.midia_digital (id_midia, codigo_licenca, validade, tipo)"));
        assertEquals(List.of("1=8", "2=LIC-9", "3=2027-05-01"), jdbc.comandos.get(0).parametros());
    }

    @Test
    void validadeNulaEGravadaComoNullSemErro() throws SQLException {
        // Antes, Date.valueOf(null) lançaria NullPointerException; o banco aceita NULL.
        JdbcFalso jdbc = new JdbcFalso();
        dao.atualizarDetalhe(jdbc.conexao(), 8, new MidiaDigital("LIC-9", null));
        assertTrue(jdbc.comandos.get(0).sql().contains("UPDATE public.midia_digital"));
        assertEquals(List.of("1=LIC-9", "2=NULL", "3=8"), jdbc.comandos.get(0).parametros());
    }

    @Test
    void atualizacaoDaMidiaFisicaUsaATabelaFisica() throws SQLException {
        JdbcFalso jdbc = new JdbcFalso();
        dao.atualizarDetalhe(jdbc.conexao(), 7, new MidiaFisica("111", "RUIM"));
        assertTrue(jdbc.comandos.get(0).sql().contains("UPDATE public.midia_fisica"));
        assertEquals(List.of("1=111", "2=RUIM", "3=7"), jdbc.comandos.get(0).parametros());
    }
}

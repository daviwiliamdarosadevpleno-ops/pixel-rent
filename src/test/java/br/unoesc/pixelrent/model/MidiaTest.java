package br.unoesc.pixelrent.model;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.math.BigDecimal;
import java.time.LocalDate;
import org.junit.jupiter.api.Test;

/** Comportamento polimórfico de {@link DetalheMidia} e acessores de {@link Midia} usados pelas telas. */
class MidiaTest {

    private static Midia midia(DetalheMidia detalhe) {
        return new Midia(1, 2, "Jogo", 3, "PS5", "DISPONIVEL", new BigDecimal("9.90"), detalhe);
    }

    @Test
    void midiaFisicaSeIdentificaPeloCodigoDeBarras() {
        Midia m = midia(new MidiaFisica("789000", "BOM"));
        assertEquals("FISICA", m.tipo());
        assertEquals("789000", m.identificacao());
        assertEquals("789000", m.codigoBarras());
        assertEquals("BOM", m.estadoConservacao());
        assertNull(m.codigoLicenca());
        assertNull(m.validade());
    }

    @Test
    void midiaDigitalSeIdentificaPelaLicenca() {
        Midia m = midia(new MidiaDigital("LIC-1", LocalDate.of(2027, 1, 31)));
        assertEquals("DIGITAL", m.tipo());
        assertEquals("LIC-1", m.identificacao());
        assertEquals("LIC-1", m.codigoLicenca());
        assertEquals(LocalDate.of(2027, 1, 31), m.validade());
        assertNull(m.codigoBarras());
        assertNull(m.estadoConservacao());
    }

    @Test
    void tiposCorrespondemAoCheckDaColunaTipo() {
        assertEquals("FISICA", MidiaFisica.TIPO);
        assertEquals("DIGITAL", MidiaDigital.TIPO);
    }

    @Test
    void midiaSemDetalheERecusada() {
        assertThrows(NullPointerException.class, () -> midia(null));
    }

    @Test
    void linhaEspecializadaAusenteNaoQuebraOsAcessores() {
        // Mídia inserida direto no banco, sem linha em midia_fisica: campos nulos, como antes.
        Midia m = midia(new MidiaFisica(null, null));
        assertEquals("FISICA", m.tipo());
        assertNull(m.identificacao());
    }
}

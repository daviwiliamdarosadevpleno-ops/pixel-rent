package br.unoesc.pixelrent.integracao;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;

/** Proteção de banco dos testes de escrita, conferida sem conectar. */
class EscritaIntegracaoBaseTest {

    @Test
    void semConfiguracaoUsaOBancoDeTestesPadrao() {
        assertEquals("pixelrent_web_test", EscritaIntegracaoBase.bancoDeEscrita(null, null));
        assertEquals("pixelrent_web_test", EscritaIntegracaoBase.bancoDeEscrita("  ", ""));
    }

    @Test
    void aceitaOutroBancoDeTestesInformado() {
        assertEquals("pixelrent_teste_escrita", EscritaIntegracaoBase.bancoDeEscrita("pixelrent_teste_escrita", null));
        assertEquals("meu_test", EscritaIntegracaoBase.bancoDeEscrita("outro_test", "meu_test"));
    }

    @Test
    void recusaOsBancosReaisEmQualquerGrafia() {
        for (String banco : new String[] {"pixelrent", "pixelrent_restore", "PixelRent", " PIXELRENT_RESTORE "}) {
            assertThrows(IllegalStateException.class, () -> EscritaIntegracaoBase.bancoDeEscrita(banco, null), banco);
            assertThrows(IllegalStateException.class, () -> EscritaIntegracaoBase.bancoDeEscrita(null, banco), banco);
        }
    }

    @Test
    void recusaBancoSemTestNoNome() {
        assertThrows(IllegalStateException.class, () -> EscritaIntegracaoBase.bancoDeEscrita("producao", null));
    }
}

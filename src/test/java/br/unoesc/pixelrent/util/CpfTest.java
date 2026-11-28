package br.unoesc.pixelrent.util;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Random;
import org.junit.jupiter.api.Test;

class CpfTest {

    @Test
    void aceitaCpfComDigitosCorretos() {
        assertTrue(Cpf.valido("52998224725"));
        assertTrue(Cpf.valido("11144477735"));
    }

    @Test
    void recusaDigitoErradoTamanhoErradoESequenciaRepetida() {
        assertFalse(Cpf.valido("52998224724"));
        assertFalse(Cpf.valido("5299822472"));
        assertFalse(Cpf.valido("529982247250"));
        assertFalse(Cpf.valido("11111111111"));
        assertFalse(Cpf.valido("00000000000"));
        assertFalse(Cpf.valido(""));
    }

    @Test
    void removeMascara() {
        assertEquals("52998224725", Cpf.somenteDigitos("529.982.247-25"));
        assertEquals("52998224725", Cpf.somenteDigitos(" 529 982 247 25 "));
    }

    /** Compara com uma cópia do algoritmo que estava duplicado em ClienteService e FuncionarioService. */
    @Test
    void mesmoResultadoQueOAlgoritmoAnterior() {
        Random aleatorio = new Random(20261125L);
        for (int n = 0; n < 200_000; n++) {
            StringBuilder cpf = new StringBuilder();
            int tamanho = n % 50 == 0 ? aleatorio.nextInt(13) : 11;
            for (int i = 0; i < tamanho; i++) cpf.append((char) ('0' + aleatorio.nextInt(10)));
            if (n % 7 == 0 && tamanho == 11) {
                cpf.setLength(9);
                int d1 = digitoAnterior(cpf.toString(), 10);
                cpf.append(d1).append(digitoAnterior(cpf.toString(), 11));
            }
            String digitos = cpf.toString();
            assertEquals(validoAnterior(digitos), Cpf.valido(digitos), digitos);
        }
    }

    private static boolean validoAnterior(String valor) {
        if (valor.length() != 11 || valor.chars().distinct().count() == 1) return false;
        int primeiro = digitoAnterior(valor.substring(0, 9), 10);
        int segundo = digitoAnterior(valor.substring(0, 9) + primeiro, 11);
        return !(valor.charAt(9) - '0' != primeiro || valor.charAt(10) - '0' != segundo);
    }

    private static int digitoAnterior(String base, int pesoInicial) {
        int soma = 0;
        for (int i = 0; i < base.length(); i++) soma += (base.charAt(i) - '0') * (pesoInicial - i);
        int resto = soma % 11;
        return resto < 2 ? 0 : 11 - resto;
    }
}

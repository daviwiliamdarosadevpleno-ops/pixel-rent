package br.unoesc.pixelrent.util;

/**
 * Normalização e conferência dos dígitos verificadores de CPF, usada nos cadastros de clientes e
 * de funcionários. As mensagens de erro ficam em cada service, que sabe de quem é o CPF.
 */
public final class Cpf {

    private Cpf() {
    }

    /**
     * Remove a máscara do CPF.
     *
     * @param valor CPF digitado, com ou sem pontos e hífen
     * @return só os dígitos de 0 a 9
     */
    public static String somenteDigitos(String valor) {
        return valor.replaceAll("\\D", "");
    }

    /**
     * Confere se o CPF sem máscara tem 11 dígitos, não é uma sequência repetida (como 111.111.111-11)
     * e tem os dois dígitos verificadores corretos.
     *
     * @param digitos CPF já sem máscara
     * @return {@code true} se o CPF é válido
     */
    public static boolean valido(String digitos) {
        if (digitos.length() != 11 || digitos.chars().distinct().count() == 1) {
            return false;
        }
        int primeiro = digitoVerificador(digitos.substring(0, 9), 10);
        int segundo = digitoVerificador(digitos.substring(0, 9) + primeiro, 11);
        return digitos.charAt(9) - '0' == primeiro && digitos.charAt(10) - '0' == segundo;
    }

    private static int digitoVerificador(String base, int pesoInicial) {
        int soma = 0;
        for (int i = 0; i < base.length(); i++) {
            soma += (base.charAt(i) - '0') * (pesoInicial - i);
        }
        int resto = soma % 11;
        return resto < 2 ? 0 : 11 - resto;
    }
}

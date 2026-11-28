package br.unoesc.pixelrent.model;

/**
 * Dados que dependem do tipo da mídia.
 *
 * <p>Espelha a especialização do banco: a coluna {@code tipo} de {@code public.midia} só aceita
 * {@code FISICA} ou {@code DIGITAL}, e os dados específicos ficam em {@code public.midia_fisica}
 * ou {@code public.midia_digital} (as FKs compostas com {@code tipo} impedem que uma mídia física
 * tenha linha na tabela digital e vice-versa). Por isso a interface é {@code sealed}: só existem
 * os dois tipos, e um {@code switch} sobre ela é verificado pelo compilador.</p>
 *
 * <p>O banco não obriga a existência da linha especializada (uma mídia inserida diretamente por
 * SQL pode não ter). Nesse caso a aplicação monta o detalhe com os campos {@code null}, como já
 * fazia antes, e a mídia não aparece para locação.</p>
 */
public sealed interface DetalheMidia permits MidiaFisica, MidiaDigital {

    /**
     * Valor da coluna {@code tipo} correspondente.
     *
     * @return {@code "FISICA"} ou {@code "DIGITAL"}
     */
    String tipo();

    /**
     * Código que identifica a unidade para o atendente.
     *
     * @return código de barras da mídia física ou código da licença digital
     */
    String identificacao();
}

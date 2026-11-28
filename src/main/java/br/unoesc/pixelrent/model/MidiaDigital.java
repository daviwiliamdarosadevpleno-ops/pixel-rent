package br.unoesc.pixelrent.model;

import java.time.LocalDate;

/**
 * Detalhe de uma licença digital (tabela {@code public.midia_digital}).
 *
 * @param codigoLicenca código da licença, único no banco ({@code null} só se faltar a linha especializada)
 * @param validade último dia de uso da licença; o banco aceita {@code null} (sem expiração),
 *     mas o cadastro pela aplicação exige a data
 */
public record MidiaDigital(String codigoLicenca, LocalDate validade) implements DetalheMidia {

    /** Valor da coluna {@code tipo} para mídias digitais. */
    public static final String TIPO = "DIGITAL";

    @Override
    public String tipo() {
        return TIPO;
    }

    @Override
    public String identificacao() {
        return codigoLicenca;
    }
}

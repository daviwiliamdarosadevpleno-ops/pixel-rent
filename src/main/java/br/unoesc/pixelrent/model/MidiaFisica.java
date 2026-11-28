package br.unoesc.pixelrent.model;

/**
 * Detalhe de uma mídia física (tabela {@code public.midia_fisica}).
 *
 * @param codigoBarras código de barras, único no banco ({@code null} só se faltar a linha especializada)
 * @param estadoConservacao um dos estados aceitos pelo CHECK da tabela
 *     (por exemplo {@code NOVO} ou {@code BOM})
 */
public record MidiaFisica(String codigoBarras, String estadoConservacao) implements DetalheMidia {

    /** Valor da coluna {@code tipo} para mídias físicas. */
    public static final String TIPO = "FISICA";

    @Override
    public String tipo() {
        return TIPO;
    }

    @Override
    public String identificacao() {
        return codigoBarras;
    }
}

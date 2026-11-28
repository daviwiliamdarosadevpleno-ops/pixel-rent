package br.unoesc.pixelrent.model;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.Objects;

/**
 * Unidade do catálogo que pode ser locada: uma mídia física ou uma licença digital de um jogo
 * numa plataforma.
 *
 * <p>Os dados comuns ficam aqui; os que dependem do tipo ficam em {@link #detalhe()}
 * ({@link MidiaFisica} ou {@link MidiaDigital}). Os acessores {@link #codigoBarras()},
 * {@link #codigoLicenca()} e semelhantes existem para as telas e retornam {@code null} quando o
 * campo não se aplica ao tipo da mídia.</p>
 *
 * @param idMidia identificador da mídia
 * @param idJogo identificador do jogo
 * @param tituloJogo título do jogo, para exibição
 * @param idPlataforma identificador da plataforma
 * @param nomePlataforma nome da plataforma, para exibição
 * @param status {@code DISPONIVEL}, {@code ALUGADA} ou {@code MANUTENCAO}
 * @param valorDiaria valor cobrado por dia de locação
 * @param detalhe dados específicos do tipo da mídia
 */
public record Midia(
        int idMidia,
        int idJogo,
        String tituloJogo,
        int idPlataforma,
        String nomePlataforma,
        String status,
        BigDecimal valorDiaria,
        DetalheMidia detalhe) {

    /** Exige o detalhe do tipo. */
    public Midia {
        Objects.requireNonNull(detalhe, "detalhe");
    }

    /**
     * Tipo da mídia.
     *
     * @return {@code "FISICA"} ou {@code "DIGITAL"}
     */
    public String tipo() {
        return detalhe.tipo();
    }

    /**
     * Código mostrado na lista de mídias.
     *
     * @return código de barras ou código da licença, conforme o tipo
     */
    public String identificacao() {
        return detalhe.identificacao();
    }

    /** @return código de barras, ou {@code null} se a mídia for digital */
    public String codigoBarras() {
        return detalhe instanceof MidiaFisica fisica ? fisica.codigoBarras() : null;
    }

    /** @return estado de conservação, ou {@code null} se a mídia for digital */
    public String estadoConservacao() {
        return detalhe instanceof MidiaFisica fisica ? fisica.estadoConservacao() : null;
    }

    /** @return código da licença, ou {@code null} se a mídia for física */
    public String codigoLicenca() {
        return detalhe instanceof MidiaDigital digital ? digital.codigoLicenca() : null;
    }

    /** @return validade da licença, ou {@code null} se a mídia for física ou não tiver validade */
    public LocalDate validade() {
        return detalhe instanceof MidiaDigital digital ? digital.validade() : null;
    }
}

package br.unoesc.pixelrent.model;

import java.math.BigDecimal;

/**
 * Mídia disponível oferecida no formulário de locação.
 *
 * @param idMidia identificador da mídia
 * @param tituloJogo título do jogo
 * @param genero gênero do jogo
 * @param plataforma plataforma
 * @param tipo FISICA ou DIGITAL
 * @param identificador código de barras ou código da licença
 * @param valorDiaria valor da diária
 */
public record MidiaOpcaoLocacao(
        int idMidia,
        String tituloJogo,
        String genero,
        String plataforma,
        String tipo,
        String identificador,
        BigDecimal valorDiaria) { }

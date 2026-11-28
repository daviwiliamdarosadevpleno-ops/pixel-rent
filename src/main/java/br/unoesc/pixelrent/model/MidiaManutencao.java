package br.unoesc.pixelrent.model;

import java.time.LocalDate;

/**
 * Mídia com status MANUTENCAO, exibida na tela de manutenção.
 *
 * @param idMidia identificador da mídia
 * @param tituloJogo título do jogo
 * @param plataforma plataforma
 * @param tipo FISICA ou DIGITAL
 * @param identificador código de barras ou código da licença
 * @param validadeLicenca validade da licença digital; {@code null} para mídia física ou sem validade
 */
public record MidiaManutencao(
        int idMidia,
        String tituloJogo,
        String plataforma,
        String tipo,
        String identificador,
        LocalDate validadeLicenca) { }

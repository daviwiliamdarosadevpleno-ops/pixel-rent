package br.unoesc.pixelrent.model;

/**
 * Par jogo e plataforma existente em {@code jogo_plataforma}: as combinações válidas para uma mídia.
 *
 * @param idJogo identificador do jogo
 * @param tituloJogo título do jogo
 * @param idPlataforma identificador da plataforma
 * @param nomePlataforma nome da plataforma
 */
public record OpcaoJogoPlataforma(
        int idJogo,
        String tituloJogo,
        int idPlataforma,
        String nomePlataforma) {

    /**
     * Valor do campo de seleção no formulário de mídia.
     *
     * @return {@code idJogo:idPlataforma}
     */
    public String chave() {
        return idJogo + ":" + idPlataforma;
    }

    /**
     * Texto exibido no campo de seleção.
     *
     * @return título e plataforma
     */
    public String descricao() {
        return tituloJogo + " — " + nomePlataforma;
    }
}

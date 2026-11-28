package br.unoesc.pixelrent.exception;

/** Indica uma falha técnica; a causa fica disponível para registro interno, não para a tela. */
public class FalhaTecnicaException extends PixelRentException {

    private static final long serialVersionUID = 1L;

    /**
     * Cria a exceção.
     *
     * @param mensagem texto genérico, seguro para exibir ao usuário
     * @param causa erro original, para o log
     */
    public FalhaTecnicaException(String mensagem, Throwable causa) {
        super(mensagem, causa);
    }
}

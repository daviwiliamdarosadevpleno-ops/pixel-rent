package br.unoesc.pixelrent.exception;

/** Indica que um dado obrigatório ou seu formato não passou pela validação da aplicação. */
public class DadosInvalidosException extends PixelRentException {

    private static final long serialVersionUID = 1L;

    /**
     * Cria a exceção.
     *
     * @param mensagem texto exibido ao usuário
     */
    public DadosInvalidosException(String mensagem) {
        super(mensagem);
    }
}

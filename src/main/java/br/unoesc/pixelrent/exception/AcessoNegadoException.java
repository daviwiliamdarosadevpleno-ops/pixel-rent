package br.unoesc.pixelrent.exception;

/** Indica credenciais recusadas ou tentativa de acessar uma funcionalidade não autorizada. */
public class AcessoNegadoException extends PixelRentException {

    private static final long serialVersionUID = 1L;

    /**
     * Cria a exceção.
     *
     * @param mensagem texto exibido ao usuário
     */
    public AcessoNegadoException(String mensagem) {
        super(mensagem);
    }
}

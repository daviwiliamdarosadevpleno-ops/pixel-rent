package br.unoesc.pixelrent.dao;

/**
 * Acesso JDBC à tabela {@code public.genero}.
 *
 * <p>As consultas são as de {@link CatalogoNomeDao}; esta classe só informa a tabela, a chave
 * primária {@code id_genero} e como o registro aparece nas mensagens.</p>
 */
public final class GeneroDao extends CatalogoNomeDao {

    /** Cria o DAO de gêneros. */
    public GeneroDao() {
        super("genero", "id_genero", "o gênero cadastrado");
    }
}

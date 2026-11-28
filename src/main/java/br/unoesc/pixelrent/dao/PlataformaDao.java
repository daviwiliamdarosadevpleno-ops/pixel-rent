package br.unoesc.pixelrent.dao;

/**
 * Acesso JDBC à tabela {@code public.plataforma}.
 *
 * <p>As consultas são as de {@link CatalogoNomeDao}; esta classe só informa a tabela, a chave
 * primária {@code id_plataforma} e como o registro aparece nas mensagens.</p>
 */
public final class PlataformaDao extends CatalogoNomeDao {

    /** Cria o DAO de plataformas. */
    public PlataformaDao() {
        super("plataforma", "id_plataforma", "a plataforma cadastrada");
    }
}

package br.unoesc.pixelrent.service;

import br.unoesc.pixelrent.dao.GeneroDao;
import br.unoesc.pixelrent.db.ConnectionProvider;
import br.unoesc.pixelrent.security.Permissao;
import br.unoesc.pixelrent.security.PoliticaAcesso;

/**
 * Regras de negócio e autorização do cadastro de gêneros.
 *
 * <p>As operações e validações são as de {@link CatalogoNomeService}; todas exigem
 * {@link Permissao#GENEROS}, que só o perfil administrador possui.</p>
 */
public final class GeneroService extends CatalogoNomeService {

    /**
     * Cria o service.
     *
     * @param provider fornece conexões com o papel do perfil
     * @param dao acesso à tabela {@code genero}
     * @param politica política de acesso por perfil
     */
    public GeneroService(ConnectionProvider provider, GeneroDao dao, PoliticaAcesso politica) {
        super(provider, dao, politica, Permissao.GENEROS, new Termo("gênero", "gêneros", false));
    }
}

package br.unoesc.pixelrent.service;

import br.unoesc.pixelrent.dao.PlataformaDao;
import br.unoesc.pixelrent.db.ConnectionProvider;
import br.unoesc.pixelrent.security.Permissao;
import br.unoesc.pixelrent.security.PoliticaAcesso;

/**
 * Regras de negócio e autorização do cadastro de plataformas.
 *
 * <p>As operações e validações são as de {@link CatalogoNomeService}; todas exigem
 * {@link Permissao#PLATAFORMAS}, que só o perfil administrador possui.</p>
 */
public final class PlataformaService extends CatalogoNomeService {

    /**
     * Cria o service.
     *
     * @param provider fornece conexões com o papel do perfil
     * @param dao acesso à tabela {@code plataforma}
     * @param politica política de acesso por perfil
     */
    public PlataformaService(ConnectionProvider provider, PlataformaDao dao, PoliticaAcesso politica) {
        super(provider, dao, politica, Permissao.PLATAFORMAS, new Termo("plataforma", "plataformas", true));
    }
}

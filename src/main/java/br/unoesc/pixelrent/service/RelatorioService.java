package br.unoesc.pixelrent.service;

import br.unoesc.pixelrent.dao.RelatorioDao;
import br.unoesc.pixelrent.db.ConnectionProvider;
import br.unoesc.pixelrent.exception.ConfiguracaoException;
import br.unoesc.pixelrent.exception.FalhaTecnicaException;
import br.unoesc.pixelrent.model.FaturamentoMensal;
import br.unoesc.pixelrent.model.JogoMaisAlugado;
import br.unoesc.pixelrent.security.Permissao;
import br.unoesc.pixelrent.security.PoliticaAcesso;
import br.unoesc.pixelrent.security.Sessao;

import java.sql.Connection;
import java.sql.SQLException;
import java.util.List;
import java.util.Objects;

/** Regras de acesso e consultas aos relatórios já existentes no banco. */
public final class RelatorioService {
    private final ConnectionProvider provider;
    private final RelatorioDao dao;
    private final PoliticaAcesso politica;

    /**
     * Cria o service.
     *
     * @param provider fornece conexões somente leitura com o papel do perfil
     * @param dao consultas às views de relatório
     * @param politica política de acesso por perfil
     */
    public RelatorioService(ConnectionProvider provider, RelatorioDao dao, PoliticaAcesso politica) {
        this.provider = Objects.requireNonNull(provider, "provider");
        this.dao = Objects.requireNonNull(dao, "dao");
        this.politica = Objects.requireNonNull(politica, "politica");
    }

    /**
     * Consulta o relatório de jogos mais alugados.
     *
     * @param sessao funcionário autenticado
     * @return linhas do relatório, do mais alugado para o menos alugado
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão RELATORIO_JOGOS_MAIS_ALUGADOS
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public List<JogoMaisAlugado> listarJogosMaisAlugados(Sessao sessao) {
        politica.exigir(sessao, Permissao.RELATORIO_JOGOS_MAIS_ALUGADOS);
        try (Connection conexao = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.listarJogosMaisAlugados(conexao);
        } catch (SQLException | ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível consultar o relatório de jogos mais alugados.", e);
        }
    }

    /**
     * Consulta o relatório de faturamento mensal (somente administrador).
     *
     * @param sessao funcionário autenticado
     * @return linhas do relatório, do mês mais recente para o mais antigo
     * @throws br.unoesc.pixelrent.exception.AcessoNegadoException se o perfil não tiver a permissão RELATORIO_FATURAMENTO_MENSAL
     * @throws FalhaTecnicaException se o banco ou a configuração de acesso falharem
     */
    public List<FaturamentoMensal> listarFaturamentoMensal(Sessao sessao) {
        politica.exigir(sessao, Permissao.RELATORIO_FATURAMENTO_MENSAL);
        try (Connection conexao = provider.abrirSomenteLeitura(sessao.perfilConexao())) {
            return dao.listarFaturamentoMensal(conexao);
        } catch (SQLException | ConfiguracaoException e) {
            throw new FalhaTecnicaException("Não foi possível consultar o relatório de faturamento mensal.", e);
        }
    }
}

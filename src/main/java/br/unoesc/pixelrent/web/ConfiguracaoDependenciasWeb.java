package br.unoesc.pixelrent.web;

import br.unoesc.pixelrent.config.ConfiguracaoBanco;
import br.unoesc.pixelrent.config.ConfiguracaoLoader;
import br.unoesc.pixelrent.dao.AutenticacaoDao;
import br.unoesc.pixelrent.dao.AuditoriaDao;
import br.unoesc.pixelrent.dao.ClienteDao;
import br.unoesc.pixelrent.dao.GeneroDao;
import br.unoesc.pixelrent.dao.FuncionarioDao;
import br.unoesc.pixelrent.dao.JogoDao;
import br.unoesc.pixelrent.dao.MidiaDao;
import br.unoesc.pixelrent.dao.OperacaoDao;
import br.unoesc.pixelrent.dao.PlataformaDao;
import br.unoesc.pixelrent.dao.RelatorioDao;
import br.unoesc.pixelrent.db.ConnectionProvider;
import br.unoesc.pixelrent.security.PoliticaAcesso;
import br.unoesc.pixelrent.service.AutenticacaoService;
import br.unoesc.pixelrent.service.AuditoriaService;
import br.unoesc.pixelrent.service.ClienteService;
import br.unoesc.pixelrent.service.GeneroService;
import br.unoesc.pixelrent.service.FuncionarioService;
import br.unoesc.pixelrent.service.JogoService;
import br.unoesc.pixelrent.service.MidiaService;
import br.unoesc.pixelrent.service.OperacaoService;
import br.unoesc.pixelrent.service.PlataformaService;
import br.unoesc.pixelrent.service.RelatorioService;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * Cria os DAOs, services e a política de acesso como beans do Spring. As classes dessas camadas não
 * dependem do Spring: recebem as dependências pelo construtor, o que também as mantém testáveis sem
 * o contêiner. Os métodos de fábrica de DAOs e services só repassam as dependências.
 */
@Configuration
public class ConfiguracaoDependenciasWeb {
    /**
     * Lê a configuração do banco (arquivo e variáveis de ambiente, conforme o {@code ConfiguracaoLoader}).
     *
     * @return configuração validada
     */
    @Bean
    public ConfiguracaoBanco configuracaoBanco() { return ConfiguracaoLoader.carregar(); }

    /**
     * Fornece conexões com o papel PostgreSQL de cada perfil.
     *
     * @param configuracaoBanco configuração validada
     * @return o provider
     */
    @Bean
    public ConnectionProvider connectionProvider(ConfiguracaoBanco configuracaoBanco) {
        return new ConnectionProvider(configuracaoBanco);
    }

    /**
     * DAO que chama a função de autenticação do banco ({@code fn_autenticar_funcionario}).
     *
     * @return o DAO de autenticação
     */
    @Bean
    public AutenticacaoDao autenticacaoDao() { return new AutenticacaoDao(); }

    /**
     * Service que confere login e senha e monta a sessão do funcionário.
     *
     * @param provider fornecedor de conexões por perfil
     * @param dao DAO de autenticação
     * @return o service de autenticação
     */
    @Bean
    public AutenticacaoService autenticacaoService(ConnectionProvider provider, AutenticacaoDao dao) {
        return new AutenticacaoService(provider, dao);
    }

    /**
     * DAO com o SQL de clientes.
     *
     * @return o DAO de clientes
     */
    @Bean
    public ClienteDao clienteDao() { return new ClienteDao(); }

    /**
     * Service de clientes: valida os dados e confere as permissões antes de acessar o banco.
     *
     * @param provider fornecedor de conexões por perfil
     * @param dao DAO de clientes
     * @param politica política de acesso por perfil
     * @return o service de clientes
     */
    @Bean
    public ClienteService clienteService(ConnectionProvider provider, ClienteDao dao, PoliticaAcesso politica) {
        return new ClienteService(provider, dao, politica);
    }

    /**
     * DAO com o SQL de gêneros.
     *
     * @return o DAO de gêneros
     */
    @Bean
    public GeneroDao generoDao() { return new GeneroDao(); }

    /**
     * Service de gêneros (cadastro de apoio do administrador).
     *
     * @param provider fornecedor de conexões por perfil
     * @param dao DAO de gêneros
     * @param politica política de acesso por perfil
     * @return o service de gêneros
     */
    @Bean
    public GeneroService generoService(ConnectionProvider provider, GeneroDao dao, PoliticaAcesso politica) {
        return new GeneroService(provider, dao, politica);
    }

    /**
     * DAO com o SQL de plataformas.
     *
     * @return o DAO de plataformas
     */
    @Bean
    public PlataformaDao plataformaDao() { return new PlataformaDao(); }

    /**
     * Service de plataformas (cadastro de apoio do administrador).
     *
     * @param provider fornecedor de conexões por perfil
     * @param dao DAO de plataformas
     * @param politica política de acesso por perfil
     * @return o service de plataformas
     */
    @Bean
    public PlataformaService plataformaService(ConnectionProvider provider, PlataformaDao dao, PoliticaAcesso politica) {
        return new PlataformaService(provider, dao, politica);
    }

    /**
     * DAO com o SQL de jogos e da associação com plataformas.
     *
     * @return o DAO de jogos
     */
    @Bean
    public JogoDao jogoDao() { return new JogoDao(); }

    /**
     * Service de jogos: valida os dados e confere as permissões de cadastro, exclusão e plataformas.
     *
     * @param provider fornecedor de conexões por perfil
     * @param dao DAO de jogos
     * @param politica política de acesso por perfil
     * @return o service de jogos
     */
    @Bean
    public JogoService jogoService(ConnectionProvider provider, JogoDao dao, PoliticaAcesso politica) {
        return new JogoService(provider, dao, politica);
    }

    /**
     * DAO com o SQL de mídias físicas e digitais.
     *
     * @return o DAO de mídias
     */
    @Bean
    public MidiaDao midiaDao() { return new MidiaDao(); }

    /**
     * Service de mídias: cadastro das mídias físicas e digitais pelo administrador.
     *
     * @param provider fornecedor de conexões por perfil
     * @param dao DAO de mídias
     * @param politica política de acesso por perfil
     * @return o service de mídias
     */
    @Bean
    public MidiaService midiaService(ConnectionProvider provider, MidiaDao dao, PoliticaAcesso politica) {
        return new MidiaService(provider, dao, politica);
    }

    /**
     * DAO das operações: chama as procedures de locação e devolução e lê as views de consulta.
     *
     * @return o DAO de operações
     */
    @Bean
    public OperacaoDao operacaoDao() { return new OperacaoDao(); }

    /**
     * Service de locação, devolução, manutenção e consultas; traduz os erros do banco em mensagens.
     *
     * @param provider fornecedor de conexões por perfil
     * @param dao DAO de operações
     * @param politica política de acesso por perfil
     * @return o service de operações
     */
    @Bean
    public OperacaoService operacaoService(ConnectionProvider provider, OperacaoDao dao, PoliticaAcesso politica) {
        return new OperacaoService(provider, dao, politica);
    }


    /**
     * DAO com o SQL de funcionários.
     *
     * @return o DAO de funcionários
     */
    @Bean
    public FuncionarioDao funcionarioDao() { return new FuncionarioDao(); }

    /**
     * Service de funcionários: cadastro, perfil e ativação, restrito ao administrador.
     *
     * @param provider fornecedor de conexões por perfil
     * @param dao DAO de funcionários
     * @param politica política de acesso por perfil
     * @return o service de funcionários
     */
    @Bean
    public FuncionarioService funcionarioService(ConnectionProvider provider, FuncionarioDao dao, PoliticaAcesso politica) {
        return new FuncionarioService(provider, dao, politica);
    }

    /**
     * DAO que lê as views dos relatórios.
     *
     * @return o DAO de relatórios
     */
    @Bean
    public RelatorioDao relatorioDao() { return new RelatorioDao(); }

    /**
     * Service dos relatórios de faturamento mensal e de jogos mais alugados.
     *
     * @param provider fornecedor de conexões por perfil
     * @param dao DAO de relatórios
     * @param politica política de acesso por perfil
     * @return o service de relatórios
     */
    @Bean
    public RelatorioService relatorioService(ConnectionProvider provider, RelatorioDao dao, PoliticaAcesso politica) {
        return new RelatorioService(provider, dao, politica);
    }

    /**
     * DAO que lê a tabela de auditoria das locações.
     *
     * @return o DAO de auditoria
     */
    @Bean
    public AuditoriaDao auditoriaDao() { return new AuditoriaDao(); }

    /**
     * Service de consulta da auditoria, restrito ao administrador.
     *
     * @param provider fornecedor de conexões por perfil
     * @param dao DAO de auditoria
     * @param politica política de acesso por perfil
     * @return o service de auditoria
     */
    @Bean
    public AuditoriaService auditoriaService(ConnectionProvider provider, AuditoriaDao dao, PoliticaAcesso politica) {
        return new AuditoriaService(provider, dao, politica);
    }

    /**
     * Política de acesso por perfil, usada pelos services e pela camada web.
     *
     * @return a política
     */
    @Bean
    public PoliticaAcesso politicaAcesso() { return new PoliticaAcesso(); }
}

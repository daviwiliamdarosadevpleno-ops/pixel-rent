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
     * Cria o DAO AutenticacaoDao, que só contém SQL e não guarda estado.
     *
     * @return a instância usada pela aplicação
     */
    @Bean
    public AutenticacaoDao autenticacaoDao() { return new AutenticacaoDao(); }

    /**
     * Cria o service AutenticacaoService com as dependências que ele recebe pelo construtor.
     *
     * @param provider fornece as conexões com o banco
     * @param dao acesso aos dados usado pelo service
     * @return a instância usada pela aplicação
     */
    @Bean
    public AutenticacaoService autenticacaoService(ConnectionProvider provider, AutenticacaoDao dao) {
        return new AutenticacaoService(provider, dao);
    }

    /**
     * Cria o DAO ClienteDao, que só contém SQL e não guarda estado.
     *
     * @return a instância usada pela aplicação
     */
    @Bean
    public ClienteDao clienteDao() { return new ClienteDao(); }

    /**
     * Cria o service ClienteService com as dependências que ele recebe pelo construtor.
     *
     * @param provider fornece as conexões com o banco
     * @param dao acesso aos dados usado pelo service
     * @param politica política de acesso que confere as permissões do perfil
     * @return a instância usada pela aplicação
     */
    @Bean
    public ClienteService clienteService(ConnectionProvider provider, ClienteDao dao, PoliticaAcesso politica) {
        return new ClienteService(provider, dao, politica);
    }

    /**
     * Cria o DAO GeneroDao, que só contém SQL e não guarda estado.
     *
     * @return a instância usada pela aplicação
     */
    @Bean
    public GeneroDao generoDao() { return new GeneroDao(); }

    /**
     * Cria o service GeneroService com as dependências que ele recebe pelo construtor.
     *
     * @param provider fornece as conexões com o banco
     * @param dao acesso aos dados usado pelo service
     * @param politica política de acesso que confere as permissões do perfil
     * @return a instância usada pela aplicação
     */
    @Bean
    public GeneroService generoService(ConnectionProvider provider, GeneroDao dao, PoliticaAcesso politica) {
        return new GeneroService(provider, dao, politica);
    }

    /**
     * Cria o DAO PlataformaDao, que só contém SQL e não guarda estado.
     *
     * @return a instância usada pela aplicação
     */
    @Bean
    public PlataformaDao plataformaDao() { return new PlataformaDao(); }

    /**
     * Cria o service PlataformaService com as dependências que ele recebe pelo construtor.
     *
     * @param provider fornece as conexões com o banco
     * @param dao acesso aos dados usado pelo service
     * @param politica política de acesso que confere as permissões do perfil
     * @return a instância usada pela aplicação
     */
    @Bean
    public PlataformaService plataformaService(ConnectionProvider provider, PlataformaDao dao, PoliticaAcesso politica) {
        return new PlataformaService(provider, dao, politica);
    }

    /**
     * Cria o DAO JogoDao, que só contém SQL e não guarda estado.
     *
     * @return a instância usada pela aplicação
     */
    @Bean
    public JogoDao jogoDao() { return new JogoDao(); }

    /**
     * Cria o service JogoService com as dependências que ele recebe pelo construtor.
     *
     * @param provider fornece as conexões com o banco
     * @param dao acesso aos dados usado pelo service
     * @param politica política de acesso que confere as permissões do perfil
     * @return a instância usada pela aplicação
     */
    @Bean
    public JogoService jogoService(ConnectionProvider provider, JogoDao dao, PoliticaAcesso politica) {
        return new JogoService(provider, dao, politica);
    }

    /**
     * Cria o DAO MidiaDao, que só contém SQL e não guarda estado.
     *
     * @return a instância usada pela aplicação
     */
    @Bean
    public MidiaDao midiaDao() { return new MidiaDao(); }

    /**
     * Cria o service MidiaService com as dependências que ele recebe pelo construtor.
     *
     * @param provider fornece as conexões com o banco
     * @param dao acesso aos dados usado pelo service
     * @param politica política de acesso que confere as permissões do perfil
     * @return a instância usada pela aplicação
     */
    @Bean
    public MidiaService midiaService(ConnectionProvider provider, MidiaDao dao, PoliticaAcesso politica) {
        return new MidiaService(provider, dao, politica);
    }

    /**
     * Cria o DAO OperacaoDao, que só contém SQL e não guarda estado.
     *
     * @return a instância usada pela aplicação
     */
    @Bean
    public OperacaoDao operacaoDao() { return new OperacaoDao(); }

    /**
     * Cria o service OperacaoService com as dependências que ele recebe pelo construtor.
     *
     * @param provider fornece as conexões com o banco
     * @param dao acesso aos dados usado pelo service
     * @param politica política de acesso que confere as permissões do perfil
     * @return a instância usada pela aplicação
     */
    @Bean
    public OperacaoService operacaoService(ConnectionProvider provider, OperacaoDao dao, PoliticaAcesso politica) {
        return new OperacaoService(provider, dao, politica);
    }


    /**
     * Cria o DAO FuncionarioDao, que só contém SQL e não guarda estado.
     *
     * @return a instância usada pela aplicação
     */
    @Bean
    public FuncionarioDao funcionarioDao() { return new FuncionarioDao(); }

    /**
     * Cria o service FuncionarioService com as dependências que ele recebe pelo construtor.
     *
     * @param provider fornece as conexões com o banco
     * @param dao acesso aos dados usado pelo service
     * @param politica política de acesso que confere as permissões do perfil
     * @return a instância usada pela aplicação
     */
    @Bean
    public FuncionarioService funcionarioService(ConnectionProvider provider, FuncionarioDao dao, PoliticaAcesso politica) {
        return new FuncionarioService(provider, dao, politica);
    }

    /**
     * Cria o DAO RelatorioDao, que só contém SQL e não guarda estado.
     *
     * @return a instância usada pela aplicação
     */
    @Bean
    public RelatorioDao relatorioDao() { return new RelatorioDao(); }

    /**
     * Cria o service RelatorioService com as dependências que ele recebe pelo construtor.
     *
     * @param provider fornece as conexões com o banco
     * @param dao acesso aos dados usado pelo service
     * @param politica política de acesso que confere as permissões do perfil
     * @return a instância usada pela aplicação
     */
    @Bean
    public RelatorioService relatorioService(ConnectionProvider provider, RelatorioDao dao, PoliticaAcesso politica) {
        return new RelatorioService(provider, dao, politica);
    }

    /**
     * Cria o DAO AuditoriaDao, que só contém SQL e não guarda estado.
     *
     * @return a instância usada pela aplicação
     */
    @Bean
    public AuditoriaDao auditoriaDao() { return new AuditoriaDao(); }

    /**
     * Cria o service AuditoriaService com as dependências que ele recebe pelo construtor.
     *
     * @param provider fornece as conexões com o banco
     * @param dao acesso aos dados usado pelo service
     * @param politica política de acesso que confere as permissões do perfil
     * @return a instância usada pela aplicação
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

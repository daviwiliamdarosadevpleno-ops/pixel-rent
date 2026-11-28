package br.unoesc.pixelrent.integracao;

import static org.junit.jupiter.api.Assumptions.assumeTrue;

import br.unoesc.pixelrent.config.ConfiguracaoLoader;
import br.unoesc.pixelrent.config.PerfilConexao;
import br.unoesc.pixelrent.dao.OperacaoDao;
import br.unoesc.pixelrent.db.ConnectionProvider;
import br.unoesc.pixelrent.security.PerfilFuncionario;
import br.unoesc.pixelrent.security.PoliticaAcesso;
import br.unoesc.pixelrent.security.Sessao;
import br.unoesc.pixelrent.service.OperacaoService;

import java.math.BigDecimal;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.BeforeEach;

/**
 * Base dos testes de integração <strong>com escrita</strong> (locação, devolução, manutenção).
 *
 * <p>Proteções, nesta ordem:</p>
 * <ol>
 *   <li>só rodam se habilitados: variável {@code PIXELRENT_TESTES_ESCRITA=true} ou
 *       {@code -Dpixelrent.testes.escrita=true}. Sem isso, aparecem como ignorados e o
 *       {@code mvn verify} continua somente leitura;</li>
 *   <li>o banco é {@value #BANCO_PADRAO}, ou o informado em {@code PIXELRENT_TESTES_ESCRITA_BANCO}
 *       / {@code -Dpixelrent.testes.escrita.banco}. O nome precisa conter "test" e nunca pode ser
 *       {@code pixelrent} nem {@code pixelrent_restore}: nesses casos o teste <em>falha</em>, em vez
 *       de ser ignorado, para o erro de configuração aparecer;</li>
 *   <li>depois de conectar, {@code current_database()} precisa ser o banco escolhido.</li>
 * </ol>
 * <p>Cada teste cria os próprios cadastros com nomes únicos e os apaga no {@code @AfterEach}. Os
 * registros de {@code auditoria_locacao} ficam, porque o grupo administrador só tem SELECT nessa
 * tabela; perdem o vínculo com o funcionário apagado ({@code ON DELETE SET NULL}).</p>
 * <p>Preparação: criar o banco de testes vazio e executar {@code 00_roles_usuarios.sql}, a estrutura,
 * {@code 03_grants_views.sql} e {@code 04_dados_iniciais.sql}. A configuração precisa da credencial do
 * perfil ADMINISTRADOR. Os passos destes testes foram conferidos em PostgreSQL 16 com
 * {@code SET ROLE grp_admin}.</p>
 */
abstract class EscritaIntegracaoBase {

    /** Banco usado quando nenhum outro é informado. */
    static final String BANCO_PADRAO = "pixelrent_web_test";

    /** Bancos em que estes testes nunca podem gravar. */
    static final Set<String> BANCOS_PROIBIDOS = Set.of("pixelrent", "pixelrent_restore");

    static ConnectionProvider provider;

    protected final OperacaoDao dao = new OperacaoDao();
    protected OperacaoService service;
    protected Sessao sessao;

    protected int idGenero;
    protected int idPlataforma;
    protected int idJogo;
    protected int idCliente;
    protected int idFuncionario;
    protected final List<Integer> midias = new ArrayList<>();
    private String sufixo;

    /** Lê o banco de escrita configurado e recusa os bancos reais. */
    static String bancoDeEscrita(String doAmbiente, String daPropriedade) {
        String banco = daPropriedade != null && !daPropriedade.isBlank() ? daPropriedade.trim()
                : doAmbiente != null && !doAmbiente.isBlank() ? doAmbiente.trim() : BANCO_PADRAO;
        String minusculo = banco.toLowerCase(Locale.ROOT);
        if (BANCOS_PROIBIDOS.contains(minusculo)) {
            throw new IllegalStateException("Testes de escrita nunca podem usar o banco '" + banco + "'.");
        }
        if (!minusculo.contains("test")) {
            throw new IllegalStateException("O banco de testes de escrita precisa ter 'test' no nome; recebido '"
                    + banco + "'.");
        }
        return banco;
    }

    @BeforeAll
    static void habilitarSomenteNoBancoDeTeste() throws SQLException {
        boolean habilitado = Boolean.parseBoolean(System.getenv("PIXELRENT_TESTES_ESCRITA"))
                || Boolean.getBoolean("pixelrent.testes.escrita");
        assumeTrue(habilitado, "Testes de escrita desabilitados. Defina PIXELRENT_TESTES_ESCRITA=true e crie "
                + "o banco de testes (padrão " + BANCO_PADRAO + ") com os scripts de instalação.");

        String banco = bancoDeEscrita(System.getenv("PIXELRENT_TESTES_ESCRITA_BANCO"),
                System.getProperty("pixelrent.testes.escrita.banco"));
        provider = new ConnectionProvider(ConfiguracaoLoader.carregar().comBanco(banco));
        try (Connection c = provider.abrirSomenteLeitura(PerfilConexao.ADMINISTRADOR)) {
            String conectado = texto(c, "SELECT current_database()");
            if (!banco.equals(conectado)) {
                throw new IllegalStateException("Teste de escrita abortado: conectado a '" + conectado
                        + "', mas o esperado era '" + banco + "'.");
            }
        }
    }

    @BeforeEach
    void criarCadastrosBase() throws SQLException {
        sufixo = UUID.randomUUID().toString().substring(0, 8);
        try (Connection c = provider.abrir(PerfilConexao.ADMINISTRADOR)) {
            idGenero = inserir(c, "INSERT INTO public.genero (nome) VALUES (?) RETURNING id_genero", "IT Gênero " + sufixo);
            idPlataforma = inserir(c, "INSERT INTO public.plataforma (nome) VALUES (?) RETURNING id_plataforma",
                    "IT Plataforma " + sufixo);
            idJogo = inserir(c, "INSERT INTO public.jogo (titulo, ano_lancamento, id_genero) VALUES (?, 2020, "
                    + idGenero + ") RETURNING id_jogo", "IT Jogo " + sufixo);
            executar(c, "INSERT INTO public.jogo_plataforma (id_jogo, id_plataforma) VALUES (" + idJogo + ", "
                    + idPlataforma + ")");
            idCliente = inserir(c, "INSERT INTO public.cliente (nome, cpf) VALUES ('IT Cliente " + sufixo
                    + "', ?) RETURNING id_cliente", cpfValido());
            idFuncionario = inserir(c, "INSERT INTO public.funcionario (nome, cpf, login, senha_hash, perfil) VALUES "
                    + "('IT Funcionário', '" + cpfValido() + "', ?, 'fixture-sem-login', 'ADMINISTRADOR') "
                    + "RETURNING id_funcionario", "it_escrita_" + sufixo);
        }
        service = new OperacaoService(provider, dao, new PoliticaAcesso());
        sessao = new Sessao(idFuncionario, "IT Funcionário", PerfilFuncionario.ADMINISTRADOR);
    }

    /** Cria uma mídia física DISPONIVEL do jogo e da plataforma do teste. */
    protected int criarMidiaFisica(String valorDiaria) throws SQLException {
        try (Connection c = provider.abrir(PerfilConexao.ADMINISTRADOR)) {
            int id = inserir(c, "INSERT INTO public.midia (id_jogo, id_plataforma, tipo, valor_diaria) VALUES ("
                    + idJogo + ", " + idPlataforma + ", 'FISICA', " + new BigDecimal(valorDiaria)
                    + ") RETURNING id_midia", null);
            executar(c, "INSERT INTO public.midia_fisica (id_midia, codigo_barras) VALUES (" + id + ", 'IT-"
                    + sufixo + "-" + midias.size() + "')");
            midias.add(id);
            return id;
        }
    }

    /** Coloca a locação {@code dias} dias em atraso (locada há {@code dias + 2} dias). */
    protected void atrasar(int idLocacao, int dias) throws SQLException {
        try (Connection c = provider.abrir(PerfilConexao.ADMINISTRADOR)) {
            executar(c, "UPDATE public.locacao SET data_locacao = CURRENT_DATE - " + (dias + 2)
                    + ", prazo_devolucao = CURRENT_DATE - " + dias + " WHERE id_locacao = " + idLocacao);
        }
    }

    @AfterEach
    void removerDadosDoTeste() throws SQLException {
        if (provider == null || idCliente == 0) {
            return;
        }
        try (Connection c = provider.abrir(PerfilConexao.ADMINISTRADOR)) {
            c.setAutoCommit(false);
            executar(c, "DELETE FROM public.item_locacao WHERE id_locacao IN "
                    + "(SELECT id_locacao FROM public.locacao WHERE id_cliente = " + idCliente + ")");
            executar(c, "DELETE FROM public.locacao WHERE id_cliente = " + idCliente);
            executar(c, "DELETE FROM public.midia WHERE id_jogo = " + idJogo);
            executar(c, "DELETE FROM public.jogo_plataforma WHERE id_jogo = " + idJogo);
            executar(c, "DELETE FROM public.jogo WHERE id_jogo = " + idJogo);
            executar(c, "DELETE FROM public.genero WHERE id_genero = " + idGenero);
            executar(c, "DELETE FROM public.plataforma WHERE id_plataforma = " + idPlataforma);
            executar(c, "DELETE FROM public.cliente WHERE id_cliente = " + idCliente);
            executar(c, "DELETE FROM public.funcionario WHERE id_funcionario = " + idFuncionario);
            c.commit();
        }
        midias.clear();
    }

    // ------------------------------------------------------------------ utilitários

    static int inserir(Connection c, String sql, String parametro) throws SQLException {
        try (PreparedStatement ps = c.prepareStatement(sql)) {
            if (parametro != null) ps.setString(1, parametro);
            try (ResultSet rs = ps.executeQuery()) {
                rs.next();
                return rs.getInt(1);
            }
        }
    }

    static void executar(Connection c, String sql) throws SQLException {
        try (PreparedStatement ps = c.prepareStatement(sql)) {
            ps.executeUpdate();
        }
    }

    static int contar(Connection c, String sql) throws SQLException {
        try (PreparedStatement ps = c.prepareStatement(sql); ResultSet rs = ps.executeQuery()) {
            rs.next();
            return rs.getInt(1);
        }
    }

    static String texto(Connection c, String sql) throws SQLException {
        try (PreparedStatement ps = c.prepareStatement(sql); ResultSet rs = ps.executeQuery()) {
            rs.next();
            return rs.getString(1);
        }
    }

    static BigDecimal valor(Connection c, String sql) throws SQLException {
        try (PreparedStatement ps = c.prepareStatement(sql); ResultSet rs = ps.executeQuery()) {
            rs.next();
            return rs.getBigDecimal(1);
        }
    }

    /** CPF fictício com dígitos verificadores válidos, para não colidir com dados reais. */
    static String cpfValido() {
        int[] d = new int[11];
        for (int i = 0; i < 9; i++) d[i] = ThreadLocalRandom.current().nextInt(10);
        for (int pos = 9; pos <= 10; pos++) {
            int soma = 0;
            for (int i = 0; i < pos; i++) soma += d[i] * (pos + 1 - i);
            int resto = soma % 11;
            d[pos] = resto < 2 ? 0 : 11 - resto;
        }
        StringBuilder sb = new StringBuilder();
        for (int x : d) sb.append(x);
        return sb.toString();
    }
}

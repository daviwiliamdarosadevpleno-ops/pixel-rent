package br.unoesc.pixelrent.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import br.unoesc.pixelrent.config.ConfiguracaoBanco;
import br.unoesc.pixelrent.dao.GeneroDao;
import br.unoesc.pixelrent.dao.PlataformaDao;
import br.unoesc.pixelrent.db.ConnectionProvider;
import br.unoesc.pixelrent.exception.AcessoNegadoException;
import br.unoesc.pixelrent.exception.DadosInvalidosException;
import br.unoesc.pixelrent.exception.FalhaTecnicaException;
import br.unoesc.pixelrent.security.PerfilFuncionario;
import br.unoesc.pixelrent.security.PoliticaAcesso;
import br.unoesc.pixelrent.security.Sessao;

import java.sql.SQLException;
import java.util.Map;
import org.junit.jupiter.api.Test;

/**
 * Testes sem banco de {@link GeneroService} e {@link PlataformaService} depois da extração de
 * {@link CatalogoNomeService}: permissão, validações e mensagens precisam ser exatamente as de antes.
 * Nenhum caso abre conexão: todos param antes, na autorização ou na validação.
 */
class CatalogoNomeServiceTest {

    /** Configuração sem credenciais: se algum caso tentasse conectar, falharia com erro de configuração. */
    private static final ConnectionProvider SEM_BANCO =
            new ConnectionProvider(new ConfiguracaoBanco("localhost", 5432, "sem_banco", Map.of()));

    private static final Sessao ADMINISTRADOR = new Sessao(1, "Admin", PerfilFuncionario.ADMINISTRADOR);
    private static final Sessao ATENDENTE = new Sessao(2, "Atendente", PerfilFuncionario.FUNCIONARIO);

    private final GeneroService generos = new GeneroService(SEM_BANCO, new GeneroDao(), new PoliticaAcesso());
    private final PlataformaService plataformas = new PlataformaService(SEM_BANCO, new PlataformaDao(), new PoliticaAcesso());

    @Test
    void atendenteNaoAcessaNenhumaOperacaoDeGeneroOuPlataforma() {
        for (CatalogoNomeService s : new CatalogoNomeService[] {generos, plataformas}) {
            assertThrows(AcessoNegadoException.class, () -> s.listar(ATENDENTE, null));
            assertThrows(AcessoNegadoException.class, () -> s.buscarPorId(ATENDENTE, 1));
            assertThrows(AcessoNegadoException.class, () -> s.cadastrar(ATENDENTE, "Ação"));
            assertThrows(AcessoNegadoException.class, () -> s.atualizar(ATENDENTE, 1, "Ação"));
            assertThrows(AcessoNegadoException.class, () -> s.excluir(ATENDENTE, 1));
            assertThrows(AcessoNegadoException.class, () -> s.listar(null, null));
        }
    }

    @Test
    void mensagensDeValidacaoDoGeneroSaoAsDeAntes() {
        assertEquals("Identificador de gênero inválido.", mensagem(() -> generos.excluir(ADMINISTRADOR, 0)));
        assertEquals("Informe o nome do gênero.", mensagem(() -> generos.cadastrar(ADMINISTRADOR, "   ")));
        assertEquals("O nome do gênero deve possuir no máximo 50 caracteres.",
                mensagem(() -> generos.cadastrar(ADMINISTRADOR, "x".repeat(51))));
    }

    @Test
    void mensagensDeValidacaoDaPlataformaSaoAsDeAntes() {
        assertEquals("Identificador de plataforma inválido.", mensagem(() -> plataformas.buscarPorId(ADMINISTRADOR, -3)));
        assertEquals("Informe o nome da plataforma.", mensagem(() -> plataformas.atualizar(ADMINISTRADOR, 1, null)));
        assertEquals("O nome da plataforma deve possuir no máximo 50 caracteres.",
                mensagem(() -> plataformas.atualizar(ADMINISTRADOR, 1, "y".repeat(51))));
    }

    @Test
    void nomeComCinquentaCaracteresEhAceitoESemEspacosNasPontas() {
        assertEquals("z".repeat(50), generos.validarNome("  " + "z".repeat(50) + "  "));
    }

    @Test
    void traducaoDosErrosDoBancoPreservaAsMensagens() {
        SQLException duplicado = new SQLException("dup", "23505");
        SQLException emUso = new SQLException("fk", "23503");

        assertEquals("Já existe um gênero com esse nome.", generos.traduzir(duplicado, "cadastrar o gênero", false).getMessage());
        assertEquals("Já existe uma plataforma com esse nome.", plataformas.traduzir(duplicado, "cadastrar a plataforma", false).getMessage());
        assertEquals("Não é possível excluir este gênero porque ele está associado a um ou mais jogos.",
                generos.traduzir(emUso, "excluir o gênero", true).getMessage());
        assertEquals("Não é possível excluir esta plataforma porque ela está associada a um ou mais jogos.",
                plataformas.traduzir(emUso, "excluir a plataforma", true).getMessage());
    }

    @Test
    void chaveEstrangeiraForaDaExclusaoEOutrosErrosViramFalhaTecnicaComCausa() {
        SQLException emUso = new SQLException("fk", "23503");
        RuntimeException r = generos.traduzir(emUso, "atualizar o gênero", false);
        assertTrue(r instanceof FalhaTecnicaException);
        assertEquals("Não foi possível atualizar o gênero.", r.getMessage());
        assertSame(emUso, r.getCause());

        SQLException conexao = new SQLException("caiu", "08006");
        assertEquals("Não foi possível consultar plataformas.",
                plataformas.traduzir(conexao, "consultar plataformas", false).getMessage());
    }

    @Test
    void falhaDeConfiguracaoTemAMensagemDeAntes() {
        // Sem credencial do perfil, ConnectionProvider lança ConfiguracaoException ao abrir a conexão.
        FalhaTecnicaException g = assertThrows(FalhaTecnicaException.class, () -> generos.listar(ADMINISTRADOR, null));
        assertEquals("Não foi possível configurar o acesso aos gêneros.", g.getMessage());
        FalhaTecnicaException p = assertThrows(FalhaTecnicaException.class, () -> plataformas.listar(ADMINISTRADOR, "x"));
        assertEquals("Não foi possível configurar o acesso às plataformas.", p.getMessage());
    }

    private static String mensagem(org.junit.jupiter.api.function.Executable chamada) {
        return assertThrows(DadosInvalidosException.class, chamada).getMessage();
    }
}

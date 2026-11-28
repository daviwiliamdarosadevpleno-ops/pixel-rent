package br.unoesc.pixelrent.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import br.unoesc.pixelrent.config.ConfiguracaoBanco;
import br.unoesc.pixelrent.dao.JogoDao;
import br.unoesc.pixelrent.db.ConnectionProvider;
import br.unoesc.pixelrent.exception.AcessoNegadoException;
import br.unoesc.pixelrent.exception.DadosInvalidosException;
import br.unoesc.pixelrent.security.PerfilFuncionario;
import br.unoesc.pixelrent.security.Permissao;
import br.unoesc.pixelrent.security.PoliticaAcesso;
import br.unoesc.pixelrent.security.Sessao;

import java.util.EnumSet;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/**
 * Permissões e validações de {@link JogoService} que não dependem do banco, depois de trocar a
 * comparação direta com {@code PerfilFuncionario.ADMINISTRADOR} pela {@link PoliticaAcesso}.
 */
class JogoServicePermissoesTest {

    private static final ConnectionProvider SEM_BANCO =
            new ConnectionProvider(new ConfiguracaoBanco("localhost", 5432, "sem_banco", Map.of()));
    private static final Sessao ADMINISTRADOR = new Sessao(1, "Admin", PerfilFuncionario.ADMINISTRADOR);
    private static final Sessao ATENDENTE = new Sessao(2, "Atendente", PerfilFuncionario.FUNCIONARIO);

    private final JogoService service = new JogoService(SEM_BANCO, new JogoDao(), new PoliticaAcesso());

    @Test
    void permissoesDoAtendenteContinuamExatamenteAsMesmas() {
        assertEquals(EnumSet.of(Permissao.CLIENTES, Permissao.LOCACOES, Permissao.DEVOLUCOES, Permissao.CONSULTAS,
                        Permissao.JOGOS, Permissao.RELATORIO_JOGOS_MAIS_ALUGADOS),
                new PoliticaAcesso().permissoesPara(PerfilFuncionario.FUNCIONARIO));
    }

    @Test
    void somenteOAdministradorExcluiEAlteraPlataformas() {
        assertTrue(service.podeExcluir(ADMINISTRADOR));
        assertTrue(service.podeAlterarPlataformas(ADMINISTRADOR));
        assertFalse(service.podeExcluir(ATENDENTE));
        assertFalse(service.podeAlterarPlataformas(ATENDENTE));
        assertFalse(service.podeExcluir(null));
    }

    @Test
    void atendenteRecebeAMesmaMensagemDeAntesAoTentarExcluir() {
        AcessoNegadoException erro = assertThrows(AcessoNegadoException.class, () -> service.excluir(ATENDENTE, 5));
        assertEquals("Somente administradores podem excluir jogos.", erro.getMessage());
    }

    @Test
    void autorizacaoVemAntesDaValidacaoDoIdentificador() {
        // Atendente com id inválido: o acesso negado prevalece, como antes.
        assertThrows(AcessoNegadoException.class, () -> service.excluir(ATENDENTE, 0));
        assertEquals("Identificador de jogo inválido.",
                assertThrows(DadosInvalidosException.class, () -> service.excluir(ADMINISTRADOR, 0)).getMessage());
    }

    @Test
    void plataformasSoSaoObrigatoriasParaQuemPodeAlteraLas() {
        // Administrador editando sem plataformas: recusado antes de abrir conexão.
        assertEquals("Selecione ao menos uma plataforma.", assertThrows(DadosInvalidosException.class,
                () -> service.atualizar(ADMINISTRADOR, 3, "Jogo", 2020, "LIVRE", 1, List.of())).getMessage());
        // Atendente: a lista vazia é aceita na validação (as plataformas atuais são mantidas); a falha
        // seguinte é a de configuração, porque o teste não tem banco.
        assertThrows(br.unoesc.pixelrent.exception.FalhaTecnicaException.class,
                () -> service.atualizar(ATENDENTE, 3, "Jogo", 2020, "LIVRE", 1, List.of()));
    }

    @Test
    void cadastroExigePermissaoDeJogosEValidaOsDados() {
        assertThrows(AcessoNegadoException.class, () -> service.cadastrar(null, "Jogo", 2020, null, 1, List.of(1)));
        assertEquals("Informe um ano entre 1970 e 2100.", assertThrows(DadosInvalidosException.class,
                () -> service.cadastrar(ATENDENTE, "Jogo", 1969, null, 1, List.of(1))).getMessage());
    }
}

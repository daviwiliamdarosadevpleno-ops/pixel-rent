package br.unoesc.pixelrent.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import br.unoesc.pixelrent.config.ConfiguracaoBanco;
import br.unoesc.pixelrent.dao.OperacaoDao;
import br.unoesc.pixelrent.db.ConnectionProvider;
import br.unoesc.pixelrent.exception.AcessoNegadoException;
import br.unoesc.pixelrent.exception.DadosInvalidosException;
import br.unoesc.pixelrent.exception.FalhaTecnicaException;
import br.unoesc.pixelrent.security.PerfilFuncionario;
import br.unoesc.pixelrent.security.PoliticaAcesso;
import br.unoesc.pixelrent.security.Sessao;

import java.sql.SQLException;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/**
 * Regras de locação, devolução e manutenção que o {@link OperacaoService} confere antes do banco,
 * e as permissões por perfil. Sem banco: a configuração não tem credenciais, então uma entrada
 * válida chega até a abertura da conexão e termina em {@link FalhaTecnicaException}; uma entrada
 * inválida ou um perfil sem permissão é recusado antes disso.
 */
class OperacaoServiceRegrasTest {

    private static final ConnectionProvider SEM_BANCO =
            new ConnectionProvider(new ConfiguracaoBanco("localhost", 5432, "sem_banco", Map.of()));

    private final OperacaoService service = new OperacaoService(SEM_BANCO, new OperacaoDao(), new PoliticaAcesso());
    private final Sessao admin = new Sessao(1, "Admin", PerfilFuncionario.ADMINISTRADOR);
    private final Sessao atendente = new Sessao(2, "Atendente", PerfilFuncionario.FUNCIONARIO);

    private void recusa(String mensagem, Runnable acao) {
        assertEquals(mensagem, assertThrows(DadosInvalidosException.class, acao::run).getMessage());
    }

    @Test
    void locacaoValidaCadaCampoAntesDoBanco() {
        recusa("Selecione um cliente.", () -> service.criarLocacao(admin, null, List.of(1), 3));
        recusa("Selecione um cliente.", () -> service.criarLocacao(admin, 0, List.of(1), 3));
        recusa("Informe uma quantidade de dias maior que zero.", () -> service.criarLocacao(admin, 1, List.of(1), null));
        recusa("Informe uma quantidade de dias maior que zero.", () -> service.criarLocacao(admin, 1, List.of(1), 0));
        recusa("Selecione ao menos uma mídia.", () -> service.criarLocacao(admin, 1, List.of(), 3));
        recusa("Selecione ao menos uma mídia.", () -> service.criarLocacao(admin, 1, null, 3));
        recusa("A seleção contém uma mídia inválida.", () -> service.criarLocacao(admin, 1, Arrays.asList(1, null), 3));
        recusa("A seleção contém uma mídia inválida.", () -> service.criarLocacao(admin, 1, List.of(1, -4), 3));
        recusa("Não selecione a mesma mídia mais de uma vez.", () -> service.criarLocacao(admin, 1, List.of(5, 5), 3));
    }

    @Test
    void locacaoValidaPassaPelasRegrasEChegaAoBanco() {
        assertThrows(FalhaTecnicaException.class, () -> service.criarLocacao(atendente, 1, List.of(1, 2), 3));
        assertThrows(FalhaTecnicaException.class, () -> service.criarLocacao(admin, 1, List.of(1), 1));
    }

    @Test
    void devolucaoExigeIdentificadoresPositivos() {
        recusa("Identificador da devolução inválido.", () -> service.registrarDevolucao(admin, 0, 1, false));
        recusa("Identificador da devolução inválido.", () -> service.registrarDevolucao(admin, 1, -1, true));
        assertThrows(FalhaTecnicaException.class, () -> service.registrarDevolucao(atendente, 1, 1, true));
    }

    @Test
    void manutencaoESomenteDoAdministradorEAutorizacaoVemAntesDaValidacao() {
        assertThrows(AcessoNegadoException.class, () -> service.listarManutencao(atendente));
        assertThrows(AcessoNegadoException.class, () -> service.liberarManutencao(atendente, 1));
        assertThrows(AcessoNegadoException.class, () -> service.liberarManutencao(atendente, -1));
        recusa("Identificador de mídia inválido.", () -> service.liberarManutencao(admin, 0));
        assertThrows(FalhaTecnicaException.class, () -> service.liberarManutencao(admin, 1));
    }

    @Test
    void atendenteTemAcessoAsOperacoesDoBalcao() {
        assertThrows(FalhaTecnicaException.class, () -> service.listarLocacoesAtivas(atendente));
        assertThrows(FalhaTecnicaException.class, () -> service.listarClientesAtivos(atendente));
        assertThrows(FalhaTecnicaException.class, () -> service.listarMidiasDisponiveis(atendente));
        assertThrows(FalhaTecnicaException.class, () -> service.listarItensPendentes(atendente));
        assertThrows(FalhaTecnicaException.class, () -> service.consultarPainel(atendente));
    }

    /** Mensagens reais do PostgreSQL (procedures e trigger do projeto) e o texto mostrado ao usuário. */
    @Test
    void recusasDoBancoViramMensagensSemDetalhesTecnicos() {
        String[][] casos = {
            {"Midia 11 nao esta disponivel (status atual: MANUTENCAO)", "Uma das mídias não está disponível ou a seleção é inválida."},
            {"Licenca da midia 12 esta vencida", "Uma das licenças digitais está vencida."},
            {"Midia 7 ja foi devolvida na locacao 3", "Esta mídia já foi devolvida."},
            {"Item nao encontrado (locacao 3, midia 9)", "A locação ou o item selecionado não foi encontrado."},
            {"Locacao 99 nao encontrada", "A locação ou o item selecionado não foi encontrado."},
            {"Cliente 4 esta inativo", "O cliente selecionado está inativo."},
            {"Lista de midias invalida (id inexistente ou repetido)", "Uma das mídias não está disponível ou a seleção é inválida."},
        };
        for (String[] caso : casos) {
            RuntimeException erro = OperacaoService.traduzir(new SQLException(caso[0], "P0001"), "realizar a locação");
            assertEquals(DadosInvalidosException.class, erro.getClass(), caso[0]);
            assertEquals(caso[1], erro.getMessage(), caso[0]);
        }
    }
}

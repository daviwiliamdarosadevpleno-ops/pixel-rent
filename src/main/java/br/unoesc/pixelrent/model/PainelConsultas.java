package br.unoesc.pixelrent.model;

import java.util.List;

/**
 * Dados da tela de consultas operacionais. As listas são copiadas e ficam imutáveis.
 *
 * @param locacoesAtivas itens de locações em aberto
 * @param locacoesAtrasadas itens com prazo vencido
 * @param historico histórico de locações
 * @param midiasDisponiveis quantidade de mídias que podem ser locadas agora
 */
public record PainelConsultas(
        List<ItemLocacaoAtiva> locacoesAtivas,
        List<LocacaoAtrasada> locacoesAtrasadas,
        List<ItemHistoricoLocacao> historico,
        int midiasDisponiveis) {
    /**
     * Copia as listas recebidas.
     *
     * @throws NullPointerException se alguma lista for {@code null}
     */
    public PainelConsultas {
        locacoesAtivas = List.copyOf(locacoesAtivas);
        locacoesAtrasadas = List.copyOf(locacoesAtrasadas);
        historico = List.copyOf(historico);
    }
}

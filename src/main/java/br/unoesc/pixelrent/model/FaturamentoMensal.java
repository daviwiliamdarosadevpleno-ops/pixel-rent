package br.unoesc.pixelrent.model;

import java.math.BigDecimal;
import java.time.YearMonth;
import java.time.format.DateTimeFormatter;

/**
 * Linha do relatório de faturamento mensal ({@code vw_faturamento_mensal}). A view considera
 * só locações CONCLUIDA, agrupadas pelo mês da data de locação.
 *
 * @param mes mês de referência
 * @param quantidadeLocacoes locações concluídas iniciadas no mês
 * @param faturamento soma do valor total dessas locações, multas incluídas
 */
public record FaturamentoMensal(YearMonth mes, long quantidadeLocacoes, BigDecimal faturamento) {
    private static final DateTimeFormatter FORMATO = DateTimeFormatter.ofPattern("MM/yyyy");

    /**
     * Mês no formato usado na tela.
     *
     * @return mês como {@code MM/yyyy}
     */
    public String mesFormatado() {
        return mes.format(FORMATO);
    }
}

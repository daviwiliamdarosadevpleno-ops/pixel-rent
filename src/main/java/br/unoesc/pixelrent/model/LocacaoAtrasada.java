package br.unoesc.pixelrent.model;

import java.math.BigDecimal;
import java.time.LocalDate;

/**
 * Item com prazo de devolução vencido ({@code vw_locacoes_atrasadas}).
 *
 * @param idLocacao locação
 * @param cliente nome do cliente
 * @param telefone telefone do cliente, para contato
 * @param tituloJogo título do jogo
 * @param prazoDevolucao prazo que venceu
 * @param diasAtraso dias desde o prazo
 * @param multaEstimada multa se a devolução fosse hoje, calculada pela view
 */
public record LocacaoAtrasada(
        int idLocacao,
        String cliente,
        String telefone,
        String tituloJogo,
        LocalDate prazoDevolucao,
        int diasAtraso,
        BigDecimal multaEstimada) { }

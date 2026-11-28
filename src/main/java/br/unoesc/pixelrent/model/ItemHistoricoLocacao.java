package br.unoesc.pixelrent.model;

import java.math.BigDecimal;
import java.time.LocalDate;

/**
 * Item de locação no histórico por cliente ({@code vw_historico_cliente}).
 *
 * @param idCliente identificador do cliente
 * @param cliente nome do cliente
 * @param idLocacao locação do item
 * @param tituloJogo título do jogo
 * @param plataforma plataforma da mídia
 * @param dataLocacao data da locação
 * @param dataDevolucao data da devolução; {@code null} se ainda não devolvida
 * @param valorDiaria valor da diária cobrado no item
 * @param multa multa por atraso; {@code null} ou zero se não houve
 * @param status status da locação
 */
public record ItemHistoricoLocacao(
        int idCliente,
        String cliente,
        int idLocacao,
        String tituloJogo,
        String plataforma,
        LocalDate dataLocacao,
        LocalDate dataDevolucao,
        BigDecimal valorDiaria,
        BigDecimal multa,
        String status) { }

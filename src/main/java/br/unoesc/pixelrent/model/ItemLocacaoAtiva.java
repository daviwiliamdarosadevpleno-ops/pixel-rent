package br.unoesc.pixelrent.model;

import java.math.BigDecimal;
import java.time.LocalDate;

/**
 * Item ainda não devolvido de uma locação em aberto ({@code vw_locacoes_ativas}).
 *
 * @param idLocacao locação
 * @param idItemLocacao item dentro da locação
 * @param idMidia mídia locada
 * @param cliente nome do cliente
 * @param funcionario nome do funcionário que registrou a locação
 * @param tituloJogo título do jogo
 * @param plataforma plataforma da mídia
 * @param dataLocacao data da locação
 * @param prazoDevolucao data limite sem multa
 * @param status status da locação
 * @param valorDiaria valor da diária cobrado no item
 */
public record ItemLocacaoAtiva(
        int idLocacao,
        int idItemLocacao,
        int idMidia,
        String cliente,
        String funcionario,
        String tituloJogo,
        String plataforma,
        LocalDate dataLocacao,
        LocalDate prazoDevolucao,
        String status,
        BigDecimal valorDiaria) { }

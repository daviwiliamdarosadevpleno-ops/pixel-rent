package br.unoesc.pixelrent.web;

import br.unoesc.pixelrent.security.Sessao;
import br.unoesc.pixelrent.service.RelatorioService;

import java.math.BigDecimal;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;

/**
 * Relatório de faturamento mensal ({@code /relatorios/faturamento-mensal}), somente administrador.
 */
@Controller
@RequestMapping("/relatorios/faturamento-mensal")
public class RelatorioFaturamentoMensalController {
    private final RelatorioService service;

    /**
     * Cria o controller.
     *
     * @param service service usado pelas telas
     */
    public RelatorioFaturamentoMensalController(RelatorioService service) { this.service = service; }

    /**
     * GET /relatorios/faturamento-mensal: mostra o faturamento por mês e os totais.
     *
     * @param sessao funcionário autenticado
     * @param model model da página
     * @return a página do relatório
     */
    @GetMapping
    public String listar(@AuthenticationPrincipal Sessao sessao, Model model) {
        var meses = service.listarFaturamentoMensal(sessao);
        BigDecimal total = meses.stream().map(m -> m.faturamento()).reduce(BigDecimal.ZERO, BigDecimal::add);
        long locacoes = meses.stream().mapToLong(m -> m.quantidadeLocacoes()).sum();
        model.addAttribute("meses", meses);
        model.addAttribute("faturamentoTotal", total);
        model.addAttribute("totalLocacoes", locacoes);
        model.addAttribute("quantidadeMeses", meses.size());
        return "relatorios/faturamento-mensal";
    }
}

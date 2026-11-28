package br.unoesc.pixelrent.web;

import br.unoesc.pixelrent.model.PainelConsultas;
import br.unoesc.pixelrent.security.Sessao;
import br.unoesc.pixelrent.service.OperacaoService;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;

/**
 * Tela de consultas operacionais ({@code /consultas}), para os dois perfis.
 */
@Controller
@RequestMapping("/consultas")
public class ConsultaController {
    private final OperacaoService service;

    /**
     * Cria o controller.
     *
     * @param service service usado pelas telas
     */
    public ConsultaController(OperacaoService service) { this.service = service; }

    /**
     * GET /consultas: mostra locações ativas, atrasadas, histórico e mídias disponíveis.
     *
     * @param sessao funcionário autenticado
     * @param model model da página
     * @return a página de consultas
     */
    @GetMapping
    public String consultar(@AuthenticationPrincipal Sessao sessao, Model model) {
        PainelConsultas painel = service.consultarPainel(sessao);
        model.addAttribute("painel", painel);
        return "consultas/index";
    }
}

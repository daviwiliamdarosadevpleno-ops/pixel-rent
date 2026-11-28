package br.unoesc.pixelrent.web;

import br.unoesc.pixelrent.exception.DadosInvalidosException;
import br.unoesc.pixelrent.security.Sessao;
import br.unoesc.pixelrent.service.OperacaoService;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

/**
 * Telas de locação ({@code /locacoes}), para os dois perfis.
 */
@Controller
@RequestMapping("/locacoes")
public class LocacaoController {
    private final OperacaoService service;

    /**
     * Cria o controller.
     *
     * @param service service usado pelas telas
     */
    public LocacaoController(OperacaoService service) { this.service = service; }

    /**
     * GET /locacoes: lista os itens das locações em aberto.
     *
     * @param sessao funcionário autenticado
     * @param model model da página
     * @return a página de locações
     */
    @GetMapping
    public String listar(@AuthenticationPrincipal Sessao sessao, Model model) {
        model.addAttribute("itens", service.listarLocacoesAtivas(sessao));
        return "locacoes/lista";
    }

    /**
     * GET /locacoes/nova: abre o formulário com os clientes ativos e as mídias disponíveis.
     *
     * @param sessao funcionário autenticado
     * @param model model da página
     * @return o formulário
     */
    @GetMapping("/nova")
    public String nova(@AuthenticationPrincipal Sessao sessao, Model model) {
        prepararFormulario(sessao, model, new LocacaoForm(), null);
        return "locacoes/formulario";
    }

    /**
     * POST /locacoes: registra a locação. Se o service recusar (inclusive quando outra operação
     * locou a mesma mídia antes, SQLState 23505), o formulário é reexibido com a mensagem e as listas
     * atualizadas.
     *
     * @return redirecionamento para a lista ou o formulário com erro
     */
    @PostMapping
    public String criar(@AuthenticationPrincipal Sessao sessao,
                        @ModelAttribute LocacaoForm form,
                        Model model, RedirectAttributes redirect) {
        try {
            int id = service.criarLocacao(sessao, form.getIdCliente(), form.getIdsMidias(), form.getDias());
            redirect.addFlashAttribute("sucesso", "Locação #" + id + " registrada com sucesso.");
            return "redirect:/locacoes";
        } catch (DadosInvalidosException e) {
            prepararFormulario(sessao, model, form, e.getMessage());
            return "locacoes/formulario";
        }
    }

    private void prepararFormulario(Sessao sessao, Model model, LocacaoForm form, String erro) {
        model.addAttribute("form", form);
        model.addAttribute("clientes", service.listarClientesAtivos(sessao));
        model.addAttribute("midiasDisponiveis", service.listarMidiasDisponiveis(sessao));
        model.addAttribute("erro", erro);
    }
}

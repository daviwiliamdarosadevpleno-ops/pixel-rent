package br.unoesc.pixelrent.web;

import br.unoesc.pixelrent.exception.DadosInvalidosException;
import br.unoesc.pixelrent.model.RegistroCatalogo;
import br.unoesc.pixelrent.security.Sessao;
import br.unoesc.pixelrent.service.PlataformaService;

import java.util.List;
import java.util.Optional;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

/**
 * Telas de plataformas ({@code /plataformas}), somente administrador. Usa os templates compartilhados de
 * {@code catalogos/}, que recebem o título e a rota pelo model.
 */
@Controller
@RequestMapping("/plataformas")
public class PlataformaController {

    private static final String TITULO = "Plataformas";
    private static final String DESCRICAO = "Gerencie as plataformas disponíveis no catálogo de jogos.";
    private final PlataformaService service;

    /**
     * Cria o controller.
     *
     * @param service service usado pelas telas
     */
    public PlataformaController(PlataformaService service) {
        this.service = service;
    }

    /**
     * GET /plataformas: lista as plataformas, com pesquisa opcional.
     *
     * @return a página de listagem
     */
    @GetMapping
    public String listar(@AuthenticationPrincipal Sessao sessao,
                         @RequestParam(required = false) String pesquisa,
                         Model model) {
        List<RegistroCatalogo> itens = service.listar(sessao, pesquisa);
        prepararLista(model, itens, pesquisa);
        return "catalogos/lista";
    }

    /**
     * GET /plataformas/novo: abre o formulário vazio.
     *
     * @return o formulário
     */
    @GetMapping("/novo")
    public String novo(Model model) {
        prepararFormulario(model, new NomeCadastroForm(), false, "/plataformas", null);
        return "catalogos/formulario";
    }

    /**
     * POST /plataformas: cadastra. Em caso de sucesso, volta à lista com mensagem; se a validação
     * falhar, reexibe o formulário preenchido com a mensagem de erro.
     *
     * @return redirecionamento para a lista ou o formulário com erro
     */
    @PostMapping
    public String cadastrar(@AuthenticationPrincipal Sessao sessao,
                            @ModelAttribute NomeCadastroForm nomeForm,
                            Model model,
                            RedirectAttributes redirect) {
        try {
            service.cadastrar(sessao, nomeForm.getNome());
            redirect.addFlashAttribute("sucesso", "Plataforma cadastrada com sucesso.");
            return "redirect:/plataformas";
        } catch (DadosInvalidosException e) {
            prepararFormulario(model, nomeForm, false, "/plataformas", e.getMessage());
            return "catalogos/formulario";
        }
    }

    /**
     * GET /plataformas/{id}/editar: abre o formulário com os dados atuais. Se o registro não
     * existir, volta à lista com mensagem de erro.
     *
     * @return o formulário ou redirecionamento para a lista
     */
    @GetMapping("/{id}/editar")
    public String editar(@PathVariable int id,
                         @AuthenticationPrincipal Sessao sessao,
                         Model model,
                         RedirectAttributes redirect) {
        Optional<RegistroCatalogo> encontrado = service.buscarPorId(sessao, id);
        if (encontrado.isEmpty()) {
            redirect.addFlashAttribute("erro", "Plataforma não encontrada.");
            return "redirect:/plataformas";
        }
        prepararFormulario(model, new NomeCadastroForm(encontrado.get().nome()), true,
                "/plataformas/" + id, null);
        model.addAttribute("registroId", id);
        return "catalogos/formulario";
    }

    /**
     * POST /plataformas/{id}: grava a alteração. Se a validação falhar, reexibe o formulário com a
     * mensagem de erro.
     *
     * @return redirecionamento para a lista ou o formulário com erro
     */
    @PostMapping("/{id}")
    public String atualizar(@PathVariable int id,
                            @AuthenticationPrincipal Sessao sessao,
                            @ModelAttribute NomeCadastroForm nomeForm,
                            Model model,
                            RedirectAttributes redirect) {
        try {
            Optional<RegistroCatalogo> atualizado = service.atualizar(sessao, id, nomeForm.getNome());
            if (atualizado.isEmpty()) {
                redirect.addFlashAttribute("erro", "Plataforma não encontrada.");
                return "redirect:/plataformas";
            }
            redirect.addFlashAttribute("sucesso", "Plataforma atualizada com sucesso.");
            return "redirect:/plataformas";
        } catch (DadosInvalidosException e) {
            prepararFormulario(model, nomeForm, true, "/plataformas/" + id, e.getMessage());
            model.addAttribute("registroId", id);
            return "catalogos/formulario";
        }
    }

    /**
     * POST /plataformas/{id}/excluir: exclui o registro. Se ele estiver em uso, o service recusa e a
     * mensagem aparece na lista.
     *
     * @return redirecionamento para a lista
     */
    @PostMapping("/{id}/excluir")
    public String excluir(@PathVariable int id,
                          @AuthenticationPrincipal Sessao sessao,
                          RedirectAttributes redirect) {
        try {
            if (service.excluir(sessao, id)) {
                redirect.addFlashAttribute("sucesso", "Plataforma excluída com sucesso.");
            } else {
                redirect.addFlashAttribute("erro", "Plataforma não encontrada.");
            }
        } catch (DadosInvalidosException e) {
            redirect.addFlashAttribute("erro", e.getMessage());
        }
        return "redirect:/plataformas";
    }

    private void prepararLista(Model model, List<RegistroCatalogo> itens, String pesquisa) {
        model.addAttribute("itens", itens);
        model.addAttribute("pesquisa", pesquisa == null ? "" : pesquisa);
        model.addAttribute("tituloModulo", TITULO);
        model.addAttribute("descricaoModulo", DESCRICAO);
        model.addAttribute("nomeSingular", "plataforma");
        model.addAttribute("urlBase", "/plataformas");
    }

    private void prepararFormulario(Model model, NomeCadastroForm form,
                                    boolean modoEdicao, String urlAcao, String erro) {
        model.addAttribute("nomeForm", form);
        model.addAttribute("modoEdicao", modoEdicao);
        model.addAttribute("urlAcao", urlAcao);
        model.addAttribute("urlLista", "/plataformas");
        model.addAttribute("tituloModulo", TITULO);
        model.addAttribute("nomeSingular", "plataforma");
        model.addAttribute("erro", erro);
    }
}

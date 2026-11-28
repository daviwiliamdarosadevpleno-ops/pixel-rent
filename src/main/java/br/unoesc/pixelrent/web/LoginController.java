package br.unoesc.pixelrent.web;

import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;

/**
 * Página de login. O POST de {@code /login} é tratado pelo Spring Security.
 */
@Controller
public class LoginController {

    /**
     * GET /login: exibe o formulário de login.
     *
     * @return a página de login
     */
    @GetMapping("/login")
    public String paginaLogin() {
        return "login";
    }
}
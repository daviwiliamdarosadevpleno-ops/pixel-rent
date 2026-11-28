package br.unoesc.pixelrent.integracao;

import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.authentication;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrlPattern;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import br.unoesc.pixelrent.config.ConfiguracaoBanco;
import br.unoesc.pixelrent.config.ConfiguracaoLoader;
import br.unoesc.pixelrent.security.PerfilFuncionario;
import br.unoesc.pixelrent.security.Permissao;
import br.unoesc.pixelrent.security.PoliticaAcesso;
import br.unoesc.pixelrent.security.Sessao;
import br.unoesc.pixelrent.web.PixelRentWebApplication;

import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Primary;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.test.web.servlet.MockMvc;

/**
 * Confere, pela camada web, o controle de acesso das rotas por perfil.
 *
 * <p>Sobe a aplicação Spring inteira e faz requisições simuladas com o {@link MockMvc}, sem abrir
 * o navegador. A aplicação é obrigada a usar o banco {@value IntegracaoBase#BANCO_PERMITIDO}
 * (bean {@code configuracaoBancoDeTeste}) e os testes só fazem consultas: nenhum dado é gravado.</p>
 */
@SpringBootTest(classes = PixelRentWebApplication.class)
@AutoConfigureMockMvc
class RotasPorPerfilIT extends IntegracaoBase {

    /** Troca a configuração do banco da aplicação pela do banco de testes de leitura. */
    @TestConfiguration
    static class BancoDeTeste {

        /**
         * Configuração lida do ambiente, com o banco trocado por {@code pixelrent_restore}.
         *
         * @return configuração usada pela aplicação durante o teste
         */
        @Bean
        @Primary
        ConfiguracaoBanco configuracaoBancoDeTeste() {
            return ConfiguracaoLoader.carregar().comBanco(BANCO_PERMITIDO);
        }
    }

    @Autowired
    private MockMvc mvc;

    @Test
    void visitanteSemLoginEhLevadoParaATelaDeLogin() throws Exception {
        mvc.perform(get("/clientes"))
                .andExpect(status().is3xxRedirection())
                .andExpect(redirectedUrlPattern("**/login"));
    }

    @ParameterizedTest(name = "atendente em {0}")
    @ValueSource(strings = {
            "/funcionarios", "/auditoria", "/relatorios/faturamento-mensal",
            "/manutencao", "/midias", "/generos", "/plataformas"})
    void atendenteNaoAcessaTelasDoAdministradorPelaUrl(String rota) throws Exception {
        mvc.perform(get(rota).with(authentication(logado(PerfilFuncionario.FUNCIONARIO))))
                .andExpect(status().isForbidden());
    }

    @ParameterizedTest(name = "administrador em {0}")
    @ValueSource(strings = {"/funcionarios", "/auditoria", "/relatorios/faturamento-mensal"})
    void administradorAcessaAsTelasDeAdministrador(String rota) throws Exception {
        mvc.perform(get(rota).with(authentication(logado(PerfilFuncionario.ADMINISTRADOR))))
                .andExpect(status().isOk());
    }

    @Test
    void atendenteAcessaAsTelasDeAtendimento() throws Exception {
        mvc.perform(get("/clientes").with(authentication(logado(PerfilFuncionario.FUNCIONARIO))))
                .andExpect(status().isOk());
    }

    @Test
    void loginComSenhaErradaVoltaParaOLoginComErro() throws Exception {
        mvc.perform(post("/login").with(csrf())
                        .param("username", "usuario_que_nao_existe")
                        .param("password", "senha-errada"))
                .andExpect(redirectedUrl("/login?error"));
    }

    @Test
    void formularioSemTokenCsrfEhRecusado() throws Exception {
        mvc.perform(post("/clientes").with(authentication(logado(PerfilFuncionario.FUNCIONARIO)))
                        .param("nome", "Cliente sem CSRF"))
                .andExpect(status().isForbidden());
    }

    /**
     * Monta o mesmo usuário autenticado que o {@code AutenticacaoWebProvider} cria no login:
     * a {@link Sessao} como principal e as permissões do perfil como autoridades.
     */
    private static Authentication logado(PerfilFuncionario perfil) {
        Sessao sessao = new Sessao(1, "Funcionário de teste", perfil);
        List<GrantedAuthority> autoridades = new ArrayList<>();
        autoridades.add(new SimpleGrantedAuthority("ROLE_" + perfil.name()));
        for (Permissao permissao : new PoliticaAcesso().permissoesPara(perfil)) {
            autoridades.add(new SimpleGrantedAuthority("PERM_" + permissao.name()));
        }
        return UsernamePasswordAuthenticationToken.authenticated(sessao, null, autoridades);
    }
}

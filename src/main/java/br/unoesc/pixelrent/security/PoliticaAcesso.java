package br.unoesc.pixelrent.security;

import br.unoesc.pixelrent.exception.AcessoNegadoException;

import java.util.Collections;
import java.util.EnumSet;
import java.util.Set;

/**
 * Política centralizada de acesso: define quais {@link Permissao permissões} cada
 * {@link PerfilFuncionario perfil} possui e bloqueia as operações não permitidas.
 *
 * <p>É usada em dois pontos: no login, para montar as autoridades do Spring Security que protegem
 * as rotas, e no início de cada operação dos services, para que a regra valha mesmo que uma rota
 * seja chamada diretamente. O administrador possui todas as permissões; o funcionário (atendente)
 * possui só as de atendimento.</p>
 */
public final class PoliticaAcesso {

    private static final Set<Permissao> PERMISSOES_FUNCIONARIO = Collections.unmodifiableSet(
            EnumSet.of(
                    Permissao.CLIENTES,
                    Permissao.LOCACOES,
                    Permissao.DEVOLUCOES,
                    Permissao.CONSULTAS,
                    Permissao.JOGOS,
                    Permissao.RELATORIO_JOGOS_MAIS_ALUGADOS));

    private static final Set<Permissao> PERMISSOES_ADMINISTRADOR = Collections.unmodifiableSet(
            EnumSet.allOf(Permissao.class));

    /**
     * Verifica se o perfil tem acesso à funcionalidade.
     *
     * @param perfil perfil do funcionário; {@code null} não tem acesso a nada
     * @param permissao funcionalidade desejada; {@code null} é sempre negada
     * @return {@code true} se o perfil possui a permissão
     */
    public boolean podeAcessar(PerfilFuncionario perfil, Permissao permissao) {
        if (perfil == null || permissao == null) {
            return false;
        }
        return permissoesPara(perfil).contains(permissao);
    }

    /**
     * Retorna as permissões do perfil.
     *
     * @param perfil perfil do funcionário
     * @return conjunto imutável; vazio para {@code null}
     */
    public Set<Permissao> permissoesPara(PerfilFuncionario perfil) {
        if (perfil == null) {
            return Set.of();
        }
        return perfil == PerfilFuncionario.ADMINISTRADOR
                ? PERMISSOES_ADMINISTRADOR : PERMISSOES_FUNCIONARIO;
    }

    /**
     * Impede que uma chamada a service prossiga sem a permissão necessária.
     *
     * @param sessao funcionário autenticado; {@code null} é tratado como sem permissão
     * @param permissao permissão exigida
     * @throws AcessoNegadoException com a mensagem padrão, se o perfil não tiver a permissão
     */
    public void exigir(Sessao sessao, Permissao permissao) {
        exigir(sessao, permissao, "Seu perfil não tem permissão para esta operação.");
    }

    /**
     * Igual a {@link #exigir(Sessao, Permissao)}, mas com uma mensagem específica para a operação.
     *
     * @param sessao funcionário autenticado; {@code null} é tratado como sem permissão
     * @param permissao permissão exigida
     * @param mensagemNegacao mensagem mostrada ao usuário quando o acesso é negado
     * @throws AcessoNegadoException se o perfil não tiver a permissão
     */
    public void exigir(Sessao sessao, Permissao permissao, String mensagemNegacao) {
        if (sessao == null || !podeAcessar(sessao.perfil(), permissao)) {
            throw new AcessoNegadoException(mensagemNegacao);
        }
    }
}

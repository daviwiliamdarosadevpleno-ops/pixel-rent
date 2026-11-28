package br.unoesc.pixelrent.security;

/**
 * Funcionalidades da aplicação controladas pela {@link PoliticaAcesso}.
 *
 * <p>Cada permissão também vira a autoridade {@code PERM_<nome>} do Spring Security
 * (usada nas rotas de {@code ConfiguracaoSegurancaWeb}) e é publicada para os menus.</p>
 */
public enum Permissao {
    /** Cadastro de clientes (os dois perfis). */
    CLIENTES,
    /** Registrar e consultar locações (os dois perfis). */
    LOCACOES,
    /** Registrar devoluções (os dois perfis). */
    DEVOLUCOES,
    /** Consultas operacionais: ativas, atrasadas e histórico (os dois perfis). */
    CONSULTAS,
    /** Consultar, cadastrar e editar os dados de jogos (os dois perfis). */
    JOGOS,
    /** Excluir jogos (somente administrador; complementa {@link #JOGOS}). */
    JOGOS_EXCLUIR,
    /** Alterar as plataformas de um jogo já cadastrado (somente administrador; complementa {@link #JOGOS}). */
    JOGOS_PLATAFORMAS,
    /** Cadastro de gêneros (somente administrador). */
    GENEROS,
    /** Cadastro de plataformas (somente administrador). */
    PLATAFORMAS,
    /** Cadastro de mídias físicas e digitais (somente administrador). */
    MIDIAS,
    /** Cadastro de funcionários (somente administrador). */
    FUNCIONARIOS,
    /** Liberar mídias em manutenção (somente administrador). */
    MANUTENCAO,
    /** Relatório de jogos mais alugados (os dois perfis). */
    RELATORIO_JOGOS_MAIS_ALUGADOS,
    /** Relatório de faturamento mensal (somente administrador). */
    RELATORIO_FATURAMENTO_MENSAL,
    /** Consulta da auditoria de locações (somente administrador). */
    AUDITORIA
}

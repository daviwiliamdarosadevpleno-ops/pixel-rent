NOME = '02a_classes_seguranca_infraestrutura'
TITULO = '02a — Diagrama de Classes — Segurança, autenticação e infraestrutura'
SUBTITULO = 'Autenticação web (Spring Security), política de acesso, sessão, conexões por perfil e exceções'
DETALHE = True
RANKDIR = 'TB'
PACOTES = {
    'web':       ('#E8F0FE', 'web'),
    'service':   ('#E6F4EA', 'service'),
    'dao':       ('#FEF7E0', 'dao'),
    'security':  ('#FCE8E6', 'security'),
    'db':        ('#F1F3F4', 'db'),
    'config':    ('#F1F3F4', 'config'),
    'exception': ('#FFF3E0', 'exception'),
    'ext':       ('#FFFFFF', 'tipos externos'),
}
CLASSES = {
    'ConfiguracaoSegurancaWeb': dict(pkg='web', tipo='class', estereotipo='Configuration',
        attrs=['- autenticacaoWebProvider: AutenticacaoWebProvider'],
        metodos=['+ filtroSeguranca(http: HttpSecurity): SecurityFilterChain']),
    'AutenticacaoWebProvider': dict(pkg='web', tipo='class', estereotipo='Component',
        attrs=['- autenticacaoService: AutenticacaoService', '- politicaAcesso: PoliticaAcesso'],
        metodos=['+ authenticate(authentication: Authentication): Authentication', '+ supports(authentication: Class<?>): boolean']),
    'ConfiguracaoDependenciasWeb': dict(pkg='web', tipo='class', estereotipo='Configuration',
        attrs=[], metodos=['+ configuracaoBanco(): ConfiguracaoBanco', '+ connectionProvider(c: ConfiguracaoBanco): ConnectionProvider',
                           '+ politicaAcesso(): PoliticaAcesso']),
    'AtributosMenuWeb': dict(pkg='web', tipo='class', estereotipo='ControllerAdvice',
        attrs=['- politicaAcesso: PoliticaAcesso'], metodos=['+ adicionarPermissoes(sessao: Sessao): Set<String>']),
    'PermissoesMenuWeb': dict(pkg='web', tipo='class', estereotipo='ControllerAdvice',
        attrs=['- politicaAcesso: PoliticaAcesso'], metodos=['+ adicionarPermissoes(model: Model): void']),
    'TratamentoErrosWeb': dict(pkg='web', tipo='class', estereotipo='ControllerAdvice',
        attrs=['- LOGGER: Logger {static}'],
        metodos=['+ tratarAcessoNegado(): String  «403»', '+ tratarDadosInvalidos(erro, model): String  «400»',
                 '+ tratarFalhaTecnica(erro: Exception): String  «500»', '+ tratarErroAplicacao(erro, model): String']),
    'AutenticacaoService': dict(pkg='service', tipo='class',
        attrs=['- connectionProvider: ConnectionProvider', '- autenticacaoDao: AutenticacaoDao'],
        metodos=['+ autenticar(login: String, senha: char[]): Sessao']),
    'AutenticacaoDao': dict(pkg='dao', tipo='class',
        attrs=[], metodos=['+ autenticar(conexao: Connection, login: String, senha: char[]): Optional<Sessao>', '  «chama public.fn_autenticar_funcionario»']),
    'PoliticaAcesso': dict(pkg='security', tipo='class',
        attrs=['- PERMISSOES_FUNCIONARIO: Set<Permissao> {static}', '- PERMISSOES_ADMINISTRADOR: Set<Permissao> {static}'],
        metodos=['+ podeAcessar(perfil: PerfilFuncionario, permissao: Permissao): boolean',
                 '+ permissoesPara(perfil: PerfilFuncionario): Set<Permissao>', '+ exigir(sessao: Sessao, permissao: Permissao): void',
                 '+ exigir(sessao, permissao, mensagemNegacao: String): void',
                 '  «FUNCIONARIO: 6 permissões · ADMINISTRADOR: as 15,»',
                 '  «inclusive JOGOS_EXCLUIR e JOGOS_PLATAFORMAS»']),
    'Sessao': dict(pkg='security', tipo='record',
        attrs=['+ idFuncionario: int', '+ nome: String', '+ perfil: PerfilFuncionario'],
        metodos=['+ perfilConexao(): PerfilConexao']),
    'PerfilFuncionario': dict(pkg='security', tipo='enum', valores=['FUNCIONARIO', 'ADMINISTRADOR'],
        attrs=['- descricao: String'], metodos=['+ deBanco(valor: String): PerfilFuncionario {static}', '+ perfilConexao(): PerfilConexao', '+ descricao(): String']),
    'Permissao': dict(pkg='security', tipo='enum',
        valores=['CLIENTES', 'LOCACOES', 'DEVOLUCOES', 'CONSULTAS', 'JOGOS', 'JOGOS_EXCLUIR',
                 'JOGOS_PLATAFORMAS', 'GENEROS', 'PLATAFORMAS', 'MIDIAS',
                 'FUNCIONARIOS', 'MANUTENCAO', 'RELATORIO_JOGOS_MAIS_ALUGADOS', 'RELATORIO_FATURAMENTO_MENSAL', 'AUDITORIA'],
        attrs=[], metodos=[]),
    'ContextoSessao': dict(pkg='security', tipo='class', estereotipo='usado só pelo Swing',
        attrs=['- sessaoAtual: AtomicReference<Sessao>'],
        metodos=['+ iniciar(novaSessao: Sessao): void', '+ sessaoAtual(): Optional<Sessao>', '+ exigirSessao(): Sessao', '+ encerrar(): void']),
    'ConnectionProvider': dict(pkg='db', tipo='class',
        attrs=['~ NOME_APLICACAO: String {static}', '~ TIMEOUT_CONEXAO_SEGUNDOS: int {static}', '~ OPCAO_SOMENTE_LEITURA: String {static}',
               '- configuracao: ConfiguracaoBanco'],
        metodos=['+ abrir(perfil: PerfilConexao): Connection', '+ abrirSomenteLeitura(perfil: PerfilConexao): Connection',
                 '~ montarPropriedades(perfil, somenteLeitura): Properties']),
    'ConfiguracaoBanco': dict(pkg='config', tipo='class',
        attrs=['- host: String', '- porta: int', '- nomeBanco: String', '- credenciais: Map<PerfilConexao, Credencial>'],
        metodos=['+ credencial(perfil: PerfilConexao): Credencial', '+ possuiCredencial(perfil: PerfilConexao): boolean',
                 '+ comBanco(outroBanco: String): ConfiguracaoBanco', '+ urlJdbc(): String', '+ toString(): String  «sem senhas»']),
    'ConfiguracaoLoader': dict(pkg='config', tipo='class',
        attrs=['+ HOST_PADRAO: String {static}', '+ PORTA_PADRAO: int {static}', '+ ARQUIVO_PADRAO: Path {static}'],
        metodos=['+ carregar(): ConfiguracaoBanco {static}', '+ carregar(ambiente, arquivoPadrao): ConfiguracaoBanco {static}']),
    'ChavesConfiguracao': dict(pkg='config', tipo='class',
        attrs=['+ HOST: String {static}', '+ PORTA: String {static}', '+ BANCO: String {static}', '+ VARIAVEL_ARQUIVO: String {static}'],
        metodos=['+ variavelDe(chave: String): String {static}']),
    'Credencial': dict(pkg='config', tipo='record', attrs=['+ usuario: String', '+ senha: String'], metodos=['+ toString(): String  «oculta a senha»']),
    'PerfilConexao': dict(pkg='config', tipo='enum', valores=['ATENDENTE  «grp_atendente»', 'ADMINISTRADOR  «grp_admin»'],
        attrs=['- chave: String'], metodos=['+ chaveUsuario(): String', '+ chaveSenha(): String']),
    'PixelRentException': dict(pkg='exception', tipo='class', attrs=[], metodos=[]),
    'AcessoNegadoException': dict(pkg='exception', tipo='class', attrs=[], metodos=[]),
    'DadosInvalidosException': dict(pkg='exception', tipo='class', attrs=[], metodos=[]),
    'FalhaTecnicaException': dict(pkg='exception', tipo='class', attrs=[], metodos=[]),
    'ConfiguracaoException': dict(pkg='exception', tipo='class', attrs=[], metodos=[]),
    'AuthenticationProvider': dict(pkg='-', tipo='externo', estereotipo='interface Spring Security', externo_interface=True, attrs=[], metodos=[]),
    'RuntimeException': dict(pkg='-', tipo='externo', estereotipo='java.lang', attrs=[], metodos=[]),
}
RELACOES = [
    ('AutenticacaoWebProvider', 'AuthenticationProvider', 'impl', ''),
    ('ConfiguracaoSegurancaWeb', 'AutenticacaoWebProvider', 'assoc', 'registra', '1'),
    ('AutenticacaoWebProvider', 'AutenticacaoService', 'assoc', '', '1'),
    ('AutenticacaoWebProvider', 'PoliticaAcesso', 'assoc', 'PERM_*', '1'),
    ('AutenticacaoWebProvider', 'Sessao', 'dep', 'principal'),
    ('AutenticacaoService', 'AutenticacaoDao', 'assoc', '', '1'),
    ('AutenticacaoService', 'ConnectionProvider', 'assoc', '', '1'),
    ('AutenticacaoDao', 'Sessao', 'dep', 'cria'),
    ('AtributosMenuWeb', 'PoliticaAcesso', 'assoc', '', '1'),
    ('PermissoesMenuWeb', 'PoliticaAcesso', 'assoc', '', '1'),
    ('ConfiguracaoDependenciasWeb', 'ConfiguracaoLoader', 'dep', 'carregar()'),
    ('ConfiguracaoDependenciasWeb', 'ConnectionProvider', 'dep', '@Bean'),
    ('ConfiguracaoDependenciasWeb', 'PoliticaAcesso', 'dep', '@Bean'),
    ('PoliticaAcesso', 'Permissao', 'dep', ''),
    ('PoliticaAcesso', 'PerfilFuncionario', 'dep', 'parâmetro'),
    ('PoliticaAcesso', 'Sessao', 'dep', 'parâmetro'),
    ('PoliticaAcesso', 'AcessoNegadoException', 'dep', 'lança'),
    ('Sessao', 'PerfilFuncionario', 'assoc', 'perfil', '1'),
    ('PerfilFuncionario', 'PerfilConexao', 'dep', 'perfilConexao()'),
    ('ContextoSessao', 'Sessao', 'agg', '', '0..1'),
    ('ConnectionProvider', 'ConfiguracaoBanco', 'assoc', 'configuracao', '1'),
    ('ConnectionProvider', 'PerfilConexao', 'dep', ''),
    ('ConfiguracaoBanco', 'Credencial', 'comp', 'credenciais', '0..2'),
    ('ConfiguracaoLoader', 'ConfiguracaoBanco', 'dep', 'cria'),
    ('ConfiguracaoLoader', 'ChavesConfiguracao', 'dep', ''),
    ('ConfiguracaoLoader', 'ConfiguracaoException', 'dep', 'lança'),
    ('TratamentoErrosWeb', 'PixelRentException', 'dep', 'trata'),
    ('PixelRentException', 'RuntimeException', 'inh', ''),
    ('AcessoNegadoException', 'PixelRentException', 'inh', ''),
    ('DadosInvalidosException', 'PixelRentException', 'inh', ''),
    ('FalhaTecnicaException', 'PixelRentException', 'inh', ''),
    ('ConfiguracaoException', 'PixelRentException', 'inh', ''),
]
NOTAS = [
    ('Na web, a Sessao autenticada é o principal\n'
     'do Spring Security (@AuthenticationPrincipal).\n'
     'ContextoSessao não participa do fluxo web:\n'
     'só App/JanelaPrincipal (Swing) a usam.', 'ContextoSessao'),
    ('ConfiguracaoDependenciasWeb tem 23\nmétodos @Bean: além dos três mostrados,\num para cada DAO e service (omitidos).', 'ConfiguracaoDependenciasWeb'),
    ('Conexões: abrir() para escrita, abrirSomenteLeitura() para consultas\n'
     '(default_transaction_read_only=on), sempre com o papel do perfil\n'
     'da sessão (grp_admin ou grp_atendente).', 'ConnectionProvider'),
    ('AtributosMenuWeb e PermissoesMenuWeb\npublicam o mesmo atributo "permissoes"\nno Model (duplicação registrada no\ninventário de inconsistências).', 'PermissoesMenuWeb'),
]
GRADE = {'web': 3, 'security': 2, 'config': 2, 'exception': 3}
ORDEM = [('web', 'service'), ('service', 'dao'), ('web', 'security'), ('service', 'db'), ('db', 'config'), ('security', 'exception')]

LEGENDA = ('Legenda\n'
           '+ público · - privado · ~ pacote\n'
           '{static} = membro estático\n'
           '«record»: cada componente listado é um campo\n'
           '  privado e imutável com acessor público\n'
           'Linha longa continua recuada na linha seguinte\n'
           'Seta cheia = associação (campo) · tracejada =\n'
           '  dependência · triângulo vazio = herança (linha\n'
           '  cheia) ou realização (tracejada) · losango cheio\n'
           '  = composição · losango vazio = agregação\n'
           'Caixa tracejada = tipo externo ou classe\n'
           '  detalhada na outra página')
PAGINAS = [
  dict(nome='02a_classes_seguranca_infraestrutura_p1', ref_padrao='detalhada na página 2',
       subtitulo='Página 1: autenticação web (Spring Security), política de acesso e sessão · caixas tracejadas = detalhadas na página 2 ou tipo externo',
       linhas=[
    [('web', [['ConfiguracaoSegurancaWeb', 'AutenticacaoWebProvider'],
              ['ConfiguracaoDependenciasWeb'],
              ['AtributosMenuWeb', 'PermissoesMenuWeb']]),
     ('ext', [['AuthenticationProvider']]), ('service', [['AutenticacaoService']])],
    [('dao', [['AutenticacaoDao']]),
     ('security', [['PoliticaAcesso', 'Sessao'], ['Permissao'], ['PerfilFuncionario', 'ContextoSessao']]),
     ('exception', [['~AcessoNegadoException']])],
    [('db', [['~ConnectionProvider']]), ('config', [['~ConfiguracaoLoader']]), ('nota', 0), ('nota', 1), ('nota', 3)],
  ]),
  dict(nome='02a_classes_seguranca_infraestrutura_p2', ref_padrao='detalhada na página 1',
       subtitulo='Página 2: conexões por perfil, configuração do banco, exceções e tratamento de erros · caixas tracejadas = detalhadas na página 1 ou tipo externo',
       linhas=[
    [('web', [['~ConfiguracaoDependenciasWeb'], ['TratamentoErrosWeb']]), ('service', [['~AutenticacaoService']]),
     ('security', [['~PoliticaAcesso', '~PerfilFuncionario']]),
     ('db', [['ConnectionProvider']])],
    [('config', [['ConfiguracaoLoader', 'ChavesConfiguracao'], ['ConfiguracaoBanco', 'Credencial'], ['PerfilConexao']]),
     ('exception', [['PixelRentException'], ['AcessoNegadoException', 'DadosInvalidosException', 'FalhaTecnicaException', 'ConfiguracaoException']]),
     ('ext', [['RuntimeException']])],
    [('legenda', None), ('nota', 2)],
  ]),
]

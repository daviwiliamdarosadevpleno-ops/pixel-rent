NOME = '02_diagrama_de_classes_p1'
TITULO = '02 — Diagrama de Classes — Visão geral por pacotes'
SUBTITULO = 'br.unoesc.pixelrent · 90 tipos e 4 tipos externos · dependências entre pacotes na página 2 · membros detalhados em 02a, 02b e 02c'
DETALHE = False
RANKDIR = 'TB'
PACOTES = {
    'web':       ('#E8F0FE', 'web — controllers, formulários, segurança e configuração Spring'),
    'service':   ('#E6F4EA', 'service — regras de negócio e transações'),
    'dao':       ('#FEF7E0', 'dao — acesso JDBC ao PostgreSQL'),
    'security':  ('#FCE8E6', 'security — perfis, permissões e sessão'),
    'db':        ('#F1F3F4', 'db — conexões e transações'),
    'util':      ('#F1F3F4', 'util — utilitários'),
    'config':    ('#F1F3F4', 'config — configuração do banco'),
    'model':     ('#F3E8FD', 'model — records de dados'),
    'exception': ('#FFF3E0', 'exception — exceções da aplicação'),
    'ui':        ('#EEEEEE', 'ui — interface Swing (legado, fora do fluxo web)'),
    'raiz':      ('#EEEEEE', 'br.unoesc.pixelrent (pacote raiz)'),
}
def cls(pkg, tipo='class', est=None):
    return dict(pkg=pkg, tipo=tipo, estereotipo=est)
CLASSES = {}
for n in ['PixelRentWebApplication', 'ConfiguracaoSegurancaWeb', 'ConfiguracaoDependenciasWeb', 'AutenticacaoWebProvider',
          'TratamentoErrosWeb', 'AtributosMenuWeb', 'PermissoesMenuWeb', 'LoginController', 'PaginaInicialController',
          'ClienteController', 'JogoController', 'GeneroController', 'PlataformaController', 'MidiaController',
          'FuncionarioController', 'LocacaoController', 'DevolucaoController', 'ManutencaoController', 'ConsultaController',
          'RelatorioJogosMaisAlugadosController', 'RelatorioFaturamentoMensalController', 'AuditoriaController',
          'ClienteForm', 'JogoForm', 'MidiaForm', 'FuncionarioForm', 'LocacaoForm', 'NomeCadastroForm']:
    CLASSES[n] = cls('web')
for n in ['AutenticacaoService', 'ClienteService', 'JogoService', 'CatalogoNomeService', 'GeneroService', 'PlataformaService',
          'MidiaService', 'FuncionarioService', 'OperacaoService', 'RelatorioService', 'AuditoriaService']:
    CLASSES[n] = cls('service')
for n in ['AutenticacaoDao', 'ClienteDao', 'JogoDao', 'CatalogoNomeDao', 'GeneroDao', 'PlataformaDao', 'MidiaDao',
          'FuncionarioDao', 'OperacaoDao', 'RelatorioDao', 'AuditoriaDao']:
    CLASSES[n] = cls('dao')
CLASSES['CatalogoNomeService'] = cls('service', 'abstract')
CLASSES['CatalogoNomeDao'] = cls('dao', 'abstract')
CLASSES['PoliticaAcesso'] = cls('security')
CLASSES['Sessao'] = cls('security', 'record')
CLASSES['ContextoSessao'] = cls('security', est='usado só pelo Swing')
CLASSES['PerfilFuncionario'] = cls('security', 'enum')
CLASSES['Permissao'] = cls('security', 'enum')
CLASSES['ConnectionProvider'] = cls('db')
CLASSES['Transacao'] = cls('db')
CLASSES['Cpf'] = cls('util')
CLASSES['ConfiguracaoBanco'] = cls('config')
CLASSES['ConfiguracaoLoader'] = cls('config')
CLASSES['ChavesConfiguracao'] = cls('config')
CLASSES['Credencial'] = cls('config', 'record')
CLASSES['PerfilConexao'] = cls('config', 'enum')
for n in ['Cliente', 'Funcionario', 'Jogo', 'Midia', 'RegistroCatalogo', 'OpcaoJogoPlataforma', 'ClienteOpcaoLocacao',
          'MidiaOpcaoLocacao', 'ItemLocacaoAtiva', 'LocacaoAtrasada', 'ItemHistoricoLocacao', 'MidiaManutencao',
          'PainelConsultas', 'JogoMaisAlugado', 'FaturamentoMensal', 'RegistroAuditoria', 'MidiaFisica', 'MidiaDigital']:
    CLASSES[n] = cls('model', 'record')
CLASSES['DetalheMidia'] = cls('model', 'interface', 'sealed')
CLASSES['PixelRentException'] = cls('exception')
for n in ['AcessoNegadoException', 'DadosInvalidosException', 'FalhaTecnicaException', 'ConfiguracaoException']:
    CLASSES[n] = cls('exception')
CLASSES['App'] = cls('raiz', est='legado: main Swing')
CLASSES['JanelaPrincipal'] = cls('ui', est='legado')
CLASSES['LoginDialog'] = cls('ui', est='legado')
# Tipos externos (bibliotecas)
CLASSES['RuntimeException'] = dict(pkg='-', tipo='externo', estereotipo='java.lang')
CLASSES['AuthenticationProvider'] = dict(pkg='-', tipo='externo', estereotipo='interface Spring Security', externo_interface=True)
CLASSES['JFrame'] = dict(pkg='-', tipo='externo', estereotipo='javax.swing')
CLASSES['JDialog'] = dict(pkg='-', tipo='externo', estereotipo='javax.swing')

RELACOES = [
    # Herança e realização (estrutura real do código)
    ('PixelRentException', 'RuntimeException', 'inh', ''),
    ('AcessoNegadoException', 'PixelRentException', 'inh', ''),
    ('DadosInvalidosException', 'PixelRentException', 'inh', ''),
    ('FalhaTecnicaException', 'PixelRentException', 'inh', ''),
    ('ConfiguracaoException', 'PixelRentException', 'inh', ''),
    ('AutenticacaoWebProvider', 'AuthenticationProvider', 'impl', ''),
    ('JanelaPrincipal', 'JFrame', 'inh', ''),
    ('LoginDialog', 'JDialog', 'inh', ''),
    ('GeneroService', 'CatalogoNomeService', 'inh', ''),
    ('PlataformaService', 'CatalogoNomeService', 'inh', ''),
    ('GeneroDao', 'CatalogoNomeDao', 'inh', ''),
    ('PlataformaDao', 'CatalogoNomeDao', 'inh', ''),
    ('MidiaFisica', 'DetalheMidia', 'impl', ''),
    ('MidiaDigital', 'DetalheMidia', 'impl', ''),
    # Dependências entre pacotes (imports reais)
    ('web', 'service', 'pkgdep', ''),
    ('service', 'dao', 'pkgdep', 'usa'),
    ('service', 'db', 'pkgdep', 'abre conexões'),
    ('dao', 'model', 'pkgdep', 'cria'),
    ('db', 'config', 'pkgdep', 'credenciais'),
    ('service', 'security', 'pkgdep', 'exige permissão'),
]
NOTAS = []
GRADE = {'web': 7, 'service': 5, 'dao': 5, 'model': 4, 'security': 2, 'config': 2, 'exception': 2, 'ui': 2}
ORDEM = [('web', 'service'), ('service', 'dao'), ('dao', 'model'), ('web', 'security'), ('security', 'db'), ('db', 'config'), ('dao', 'exception')]

GX, GY, GY_BLOCOS = 12, 7, 10
LEGENDA = ('Legenda: triângulo vazio = herança (linha cheia) ou realização (tracejada) · caixa tracejada = tipo externo (biblioteca Java/Spring), desenhado junto de quem o usa, mas fora dos pacotes do projeto\n'
           'Só nesta visão geral (triviais ou legado Swing): LoginController, PaginaInicialController, PixelRentWebApplication, App, JanelaPrincipal e LoginDialog')
W = ['PixelRentWebApplication', 'ConfiguracaoSegurancaWeb', 'ConfiguracaoDependenciasWeb', 'AutenticacaoWebProvider',
     'TratamentoErrosWeb', 'AtributosMenuWeb', 'PermissoesMenuWeb', 'LoginController', 'PaginaInicialController',
     'ClienteController', 'JogoController', 'GeneroController', 'PlataformaController', 'MidiaController',
     'FuncionarioController', 'LocacaoController', 'DevolucaoController', 'ManutencaoController', 'ConsultaController',
     'RelatorioJogosMaisAlugadosController', 'RelatorioFaturamentoMensalController', 'AuditoriaController',
     'ClienteForm', 'JogoForm', 'MidiaForm', 'FuncionarioForm', 'LocacaoForm', 'NomeCadastroForm']
M = ['Cliente', 'Funcionario', 'Jogo', 'Midia', 'RegistroCatalogo', 'OpcaoJogoPlataforma', 'ClienteOpcaoLocacao',
     'MidiaOpcaoLocacao', 'ItemLocacaoAtiva', 'LocacaoAtrasada', 'ItemHistoricoLocacao', 'MidiaManutencao',
     'PainelConsultas', 'JogoMaisAlugado', 'FaturamentoMensal', 'RegistroAuditoria', 'DetalheMidia', 'MidiaFisica', 'MidiaDigital']
SV = [n for n, c in CLASSES.items() if c['pkg'] == 'service']
DA = [n for n, c in CLASSES.items() if c['pkg'] == 'dao']
PKGDEP_EM_OUTRA_PAGINA = True
EXTERNO_EM = ('web', 'exception', 'ui')   # na visão geral, o tipo externo fica junto de quem o usa (dito na legenda)
WEB_COLS = [['PixelRentWebApplication', 'ConfiguracaoSegurancaWeb', 'ConfiguracaoDependenciasWeb', 'AutenticacaoWebProvider', 'AuthenticationProvider'],
            ['TratamentoErrosWeb', 'AtributosMenuWeb', 'PermissoesMenuWeb', 'LoginController', 'PaginaInicialController'],
            ['ClienteController', 'JogoController', 'GeneroController', 'PlataformaController', 'MidiaController'],
            ['FuncionarioController', 'LocacaoController', 'DevolucaoController', 'ManutencaoController', 'ConsultaController'],
            ['RelatorioJogosMaisAlugadosController', 'RelatorioFaturamentoMensalController', 'AuditoriaController', 'NomeCadastroForm'],
            ['ClienteForm', 'JogoForm', 'MidiaForm', 'FuncionarioForm', 'LocacaoForm']]
assert sorted(sum(WEB_COLS, [])) == sorted(W + ['AuthenticationProvider'])
PAGINAS = [dict(nome=NOME, subtitulo=SUBTITULO, sem_pkgdep=True, pagina_de=(1, 2), linhas=[
    [('web', WEB_COLS), ('util', [['Cpf']])],
    [('security', [['PoliticaAcesso', 'Sessao', 'ContextoSessao', 'PerfilFuncionario', 'Permissao']]),
     ('service', [SV[0:6], SV[6:11]]), ('dao', [DA[0:6], DA[6:11]]), ('db', [['ConnectionProvider', 'Transacao']]),
     ('config', [['ConfiguracaoBanco', 'ConfiguracaoLoader', 'ChavesConfiguracao', 'Credencial', 'PerfilConexao']])],
    [('exception', [['RuntimeException', 'PixelRentException'], ['AcessoNegadoException', 'DadosInvalidosException', 'FalhaTecnicaException', 'ConfiguracaoException']]),
     ('model', [M[0:5], M[5:10], M[10:15], M[15:19]]), ('ui', [['JanelaPrincipal', 'JFrame'], ['LoginDialog', 'JDialog']])],
    [('raiz', [['App']]), ('legenda', None)],
])]

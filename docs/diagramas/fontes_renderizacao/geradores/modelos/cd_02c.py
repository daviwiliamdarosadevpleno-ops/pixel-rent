NOME = '02c_classes_cadastros'
TITULO = '02c — Diagrama de Classes — Cadastros (clientes, jogos, mídias, gêneros, plataformas, funcionários)'
SUBTITULO = 'Cada módulo segue Controller → Form → Service → DAO → record · ConnectionProvider e PoliticaAcesso estão detalhados no 02a, Transacao no 02b'
DETALHE = True
RANKDIR = 'TB'
PACOTES = {
    'web':      ('#E8F0FE', 'web'),
    'service':  ('#E6F4EA', 'service'),
    'dao':      ('#FEF7E0', 'dao'),
    'model':    ('#F3E8FD', 'model'),
    'security': ('#FCE8E6', 'security'),
    'db':       ('#F1F3F4', 'db'),
    'util':     ('#F1F3F4', 'util'),
}
CRUD_C = ['+ listar(…): String', '+ novo(…): String', '+ cadastrar(…): String', '+ editar(id, …): String', '+ atualizar(id, …): String']
CLASSES = {
    # ---------------- controllers + forms
    'ClienteController': dict(pkg='web', tipo='class', estereotipo='Controller  /clientes', attrs=['- clienteService: ClienteService'],
        metodos=CRUD_C + ['+ alterarSituacao(id, sessao, ativo, redirect): String']),
    'JogoController': dict(pkg='web', tipo='class', estereotipo='Controller  /jogos', attrs=['- service: JogoService'],
        metodos=CRUD_C + ['+ excluir(id, sessao, redirect): String',
                          '  «model recebe podeExcluir e podeAlterarPlataformas do service»']),
    'MidiaController': dict(pkg='web', tipo='class', estereotipo='Controller  /midias', attrs=['- service: MidiaService'],
        metodos=CRUD_C + ['+ excluir(id, sessao, redirect): String']),
    'GeneroController': dict(pkg='web', tipo='class', estereotipo='Controller  /generos', attrs=['- service: GeneroService'],
        metodos=CRUD_C + ['+ excluir(id, sessao, redirect): String']),
    'PlataformaController': dict(pkg='web', tipo='class', estereotipo='Controller  /plataformas', attrs=['- service: PlataformaService'],
        metodos=CRUD_C + ['+ excluir(id, sessao, redirect): String']),
    'FuncionarioController': dict(pkg='web', tipo='class', estereotipo='Controller  /funcionarios', attrs=['- service: FuncionarioService'],
        metodos=CRUD_C + ['+ alterarSituacao(id, sessao, ativo, redirect): String']),
    'ClienteForm': dict(pkg='web', tipo='class', attrs=['- nome: String', '- cpf: String', '- telefone: String', '- email: String'], metodos=['+ getters / setters']),
    'JogoForm': dict(pkg='web', tipo='class', attrs=['- titulo: String', '- anoLancamento: Integer', '- classificacaoIndicativa: String', '- idGenero: Integer', '- plataformas: List<Integer>'], metodos=['+ getters / setters']),
    'MidiaForm': dict(pkg='web', tipo='class', attrs=['- idJogoPlataforma: String', '- tipo: String', '- valorDiaria: BigDecimal', '- codigoBarras: String', '- estadoConservacao: String', '- codigoLicenca: String', '- validade: LocalDate'], metodos=['+ getters / setters']),
    'NomeCadastroForm': dict(pkg='web', tipo='class', estereotipo='compartilhado por Gênero e Plataforma', attrs=['- nome: String'], metodos=['+ getNome() / setNome()']),
    'FuncionarioForm': dict(pkg='web', tipo='class', attrs=['- nome, cpf, telefone, email: String', '- login: String', '- senha: String', '- confirmarSenha: String', '- perfil: PerfilFuncionario'], metodos=['+ getters / setters']),
    # ---------------- services
    'ClienteService': dict(pkg='service', tipo='class', attrs=['- connectionProvider: ConnectionProvider', '- clienteDao: ClienteDao', '- politicaAcesso: PoliticaAcesso'],
        metodos=['+ listar(sessao, incluirInativos, pesquisa): List<Cliente>', '+ buscarPorId(sessao, idCliente): Optional<Cliente>',
                 '+ cadastrar(sessao, nome, cpf, telefone, email): Cliente', '+ atualizar(sessao, idCliente, …): Optional<Cliente>',
                 '+ alterarAtivo(sessao, idCliente, ativo): boolean', '  «exige Permissao.CLIENTES; valida CPF com Cpf»']),
    'JogoService': dict(pkg='service', tipo='class', attrs=['- provider: ConnectionProvider', '- dao: JogoDao', '- politica: PoliticaAcesso'],
        metodos=['+ listar(sessao, pesquisa): List<Jogo>', '+ buscarPorId(sessao, id): Optional<Jogo>',
                 '+ listarGeneros(sessao) / listarPlataformas(sessao): List<RegistroCatalogo>',
                 '+ cadastrar(sessao, titulo, ano, classificacao, idGenero, plataformas): int',
                 '+ atualizar(sessao, id, …, plataformas): boolean  «plataformas só com JOGOS_PLATAFORMAS»',
                 '+ excluir(sessao, id): boolean  «exige JOGOS_EXCLUIR»',
                 '+ podeExcluir(sessao): boolean', '+ podeAlterarPlataformas(sessao): boolean',
                 '  «exige Permissao.JOGOS; escritas em Transacao.executar»']),
    'MidiaService': dict(pkg='service', tipo='class', attrs=['- ESTADOS: List<String> {static}', '- provider: ConnectionProvider', '- dao: MidiaDao', '- politica: PoliticaAcesso'],
        metodos=['+ listar(sessao, pesquisa): List<Midia>', '+ buscarPorId(sessao, id): Optional<Midia>',
                 '+ listarOpcoes(sessao): List<OpcaoJogoPlataforma>',
                 '+ cadastrar(sessao, chaveJogoPlataforma, tipo, valorDiaria, …, validade): int',
                 '+ atualizar(sessao, id, tipo, valorDiaria, …, validade): boolean  «só DISPONIVEL»',
                 '+ excluir(sessao, id): boolean  «só DISPONIVEL»',
                 '- validar(tipo, valorDiaria, …): Dados {static}  «cria MidiaFisica ou MidiaDigital»',
                 '  «exige Permissao.MIDIAS; cadastrar e atualizar em Transacao.executar»']),
    'CatalogoNomeService': dict(pkg='service', tipo='abstract',
        attrs=['~ TAMANHO_MAXIMO_NOME: int = 50 {static}', '- provider: ConnectionProvider', '- dao: CatalogoNomeDao',
               '- politica: PoliticaAcesso', '- permissao: Permissao', '- termo: Termo  «record protegido aninhado»'],
        metodos=['# CatalogoNomeService(provider, dao, politica, permissao, termo)',
                 '+ listar(sessao, pesquisa): List<RegistroCatalogo>', '+ buscarPorId(sessao, id: int): Optional<RegistroCatalogo>',
                 '+ cadastrar(sessao, nome): RegistroCatalogo', '+ atualizar(sessao, id: int, nome): Optional<RegistroCatalogo>',
                 '+ excluir(sessao, id: int): boolean', '  «exige a permissão recebida; mensagens montadas com o termo»']),
    'GeneroService': dict(pkg='service', tipo='class', estereotipo='final',
        attrs=[], metodos=['+ GeneroService(provider, dao: GeneroDao, politica)', '  «Permissao.GENEROS, termo "gênero"»']),
    'PlataformaService': dict(pkg='service', tipo='class', estereotipo='final',
        attrs=[], metodos=['+ PlataformaService(provider, dao: PlataformaDao, politica)', '  «Permissao.PLATAFORMAS, termo "plataforma"»']),
    'FuncionarioService': dict(pkg='service', tipo='class', attrs=['- provider: ConnectionProvider', '- dao: FuncionarioDao', '- politica: PoliticaAcesso'],
        metodos=['+ listar(sessao, incluirInativos, pesquisa): List<Funcionario>', '+ buscarPorId(sessao, idFuncionario)',
                 '+ cadastrar(sessao, nome, cpf, …, senha, confirmarSenha, perfil): Funcionario',
                 '+ atualizar(sessao, idFuncionario, …, perfil): Optional<Funcionario>',
                 '+ alterarAtivo(sessao, idFuncionario, ativo): boolean',
                 '  «protege o último administrador ativo; cadastrar e atualizar em Transacao.executar»']),
    # ---------------- daos
    'ClienteDao': dict(pkg='dao', tipo='class', attrs=[], metodos=['+ listar(…): List<Cliente>', '+ buscarPorId(…)', '+ inserir(…): Cliente', '+ atualizar(…)', '+ alterarAtivo(…): boolean']),
    'JogoDao': dict(pkg='dao', tipo='class', attrs=[], metodos=['+ listar(…)', '+ buscarPorId(…)', '+ listarGeneros(…) / listarPlataformas(…)', '+ inserir(…): int', '+ atualizar(…): boolean', '+ adicionarPlataformas(…)', '+ substituirPlataformas(…)', '+ excluir(…): boolean']),
    'MidiaDao': dict(pkg='dao', tipo='class', attrs=[], metodos=['+ listar(…)', '+ buscarPorId(…)', '+ listarOpcoes(…)', '+ inserirBase(…): int',
        '+ inserirDetalhe(…, detalhe: DetalheMidia): void', '+ atualizarBaseDisponivel(…): boolean', '+ atualizarDetalhe(…, detalhe: DetalheMidia): void',
        '+ excluirDisponivel(…): boolean', '- inserirFisica(…) / inserirDigital(…)', '- atualizarFisica(…) / atualizarDigital(…)',
        '  «switch por tipo do DetalheMidia escolhe a tabela»']),
    'CatalogoNomeDao': dict(pkg='dao', tipo='abstract',
        attrs=['- IDENTIFICADOR: Pattern {static}', '- sqlListar, sqlBuscar, sqlInserir, sqlAtualizar, sqlExcluir: String',
               '- colunaId: String', '- registroCadastrado: String'],
        metodos=['# CatalogoNomeDao(tabela, colunaId, registroCadastrado)', '+ listar(…, pesquisa): List<RegistroCatalogo>',
                 '+ buscarPorId(…, id): Optional<RegistroCatalogo>', '+ inserir(…, nome): RegistroCatalogo',
                 '+ atualizar(…, id, nome): Optional<RegistroCatalogo>', '+ excluir(…, id): boolean',
                 '  «métodos públicos final; SQL montada a partir da tabela»']),
    'GeneroDao': dict(pkg='dao', tipo='class', estereotipo='final', attrs=[], metodos=['+ GeneroDao()  «tabela genero, coluna id_genero»']),
    'PlataformaDao': dict(pkg='dao', tipo='class', estereotipo='final', attrs=[], metodos=['+ PlataformaDao()  «tabela plataforma, coluna id_plataforma»']),
    'FuncionarioDao': dict(pkg='dao', tipo='class', attrs=[], metodos=['+ listar(…)', '+ buscarPorId(…)', '+ inserir(…): Funcionario  «bcrypt via pgcrypto»', '+ atualizar(…)', '+ alterarAtivo(…): boolean', '+ bloquearEContarAdministradoresAtivos(…): long']),
    # ---------------- records
    'Cliente': dict(pkg='model', tipo='record', attrs=['+ idCliente: int', '+ nome: String', '+ cpf: String', '+ telefone: String', '+ email: String', '+ ativo: boolean', '+ dataCadastro: LocalDate'], metodos=[]),
    'Jogo': dict(pkg='model', tipo='record', attrs=['+ idJogo: int', '+ titulo: String', '+ anoLancamento: int', '+ classificacaoIndicativa: String', '+ idGenero: int', '+ nomeGenero: String', '+ idsPlataformas: List<Integer>', '+ nomesPlataformas: String'], metodos=[]),
    'Midia': dict(pkg='model', tipo='record', attrs=['+ idMidia: int', '+ idJogo: int', '+ tituloJogo: String', '+ idPlataforma: int', '+ nomePlataforma: String', '+ status: String', '+ valorDiaria: BigDecimal', '+ detalhe: DetalheMidia'],
        metodos=['+ tipo(): String', '+ identificacao(): String', '+ codigoBarras() / estadoConservacao(): String', '+ codigoLicenca(): String / validade(): LocalDate',
                 '  «delegam ao detalhe; null quando não se aplicam»']),
    'DetalheMidia': dict(pkg='model', tipo='interface', estereotipo='sealed', attrs=[], metodos=['+ tipo(): String', '+ identificacao(): String', '  «permits MidiaFisica, MidiaDigital»']),
    'MidiaFisica': dict(pkg='model', tipo='record', attrs=['+ TIPO: String = "FISICA" {static}', '+ codigoBarras: String', '+ estadoConservacao: String'],
        metodos=['+ tipo(): String', '+ identificacao(): String  «codigoBarras»']),
    'MidiaDigital': dict(pkg='model', tipo='record', attrs=['+ TIPO: String = "DIGITAL" {static}', '+ codigoLicenca: String', '+ validade: LocalDate'],
        metodos=['+ tipo(): String', '+ identificacao(): String  «codigoLicenca»']),
    'OpcaoJogoPlataforma': dict(pkg='model', tipo='record', attrs=['+ idJogo: int', '+ tituloJogo: String', '+ idPlataforma: int', '+ nomePlataforma: String'], metodos=[]),
    'RegistroCatalogo': dict(pkg='model', tipo='record', estereotipo='Gênero e Plataforma', attrs=['+ id: int', '+ nome: String'], metodos=[]),
    'Funcionario': dict(pkg='model', tipo='record', attrs=['+ idFuncionario: int', '+ nome: String', '+ cpf: String', '+ telefone: String', '+ email: String', '+ login: String', '+ perfil: PerfilFuncionario', '+ ativo: boolean'], metodos=[]),
    'PerfilFuncionario': dict(ref='detalhada no 02a', pkg='security', tipo='enum', valores=['FUNCIONARIO', 'ADMINISTRADOR'], attrs=[], metodos=[]),
    'Transacao': dict(ref='detalhada no 02b', pkg='db', tipo='class', attrs=[], metodos=['+ executar(conexao, bloco): T {static}']),
    'Cpf': dict(pkg='util', tipo='class', estereotipo='final, utilitária', attrs=[],
        metodos=['+ somenteDigitos(valor: String): String {static}', '+ valido(digitos: String): boolean {static}',
                 '- digitoVerificador(base: String, pesoInicial: int): int {static}']),
}
RELACOES = []
for ctl, frm, svc, dao, rec in [('ClienteController', 'ClienteForm', 'ClienteService', 'ClienteDao', 'Cliente'),
                                ('JogoController', 'JogoForm', 'JogoService', 'JogoDao', 'Jogo'),
                                ('MidiaController', 'MidiaForm', 'MidiaService', 'MidiaDao', 'Midia'),
                                ('FuncionarioController', 'FuncionarioForm', 'FuncionarioService', 'FuncionarioDao', 'Funcionario')]:
    RELACOES += [(ctl, svc, 'assoc', '', '1'), (ctl, frm, 'dep', ''), (svc, dao, 'assoc', '', '1'), (dao, rec, 'dep', 'cria')]
for ctl, svc, dao in [('GeneroController', 'GeneroService', 'GeneroDao'), ('PlataformaController', 'PlataformaService', 'PlataformaDao')]:
    RELACOES += [(ctl, svc, 'assoc', '', '1'), (ctl, 'NomeCadastroForm', 'dep', ''),
                 (svc, 'CatalogoNomeService', 'inh', ''), (dao, 'CatalogoNomeDao', 'inh', ''), (svc, dao, 'dep', 'construtor')]
RELACOES += [('CatalogoNomeService', 'CatalogoNomeDao', 'assoc', 'dao', '1'), ('CatalogoNomeDao', 'RegistroCatalogo', 'dep', 'cria'),
             ('Midia', 'DetalheMidia', 'comp', 'detalhe', '1'), ('MidiaFisica', 'DetalheMidia', 'impl', ''), ('MidiaDigital', 'DetalheMidia', 'impl', ''),
             ('MidiaDao', 'DetalheMidia', 'dep', 'switch'),
             ('JogoService', 'Transacao', 'dep', 'executar()'), ('MidiaService', 'Transacao', 'dep', 'executar()'),
             ('FuncionarioService', 'Transacao', 'dep', 'executar()'),
             ('ClienteService', 'Cpf', 'dep', 'valida CPF'), ('FuncionarioService', 'Cpf', 'dep', 'valida CPF')]
RELACOES += [('JogoDao', 'RegistroCatalogo', 'dep', 'cria'), ('MidiaDao', 'OpcaoJogoPlataforma', 'dep', 'cria'),
             ('Funcionario', 'PerfilFuncionario', 'assoc', 'perfil', '1'), ('FuncionarioForm', 'PerfilFuncionario', 'assoc', 'perfil', '0..1')]
NOTAS = [('Herança nos catálogos: GeneroDao e PlataformaDao só informam\ntabela e coluna; GeneroService e PlataformaService só informam\na permissão e o termo das mensagens. O comportamento (SQL,\nvalidação, permissão, tradução de erros) está nas superclasses\nabstratas CatalogoNomeDao e CatalogoNomeService.', 'CatalogoNomeService'),
         ('Polimorfismo na mídia: Midia contém um DetalheMidia\n(interface selada) que é MidiaFisica ou MidiaDigital.\ntipo() e identificacao() são respondidos pelo detalhe;\no MidiaDao escolhe a tabela com switch por tipo.', 'DetalheMidia')]
GRADE = {'web': 6, 'service': 6, 'dao': 6, 'model': 6}
ORDEM = [('web', 'service'), ('service', 'dao'), ('dao', 'model')]

LEGENDA = ('Legenda\n'
           '+ público · - privado · {static} = membro estático\n'
           '«record»: cada componente listado é um campo\n'
           '  privado e imutável com acessor público\n'
           '# protegido · itálico = abstrata ou interface\n'
           '(…) = parâmetros omitidos: nos controllers, os do\n'
           '  Spring (sessao, model, form, redirect); nos DAOs,\n'
           '  conexao: Connection seguida dos dados do service\n'
           'a / b = dois métodos resumidos na mesma linha\n'
           'getters / setters = acessores de todos os campos\n'
           '«…» numa linha de método = regra aplicada\n'
           'Seta cheia = associação (campo) · tracejada =\n'
           '  dependência · triângulo vazio = herança (linha\n'
           '  cheia) ou realização (tracejada) · losango\n'
           '  cheio = composição · caixa tracejada =\n'
           '  detalhada em outra página, no 02a ou no 02b')
PAGINAS = [
  dict(nome='02c_classes_cadastros_p1', ref_padrao='detalhada na página 2',
       subtitulo='Página 1: controllers e formulários dos cadastros · caixas tracejadas = detalhadas em outra página ou no 02a',
       linhas=[
    [('web', [['ClienteController', 'ClienteForm'], ['JogoController', 'JogoForm'], ['MidiaController', 'MidiaForm'],
              ['GeneroController', 'NomeCadastroForm', 'PlataformaController'], ['FuncionarioController', 'FuncionarioForm']])],
    [('service', [['~ClienteService', '~GeneroService'], ['~JogoService', '~PlataformaService'], ['~MidiaService', '~FuncionarioService']]),
     ('security', [['~PerfilFuncionario']]), ('legenda', None)],
  ]),
  dict(nome='02c_classes_cadastros_p2', ref_padrao='detalhada na página 3',
       subtitulo='Página 2: services e DAOs de clientes, jogos, mídias e funcionários · Gênero e Plataforma na página 4 · controllers na página 1, records na página 3 · legenda na página 1',
       linhas=[
    [('service', [['ClienteService', 'FuncionarioService'], ['JogoService'], ['MidiaService']]), ('util', [['Cpf']]), ('db', [['~Transacao']])],
    [('dao', [['ClienteDao'], ['FuncionarioDao'], ['JogoDao'], ['MidiaDao']])],
  ]),
  dict(nome='02c_classes_cadastros_p3', ref_padrao='detalhada na página 2',
       refs={'CatalogoNomeDao': 'detalhada na página 4'},
       subtitulo='Página 3: records dos cadastros, a hierarquia de mídia (DetalheMidia) e os DAOs que os criam · caixas tracejadas = detalhadas nas páginas 2 e 4 ou no 02a · legenda na página 1',
       linhas=[
    [('dao', [['~ClienteDao', '~CatalogoNomeDao'], ['~JogoDao', '~FuncionarioDao']]),
     ('model', [['Cliente'], ['Jogo', 'OpcaoJogoPlataforma'], ['RegistroCatalogo'], ['Funcionario']]), ('security', [['~PerfilFuncionario']])],
    [('dao', [['~MidiaDao']]), ('model', [['Midia'], ['DetalheMidia'], ['MidiaFisica', 'MidiaDigital']]), ('nota', 1)],
  ]),
  dict(nome='02c_classes_cadastros_p4', ref_padrao='detalhada na página 1',
       refs={'RegistroCatalogo': 'detalhada na página 3'},
       subtitulo='Página 4: Gênero e Plataforma — herança de CatalogoNomeService e CatalogoNomeDao · caixas tracejadas = detalhadas nas páginas 1 e 3 · legenda na página 1',
       linhas=[
    [('web', [['~GeneroController', '~PlataformaController']]), ('service', [['CatalogoNomeService']]), ('dao', [['CatalogoNomeDao']]),
     ('nota', 0)],
    [('service', [['GeneroService'], ['PlataformaService']]), ('dao', [['GeneroDao'], ['PlataformaDao']]), ('model', [['~RegistroCatalogo']])],
  ]),
]

NOME = '02b_classes_operacoes_locacao'
TITULO = '02b — Diagrama de Classes — Operações: locação, devolução, manutenção, consultas, relatórios e auditoria'
SUBTITULO = 'Controller → Service → DAO → PostgreSQL (procedures e views) · todos os services recebem ConnectionProvider e PoliticaAcesso'
DETALHE = True
RANKDIR = 'TB'
PACOTES = {
    'web':      ('#E8F0FE', 'web'),
    'service':  ('#E6F4EA', 'service'),
    'dao':      ('#FEF7E0', 'dao'),
    'security': ('#FCE8E6', 'security'),
    'db':       ('#F1F3F4', 'db'),
    'model':    ('#F3E8FD', 'model'),
}
S = 'sessao: Sessao'
CLASSES = {
    # ---------------- web
    'LocacaoController': dict(pkg='web', tipo='class', estereotipo='Controller  /locacoes',
        attrs=['- service: OperacaoService'],
        metodos=['+ listar(sessao, model): String', '+ nova(sessao, model): String',
                 '+ criar(sessao, form: LocacaoForm, model, redirect): String', '- prepararFormulario(sessao, model, form, erro): void']),
    'LocacaoForm': dict(pkg='web', tipo='class',
        attrs=['- idCliente: Integer', '- idsMidias: List<Integer>', '- dias: Integer = 7'],
        metodos=['+ getIdCliente() / setIdCliente()', '+ getIdsMidias() / setIdsMidias()', '+ getDias() / setDias()']),
    'DevolucaoController': dict(pkg='web', tipo='class', estereotipo='Controller  /devolucoes',
        attrs=['- service: OperacaoService'],
        metodos=['+ listar(sessao, model): String', '+ devolver(idLocacao, idMidia, comDefeito, sessao, redirect): String']),
    'ManutencaoController': dict(pkg='web', tipo='class', estereotipo='Controller  /manutencao',
        attrs=['- service: OperacaoService'],
        metodos=['+ listar(sessao, model): String', '+ liberar(idMidia, sessao, redirect): String']),
    'ConsultaController': dict(pkg='web', tipo='class', estereotipo='Controller  /consultas',
        attrs=['- service: OperacaoService'], metodos=['+ consultar(sessao, model): String']),
    'RelatorioJogosMaisAlugadosController': dict(pkg='web', tipo='class', estereotipo='Controller',
        attrs=['- service: RelatorioService'], metodos=['+ listar(sessao, model): String']),
    'RelatorioFaturamentoMensalController': dict(pkg='web', tipo='class', estereotipo='Controller',
        attrs=['- service: RelatorioService'], metodos=['+ listar(sessao, model): String']),
    'AuditoriaController': dict(pkg='web', tipo='class', estereotipo='Controller  /auditoria',
        attrs=['- service: AuditoriaService'], metodos=['+ listar(sessao, idLocacao, operacao, model): String']),
    # ---------------- service
    'OperacaoService': dict(pkg='service', tipo='class', limite=66,
        attrs=['~ RESTRICAO_MIDIA_LOCACAO_ABERTA: String {static}', '~ MENSAGEM_MIDIA_INDISPONIVEL: String {static}',
               '~ MENSAGEM_UNICIDADE_GENERICA: String {static}',
               '- provider: ConnectionProvider', '- dao: OperacaoDao', '- politica: PoliticaAcesso'],
        metodos=['+ listarLocacoesAtivas(sessao): List<ItemLocacaoAtiva>', '+ listarClientesAtivos(sessao): List<ClienteOpcaoLocacao>',
                 '+ listarMidiasDisponiveis(sessao): List<MidiaOpcaoLocacao>',
                 '+ criarLocacao(sessao, idCliente: Integer, idsMidias: List<Integer>, dias: Integer): int',
                 '+ listarItensPendentes(sessao): List<ItemLocacaoAtiva>',
                 '+ registrarDevolucao(sessao, idLocacao: int, idMidia: int, comDefeito: boolean): BigDecimal',
                 '+ listarManutencao(sessao): List<MidiaManutencao>', '+ liberarManutencao(sessao, idMidia: int): boolean',
                 '+ consultarPainel(sessao): PainelConsultas',
                 '- exigir(sessao, permissao: Permissao): void',
                 '~ traduzir(e: SQLException, operacao: String): RuntimeException {static}',
                 '~ restricaoViolada(e: SQLException): String {static}',
                 '- mensagemCompleta(e: SQLException): String {static}']),
    'RelatorioService': dict(pkg='service', tipo='class',
        attrs=['- provider: ConnectionProvider', '- dao: RelatorioDao', '- politica: PoliticaAcesso'],
        metodos=['+ listarJogosMaisAlugados(sessao): List<JogoMaisAlugado>', '+ listarFaturamentoMensal(sessao): List<FaturamentoMensal>']),
    'AuditoriaService': dict(pkg='service', tipo='class',
        attrs=['- OPERACOES: Set<String> {static}', '- provider: ConnectionProvider', '- dao: AuditoriaDao', '- politica: PoliticaAcesso'],
        metodos=['+ listar(sessao, idLocacao: Integer, operacao: String): List<RegistroAuditoria>']),
    # ---------------- dao
    'OperacaoDao': dict(pkg='dao', tipo='class', limite=70,
        attrs=['- SQL_CLIENTES_ATIVOS, SQL_MIDIAS_DISPONIVEIS, SQL_LOCACOES_ATIVAS,', '  SQL_HISTORICO, SQL_ATRASADAS, SQL_MANUTENCAO: String {static}'],
        metodos=['+ listarClientesAtivos(conexao): List<ClienteOpcaoLocacao>', '+ listarMidiasDisponiveis(conexao): List<MidiaOpcaoLocacao>',
                 '+ realizarLocacao(conexao, idCliente, idFuncionario, idsMidias, dias): int  «CALL sp_realizar_locacao»',
                 '+ listarLocacoesAtivas(conexao): List<ItemLocacaoAtiva>  «vw_locacoes_ativas»', '+ listarItensPendentes(conexao): List<ItemLocacaoAtiva>',
                 '+ registrarDevolucao(conexao, idLocacao, idMidia, comDefeito, idFuncionario): BigDecimal  «CALL sp_registrar_devolucao»',
                 '+ listarAtrasadas(conexao): List<LocacaoAtrasada>  «vw_locacoes_atrasadas»', '+ listarHistorico(conexao): List<ItemHistoricoLocacao>  «vw_historico_cliente»',
                 '+ listarMidiasManutencao(conexao): List<MidiaManutencao>', '+ liberarDaManutencao(conexao, idMidia): boolean',
                 '+ contarMidiasDisponiveis(conexao): int',
                 '- executarComContextoAuditoria(conexao, idFuncionario, operacao: Transacao.Bloco<T>): T {static}',
                 '  «valida idFuncionario; Transacao.executar(set_config + procedure)»']),
    # ---------------- db: controle de transação compartilhado
    'Transacao': dict(pkg='db', tipo='class', estereotipo='final, utilitária',
        attrs=[],
        metodos=['+ executar(conexao: Connection, bloco: Bloco<T>): T {static}', '  «throws SQLException»',
                 '- desfazer(conexao: Connection, causa: Exception): void {static}',
                 '- restaurar(conexao: Connection, causa: Exception): void {static}']),
    'Bloco': dict(pkg='db', tipo='interface', rotulo='Transacao::Bloco<T>', estereotipo='FunctionalInterface, aninhada em Transacao',
        attrs=[], metodos=['+ executar(): T  «throws SQLException»']),
    'FuncionarioService': dict(ref='detalhada no 02c', pkg='service', tipo='class', attrs=[], metodos=['+ cadastrar(…) / atualizar(…)']),
    'JogoService': dict(ref='detalhada no 02c', pkg='service', tipo='class', attrs=[], metodos=['+ cadastrar(…) / atualizar(…) / excluir(…)']),
    'MidiaService': dict(ref='detalhada no 02c', pkg='service', tipo='class', attrs=[], metodos=['+ cadastrar(…) / atualizar(…)']),
    'RelatorioDao': dict(pkg='dao', tipo='class', attrs=[],
        metodos=['+ listarJogosMaisAlugados(conexao): List<JogoMaisAlugado>  «vw_jogos_mais_alugados»', '+ listarFaturamentoMensal(conexao): List<FaturamentoMensal>  «vw_faturamento_mensal»']),
    'AuditoriaDao': dict(pkg='dao', tipo='class', attrs=[],
        metodos=['+ listar(conexao, idLocacao, operacao): List<RegistroAuditoria>  «auditoria_locacao ⟕ funcionario»']),
    # ---------------- compartilhadas
    'PoliticaAcesso': dict(ref='detalhada no 02a', pkg='security', tipo='class', attrs=[], metodos=['+ exigir(sessao: Sessao, permissao: Permissao): void']),
    'Sessao': dict(ref='detalhada no 02a', pkg='security', tipo='record', attrs=['+ idFuncionario: int', '+ nome: String', '+ perfil: PerfilFuncionario'], metodos=['+ perfilConexao(): PerfilConexao']),
    'ConnectionProvider': dict(ref='detalhada no 02a', pkg='db', tipo='class', attrs=[], metodos=['+ abrir(perfil: PerfilConexao): Connection', '+ abrirSomenteLeitura(perfil: PerfilConexao): Connection']),
    # ---------------- model
    'ClienteOpcaoLocacao': dict(pkg='model', tipo='record', attrs=['+ idCliente: int', '+ nome: String'], metodos=[]),
    'MidiaOpcaoLocacao': dict(pkg='model', tipo='record', attrs=['+ idMidia: int', '+ tituloJogo: String', '+ genero: String', '+ plataforma: String', '+ tipo: String', '+ identificador: String', '+ valorDiaria: BigDecimal'], metodos=[]),
    'ItemLocacaoAtiva': dict(pkg='model', tipo='record', attrs=['+ idLocacao: int', '+ idItemLocacao: int', '+ idMidia: int', '+ cliente: String', '+ funcionario: String', '+ tituloJogo: String', '+ plataforma: String', '+ dataLocacao: LocalDate', '+ prazoDevolucao: LocalDate', '+ status: String', '+ valorDiaria: BigDecimal'], metodos=[]),
    'LocacaoAtrasada': dict(pkg='model', tipo='record', attrs=['+ idLocacao: int', '+ cliente: String', '+ telefone: String', '+ tituloJogo: String', '+ prazoDevolucao: LocalDate', '+ diasAtraso: int', '+ multaEstimada: BigDecimal'], metodos=[]),
    'ItemHistoricoLocacao': dict(pkg='model', tipo='record', attrs=['+ idCliente: int', '+ cliente: String', '+ idLocacao: int', '+ tituloJogo: String', '+ plataforma: String', '+ dataLocacao: LocalDate', '+ dataDevolucao: LocalDate', '+ valorDiaria: BigDecimal', '+ multa: BigDecimal', '+ status: String'], metodos=[]),
    'MidiaManutencao': dict(pkg='model', tipo='record', attrs=['+ idMidia: int', '+ tituloJogo: String', '+ plataforma: String', '+ tipo: String', '+ identificador: String', '+ validadeLicenca: LocalDate'], metodos=[]),
    'PainelConsultas': dict(pkg='model', tipo='record', attrs=['+ locacoesAtivas: List<ItemLocacaoAtiva>', '+ locacoesAtrasadas: List<LocacaoAtrasada>', '+ historico: List<ItemHistoricoLocacao>', '+ midiasDisponiveis: int'], metodos=[]),
    'JogoMaisAlugado': dict(pkg='model', tipo='record', attrs=['+ titulo: String', '+ genero: String', '+ vezesAlugado: long'], metodos=[]),
    'FaturamentoMensal': dict(pkg='model', tipo='record', attrs=['+ mes: YearMonth', '+ quantidadeLocacoes: long', '+ faturamento: BigDecimal'], metodos=[]),
    'RegistroAuditoria': dict(pkg='model', tipo='record', attrs=['+ idAuditoria: int', '+ idLocacao: int', '+ operacao: String', '+ usuarioBanco: String', '+ dataHora: LocalDateTime', '+ idFuncionarioAcao: Integer', '+ nomeFuncionario: String', '+ dadosAntigosJson: String', '+ dadosNovosJson: String'], metodos=[]),
}
RELACOES = [
    ('LocacaoController', 'OperacaoService', 'assoc', '', '1'),
    ('DevolucaoController', 'OperacaoService', 'assoc', '', '1'),
    ('ManutencaoController', 'OperacaoService', 'assoc', '', '1'),
    ('ConsultaController', 'OperacaoService', 'assoc', '', '1'),
    ('RelatorioJogosMaisAlugadosController', 'RelatorioService', 'assoc', '', '1'),
    ('RelatorioFaturamentoMensalController', 'RelatorioService', 'assoc', '', '1'),
    ('AuditoriaController', 'AuditoriaService', 'assoc', '', '1'),
    ('LocacaoController', 'LocacaoForm', 'dep', '@ModelAttribute'),
    ('OperacaoService', 'OperacaoDao', 'assoc', '', '1'),
    ('RelatorioService', 'RelatorioDao', 'assoc', '', '1'),
    ('AuditoriaService', 'AuditoriaDao', 'assoc', '', '1'),
    ('OperacaoService', 'PoliticaAcesso', 'assoc', 'politica', '1'),
    ('OperacaoService', 'ConnectionProvider', 'assoc', 'provider', '1'),
    ('RelatorioService', 'PoliticaAcesso', 'assoc', '', '1'),
    ('RelatorioService', 'ConnectionProvider', 'assoc', '', '1'),
    ('AuditoriaService', 'PoliticaAcesso', 'assoc', '', '1'),
    ('AuditoriaService', 'ConnectionProvider', 'assoc', '', '1'),
    ('OperacaoService', 'Sessao', 'dep', 'parâmetro'),
    ('OperacaoDao', 'Transacao', 'dep', 'executar()'),
    ('Transacao', 'Bloco', 'nest', '⊕ aninhada'),
    ('FuncionarioService', 'Transacao', 'dep', 'executar()'),
    ('JogoService', 'Transacao', 'dep', 'executar()'),
    ('MidiaService', 'Transacao', 'dep', 'executar()'),
    ('OperacaoDao', 'ClienteOpcaoLocacao', 'dep', 'cria'),
    ('OperacaoDao', 'MidiaOpcaoLocacao', 'dep', 'cria'),
    ('OperacaoDao', 'ItemLocacaoAtiva', 'dep', 'cria'),
    ('OperacaoDao', 'LocacaoAtrasada', 'dep', 'cria'),
    ('OperacaoDao', 'ItemHistoricoLocacao', 'dep', 'cria'),
    ('OperacaoDao', 'MidiaManutencao', 'dep', 'cria'),
    ('OperacaoService', 'PainelConsultas', 'dep', 'cria'),
    ('PainelConsultas', 'ItemLocacaoAtiva', 'comp', '', '0..*'),
    ('PainelConsultas', 'LocacaoAtrasada', 'comp', '', '0..*'),
    ('PainelConsultas', 'ItemHistoricoLocacao', 'comp', '', '0..*'),
    ('RelatorioDao', 'JogoMaisAlugado', 'dep', 'cria'),
    ('RelatorioDao', 'FaturamentoMensal', 'dep', 'cria'),
    ('AuditoriaDao', 'RegistroAuditoria', 'dep', 'cria'),
]
NOTAS = [
    ('traduzir(SQLException) converte o erro do banco:\n'
     '• 23505 em uq_midia_locacao_aberta →\n'
     '  DadosInvalidosException ("A mídia\n'
     '  selecionada não está mais disponível…")\n'
     '• outra 23505 → mensagem genérica,\n'
     '  sem o nome da restrição\n'
     '• P0001, 23503, 23514 → mensagem da regra\n'
     '• demais SQLStates → FalhaTecnicaException\n'
     '  (página 500)', 'OperacaoService'),
    ('Escritas transacionais (locação e devolução):\n'
     'executarComContextoAuditoria valida o funcionário e chama\n'
     'Transacao.executar(), que desliga o autoCommit, executa\n'
     'SELECT set_config(\'app.id_funcionario\', ?, TRUE) e a procedure,\n'
     'faz commit (ou rollback em erro) e religa o autoCommit.\n'
     'Erros do rollback e da religação ficam como suprimidos.', 'OperacaoDao'),
    ('Transacao é o único ponto de commit/rollback:\n'
     'só controla a transação se ela ainda não foi aberta\n'
     '(autoCommit ligado); se foi, apenas executa o bloco.\n'
     'Usada por OperacaoDao e pelos services de\n'
     'funcionários, jogos e mídias (escritas em mais\n'
     'de uma tabela).', 'Transacao'),
]
GRADE = {'web': 4, 'model': 5}
GY, GY_BLOCOS = 14, 12
ORDEM = [('web', 'service'), ('service', 'dao'), ('dao', 'model'), ('service', 'security'), ('service', 'db')]

LEGENDA = ('Legenda\n'
           '+ público · - privado · ~ pacote\n'
           '{static} = membro estático\n'
           '«vw_…» / «CALL …» = objeto SQL usado\n'
           '«record»: cada componente listado é um campo\n'
           '  privado e imutável com acessor público\n'
           'Parâmetros sem tipo repetem o tipo já mostrado\n'
           '  (sessao: Sessao, conexao: Connection, model: Model)\n'
           'Linha longa continua recuada na linha seguinte\n'
           'Seta cheia = associação (campo) · tracejada =\n'
           '  dependência · losango cheio = composição\n'
           'Círculo na ponta (⊕) = tipo aninhado\n'
           'Caixa tracejada = classe detalhada em outra página')
PAGINAS = [
  dict(nome='02b_classes_operacoes_locacao_p1', ref_padrao='detalhada na página 2',
       subtitulo='Página 1: controllers e services de operação · caixas tracejadas = detalhadas na página 2 ou no 02a',
       linhas=[
    [('web', [['LocacaoController', 'LocacaoForm'], ['DevolucaoController', 'ManutencaoController'], ['ConsultaController', 'AuditoriaController'],
              ['RelatorioJogosMaisAlugadosController', 'RelatorioFaturamentoMensalController']])],
    [('service', [['OperacaoService'], ['RelatorioService', 'AuditoriaService']]), ('nota', 0), ('legenda', None)],
    [('security', [['~PoliticaAcesso'], ['~Sessao']]), ('db', [['~ConnectionProvider']]),
     ('dao', [['~OperacaoDao'], ['~RelatorioDao'], ['~AuditoriaDao']]), ('model', [['~PainelConsultas']])],
  ]),
  dict(nome='02b_classes_operacoes_locacao_p2', ref_padrao='detalhada na página 1',
       subtitulo='Página 2: DAOs de operação, controle de transação (Transacao) e records de consulta · services de operação na página 1, de cadastro no 02c · legenda na página 1',
       linhas=[
    [('dao', [['OperacaoDao'], ['RelatorioDao', 'AuditoriaDao']]), ('db', [['Transacao', 'Bloco']])],
    [('service', [['~FuncionarioService'], ['~JogoService'], ['~MidiaService']]), ('nota', 1), ('nota', 2)],
    [('model', [['PainelConsultas', 'ClienteOpcaoLocacao'], ['ItemLocacaoAtiva', 'JogoMaisAlugado'], ['ItemHistoricoLocacao', 'FaturamentoMensal'],
                ['LocacaoAtrasada', 'MidiaOpcaoLocacao'], ['RegistroAuditoria', 'MidiaManutencao']])],
  ]),
]

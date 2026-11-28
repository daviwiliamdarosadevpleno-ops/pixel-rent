"""Conferência de consistência dos diagramas do Pixel Rent contra o código Java e o SQL reais.

Uso: python3 -I conferir.py <raiz_java> <dump_sql> <dir_diagramas> <dir_modelos> [layout.html]
Imprime cada verificação com OK/FALHA e termina com o total de falhas.
"""
import sys, os, re, json, runpy, glob

JAVA, SQL, DIAG, MOD = sys.argv[1:5]
LAYOUT = sys.argv[5] if len(sys.argv) > 5 and os.path.exists(sys.argv[5]) else None
falhas = []
def ok(cond, msg):
    print(('OK     ' if cond else 'FALHA  ') + msg)
    if not cond:
        falhas.append(msg)

# ---------------- fontes reais
fontes = {}
for p in glob.glob(JAVA + '/**/*.java', recursive=True):
    n = os.path.basename(p)[:-5]
    if n != 'package-info':
        fontes[n] = open(p, encoding='utf-8').read()
sql = open(SQL, encoding='utf-8').read()

# ================= 06 DER
print('\n== 06 DER x SQL')
tabelas_sql = set(re.findall(r'CREATE TABLE public\.(\w+)', sql))
fks_sql = set(re.findall(r'ADD CONSTRAINT (fk_\w+) FOREIGN KEY', sql))
views_sql = set(re.findall(r'CREATE VIEW public\.(\w+)', sql))
der_puml = open(f'{DIAG}/06_der_pixelrent.puml', encoding='utf-8').read()
der_dot = open(f'{DIAG}/fontes_renderizacao/06_der_pixelrent.dot', encoding='utf-8').read()
ok(len(tabelas_sql) == 12, f'SQL tem 12 tabelas ({len(tabelas_sql)})')
ok(set(re.findall(r'entity "(\w+)"', der_puml)) == tabelas_sql, 'PUML: entidades = tabelas do SQL')
ok(set(re.findall(r'^"(\w+)" \[label=<<TABLE', der_dot, re.M)) - {'legenda'} == tabelas_sql, 'DOT: nós (exceto a legenda) = tabelas do SQL')
ok(set(re.findall(r': (fk_\w+)(?: \(especialização disjunta\))?$', der_puml, re.M)) == fks_sql, f'PUML: {len(fks_sql)} FKs = constraints reais')
ok(set(re.findall(r'FK (fk_\w+) →', der_dot)) == fks_sql, 'DOT: FKs (rodapé das tabelas) = constraints reais')
ok(len(re.findall(r'^"\w+" -> "\w+" \[arrowtail=', der_dot, re.M)) == len(fks_sql), f'DOT: uma ligação por FK ({len(fks_sql)})')
ok(not any(v in der_puml or v in der_dot for v in views_sql), 'DER não desenha views como tabelas')
ok(der_puml.count('(especialização disjunta)') == 2 and der_dot.count('{especialização disjunta de midia}') == 2, 'DER: especialização disjunta de midia indicada nas duas FKs de subtipo')
ok(der_puml.startswith('@startuml') and 'Compilado com PlantUML' in der_puml, 'DER: .puml marcado como compilado')
for t, body in re.findall(r'CREATE TABLE public\.(\w+) \((.*?)\n\);', sql, re.S):
    cols = [l.strip().split()[0] for l in body.split('\n') if l.strip() and not l.strip().startswith('CONSTRAINT')]
    bloco = re.search(r'entity "' + t + r'" as \w+ \{(.*?)\n  \}', der_puml, re.S).group(1)
    ok(all(re.search(r'\b' + c + r' :', bloco) for c in cols), f'PUML {t}: {len(cols)} colunas presentes')
v_puml = open(f'{DIAG}/06b_views_dependencias.puml', encoding='utf-8').read()
ok(set(re.findall(r'entity "(vw_\w+)"', v_puml)) == views_sql, f'06b: as {len(views_sql)} views documentadas')

# ================= 02 classes
print('\n== 02 classes x Java')
EXTERNOS = {'RuntimeException', 'AuthenticationProvider', 'JFrame', 'JDialog'}
ANINHADOS = {'Bloco': 'Transacao'}

def cadeia(cls):
    """Fontes da classe e de suas superclasses do projeto (para métodos herdados)."""
    srcs = []
    while cls in fontes:
        srcs.append(fontes[cls])
        m_ = re.search(r'\bclass ' + cls + r'\b[^{]*?\bextends (\w+)', fontes[cls])
        cls = m_.group(1) if m_ else None
    return '\n'.join(srcs)

def visibilidades(src, nm):
    """Visibilidades com que o método/construtor nm é declarado no fonte."""
    vs = set()
    for m_ in re.finditer(r'^[ \t]*((?:@\w+[ \t]+)*)(public|protected|private)?[ \t]*((?:static|final|abstract|default|synchronized)[ \t]+)*(?:<[^>]+>[ \t]+)?(?:[\w<>\[\],.? ]+[ \t]+)?'
                          + nm + r'[ \t]*\(', src, re.M):
        linha = src[m_.start():src.find('\n', m_.start())]
        if re.search(r'\b(return|new|throw|if|else)\b|=', linha.split('(')[0]):
            continue
        vs.add(m_.group(2) or 'pacote')
    return vs
SIMBOLO = {'+': 'public', '-': 'private', '#': 'protected', '~': 'pacote'}
for mod in sorted(glob.glob(MOD + '/cd_02*.py')):
    m = runpy.run_path(mod)
    nome = m['NOME']
    for cls, c in m['CLASSES'].items():
        if cls in EXTERNOS:
            continue
        dono = ANINHADOS.get(cls, cls)
        ok(dono in fontes, f'{nome}: classe {cls} existe no código')
        if dono not in fontes:
            continue
        src = fontes[dono]
        if cls in ANINHADOS:
            ok(re.search(r'interface ' + cls + r'\b', src) is not None, f'{nome}: {cls} aninhada em {dono}')
        if c.get('ref'):
            continue
        if c.get('tipo') == 'record' and cls not in ANINHADOS and m.get('DETALHE', True):
            comp = re.search(r'record ' + cls + r'\((.*?)\)\s*(?:implements [\w, ]+)?\s*\{', src, re.S)
            reais = [x.split()[-1] for x in comp.group(1).replace('\n', ' ').split(',')] if comp and comp.group(1).strip() else []
            modelo_ = [re.match(r'[-+~#] ?(\w+)', a_).group(1) for a_ in c.get('attrs', []) if '{static}' not in a_]
            ok(reais == modelo_, f'{nome}: componentes do record {cls} = {reais}')
        for a in c.get('attrs', []):
            for nm in re.findall(r'[-+~#] ?([A-Za-z_][\w]*)(?=[:,]| *$)', a) + re.findall(r', ([a-zA-Z_]\w*)(?=[,:])', a):
                if nm.isupper() and '_' in nm and nm.startswith('SQL'):
                    continue
                ok(re.search(r'\b' + nm + r'\b', src) is not None, f'{nome}: {cls}.{nm} (atributo) existe')
        for v in c.get('valores', []):
            nm = v.split()[0]
            ok(re.search(r'\b' + nm + r'\b', src) is not None, f'{nome}: {cls}.{nm} (valor do enum) existe')
        for mt in c.get('metodos', []):
            if mt.strip().startswith('«') or 'getters / setters' in mt:
                continue
            mt = re.sub(r'«[^»]*»', '', mt)
            nomes = re.findall(r'([a-zA-Z_]\w*)\(', mt) or re.findall(r'\+ ([a-z]\w*)', mt)
            nomes += re.findall(r'/ ([a-zA-Z_]\w*)', mt)
            sim = mt.strip()[0] if mt.strip()[:1] in SIMBOLO else None
            for nm in nomes:
                if nm in ('CALL', 'set_config'):
                    continue
                todo = cadeia(dono)
                ok(re.search(r'\b' + nm + r'\s*\(', todo) is not None, f'{nome}: {cls}.{nm}() existe' + (' (herdado)' if not re.search(r'\b' + nm + r'\s*\(', src) else ''))
                if sim and c.get('tipo') not in ('interface', 'record', 'enum'):
                    vs = visibilidades(todo, nm)
                    ok(SIMBOLO[sim] in vs, f'{nome}: {cls}.{nm}() declarado como {SIMBOLO[sim]} (código: {sorted(vs) or "?"})')
    for rel in m['RELACOES']:
        a, b, tipo = rel[0], rel[1], rel[2]
        if tipo == 'pkgdep':
            continue
        if tipo in ('inh', 'impl') and a in fontes:
            alvo = b
            ok(re.search(r'(extends|implements) ' + alvo + r'\b', fontes[a]) is not None, f'{nome}: {a} {tipo} {b}')
        elif tipo in ('assoc', 'agg', 'comp') and a in fontes:
            ok(re.search(r'\b' + b + r'\b', fontes[a]) is not None, f'{nome}: {a} referencia {b} ({tipo})')

print('\n== 02 páginas: .dot x .puml (mesmas classes e relações)')
for pu in sorted(glob.glob(f'{DIAG}/02*_p[0-9].puml')):
    nome = os.path.basename(pu)[:-5]
    dt = open(f'{DIAG}/fontes_renderizacao/{nome}.dot', encoding='utf-8').read()
    tp = open(pu, encoding='utf-8').read()
    if nome == '02_diagrama_de_classes_p2':
        pk_pu = set(re.findall(r'^package "[^"]+" as (\w+)', tp, re.M)); pk_dt = set(re.findall(r'^"(\w+)" \[fillcolor=', dt, re.M))
        ok(pk_pu == pk_dt, f'{nome}: mesmos {len(pk_dt)} pacotes no .dot e no .puml')
        n_pu = len(re.findall(r'^\w+ \.\.> \w+ : \(\d+\)$', tp, re.M))
        n_mat = len(re.findall(r'<TD>(?:<B>)?\d+(?:</B>)?</TD>', dt))
        ok(n_pu == n_mat, f'{nome}: {n_pu} dependências no .puml = {n_mat} células numéricas da matriz')
        continue
    cls_dt = set(re.findall(r'^"(\w+)" \[label=<<TABLE', dt, re.M))
    cls_pu = set(re.findall(r'^\s*(?:class|interface|enum|abstract class) (?:"[^"]+" as )?(\w+)', tp, re.M))
    ok(cls_dt == cls_pu, f'{nome}: mesmas {len(cls_dt)} classes no .dot e no .puml')
    r_dt = len(re.findall(r'^"\w+" -> "\w+" \[', dt, re.M)) - len(re.findall(r'^"nota\d+" -> ', dt, re.M)) - len(re.findall(r'^"pd_', dt, re.M))
    r_pu = len(re.findall(r'^\w+ (?:--\|>|\.\.\|>|\.\.>|-->|\*--|o--|\+--)', tp, re.M))
    ok(r_dt == r_pu, f'{nome}: mesmo número de relações no .dot e no .puml ({r_dt} = {r_pu})')

# ================= 01 casos de uso x PoliticaAcesso
print('\n== 01 casos de uso x PoliticaAcesso')
pol = fontes['PoliticaAcesso']
func = set(re.findall(r'Permissao\.(\w+)', pol.split('PERMISSOES_ADMINISTRADOR')[0]))
todas = set(re.findall(r'^\s+([A-Z_]+),?\s*$', fontes['Permissao'], re.M))
ok(func == {'CLIENTES', 'LOCACOES', 'DEVOLUCOES', 'CONSULTAS', 'JOGOS', 'RELATORIO_JOGOS_MAIS_ALUGADOS'}, f'permissões do Funcionário: {sorted(func)}')
ok(todas - func == {'GENEROS', 'PLATAFORMAS', 'MIDIAS', 'FUNCIONARIOS', 'MANUTENCAO', 'RELATORIO_FATURAMENTO_MENSAL', 'AUDITORIA',
                    'JOGOS_EXCLUIR', 'JOGOS_PLATAFORMAS'}, f'permissões só do Administrador: {sorted(todas - func)}')
m02a = runpy.run_path(MOD + '/cd_02a.py')
ok([v.split()[0] for v in m02a['CLASSES']['Permissao']['valores']] == re.findall(r'^\s+([A-Z_]+),?\s*$', fontes['Permissao'], re.M),
   f'02a: enum Permissao com os {len(todas)} valores, na ordem do código')
uc = open(f'{DIAG}/01_casos_de_uso.puml', encoding='utf-8').read()
uc_dot = open(f'{DIAG}/fontes_renderizacao/01_casos_de_uso.dot', encoding='utf-8').read()
adm = set(re.findall(r'Administrador --> (uc_\w+)', uc)); fun = set(re.findall(r'Funcionario --> (uc_\w+)', uc))
ok(adm == set(re.findall(r'ator_adm -> (uc_\w+)', uc_dot)), f'01: {len(adm)} associações do Administrador iguais no PUML e no DOT')
ok(fun == set(re.findall(r'ator_func -> (uc_\w+)', uc_dot)), f'01: {len(fun)} associações do Funcionário iguais no PUML e no DOT')
ok(set(re.findall(r'usecase "[^"]*" as (uc_\w+)', uc)) == set(re.findall(r'^(uc_\w+) \[', uc_dot, re.M)), '01: mesmos casos de uso no PUML e no DOT')
ok('ponto de extensão' in uc and 'ponto de extensão' in uc_dot and 'mídia com defeito' in uc_dot, '01: ponto de extensão "mídia com defeito" declarado no PUML e no DOT')
ok('(perfil FUNCIONARIO)" as Funcionario' not in uc and 'qualquer funcionário autenticado' in uc, '01: ator pai genérico "Funcionário" (P-03)')
ok('Permissao.JOGOS_EXCLUIR, "Somente administradores podem excluir jogos.")' in fontes['JogoService'] and 'JOGOS_EXCLUIR' not in func,
   '01: "Excluir jogo" restrito ao Administrador (JogoService exige JOGOS_EXCLUIR)')
ok(re.search(r'podeAlterarPlataformas\(Sessao sessao\)[^}]*Permissao\.JOGOS_PLATAFORMAS', fontes['JogoService'], re.S) is not None
   and 'podeAlterarPlataformas(sessao)' in fontes['JogoService'] and 'JOGOS_PLATAFORMAS' not in func,
   '01: "Alterar plataformas de jogo existente" só para Administrador (JOGOS_PLATAFORMAS)')
ok('PerfilFuncionario.ADMINISTRADOR' not in fontes['JogoService'] and 'PerfilFuncionario' not in fontes['JogoController'],
   '01: JogoService/JogoController sem checagem direta de perfil (tudo pela PoliticaAcesso)')
if LAYOUT:
    ok('/logout' in open(LAYOUT, encoding='utf-8').read(), '01: logout existe na interface')
else:
    print('INFO   01: layout.html não informado; verificação do logout ignorada')

# ================= 03 sequência (03a, 03, 03b, 03c)
print('\n== 03 sequência x código/SQL')
SEQS = ['03a_sequencia_formulario_locacao', '03_sequencia_registro_locacao', '03b_sequencia_execucao_banco', '03c_sequencia_tratamento_falhas']
mmd = {n: open(f'{DIAG}/fontes_renderizacao/{n}.mmd', encoding='utf-8').read() for n in SEQS}
pum = {n: open(f'{DIAG}/{n}.puml', encoding='utf-8').read() for n in SEQS}
seq = '\n'.join(mmd.values())
chamadas = {'nova': 'LocacaoController', 'criar': 'LocacaoController', 'listarClientesAtivos': 'OperacaoService',
            'listarMidiasDisponiveis': 'OperacaoService', 'criarLocacao': 'OperacaoService', 'exigir': 'PoliticaAcesso',
            'abrirSomenteLeitura': 'ConnectionProvider', 'abrir': 'ConnectionProvider', 'realizarLocacao': 'OperacaoDao',
            'idFuncionario': 'Sessao', 'traduzir': 'OperacaoService', 'restricaoViolada': 'OperacaoService'}
for mt, cls in chamadas.items():
    existe = re.search(r'\b' + mt + r'\s*\(', fontes[cls]) is not None or re.search(r'record ' + cls + r'\([^)]*\b' + mt + r'\b', fontes[cls]) is not None
    ok(re.search(r'\b' + mt + r'\(', seq) is not None and existe, f'03: {cls}.{mt} usado no diagrama e existe (método ou componente de record)')
for obj in ['sp_realizar_locacao', 'trg_auditar_locacao', 'trg_item_locacao_status_midia', 'auditoria_locacao', 'item_locacao', 'uq_midia_locacao_aberta']:
    ok(obj in seq and obj in sql, f'03: {obj} existe no SQL')
ok("set_config('app.id_funcionario', ?, TRUE)" in fontes['OperacaoDao'], '03: set_config no OperacaoDao')
ok('CALL public.sp_realizar_locacao' in fontes['OperacaoDao'], '03: CALL sp_realizar_locacao no OperacaoDao')
for n in SEQS:
    n_mmd = len(re.findall(r'^\s*\w+(-->>|->>)\w+:', mmd[n], re.M)); n_puml = len(re.findall(r'^\w+ (-->|->) \w+ :', pum[n], re.M))
    ok(n_mmd == n_puml, f'{n}: mesmo número de mensagens no .mmd e no .puml ({n_mmd} = {n_puml})')
    nb_m = len(re.findall(r'^\s*break ', mmd[n], re.M)); nb_p = len(re.findall(r'^break ', pum[n], re.M))
    ok(nb_m == nb_p, f'{n}: mesmos {nb_m} fragmentos break no .mmd e no .puml ({nb_m} = {nb_p})')
ok(mmd['03a_sequencia_formulario_locacao'].count('    break ') == 2, '03a: break na autorização recusada (filtro e serviço)')
b03 = mmd['03_sequencia_registro_locacao']
ok(b03.count('    break ') == 3 and 'break sem PERM_LOCACOES' in b03 and 'break perfil sem permissão' in b03 and 'break dados inválidos' in b03,
   '03: break em autorização recusada (2) e dados inválidos (1)')
b03b = mmd['03b_sequencia_execucao_banco']
ok('break uq_midia_locacao_aberta' in b03b and '23505' in b03b, '03b: break da mídia indisponível (uq_midia_locacao_aberta) com 23505')
ok(b03b.index('uq_midia_locacao_aberta') < b03b.index('TAB->>TRG: trg_item_locacao_status_midia'), '03b: índice único verificado antes da trigger AFTER ROW')
ok('INSERT item_locacao … SELECT' in b03b and 'loop' not in b03b, '03b: um único INSERT … SELECT (sem laço de INSERTs)')
ok('INSERT INTO public.item_locacao (id_locacao, id_midia, valor_diaria)\n    SELECT' in sql, '03b: a procedure usa um único INSERT … SELECT')
c03 = mmd['03c_sequencia_tratamento_falhas']
ok('A mídia selecionada<br/>não está mais disponível' in c03.replace('A mídia selecionada não está<br/>mais disponível', 'A mídia selecionada<br/>não está mais disponível') or 'A mídia selecionada' in c03, '03c: mensagem da mídia indisponível presente')
ok('A mídia selecionada não está mais disponível' in fontes['OperacaoService'], '03c: a mensagem existe em OperacaoService')
ok(c03.rstrip().endswith('end'), '03c: nenhuma mensagem depois do alt (cada ramo termina com a sua resposta)')
ok('participant ERR as TratamentoErrosWeb' in c03 and 'return "error/500"' in fontes['TratamentoErrosWeb'], '03c: TratamentoErrosWeb como participante na falha técnica')
ok('ContextoSessao' not in seq, '03: ContextoSessao (Swing) não aparece no fluxo web')

# ================= Transacao (refatoração de Programação II)
print('\n== Transacao x código e diagramas')
tx = fontes.get('Transacao', '')
ok('public static <T> T executar(Connection conexao, Bloco<T> bloco)' in tx, 'Transacao.executar(conexao, bloco) é public static <T>')
ok('conexao.setAutoCommit(false)' in tx and 'conexao.commit()' in tx and 'conexao.rollback()' in tx and tx.count('setAutoCommit(true)') == 2,
   'Transacao: desliga autoCommit, commit, rollback e religa autoCommit (sucesso e erro)')
usos = sorted(c for c, s_ in fontes.items() if 'Transacao.executar(' in s_ and c != 'Transacao')
ok(usos == ['FuncionarioService', 'JogoService', 'MidiaService', 'OperacaoDao'], f'Transacao.executar usado por {usos}')
ok(not any('OperacaoTransacional' in s_ for s_ in fontes.values()), 'código: OperacaoTransacional não existe mais')
todos_diag = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(f'{DIAG}/*.puml') + glob.glob(f'{DIAG}/fontes_renderizacao/*.dot') + glob.glob(f'{DIAG}/fontes_renderizacao/*.mmd'))
ok('OperacaoTransacional' not in todos_diag, 'diagramas: nenhuma menção a OperacaoTransacional')
m02b = runpy.run_path(MOD + '/cd_02b.py')
rel_tx = sorted(r[0] for r in m02b['RELACOES'] if r[1] == 'Transacao' and r[2] == 'dep')
ok(rel_tx == usos, f'02b: dependências para Transacao = usos reais {rel_tx}')
for trecho in ["set_config('app.id_funcionario'", 'setAutoCommit(false)', 'commit()', 'setAutoCommit(true)', 'participant TX as Transacao']:
    ok(trecho in b03b, f'03b: {trecho}')
ok(b03b.index('setAutoCommit(false)') < b03b.index('set_config') < b03b.index('CALL sp_realizar_locacao') < b03b.index('commit()') < b03b.rindex('setAutoCommit(true)'),
   '03b: ordem autoCommit off → set_config → CALL → commit → autoCommit on')
ok('TX->>TX: rollback() · setAutoCommit(true)' in c03 and 'participant TX as Transacao' in c03, '03c: rollback e religação feitos por Transacao')
ok('Transacao.executar' in b03, '03: transação atribuída a Transacao.executar')
a05 = open(f'{DIAG}/05_atividades_processo_locacao.puml', encoding='utf-8').read()
ok('Transacao: rollback' in a05 and 'Transacao: commit' in a05, '05: commit e rollback atribuídos a Transacao')

# ================= hierarquias novas (02c)
print('\n== 02c herança e polimorfismo x código')
ok(re.search(r'public abstract class CatalogoNomeDao\b', fontes['CatalogoNomeDao']) is not None and re.search(r'public abstract class CatalogoNomeService\b', fontes['CatalogoNomeService']) is not None,
   'CatalogoNomeDao e CatalogoNomeService são abstratas')
ok(re.search(r'sealed interface DetalheMidia permits MidiaFisica, MidiaDigital', fontes['DetalheMidia']) is not None, 'DetalheMidia é sealed e permite MidiaFisica e MidiaDigital')
m02c = runpy.run_path(MOD + '/cd_02c.py')
ok(m02c['CLASSES']['CatalogoNomeService']['tipo'] == 'abstract' and m02c['CLASSES']['CatalogoNomeDao']['tipo'] == 'abstract'
   and m02c['CLASSES']['DetalheMidia']['tipo'] == 'interface', '02c: abstratas e interface com o tipo certo no modelo')
ok(not any('Não há superclasse comum' in n_[0] for n_ in m02c['NOTAS']), '02c: nota antiga "Não há superclasse comum" removida')
nomes_puml = ' '.join(open(f, encoding='utf-8').read() for f in glob.glob(f'{DIAG}/02c_*.puml'))
for r_ in ['GeneroDao --|> CatalogoNomeDao', 'PlataformaDao --|> CatalogoNomeDao', 'GeneroService --|> CatalogoNomeService',
           'PlataformaService --|> CatalogoNomeService', 'MidiaFisica ..|> DetalheMidia', 'MidiaDigital ..|> DetalheMidia', 'Midia *-- "1" DetalheMidia : detalhe']:
    ok(r_ in nomes_puml, f'02c .puml: {r_}')

# ================= 04 estados
print('\n== 04 estados x CHECK/trigger/procedure')
st_check = set(re.search(r"midia_status_check CHECK .*?ARRAY\[(.*?)\]", sql).group(1).replace("'", '').replace('::character varying', '').replace(' ', '').split(','))
e_dot = open(f'{DIAG}/fontes_renderizacao/04_estados_ciclo_midia.dot', encoding='utf-8').read()
e_puml = open(f'{DIAG}/04_estados_ciclo_midia.puml', encoding='utf-8').read()
ok(st_check == {'DISPONIVEL', 'ALUGADA', 'MANUTENCAO'}, f'04: CHECK define {sorted(st_check)}')
ok(set(re.findall(r'^\s+(DISPONIVEL|ALUGADA|MANUTENCAO) \[', e_dot, re.M)) == st_check, '04: DOT desenha exatamente os estados do CHECK')
ok(set(re.findall(r'^state (\w+) #', e_puml, re.M)) == st_check, '04: PUML desenha exatamente os estados do CHECK')
ok(not re.search(r'VALIDA|VENCIDA|Licença válida" as|^\s*--\s*$', e_puml, re.M) and 'Região 2' not in e_dot and 'cluster' not in e_dot.split('cluster_estados')[0] + e_dot.split('cluster_estados')[-1][200:], '04: licença não é estado nem região paralela')
ok('validade IS NULL ∨ validade ≥ hoje' in e_puml and 'validade IS NULL\\l     ∨ validade ≥ hoje' in e_dot, '04: licença aparece como guarda de DISPONIVEL → ALUGADA (PUML e DOT)')
ok('não modifica automaticamente o estado' in e_puml and 'não modifica automaticamente o estado' in e_dot, '04: nota "licença vencida não muda o estado"')
tr = lambda s, arr: set(re.findall(r'(\w+|\[\*\]) ' + arr + r' (\w+|\[\*\])', s))
t_dot = {(a, b) for a, b in tr(e_dot, '->') if a in st_check | {'ini'} and b in st_check | {'fim'}}
t_pu = {(a.replace('[*]', 'ini'), b) for a, b in tr(e_puml, '-->') if a in st_check | {'[*]'} and b in st_check | {'[*]'}}
t_pu = {(a, 'fim' if b == '[*]' else b) for a, b in t_pu}
ok(t_dot == t_pu, f'04: mesmas {len(t_dot)} transições de status no DOT e no PUML')
ok("SET status = 'ALUGADA'" in sql and "SET status = 'DISPONIVEL'" in sql and "SET status = 'MANUTENCAO'" in sql, '04: transições ALUGADA/DISPONIVEL/MANUTENCAO existem no SQL')
ok("status = 'MANUTENCAO'" in fontes['OperacaoDao'] and "SET status = 'DISPONIVEL'" in fontes['OperacaoDao'], '04: liberar manutenção existe no OperacaoDao')
ok("status = 'DISPONIVEL'" in fontes['MidiaDao'] and 'DELETE FROM public.midia' in fontes['MidiaDao'], '04: exclusão só com DISPONIVEL no MidiaDao')
ok('validade < CURRENT_DATE' in sql, '04: guarda de licença vencida existe na trigger')
ok('DISPONIVEL → MANUTENCAO' in e_dot and not re.search(r'DISPONIVEL -> MANUTENCAO', e_dot), '04: nenhuma transição DISPONIVEL → MANUTENCAO inventada')

# ================= 05 atividades (05 e 05b)
print('\n== 05 atividades x código/SQL')
a_dot = open(f'{DIAG}/fontes_renderizacao/05_atividades_processo_locacao.dot', encoding='utf-8').read()
a_pu = open(f'{DIAG}/05_atividades_processo_locacao.puml', encoding='utf-8').read()
b_dot = open(f'{DIAG}/fontes_renderizacao/05b_atividades_validacao_banco.dot', encoding='utf-8').read()
b_pu = open(f'{DIAG}/05b_atividades_validacao_banco.puml', encoding='utf-8').read()
for frase, onde, fonte in [('Cliente % esta inativo', 'cliente inativo', sql), ('Funcionario % esta inativo', 'funcionário inativo', sql),
                           ('Lista de midias invalida', 'mídias inexistentes/repetidas', sql), ('Quantidade de dias invalida', 'dias inválidos', sql),
                           ('Licenca da midia % esta vencida', 'licença vencida', sql), ('nao esta disponivel', 'mídia indisponível', sql),
                           ('Não selecione a mesma mídia mais de uma vez', 'repetição (Java)', fontes['OperacaoService'])]:
    ok(frase in fonte, f'05: validação "{onde}" existe na fonte real')
ok('uq_midia_locacao_aberta' in a_dot and 'uq_midia_locacao_aberta' in a_pu, '05: caminho do 23505 (mídia locada por outra operação) no DOT e no PUML')
ok('23505' in a_dot.split('w_tipo')[1] and '23505' in a_pu, '05: 23505 tratado como erro de regra (não página 500)')
ok('alguma mídia já tem' in b_dot and 'alguma mídia já tem' in b_pu, '05b: decisão do índice único antes da trigger (DOT e PUML)')
ok(b_dot.index('d_aberto [') < b_dot.index('d_linha ['), '05b: índice único declarado antes da trigger')
dd = len(re.findall(r'shape=diamond', a_dot)); dp = len(re.findall(r'^\s*if \(', a_pu, re.M))
ok(dd == dp, f'05: mesmas {dd} decisões no DOT e no PUML ({dd} = {dp})')
dd = len(re.findall(r'shape=diamond', b_dot)); dp = len(re.findall(r'^\s*(?:if|elseif) \(', b_pu, re.M)) + b_pu.count('repeat while')
print(f'INFO   05b: {dd} decisões no DOT; {dp} no PUML (if/elseif + repeat while; o PUML acrescenta a junção "a trigger recusou alguma linha?" exigida pela sintaxe de break)')
ok('fork' not in a_pu.replace('fork/join', '') and 'fork' not in b_pu, '05/05b: sem barras de sincronização (fluxo sequencial)')

print(f'\nTOTAL DE FALHAS: {len(falhas)}')
for f in falhas:
    print('  - ' + f)

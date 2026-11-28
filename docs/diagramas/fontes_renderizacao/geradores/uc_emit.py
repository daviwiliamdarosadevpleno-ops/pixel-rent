"""Gera o diagrama 01 (casos de uso) em Graphviz com posições fixas (página-alvo A3 paisagem).

Uso: python3 uc_emit.py <dir_diagramas>
Fontes dos casos de uso e permissões: security/PoliticaAcesso.java, security/Permissao.java,
web/ConfiguracaoSegurancaWeb.java, web/*Controller.java, service/*Service.java.
"""
import sys, json, subprocess
out = sys.argv[1]
FUNC = [('uc_login', 'Autenticar-se\n(login / logout)'),
        ('uc_clientes', 'Manter clientes\n(cadastrar, editar,\nativar/inativar, pesquisar)'),
        ('uc_jogos', 'Manter jogos\n(cadastrar com plataformas,\neditar dados, pesquisar)'),
        ('uc_locacao', 'Registrar locação\n(1 ou mais mídias)'),
        ('uc_lista_loc', 'Listar locações ativas'),
        ('uc_devolucao', None),
        ('uc_consultas', 'Consultar painel operacional\n(ativas, atrasadas, histórico,\nmídias disponíveis)'),
        ('uc_rel_jogos', 'Emitir relatório de\njogos mais alugados')]
ADM = [('uc_jogo_plat', 'Alterar plataformas\nde jogo existente'), ('uc_jogo_exc', 'Excluir jogo'),
       ('uc_generos', 'Manter gêneros'), ('uc_plataformas', 'Manter plataformas'),
       ('uc_midias', 'Manter mídias físicas\ne digitais'), ('uc_funcs', 'Manter funcionários\n(cadastrar, editar,\nativar/inativar)'),
       ('uc_liberar', 'Liberar mídia\nda manutenção'), ('uc_faturam', 'Emitir relatório de\nfaturamento mensal'),
       ('uc_auditoria', 'Consultar auditoria\nde locações')]
INC = [('uc_validar', 'Validar cliente e\ndisponibilidade das mídias', 'uc_locacao'),
       ('uc_multa', 'Calcular multa\npor atraso', 'uc_devolucao'),
       ('uc_manut_enc', 'Encaminhar mídia\npara manutenção', None)]
Y0 = 140
XF, XI, XA = 262, 455, 660
pos = {}
alturas_f = [34, 46, 46, 36, 28, 66, 46, 34]
y = Y0
for (n, _), h in zip(FUNC, alturas_f):
    pos[n] = (XF, y + h / 2); y += h + 13
for k, (n, _) in enumerate(ADM): pos[n] = (XA, Y0 + 18 + k * 50)
pos['uc_validar'] = (XI, pos['uc_locacao'][1] - 30)
pos['uc_multa'] = (XI, pos['uc_devolucao'][1] - 22)
pos['uc_manut_enc'] = (XI, pos['uc_devolucao'][1] + 48)
pos['ator_func'] = (60, 330); pos['ator_adm'] = (860, 330)
pos['g1'] = (860, 40); pos['g2'] = (60, 40)
pos['nota'] = (XI, 640)
H = 712

def lab(t):
    return t.replace('\n', '\\n')

uc = 'shape=ellipse, style=filled, fillcolor="#E8F0FE", color="#2E5496", fontsize=9, margin="0.04,0.02"'
g = ['// 01 — Casos de uso (fonte de renderização Graphviz, equivalente a 01_casos_de_uso.puml). Página-alvo: A3 paisagem.',
     'digraph CasosDeUso {']
bg = (f'c 7 -#5F6368 C 7 -#FFFFFF P 4 140 {H - 72} 760 {H - 72} 760 8 140 8 '
      f'c 7 -#9AA0A6 C 7 -#F8F9FA P 4 150 {H - 92} 545 {H - 92} 545 {H - (H - 92) + 0} 150 {H - (H - 92) + 0} ')
# pacotes como retângulos de fundo (coordenadas do Graphviz: y para cima)
def ret(x1, x2, y1, y2, cor, borda):
    return f'c 7 -{borda} C 7 -{cor} P 4 {x1} {H - y1} {x2} {H - y1} {x2} {H - y2} {x1} {H - y2} '
bg = (ret(140, 765, 68, H - 4, '#FFFFFF', '#5F6368') + ret(150, 548, 100, H - 14, '#F8F9FA', '#9AA0A6')
      + ret(556, 755, 100, H - 14, '#FCF4F3', '#C5221F'))
g.append(f'graph [_background="{bg}", layout=neato, inputscale=72, splines=true, overlap=true, forcelabels=true, pad=0.05, fontname="DejaVu Sans", fontsize=14, labelloc=t,')
g.append(' label=<<B>01 — Diagrama de Casos de Uso — Pixel Rent</B><BR/><FONT POINT-SIZE="9">Atores = perfis da aplicação (coluna funcionario.perfil). Permissões conforme PoliticaAcesso e ConfiguracaoSegurancaWeb.</FONT>>];')
g.append('node [fontname="DejaVu Sans"];')
g.append('edge [fontname="DejaVu Sans", fontsize=8, color="#3C4043", arrowhead=none, penwidth=1.0];')
g.append(f'ator_func [shape=none, image="ator.png", height=0.75, width=0.45, fixedsize=true, fontsize=9, label="", pos="{pos["ator_func"][0]},{H - pos["ator_func"][1]}!"];')
g.append(f'ator_adm [shape=none, image="ator.png", height=0.75, width=0.45, fixedsize=true, fontsize=9, label="", pos="{pos["ator_adm"][0]},{H - pos["ator_adm"][1]}!"];')
g.append(f'n_func [shape=plaintext, height=0.2, width=0.3, margin=0, fontsize=9, label="Funcionário\\n(qualquer funcionário\\nautenticado)", pos="60,{H - 382}!"];')
g.append(f'n_adm [shape=plaintext, height=0.2, width=0.3, margin=0, fontsize=9, label="Administrador\\n(perfil\\nADMINISTRADOR)", pos="860,{H - 382}!"];')
g.append(f't_sis [shape=plaintext, height=0.2, width=0.3, margin=0, fontsize=10, label=<<B>Pixel Rent — aplicação web</B>>, pos="452,{H - 84}!"];')
g.append(f't_p1 [shape=plaintext, height=0.2, width=0.3, margin=0, fontsize=9, label=<<B>Funcionário e Administrador</B>>, pos="350,{H - 114}!"];')
g.append(f't_p2 [shape=plaintext, height=0.2, width=0.3, margin=0, fontsize=9, label=<<B>Somente Administrador</B>>, pos="655,{H - 114}!"];')
for n, t in FUNC:
    if n == 'uc_devolucao':
        g.append(f'{n} [shape=ellipse, style=filled, fillcolor="#E8F0FE", color="#2E5496", margin="0.02,0.01", fontsize=9, '
                 f'label=<Registrar devolução<BR/>de mídia<BR/><FONT POINT-SIZE="8">─────────────<BR/><I>ponto de extensão:</I><BR/>mídia com defeito</FONT>>, pos="{pos[n][0]},{H - pos[n][1]}!"];')
    else:
        g.append(f'{n} [{uc}, label="{lab(t)}", pos="{pos[n][0]},{H - pos[n][1]}!"];')
for n, t, _ in INC:
    g.append(f'{n} [shape=ellipse, style=filled, fillcolor="#F1F3F4", color="#5F6368", fontsize=9, margin="0.04,0.02", label="{lab(t)}", pos="{pos[n][0]},{H - pos[n][1]}!"];')
for n, t in ADM:
    g.append(f'{n} [shape=ellipse, style=filled, fillcolor="#FCE8E6", color="#A50E0E", fontsize=9, margin="0.04,0.02", label="{lab(t)}", pos="{pos[n][0]},{H - pos[n][1]}!"];')
for n, _ in FUNC:
    g.append(f'ator_func -> {n};')
for n, _ in ADM:
    g.append(f'ator_adm -> {n};')
for gn in ('g1', 'g2'):
    g.append(f'{gn} [shape=point, width=0.01, color="#3C4043", pos="{pos[gn][0]},{H - pos[gn][1]}!"];')
g.append('ator_adm -> g1 [penwidth=1.2];')
g.append('g1 -> g2 [penwidth=1.2, label="generalização (Administrador é um Funcionário)"];')
g.append('g2 -> ator_func [arrowhead=empty, arrowsize=1.4, penwidth=1.2];')
g.append('uc_locacao -> uc_validar [style=dashed, arrowhead=vee, label="«include»"];')
g.append('uc_devolucao -> uc_multa [style=dashed, arrowhead=vee, label="«include»"];')
g.append('uc_manut_enc -> uc_devolucao [style=dashed, arrowhead=vee, label="«extend»\\n[mídia com defeito]"];')
nota = ('• "Funcionário" é o ator pai: qualquer funcionário autenticado. O perfil FUNCIONARIO tem só<BR/>'
        '  as permissões desse ator; o Administrador herda todas e tem as exclusivas da direita.<BR/>'
        '• Os papéis de conexão do PostgreSQL (grp_admin, grp_atendente e os usuários de teste)<BR/>'
        '  NÃO são atores: a aplicação escolhe o papel conforme o perfil (perfilConexao()).<BR/>'
        '• «include» Validar: sp_realizar_locacao + trigger trg_item_locacao_status_midia.<BR/>'
        '  «include» Calcular multa: sp_registrar_devolucao (dias de atraso × valor_diaria do item).<BR/>'
        '• Edição e exclusão de mídia só com status DISPONIVEL.<BR/>'
        '• Não é possível inativar o último administrador ativo.')
g.append(f'nota [shape=note, style=filled, fillcolor="#FFFDE7", color="#B0A000", fontsize=8, margin="0.1,0.06", '
         f'label=<<TABLE BORDER="0" CELLPADDING="1"><TR><TD ALIGN="LEFT" BALIGN="LEFT"><B>Notas</B><BR/>{nota}</TD></TR></TABLE>>, pos="{pos["nota"][0]},{H - pos["nota"][1]}!"];')
g.append(f'ancora_a [shape=point, style=invis, width=0.01, pos="0,0!"];')
g.append('}')
open(out + '/fontes_renderizacao/01_casos_de_uso.dot', 'w', encoding='utf-8').write('\n'.join(g) + '\n')
print('ok 01', len(FUNC), 'casos do funcionário,', len(ADM), 'do administrador,', len(INC), 'incluídos/estendidos')

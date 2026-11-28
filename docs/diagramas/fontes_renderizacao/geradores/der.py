"""Gera o DER do Pixel Rent (PlantUML + Graphviz) diretamente do dump SQL."""
import re, sys, json
sql = open(sys.argv[1], encoding='utf-8').read()
out = sys.argv[2]
TYPES = {'integer':'INTEGER','smallint':'SMALLINT','boolean':'BOOLEAN','date':'DATE','jsonb':'JSONB',
         'timestamp without time zone':'TIMESTAMP'}
def tipo(t):
    t=t.strip()
    m=re.match(r'character varying\((\d+)\)',t)
    if m: return f'VARCHAR({m[1]})'
    m=re.match(r'character\((\d+)\)',t)
    if m: return f'CHAR({m[1]})'
    m=re.match(r'numeric\((\d+),(\d+)\)',t)
    if m: return f'NUMERIC({m[1]},{m[2]})'
    return TYPES.get(t,t.upper())
tables={}
for name,body in re.findall(r'CREATE TABLE public\.(\w+) \((.*?)\n\);',sql,re.S):
    cols=[]
    for line in body.split('\n'):
        line=line.strip().rstrip(',')
        if not line or line.startswith('CONSTRAINT'): continue
        m=re.match(r'(\w+) (.+?)( DEFAULT .*?)?( NOT NULL)?$',line)
        cols.append(dict(nome=m[1],tipo=tipo(m[2]),nn=bool(m[4])))
    tables[name]=dict(cols=cols,pk=[],uk=[],fk=[],checks=re.findall(r'CONSTRAINT (\w+) CHECK',body))
for t,c,kind,cols in re.findall(r'ALTER TABLE ONLY public\.(\w+)\s+ADD CONSTRAINT (\w+) (PRIMARY KEY|UNIQUE) \(([^)]*)\)',sql):
    cols=[x.strip() for x in cols.split(',')]
    (tables[t]['pk'] if kind=='PRIMARY KEY' else tables[t]['uk']).append((c,cols))
for t,c,cols,rt,rcols,rest in re.findall(r'ALTER TABLE ONLY public\.(\w+)\s+ADD CONSTRAINT (\w+) FOREIGN KEY \(([^)]*)\) REFERENCES public\.(\w+)\(([^)]*)\)([^;]*);',sql):
    tables[t]['fk'].append(dict(nome=c,cols=[x.strip() for x in cols.split(',')],ref=rt,
        rcols=[x.strip() for x in rcols.split(',')],acao=rest.strip()))
uidx=re.findall(r'CREATE UNIQUE INDEX (\w+) ON public\.(\w+) USING btree \((\w+)\) WHERE \((.*?)\);',sql)
json.dump(dict(tables=tables,unique_index=uidx),open(out+'/der_extraido.json','w'),ensure_ascii=False,indent=1)
print(len(tables),'tabelas;', sum(len(v['fk']) for v in tables.values()),'FKs;', sum(len(v['uk']) for v in tables.values()),'UKs;',uidx)

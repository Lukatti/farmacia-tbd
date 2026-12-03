"""Verifica Supabase con ROLLBACK y compara el contenido de las tablas antes/después."""
from pathlib import Path
import sys,os,json,io,unittest,contextlib
from datetime import datetime,timezone
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0,str(root))
from dotenv import dotenv_values
import psycopg
from psycopg import sql
dest=root/'docs/fase4/parte2'
dsn=dotenv_values('.env')['DATABASE_URL']
from urllib.parse import urlsplit
if not (urlsplit(dsn).hostname or '').endswith(('.supabase.com','.supabase.co')):
 raise SystemExit('Esta verificación requiere la conexión del proyecto de Supabase.')
os.environ['FARMACIA_TEST_SUPABASE']='1'
def snapshot():
 with psycopg.connect(dsn,connect_timeout=10,options='-c default_transaction_read_only=on') as c:
  version=c.execute('SHOW server_version').fetchone()[0]
  names=[r[0] for r in c.execute("SELECT tablename FROM pg_tables WHERE schemaname='farmacia' ORDER BY tablename")]
  state={}
  for name in names:
   query=sql.SQL("SELECT count(*),md5(coalesce(string_agg(record,'|' ORDER BY record),'')) FROM (SELECT row_to_json(t)::text AS record FROM {} t) s").format(sql.Identifier('farmacia',name))
   count,digest=c.execute(query).fetchone();state[name]=(count,digest)
  return version,state
version,before=snapshot();print('Estado previo capturado. PostgreSQL:',version,flush=True)
buffer=io.StringIO()
with contextlib.redirect_stdout(buffer):
 result=unittest.TextTestRunner(stream=buffer,verbosity=2).run(unittest.defaultTestLoader.discover('tests'))
print(buffer.getvalue().replace(dsn,'[CONEXIÓN OCULTA]'),flush=True)
_,after=snapshot()
equal=before==after
report=dict(fecha_utc=datetime.now(timezone.utc).isoformat(),entorno='Supabase',postgresql=version,
 pruebas_ejecutadas=result.testsRun,fallos=len(result.failures),errores=len(result.errors),omitidas=len(result.skipped),
 datos_restaurados=equal,tablas=[dict(tabla=k,filas_antes=v[0],filas_despues=after.get(k,[None])[0],contenido_igual=v==after.get(k)) for k,v in before.items()],
 nota='Transacciones revertidas. Las secuencias de identificadores pueden avanzar aunque se reviertan los registros.')
(dest/'verificacion_supabase.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
(dest/'pruebas_supabase.txt').write_text(buffer.getvalue().replace(dsn,'[CONEXIÓN OCULTA]')+'\nContenido de tablas conservado: '+str(equal)+'\n')
print('Contenido de tablas conservado:',equal,flush=True)
raise SystemExit(0 if result.wasSuccessful() and not result.skipped and equal else 1)

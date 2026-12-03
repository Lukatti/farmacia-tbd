"""Empaqueta únicamente los archivos necesarios para entregar la fase 4."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'entrega/fase4_grupo5.zip'
files=[ROOT/p for p in ('README.md','.env.example','.gitignore','requirements.txt',
 'requirements-dev.txt','compose.yaml','iniciar.sh','.streamlit/config.toml',
 'sql/fase3_instalacion_completa.sql','sql/fase3_estructura_corregida.sql',
 'scripts/capturar_interfaces.py','scripts/verificar_supabase.py',
 'scripts/generar_informe_interfaces.py','scripts/incrustar_imagenes_docx.py',
 'scripts/preparar_entrega_fase4.py','scripts/unificar_informe_fase4.py',
 'scripts/formatear_informe_fase4.py')]
for folder in ('interfaces','tests','docs/fase4'):
 files.extend(p for p in (ROOT/folder).rglob('*') if p.is_file()
  and '__pycache__' not in p.parts and not p.name.startswith(('~$','.~lock.')))
files.append(ROOT/'entrega/LEEME_ENTREGA.txt')
DEST.parent.mkdir(exist_ok=True)
with ZipFile(DEST,'w',ZIP_DEFLATED) as z:
 for p in sorted(set(files)):
  target='LEEME_ENTREGA.txt' if p.name=='LEEME_ENTREGA.txt' else p.relative_to(ROOT).as_posix()
  z.write(p,'fase4_grupo5/'+target)
with ZipFile(DEST) as z:
 assert z.testzip() is None
 assert not any(Path(p).name=='.env' or '/.venv/' in p or '/.agents/' in p for p in z.namelist())
 print('Archivos empaquetados:',len(z.namelist()))
print('Entrega:',DEST)

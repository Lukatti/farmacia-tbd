"""Une investigación e interfaces con portada, contenido y formato comunes."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'docs/fase4'
one=(DEST/'parte1/investigacion_bases_datos_vectoriales.html').read_text()
two=(DEST/'parte2/informe_interfaces.html').read_text()
body=lambda text:re.search(r'<body[^>]*>(.*?)</body>',text,re.S|re.I).group(1)
one=body(one);two=body(two)
cover=one[:one.index('</div>')+6]
cover=cover.replace('FASE 4 · PARTE I','FASE 4').replace('<h1>Bases de datos modernas</h1>','<h1>Bases de datos modernas e interfaces</h1>').replace('Introducción a las bases de datos vectoriales','Investigación e implementación del sistema de farmacias')

def center_cover(match):
    tag=match.group()
    if 'style="' in tag:
        return tag.replace('style="','style="text-align:center;',1)
    return tag[:-1]+' style="text-align:center">'
cover=re.sub(r'<(?:p|h1|h2)\b[^>]*>',center_cover,cover)

start=one.index('<h1 style="page-break-before:always">1. Introducción</h1>')
research=one[start:]
marker='<h1 style="page-break-before:always">Referencias bibliográficas</h1>'
research,references=research.split(marker,1)
research=research.replace('<h1 style="page-break-before:always">','<h1>')
research=research.replace('<h1>1. Introducción</h1>','<h1 class="newpage">1. Introducción</h1>')
research=research.replace('<h1>Conclusiones del equipo</h1>','<h2>Conclusiones de la investigación</h2>')
research=research.replace('src="funcionamiento_vectorial.svg"','src="parte1/funcionamiento_vectorial.svg"')
two=two[two.index('<h2>1. Objetivo y alcance</h2>'):]
headings={
 '1. Objetivo y alcance':'8.1. Objetivo y alcance',
 '2. Implementación':'8.2. Tecnologías e implementación',
 '3. Entorno de las evidencias':'8.3. Conexión y entorno de verificación',
 '4. Interfaces y tablas utilizadas':'8.4. Interfaces y tablas utilizadas',
 '5. Verificación funcional':'8.5. Verificación funcional',
 '6. Ejecución y entrega':'8.6. Ejecución y entrega',
}
for old,new in headings.items():two=two.replace('>'+old+'<','>'+new+'<')
two=re.sub(r'<h2 class="page">4\.(\d+)\. (.*?)</h2>',r'<h2 class="newpage">8.4.\1. \2</h2>',two)
two=two.replace('class="page"','class="newpage"')
two=re.sub(r'Figura (\d+)\.',lambda m:f'Figura {int(m.group(1))+1}.',two)
two=two.replace('src="evidencias/','src="parte2/evidencias/')
# Texto introductorio común; el detalle de las tecnologías permanece en su capítulo.
contents='''<h1 class="newpage">Contenido</h1>
<p>1. Introducción</p><p>2. Bases de datos modernas</p>
<p>3. Bases de datos vectoriales</p><p>4. Aplicaciones actuales</p>
<p>5. Tecnologías vectoriales y cuadros comparativos</p>
<p>6. Casos de uso empresariales</p><p>7. Análisis crítico</p>
<p>Conclusiones de la investigación</p>
<p>8. Interfaces del sistema de farmacias</p>
<p>8.1–8.3. Objetivo, implementación y conexión a Supabase</p>
<p>8.4. Interfaces y tablas utilizadas</p>
<p>8.5–8.6. Verificación funcional y ejecución</p>
<p>Referencias bibliográficas</p>
<h2>Presentación del informe</h2>
<p>El informe integra la investigación sobre bases de datos modernas y vectoriales con la implementación de las interfaces del sistema de farmacias. La investigación desarrolla los siete apartados solicitados e incluye tres cuadros comparativos, un esquema explicativo y conclusiones del equipo. La implementación presenta las interfaces de las cuatro áreas funcionales, sus tablas y la verificación realizada en Supabase.</p>
<p>Las citas entre corchetes remiten a las referencias bibliográficas reunidas al final. La investigación utiliza artículos académicos, documentación técnica y publicaciones de las organizaciones estudiadas. Las comparaciones y los ejemplos de farmacias expresan el análisis del equipo. Consulta de fuentes realizada el 2 de diciembre de 2026.</p>
'''
css='''@page{size:A4;margin:2cm;}body{font-family:"Times New Roman",serif;font-size:11.5pt;line-height:1.12;color:#202020;}h1{font-family:"Times New Roman",serif;font-size:16pt;margin:14pt 0 9pt;page-break-after:avoid;}h2{font-family:"Times New Roman",serif;font-size:12.5pt;margin:12pt 0 6pt;page-break-after:avoid;}p{margin:0 0 8pt;text-align:justify;}a{color:#174b75;text-decoration:none;}table{width:100%;border-collapse:collapse;font-size:9.5pt;margin:7pt 0 9pt;table-layout:fixed;}td,th{border:1px solid #8698a3;padding:5pt;vertical-align:top;text-align:left;}th{background:#e7eef3;}tr{page-break-inside:avoid;}img{max-width:100%;}.caption{font-size:9.5pt;text-align:left;}.reference{font-size:10pt;text-align:left;margin:0 0 7pt;}.formula{font-family:"Cambria Math","Times New Roman",serif;text-align:center;font-size:12pt;margin:10pt 0;}.cover p,.cover h1,.cover h2{text-align:center;}.newpage{page-break-before:always;}code{font-family:Consolas,monospace;font-size:10pt;}'''
result='<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Fase 4 · Bases de datos modernas e interfaces</title><style>'+css+'</style></head><body>'+cover+contents+research+'<h1 class="newpage">8. Interfaces del sistema de farmacias</h1>'+two+'<h1 class="newpage">Referencias bibliográficas</h1>'+references+'</body></html>'
result=result.replace('class="newpage"','style="page-break-before:always"')
assert len(re.findall(r'<img\b',result))==12
assert result.count('class="reference"')==one.count('class="reference"')
(DEST/'informe_fase4.html').write_text(result)
print('Informe unificado generado con 12 imágenes y referencias conservadas.')

"""Genera la fuente HTML del informe a partir de capturas reales de la aplicación."""
from pathlib import Path
from html import escape
import json

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'docs/fase4/parte2'
verification=json.loads((DEST/'verificacion_supabase.json').read_text())
assert verification['pruebas_ejecutadas']==11 and not verification['fallos'] and not verification['errores'] and not verification['omitidas']
assert verification['datos_restaurados'], 'Revisar el contenido de las tablas antes de generar el informe final'
sections=[
 ('Sucursales','01_sucursales','Permite registrar, buscar, modificar y eliminar sucursales. La ciudad se selecciona de los datos existentes. Las relaciones de PostgreSQL impiden eliminar una sucursal con registros asociados.','sucursal, ciudad'),
 ('Empleados','02_empleados','Permite registrar y consultar datos personales, cargo y sucursal; también modificarlos o eliminar el empleado cuando no tiene historial relacionado. El alta guarda al empleado y su cuenta en una transacción, como exige el modelo de la fase anterior.','empleado, usuario, cargo, sucursal, rol'),
 ('Productos','03_productos','Permite registrar, buscar, editar y eliminar productos del catálogo: código, nombre, presentación, categoría y precios. El precio de venta se valida en PostgreSQL; sus cambios quedan registrados por el mecanismo de auditoría existente.','producto, categoria; auditoria al cambiar el precio'),
 ('Medicamentos','04_medicamentos','Registra los datos específicos de un producto que es medicamento: vencimiento, acción terapéutica y laboratorio. Permite consultar, modificar y eliminar esos datos sin eliminar automáticamente el producto base.','medicamento, producto, laboratorio'),
 ('Inventario por sucursal','05_inventario','Muestra las existencias y permite buscar por producto y filtrar por sucursal. Registra una combinación sucursal-producto y permite modificar su cantidad o eliminarla cuando corresponda. Los cambios de cantidad utilizan la bitácora de stock ya implementada.','stock, sucursal, producto; auditoria al actualizar la cantidad'),
 ('Registro de ventas','06_registrar_venta','Selecciona sucursal, fecha, vendedor y cliente opcional. Agrega productos con cantidades y descuentos vigentes; muestra subtotales y total en bolivianos. Guarda cabecera y detalles en una transacción. Los triggers validan y descuentan el stock y generan las bitácoras. Si falla una línea, se revierte toda la venta.','venta, detalle_venta, producto, stock, sucursal, empleado, cliente, descuento, usuario, auditoria'),
 ('Consulta de ventas y detalles','07_consultar_venta','Consulta el historial y permite filtrar por sucursal. Al seleccionar una venta muestra sus productos, cantidades, precios históricos y subtotales. El total resulta de sumar los importes de sus detalles.','venta, detalle_venta, sucursal, empleado, cliente, producto'),
 ('Clientes','08_clientes','Permite registrar, consultar, buscar y modificar nombres, apellidos, teléfono y dirección. La eliminación respeta las relaciones con el historial de ventas.','cliente'),
 ('Descuentos','09_descuentos','Administra descripción, porcentaje, vigencia, producto y sucursal. Permite registrar, consultar, editar y eliminar descuentos. En el carrito se elige explícitamente entre los descuentos aplicables a la fecha y al producto de la sucursal.','descuento, producto, sucursal'),
 ('Planillas salariales','10_salarios','Administra la planilla por empleado, año y mes: sueldo base, antigüedad, bonos, descuentos y fechas. Permite registrar, consultar, modificar y eliminar planillas. PostgreSQL calcula las columnas de total ganado y total a cobrar; los formularios no las sobrescriben.','salario, empleado'),
 ('Usuarios del sistema','11_usuarios','Consulta y modifica nombre de usuario, estado, rol y contraseña. Las contraseñas se almacenan mediante hash y no aparecen en los listados. Las cuentas se crean junto con los empleados; una cuenta existente se puede desactivar. El selector lateral identifica al responsable de las bitácoras y no autentica una sesión.','usuario, empleado, rol'),
]
html=['''<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Fase 4 — Parte II</title><style>
@page {size:A4;margin:1.8cm 2cm;} body{font-family:Calibri,Arial,sans-serif;font-size:11pt;color:#18323f;line-height:1.3;} h1{font-size:23pt;color:#0f766e;} h2{font-size:17pt;color:#0f766e;} h3{font-size:12pt;} p{margin:0 0 10pt;} .page{page-break-before:always;} .caption{font-size:9pt;color:#526571;} img{width:640px;height:auto;} table{border-collapse:collapse;width:100%;font-size:10pt;} td,th{border:1px solid #c5d5dc;padding:7px;text-align:left;} th{background:#e5f3f0;} code{font-family:Consolas,monospace;font-size:10pt;}</style></head><body>
<p>Universidad Mayor de San Simón · Taller de Base de Datos · Grupo 5</p>
<h1>Fase 4 · Parte II<br>Interfaces del sistema de farmacias</h1>
<p>Diciembre de 2026</p>
<h2>1. Objetivo y alcance</h2>
<p>Implementar interfaces funcionales para utilizar la base de datos del sistema de farmacias desarrollada en las fases anteriores. Se cubren las cuatro áreas solicitadas: farmacias y empleados, productos e inventario, ventas y gestión administrativa.</p>
<h2>2. Implementación</h2>
<p>Se utilizó Python con Streamlit para las pantallas, Psycopg para las consultas y PostgreSQL para almacenar los datos. La conexión se configura en un archivo local. La aplicación reutiliza el esquema <code>farmacia</code>, sus claves, cálculos, triggers y bitácoras, sin crear un modelo de datos paralelo.</p>
<p>Los formularios utilizan listas de referencia, campos obligatorios, búsqueda de registros, confirmación de eliminación y mensajes de resultado. Las consultas envían los valores como parámetros. Los registros relacionados se conservan cuando las claves foráneas impiden borrarlos.</p>
<h2>3. Entorno de las evidencias</h2>
<p>Las capturas y la verificación definitiva corresponden al proyecto del grupo en Supabase, con PostgreSQL 17.11. La aplicación se conecta mediante el pooler de sesión y SSL, utilizando el esquema <code>farmacia</code> de la fase anterior. Se comprobaron las cuatro áreas funcionales sobre esta conexión.</p>
<p>El sistema permite seleccionar al usuario responsable para las bitácoras existentes. Este selector corresponde a la demostración; no constituye un inicio de sesión ni un sistema de permisos.</p>
<h2>4. Interfaces y tablas utilizadas</h2>
<p>Las páginas siguientes presentan una captura real y una breve descripción por interfaz. Los nombres de las tablas corresponden al esquema <code>farmacia</code>. Las tablas auxiliares de ciudades, cargos, categorías, laboratorios y roles se reutilizan como listas de selección.</p>
''']
for i,(title,filename,description,tables) in enumerate(sections,1):
    html.append(f'<h2 class="page">4.{i}. {escape(title)}</h2><p>{escape(description)}</p><p><b>Tablas utilizadas:</b> {escape(tables)}.</p>')
    image=DEST/'evidencias'/f'{filename}.png'
    assert image.is_file(),image
    # Tamaños explícitos conservan la proporción también al importar en Word.
    import struct
    width,height=struct.unpack('>II',image.read_bytes()[16:24])
    html.append(f'<p><img src="evidencias/{filename}.png" width="640" height="{round(height/width*640)}"></p><p class="caption">Figura {i}. {escape(title)}. Captura de la aplicación conectada a PostgreSQL en Supabase.</p>')
html.append('''<h2 class="page">5. Verificación funcional</h2>
<p>Se ejecutaron 11 pruebas automáticas contra Supabase: diez sobre operaciones de PostgreSQL y una que recorre 36 vistas de la aplicación. Todas finalizaron correctamente. Las operaciones de prueba se revirtieron con ROLLBACK. Se comparó el contenido de todas las tablas del esquema antes y después, confirmando que quedó conservado. Las secuencias de identificadores pueden avanzar aunque las filas se reviertan.</p>
<table><tr><th>Comprobación</th><th>Resultado observado</th></tr>
<tr><td>Vistas y formularios</td><td>Se abren las acciones disponibles de las nueve secciones administrativas y las dos vistas de ventas.</td></tr>
<tr><td>Catálogo y existencias</td><td>Registro y eliminación de sucursal, producto y medicamento; actualización de stock con clave compuesta.</td></tr>
<tr><td>Clientes</td><td>Registro, modificación y eliminación, incluyendo texto con apóstrofos.</td></tr>
<tr><td>Empleado y cuenta</td><td>Alta conjunta, contraseña con hash y eliminación conjunta cuando no existe historial.</td></tr>
<tr><td>Venta válida</td><td>Descuento exacto de existencias, total y usuario de la bitácora correctos.</td></tr>
<tr><td>Descuentos</td><td>Aplicación del porcentaje vigente y rechazo de un descuento vencido.</td></tr>
<tr><td>Venta rechazada</td><td>Stock insuficiente revierte la cabecera; el fallo de una segunda línea también revierte el primer descuento y las bitácoras.</td></tr>
<tr><td>Reglas existentes</td><td>Precio inválido rechazado; totales salariales calculados por PostgreSQL; eliminación de sucursal con relaciones rechazada.</td></tr>
</table>
<p>En Chromium se recorrieron las interfaces conectadas a Supabase, se preparó un carrito y se consultaron ventas existentes y sus detalles. Para estas capturas no se guardaron registros nuevos. La escritura y las bitácoras se verificaron mediante las pruebas transaccionales. Las capturas se conservan en <code>evidencias</code>; los resultados, en <code>pruebas_supabase.txt</code> y <code>verificacion_supabase.json</code>.</p>
<h2>6. Ejecución y entrega</h2>
<p>El repositorio incluye el código de las interfaces, las dependencias fijadas, la configuración de ejemplo, las pruebas y las instrucciones de inicio en <code>README.md</code>. Para esta computadora se inicia con <code>./iniciar.sh</code> y se abre <code>http://127.0.0.1:8501</code>.</p>
<p>La conexión definitiva de Supabase quedó configurada y comprobada en esta computadora. Para ejecutar en otra, se debe crear el archivo local de conexión a partir de <code>.env.example</code>, instalar las dependencias y seguir <code>README.md</code>. La aplicación reutiliza la estructura existente. La guía de exposición incluye el recorrido y los pasos para demostrar una venta.</p>
</body></html>''')
(DEST/'informe_interfaces.html').write_text('\n'.join(html),encoding='utf-8')
print('Fuente del informe generada:',DEST/'informe_interfaces.html')

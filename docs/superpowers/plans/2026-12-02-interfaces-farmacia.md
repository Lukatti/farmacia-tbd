# Interfaces de farmacias — plan de implementación

**Objetivo.** Cumplir las cuatro áreas funcionales de la Parte II mediante una aplicación local con datos PostgreSQL.

**Arquitectura.** Streamlit genera formularios, listados y el carrito de ventas. Psycopg ejecuta consultas parametrizadas y transacciones sobre el esquema farmacia de fase 3. La conexión se configura mediante DATABASE_URL en un archivo local ignorado por Git.

**Decisiones de implementación.** Python y Streamlit se eligieron por la preferencia de una tecnología sencilla. La verificación usará una copia local del SQL existente. La conexión de Supabase se configurará cuando esté disponible. El usuario de operación identifica al actor de las bitácoras en esta demostración.

## Alcance

Sucursales y empleados. Productos, medicamentos y existencias por sucursal. Registro y consulta de ventas y detalles. Clientes, descuentos, salarios y cuentas de usuario. Las eliminaciones respetan las FK ya existentes.

## Pasos

- [x] Preparar entorno y pruebas de transacciones de venta, cuenta obligatoria del empleado, bitácoras y eliminación referenciada.
- [x] Implementar acceso PostgreSQL, formularios de administración y registro atómico de ventas.
- [x] Construir navegación, filtros, mensajes y selección de registros.
- [x] Ejecutar pruebas con PostgreSQL y comprobar todas las pantallas con Streamlit AppTest y navegador.
- [x] Documentar inicio, tablas utilizadas y evidencias reales de las interfaces.

## Verificación

Venta válida con descuento e inventario actualizado. Venta rechazada sin conservar cabecera ni detalles. Precio inválido rechazado. Alta y eliminación de empleado con su cuenta. Datos de salarios calculados por PostgreSQL. Consultas y cambios por cada pantalla. Los hashes y la conexión permanecen fuera de los listados.

## Resultado de la verificación

11 pruebas automatizadas aprobadas (incluyen un recorrido de 36 vistas). Navegador Chromium: alta de cliente, venta registrada y consulta de detalle; total comprobado en bitácora. Informe Word y PDF con 11 capturas incrustadas. La conexión definitiva de Supabase sigue pendiente; las pruebas utilizaron la copia local.

## Cierre sobre Supabase

Conexión de sesión y SSL verificada. PostgreSQL 17.11. Las 11 pruebas pasaron en Supabase (36 vistas), y la comparación de las 26 tablas confirmó que sus filas y contenido quedaron conservados. Capturas actualizadas mediante navegación sin registrar ventas nuevas. Informe final, guía de exposición y paquete de entrega preparados con la conexión privada excluida.

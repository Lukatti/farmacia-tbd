# Continuidad de fase 3 — 10 de noviembre de 2026

## Resultados confirmados por el usuario

Las capturas del editor SQL de Supabase muestran:

- Inspección: 11 empleados, 11 usuarios, 50 ventas, 124 detalles, 32 filas de stock y 32 de auditoría.
- Trigger de precios instalado.
- Instalación de los cuatro triggers de `06_triggers_stock.sql`.
- Prueba `06_prueba_stock.sql`: venta válida descuenta una unidad; stock insuficiente se rechaza sin descuento adicional; modificación y borrado de detalles vendidos se bloquean.

Estos resultados actualizan el estado de stock del informe anterior. Las bitácoras automáticas y los permisos efectivos siguen pendientes. La cantidad de registros de Auditoria no demuestra automatización.

## Siguiente comprobación

El usuario ejecutó `sql/06_prueba_stock_adicional.sql` y compartió una captura con ambos resultados correctos: producto sin inventario rechazado sin crear detalle, y cambio de sucursal bloqueado conservando la sucursal original. El script finaliza con ROLLBACK.

La prueba de concurrencia sigue pendiente y requiere dos conexiones independientes; dos pestañas del editor no garantizan esa condición.

## Decisiones pendientes para bitácoras

- Identidad del ejecutor: la conexión técnica del editor SQL no identifica al usuario de negocio. No inferirlo del empleado vendedor. Una identidad indicada manualmente sirve para una demostración controlada, pero no constituye autenticación.
- Ventas: registrar el total al cierre de la transacción o mediante una operación explícita de confirmación; no registrar el total incompleto de la cabecera.
- Conservar valores históricos de nombres, precios y stock. No reprocesar las ventas históricas ni descontar nuevamente sus existencias.

## Bitácoras: actualización posterior

El usuario aprobó el contexto explícito de usuario para demostración SQL. Compartió capturas de los triggers de precio y stock instalados y las seis pruebas de `07_prueba_bitacoras.sql` correctas. No equivale a autenticación ni a permisos efectivos.

Se prepararon `08_bitacora_ventas.sql` y `08_prueba_bitacora_ventas.sql`; pendientes de ejecutar en Supabase. El primero captura inmediatamente actor y fecha en Auditoria y completa el total con un trigger diferido. No agrega una FK Venta–Usuario. Las ventas nuevas requieren cabecera y detalles en una sola transacción y un usuario explícito. Se rechazan ventas vacías y detalles agregados después del cierre, incluso sobre ventas históricas, para evitar que el total registrado quede desactualizado. Los cambios posteriores de cabecera no forman parte de esta bitácora de creación; el JSON conserva su instantánea al cierre.

La prueba fuerza el trigger diferido con SET CONSTRAINTS antes de consultar y termina con ROLLBACK. Comprueba identidad original, total, movimiento auditado de stock y rechazos. Los scripts de stock anteriores necesitan indicar usuario dentro de BEGIN tras instalar el bloque 08. No hay PostgreSQL local disponible: no se afirma ejecución ni pruebas correctas de este bloque.

## Confirmación del bloque 08 e informe

El usuario compartió capturas de los tres triggers de ventas instalados y las cinco pruebas correctas. El informe principal se actualizó con los bloques 06–08, ocho capturas nuevas, anexos SQL y limitaciones. Los scripts 09 de bloqueo concurrente están preparados, pendientes de ejecución; no prueban todavía rechazo tras COMMIT ajeno.

## Bloqueo concurrente confirmado

El usuario compartió una captura de las dos ventanas de Supabase con A revertida y B bloqueada sin conservar venta. Evidencia guardada en evidencias/12_concurrencia_bloqueo.png e incorporada al informe. Se confirma bloqueo, no rechazo después de un COMMIT ajeno.

# Avance inicial — Fase 3

## Fuentes y estado

Revisión del documento `Trabajo_Farmacias_Fase2.docx.pdf`, del enunciado `Trabajo 3 - Practica Triggers y Bitacoras.pdf` y de la captura de correcciones. El repositorio solo contenía un README; todavía no se ha inspeccionado ni modificado la base de Supabase. Los hallazgos corresponden al SQL del PDF, que debe contrastarse con la base real.

## Correcciones del modelo

| Corrección recordada | Situación en fase 2 | Propuesta |
| --- | --- | --- |
| Quitar Venta–Usuario y usar Venta–Empleado | Venta tiene tanto `id_empleado` como `id_usuario_registro` | Conservar `id_empleado` y retirar el vínculo directo al usuario tras comprobar los registros existentes. La bitácora conservará al usuario que ejecutó la operación. |
| Quitar Empleado_Turno–Sucursal | La asignación tiene `id_sucursal` y el empleado también | Retirar la sucursal de la asignación según la revisión. Advertir en el documento que consultar la sucursal del empleado solo representa su asignación actual; si se necesita historial de traslados habrá que modelarlo explícitamente. Actualizar la consulta de turnos y su restricción de unicidad. |
| Todos los empleados tienen usuario | `usuario.id_empleado` es UNIQUE pero admite NULL; hay 11 empleados y 9 usuarios, incluido un administrador sin empleado | Modelar una relación 1:1 obligatoria. Completar y revisar las asociaciones. NOT NULL + UNIQUE + FK en Usuario obliga a que cada usuario tenga empleado, pero no garantiza por sí solo que todo empleado tenga usuario. Definir una validación diferida al cierre de la transacción o una estructura que garantice ambos sentidos. |
| Aumentar permisos | Solo existen Rol y Usuario; no hay catálogo de permisos ni reglas implementadas en el anexo | Proponer Permiso y Rol_Permiso, una matriz de operaciones por rol y mecanismos que realmente hagan cumplir esas operaciones. Confirmar el alcance exacto observado por el docente. |

La eliminación de vínculos debe justificarse con las reglas del negocio; un ciclo en un diagrama no implica por sí mismo una inconsistencia.

## Requisitos obligatorios de fase 3

1. Trigger que rechace detalles de venta sin existencias suficientes en la sucursal de la venta.
2. Trigger que descuente automáticamente el inventario al insertar un detalle.
3. Trigger que rechace un precio de venta de producto menor o igual que cero en INSERT y UPDATE. El CHECK actual permite cero y debe reforzarse también.
4. Bitácora automática de ventas: usuario, fecha/hora del registro, acción, venta y total.
5. Bitácora de cambios de precio: producto y nombre, precio anterior/nuevo, fecha/hora y usuario.
6. Bitácora de cambios de stock: sucursal, producto y nombre, cantidad anterior/nueva, fecha/hora y usuario cuando esté disponible.

## Decisiones que evitan nuevas inconsistencias

- Validación y descuento de stock deben coordinarse dentro de la misma transacción y bloquear la fila correspondiente para ventas simultáneas. Probar explícitamente este caso.
- Definir qué ocurre al modificar o eliminar detalles ya vendidos: ajustar/restituir stock o impedir esas operaciones. También impedir cambios de sucursal de una venta con detalles si no existe un procedimiento que traslade correctamente el movimiento.
- La cabecera de Venta se inserta antes que sus detalles. Un trigger inmediato sobre la cabecera no puede registrar el total final todavía. Elegir un registro diferido al cierre de la transacción o un flujo de confirmación de venta; no presentar un total cero como el total real.
- Empleado vendedor y usuario ejecutor son conceptos distintos. La bitácora debe identificar al actor de la sesión sin volver a introducir una FK Venta–Usuario. Una conexión compartida al editor SQL tampoco identifica automáticamente al empleado del negocio.
- Las bitácoras deben conservar el nombre y los valores históricos, incluso si luego se modifica el catálogo, y los roles operativos no deben poder alterarlas.
- Los datos del PDF ya tienen stock neto y auditoría cargada manualmente. No volver a ejecutar las ventas históricas con descuento automático sobre ese saldo. Separar la migración de una base existente de la carga desde cero.
- El script de fase 2 permite descuentos del 100 % y precio de detalle cero. La exigencia explícita de fase 3 es sobre el precio del producto; decidir aparte si siguen permitiéndose detalles gratuitos.

## Matriz inicial de permisos propuesta

Es una propuesta para revisar, no una interpretación confirmada de la observación del docente.

| Operación | Administrador | Encargado | Cajero |
| --- | --- | --- | --- |
| Administrar usuarios, roles y permisos | Sí | No | No |
| Consultar catálogo y precios | Sí | Sí | Sí |
| Cambiar precios | Sí | Pendiente de confirmar | No |
| Registrar ventas | Sí | Su sucursal | Su sucursal |
| Consultar stock | Todas | Su sucursal | Su sucursal |
| Ajustar stock con motivo | Sí | Su sucursal | No |
| Consultar bitácoras | Todas | Su sucursal, si se aprueba | No |
| Modificar o borrar bitácoras | No en el flujo operativo | No | No |

El catálogo de permisos no basta: los accesos se deben aplicar en PostgreSQL y/o en el mecanismo de acceso escogido. Distinguir roles de negocio de permisos de administración del proyecto Supabase.

## Orden de trabajo para el avance

1. Ejecutar `sql/00_inspeccion.sql` y guardar sus resultados; obtener también el script SQL original si está disponible.
2. Corregir modelo ER/lógico, datos faltantes de usuarios y dependencias del modelo físico.
3. Preparar migración sin pérdida de datos y carga reproducible desde cero por separado.
4. Implementar primero control/descuento de stock y validación de precio, con pruebas de aceptación y rechazo.
5. Incorporar las tres bitácoras, identidad del actor y total correcto de venta.
6. Implementar y demostrar permisos con un caso permitido y otro denegado.
7. Guardar capturas de resultados reales y actualizar el informe.

Para mañana, el objetivo recomendado es presentar el modelo corregido, la matriz de permisos y una demostración comprobada de venta válida, rechazo por falta de stock y precio inválido. Si el tiempo permite, añadir el cambio de precio con su bitácora. Esto es una meta propuesta, no funcionalidad implementada.

El enunciado fija presentación el 11 y 12 de noviembre, exige seis mecanismos, informe con modelos actualizados y capturas, datos coherentes y demostración completa en una sola laptop.

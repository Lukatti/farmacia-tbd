# Guía para completar los gráficos de la fase 3

En `informe_fase3.docx`, sustituir el recuadro de la sección 3.2 por el modelo ER y el de la sección 4.1 por el modelo físico. El modelo lógico escrito ya está en la sección 3.3. Usar como punto de partida el documento de fase 2 y los cambios enumerados en las secciones 3 y 4.

**ER:** representar entidades, relaciones y cardinalidades. Eliminar Venta–Usuario y Empleado_Turno–Sucursal. Mantener Venta–Empleado y Empleado–Sucursal. Empleado–Usuario es 1:1 obligatorio; Usuario–Auditoria admite una entrada sin usuario. No trazar FK de Auditoria a Venta, Producto o Stock: sus identificadores se guardan en texto y JSONB. Las tablas de respaldo no son entidades del negocio.

**Físico:** dibujar las 24 tablas, columnas, tipos y restricciones tomando los `CREATE TABLE` de `sql/fase3_estructura_corregida.sql`. Marcar PK compuestas de Stock, Detalle_Venta, Medicamento_Monodroga y Rol_Permiso. Anotar la FK inversa diferible Empleado.id_empleado → Usuario.id_empleado. Auditoria.id_usuario admite NULL; ventas y precios exigen actor mediante las funciones. El total de la venta está en la bitácora y en la vista de totales; no crear una columna total_venta en la tabla Venta.

La referencia de estructura no carga datos ni instala triggers. Para una instalación de demostración en una base vacía usar `sql/fase3_instalacion_completa.sql`. Usar una página horizontal o un anexo desplegable si el gráfico completo no se lee al imprimir en A4.

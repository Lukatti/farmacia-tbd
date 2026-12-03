-- Ejecutar completo después de 10_ajustar_al_enunciado.sql.
-- Comprueba la retirada de restricciones adicionales y revierte los datos de prueba.
BEGIN;
CREATE TEMP TABLE resultados_alcance (prueba text, resultado text) ON COMMIT DROP;
DO $$
DECLARE
    base record;
    actor integer;
    venta_prueba integer;
    sucursal_alternativa integer;
    total_registrado numeric;
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_trigger
        WHERE tgrelid IN ('farmacia.venta'::regclass, 'farmacia.detalle_venta'::regclass)
          AND tgname IN ('trg_proteger_detalle_vendido', 'trg_proteger_sucursal_venta',
                         'trg_comprobar_venta_abierta') AND NOT tgisinternal
    ) THEN
        RAISE EXCEPTION 'FALLO: siguen instalados triggers adicionales';
    END IF;
    IF EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'farmacia.producto'::regclass
          AND conname = 'ck_producto_precio_venta_positivo'
    ) THEN
        RAISE EXCEPTION 'FALLO: sigue instalado el CHECK adicional';
    END IF;
    INSERT INTO resultados_alcance VALUES ('Restricciones adicionales retiradas', 'Correcto');

    SELECT id_usuario INTO STRICT actor FROM farmacia.usuario ORDER BY id_usuario LIMIT 1;
    PERFORM farmacia.establecer_usuario_auditoria(actor);
    SELECT s.*, p.precio_venta_prod, e.id_empleado INTO STRICT base
    FROM farmacia.stock s JOIN farmacia.producto p USING (codigo_producto)
    JOIN farmacia.empleado e ON e.id_sucursal = s.id_sucursal
    WHERE s.cantidad_stock >= 1
    ORDER BY s.id_sucursal, s.codigo_producto, e.id_empleado LIMIT 1;

    INSERT INTO farmacia.venta (fecha_venta, id_sucursal, id_empleado)
    VALUES (CURRENT_TIMESTAMP AT TIME ZONE 'America/La_Paz', base.id_sucursal, base.id_empleado)
    RETURNING id_venta INTO venta_prueba;
    SET CONSTRAINTS farmacia.trg_finalizar_bitacora_venta IMMEDIATE;
    SELECT (valores_despues_aud->>'total')::numeric INTO STRICT total_registrado
    FROM farmacia.auditoria WHERE entidad_aud = 'venta'
      AND clave_registro_aud = venta_prueba::text;
    IF total_registrado IS DISTINCT FROM 0 THEN
        RAISE EXCEPTION 'FALLO: la venta sin detalles no quedó registrada con total cero';
    END IF;
    INSERT INTO resultados_alcance VALUES ('Cabecera sin detalles permitida', 'Correcto');

    INSERT INTO farmacia.detalle_venta (id_venta, codigo_producto, cantidad_det, precio_venta_det)
    VALUES (venta_prueba, base.codigo_producto, 1, base.precio_venta_prod);
    SELECT (valores_despues_aud->>'total')::numeric INTO STRICT total_registrado
    FROM farmacia.auditoria WHERE entidad_aud = 'venta'
      AND clave_registro_aud = venta_prueba::text;
    IF total_registrado IS DISTINCT FROM base.precio_venta_prod THEN
        RAISE EXCEPTION 'FALLO: el total no incorporó el detalle posterior';
    END IF;
    INSERT INTO resultados_alcance VALUES ('Agregar detalle después de registrar la cabecera permitido', 'Correcto');

    UPDATE farmacia.detalle_venta SET precio_venta_det = precio_venta_det + 1
    WHERE id_venta = venta_prueba AND codigo_producto = base.codigo_producto;
    IF NOT FOUND THEN RAISE EXCEPTION 'FALLO: no se actualizó el detalle'; END IF;
    INSERT INTO resultados_alcance VALUES ('Modificar detalle permitido', 'Correcto');

    SELECT id_sucursal INTO STRICT sucursal_alternativa FROM farmacia.sucursal
    WHERE id_sucursal <> base.id_sucursal ORDER BY id_sucursal LIMIT 1;
    UPDATE farmacia.venta SET id_sucursal = sucursal_alternativa WHERE id_venta = venta_prueba;
    IF NOT FOUND THEN RAISE EXCEPTION 'FALLO: no se actualizó la sucursal'; END IF;
    INSERT INTO resultados_alcance VALUES ('Cambiar sucursal permitido', 'Correcto');

    DELETE FROM farmacia.detalle_venta WHERE id_venta = venta_prueba;
    IF NOT FOUND THEN RAISE EXCEPTION 'FALLO: no se borró el detalle'; END IF;
    INSERT INTO resultados_alcance VALUES ('Borrar detalle permitido', 'Correcto');
END;
$$;
SELECT * FROM resultados_alcance;
ROLLBACK;

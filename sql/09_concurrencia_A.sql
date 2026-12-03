-- VENTANA A: ejecutar completo y lanzar B en otra ventana durante los 30 segundos.
-- Mantiene una venta sin confirmar; revierte todos sus cambios al terminar.
BEGIN;
SET LOCAL statement_timeout = '50s';
DO $$
DECLARE
    base record;
    venta_prueba integer;
    actor integer;
BEGIN
    SELECT id_usuario INTO STRICT actor FROM farmacia.usuario ORDER BY id_usuario LIMIT 1;
    PERFORM farmacia.establecer_usuario_auditoria(actor);
    SELECT s.*, p.precio_venta_prod, e.id_empleado INTO STRICT base
    FROM farmacia.stock s
    JOIN farmacia.producto p USING (codigo_producto)
    JOIN farmacia.empleado e ON e.id_sucursal = s.id_sucursal
    WHERE s.cantidad_stock > 0
    ORDER BY s.id_sucursal, s.codigo_producto, e.id_empleado LIMIT 1;

    INSERT INTO farmacia.venta (fecha_venta, id_sucursal, id_empleado)
    VALUES (CURRENT_TIMESTAMP AT TIME ZONE 'America/La_Paz', base.id_sucursal, base.id_empleado)
    RETURNING id_venta INTO venta_prueba;
    INSERT INTO farmacia.detalle_venta (id_venta, codigo_producto, cantidad_det, precio_venta_det)
    VALUES (venta_prueba, base.codigo_producto, base.cantidad_stock, base.precio_venta_prod);

    -- El trigger ya descontó y bloqueó el stock; otra sesión no ve ese saldo
    -- hasta COMMIT, pero no puede modificar la fila mientras exista el bloqueo.
    PERFORM pg_sleep(30);
END;
$$;
ROLLBACK;
SELECT 'Ventana A finalizada: venta y descuento revertidos' AS resultado;

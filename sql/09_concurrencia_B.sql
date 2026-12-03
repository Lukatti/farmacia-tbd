-- VENTANA B: ejecutar completo mientras A está en sus 30 segundos de espera.
-- Requiere otra conexión a LA MISMA base, sin otras pruebas en ejecución.
BEGIN;
SET LOCAL lock_timeout = '2s';
SET LOCAL statement_timeout = '15s';
DO $$
DECLARE
    base record;
    venta_prueba integer;
    actor integer;
    mensaje text;
BEGIN
    SELECT id_usuario INTO STRICT actor FROM farmacia.usuario ORDER BY id_usuario LIMIT 1;
    PERFORM farmacia.establecer_usuario_auditoria(actor);
    -- Misma selección determinista que A. La lectura sin bloqueo ve el saldo
    -- confirmado anterior, incluso cuando A lo descontó sin confirmar.
    SELECT s.*, p.precio_venta_prod, e.id_empleado INTO STRICT base
    FROM farmacia.stock s
    JOIN farmacia.producto p USING (codigo_producto)
    JOIN farmacia.empleado e ON e.id_sucursal = s.id_sucursal
    WHERE s.cantidad_stock > 0
    ORDER BY s.id_sucursal, s.codigo_producto, e.id_empleado LIMIT 1;

    BEGIN
        INSERT INTO farmacia.venta (fecha_venta, id_sucursal, id_empleado)
        VALUES (CURRENT_TIMESTAMP AT TIME ZONE 'America/La_Paz', base.id_sucursal, base.id_empleado)
        RETURNING id_venta INTO venta_prueba;
        INSERT INTO farmacia.detalle_venta (id_venta, codigo_producto, cantidad_det, precio_venta_det)
        VALUES (venta_prueba, base.codigo_producto, 1, base.precio_venta_prod);
        RAISE EXCEPTION 'PRUEBA NO CONFIRMADA: no hubo bloqueo; ejecute B mientras A sigue esperando';
    EXCEPTION WHEN lock_not_available THEN
        GET STACKED DIAGNOSTICS mensaje = MESSAGE_TEXT;
        IF mensaje NOT LIKE '%lock timeout%' THEN RAISE; END IF;
    END;
    IF EXISTS (SELECT 1 FROM farmacia.venta WHERE id_venta = venta_prueba) THEN
        RAISE EXCEPTION 'FALLO: quedó una venta del intento bloqueado';
    END IF;
END;
$$;
SELECT 'Correcto: segundo intento bloqueado; no se conservó su venta' AS resultado;
ROLLBACK;

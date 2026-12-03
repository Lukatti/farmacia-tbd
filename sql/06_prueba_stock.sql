-- Ejecutar completo después de instalar 06_triggers_stock.sql.
-- Revierte ventas, detalles y stock de prueba. Las secuencias pueden avanzar.
BEGIN;

CREATE TEMP TABLE resultado_prueba_stock (
    prueba text, resultado text
) ON COMMIT DROP;

DO $$
DECLARE
    base record;
    venta_prueba integer;
    saldo integer;
BEGIN
    SELECT s.id_sucursal, s.codigo_producto, s.cantidad_stock,
           p.precio_venta_prod, e.id_empleado
    INTO STRICT base
    FROM farmacia.stock s
    JOIN farmacia.producto p USING (codigo_producto)
    JOIN farmacia.empleado e ON e.id_sucursal = s.id_sucursal
    WHERE s.cantidad_stock BETWEEN 1 AND 2147483646
    ORDER BY s.id_sucursal, s.codigo_producto, e.id_empleado
    LIMIT 1
    FOR UPDATE OF s;

    INSERT INTO farmacia.venta (fecha_venta, id_sucursal, id_empleado)
    VALUES (CURRENT_TIMESTAMP AT TIME ZONE 'America/La_Paz', base.id_sucursal, base.id_empleado)
    RETURNING id_venta INTO venta_prueba;

    INSERT INTO farmacia.detalle_venta
        (id_venta, codigo_producto, cantidad_det, precio_venta_det)
    VALUES (venta_prueba, base.codigo_producto, 1, base.precio_venta_prod);

    SELECT cantidad_stock INTO saldo FROM farmacia.stock
    WHERE id_sucursal = base.id_sucursal AND codigo_producto = base.codigo_producto;
    IF saldo <> base.cantidad_stock - 1 THEN
        RAISE EXCEPTION 'FALLO: el descuento de stock no coincide';
    END IF;
    INSERT INTO resultado_prueba_stock VALUES ('Venta válida', 'Correcto: descontó exactamente una unidad');

    BEGIN
        INSERT INTO farmacia.detalle_venta
            (id_venta, codigo_producto, cantidad_det, precio_venta_det)
        VALUES (venta_prueba, base.codigo_producto, base.cantidad_stock + 1, base.precio_venta_prod);
        RAISE EXCEPTION 'FALLO: se aceptó una venta sin existencias suficientes';
    EXCEPTION WHEN check_violation THEN
        IF SQLERRM NOT LIKE 'Stock insuficiente:%' THEN RAISE; END IF;
    END;

    SELECT cantidad_stock INTO saldo FROM farmacia.stock
    WHERE id_sucursal = base.id_sucursal AND codigo_producto = base.codigo_producto;
    IF saldo <> base.cantidad_stock - 1 THEN
        RAISE EXCEPTION 'FALLO: el intento rechazado alteró el stock';
    END IF;
    INSERT INTO resultado_prueba_stock VALUES ('Stock insuficiente', 'Correcto: rechazado sin descuento adicional');

END;
$$;

SELECT * FROM resultado_prueba_stock;
ROLLBACK;

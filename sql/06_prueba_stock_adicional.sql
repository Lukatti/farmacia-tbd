-- Ejecutar completo después de 06_prueba_stock.sql.
-- Comprueba producto sin inventario y revierte todos los cambios.
BEGIN;

CREATE TEMP TABLE resultado_stock_adicional (
    prueba text, resultado text
) ON COMMIT DROP;

DO $$
DECLARE
    base record;
    venta_prueba integer;
BEGIN
    SELECT s.id_sucursal, s.codigo_producto, p.precio_venta_prod, e.id_empleado
    INTO STRICT base
    FROM farmacia.stock s
    JOIN farmacia.producto p USING (codigo_producto)
    JOIN farmacia.empleado e ON e.id_sucursal = s.id_sucursal
    WHERE s.cantidad_stock > 0
    ORDER BY s.id_sucursal, s.codigo_producto, e.id_empleado
    LIMIT 1;

    INSERT INTO farmacia.venta (fecha_venta, id_sucursal, id_empleado)
    VALUES (CURRENT_TIMESTAMP AT TIME ZONE 'America/La_Paz',
            base.id_sucursal, base.id_empleado)
    RETURNING id_venta INTO venta_prueba;

    -- Se retira temporalmente la fila de inventario para probar su ausencia.
    -- El subbloque revierte también el DELETE al capturar el rechazo esperado.
    BEGIN
        DELETE FROM farmacia.stock
        WHERE id_sucursal = base.id_sucursal
          AND codigo_producto = base.codigo_producto;

        INSERT INTO farmacia.detalle_venta
            (id_venta, codigo_producto, cantidad_det, precio_venta_det)
        VALUES (venta_prueba, base.codigo_producto, 1, base.precio_venta_prod);
        RAISE EXCEPTION 'FALLO: se aceptó un producto sin fila de inventario';
    EXCEPTION WHEN check_violation THEN
        IF SQLERRM NOT LIKE 'No existe inventario del producto %' THEN
            RAISE;
        END IF;
    END;

    IF EXISTS (SELECT 1 FROM farmacia.detalle_venta WHERE id_venta = venta_prueba) THEN
        RAISE EXCEPTION 'FALLO: quedó un detalle del intento rechazado';
    END IF;
    INSERT INTO resultado_stock_adicional VALUES
        ('Producto sin inventario', 'Correcto: rechazado sin crear detalle');

END;
$$;

SELECT * FROM resultado_stock_adicional;
ROLLBACK;

-- Ejecutar después de 05_trigger_precio.sql.
-- Prueba INSERT y UPDATE inválidos y un precio válido. Revierte los cambios.
BEGIN;

DO $$
DECLARE
    producto_base farmacia.producto%ROWTYPE;
BEGIN
    SELECT * INTO STRICT producto_base
    FROM farmacia.producto WHERE codigo_producto = 'P001';

    BEGIN
        UPDATE farmacia.producto SET precio_venta_prod = 0
        WHERE codigo_producto = producto_base.codigo_producto;
        RAISE EXCEPTION 'FALLO: se aceptó un precio cero';
    EXCEPTION WHEN check_violation THEN
        IF SQLERRM NOT LIKE 'El precio de venta debe ser mayor que cero.%' THEN
            RAISE;
        END IF;
    END;

    BEGIN
        UPDATE farmacia.producto SET precio_venta_prod = -1
        WHERE codigo_producto = producto_base.codigo_producto;
        RAISE EXCEPTION 'FALLO: se aceptó un precio negativo';
    EXCEPTION WHEN check_violation THEN
        IF SQLERRM NOT LIKE 'El precio de venta debe ser mayor que cero.%' THEN
            RAISE;
        END IF;
    END;

    BEGIN
        INSERT INTO farmacia.producto (
            codigo_producto, nombre_prod, presentacion_prod,
            precio_compra_prod, precio_venta_prod, id_categoria
        ) VALUES (
            'TEST_PRECIO_F3', 'Prueba temporal', 'Prueba', 1, 0,
            producto_base.id_categoria
        );
        RAISE EXCEPTION 'FALLO: se insertó un producto con precio cero';
    EXCEPTION WHEN check_violation THEN
        IF SQLERRM NOT LIKE 'El precio de venta debe ser mayor que cero.%' THEN
            RAISE;
        END IF;
    END;

    UPDATE farmacia.producto SET precio_venta_prod = 25.50
    WHERE codigo_producto = producto_base.codigo_producto;

    IF NOT EXISTS (
        SELECT 1 FROM farmacia.producto
        WHERE codigo_producto = producto_base.codigo_producto
          AND precio_venta_prod = 25.50
    ) THEN
        RAISE EXCEPTION 'FALLO: no se guardó el precio válido';
    END IF;
END;
$$;

SELECT 'Correcto: UPDATE cero y negativo rechazados, INSERT cero rechazado y precio positivo aceptado' AS resultado;

ROLLBACK;

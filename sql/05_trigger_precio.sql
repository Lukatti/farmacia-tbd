-- Ejecutar completo. No modifica precios existentes.
BEGIN;

CREATE OR REPLACE FUNCTION farmacia.validar_precio_producto()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog
AS $$
BEGIN
    IF NEW.precio_venta_prod IS NULL THEN
        RAISE EXCEPTION 'El precio de venta del producto es obligatorio'
            USING ERRCODE = '23502';
    END IF;
    IF NEW.precio_venta_prod <= 0 THEN
        RAISE EXCEPTION 'El precio de venta debe ser mayor que cero. Valor recibido: %',
            NEW.precio_venta_prod
            USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_validar_precio_producto
BEFORE INSERT OR UPDATE OF precio_venta_prod ON farmacia.producto
FOR EACH ROW EXECUTE FUNCTION farmacia.validar_precio_producto();

COMMIT;

SELECT tgname AS trigger, pg_get_triggerdef(oid) AS definicion
FROM pg_trigger
WHERE tgrelid = 'farmacia.producto'::regclass
  AND tgname = 'trg_validar_precio_producto';

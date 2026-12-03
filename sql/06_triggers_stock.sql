-- Instalar una sola vez. No reprocesa ventas históricas.
BEGIN;

CREATE FUNCTION farmacia.validar_stock_venta()
RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog AS $$
DECLARE
    sucursal integer;
    disponible integer;
BEGIN
    IF NEW.cantidad_det IS NULL OR NEW.cantidad_det <= 0 THEN
        RAISE EXCEPTION 'La cantidad vendida debe ser mayor que cero'
            USING ERRCODE = '23514';
    END IF;

    -- Coordina inserciones de detalles con modificaciones de la cabecera.
    SELECT id_sucursal INTO sucursal FROM farmacia.venta
    WHERE id_venta = NEW.id_venta FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'No existe la venta %', NEW.id_venta USING ERRCODE = '23503';
    END IF;

    -- Este bloqueo se conserva hasta COMMIT o ROLLBACK.
    SELECT cantidad_stock INTO disponible FROM farmacia.stock
    WHERE id_sucursal = sucursal AND codigo_producto = NEW.codigo_producto
    FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'No existe inventario del producto % en la sucursal %',
            NEW.codigo_producto, sucursal USING ERRCODE = '23514';
    END IF;
    IF NEW.cantidad_det > disponible THEN
        RAISE EXCEPTION 'Stock insuficiente: producto %, sucursal %, disponible %, solicitado %',
            NEW.codigo_producto, sucursal, disponible, NEW.cantidad_det
            USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_validar_stock_venta
BEFORE INSERT ON farmacia.detalle_venta
FOR EACH ROW EXECUTE FUNCTION farmacia.validar_stock_venta();

CREATE FUNCTION farmacia.descontar_stock_venta()
RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog AS $$
BEGIN
    UPDATE farmacia.stock s
    SET cantidad_stock = s.cantidad_stock - NEW.cantidad_det
    FROM farmacia.venta v
    WHERE v.id_venta = NEW.id_venta
      AND s.id_sucursal = v.id_sucursal
      AND s.codigo_producto = NEW.codigo_producto
      AND s.cantidad_stock >= NEW.cantidad_det;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'No se pudo descontar el inventario de la venta %', NEW.id_venta
            USING ERRCODE = '23514';
    END IF;
    -- Completa el total de la venta auditada con cada detalle insertado.
    UPDATE farmacia.auditoria a
    SET valores_despues_aud = jsonb_set(
        a.valores_despues_aud, '{total}',
        to_jsonb((SELECT coalesce(sum(d.cantidad_det::numeric * d.precio_venta_det), 0)
                  FROM farmacia.detalle_venta d WHERE d.id_venta = NEW.id_venta)))
    WHERE a.entidad_aud = 'venta' AND a.operacion_aud = 'INSERT'
      AND a.clave_registro_aud = NEW.id_venta::text;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_descontar_stock_venta
AFTER INSERT ON farmacia.detalle_venta
FOR EACH ROW EXECUTE FUNCTION farmacia.descontar_stock_venta();

COMMIT;

SELECT c.relname AS tabla, t.tgname AS trigger
FROM pg_trigger t
JOIN pg_class c ON c.oid = t.tgrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'farmacia' AND NOT t.tgisinternal
  AND c.relname IN ('venta', 'detalle_venta')
ORDER BY c.relname, t.tgname;

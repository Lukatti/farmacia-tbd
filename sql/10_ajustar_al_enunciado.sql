-- Ejecutar completo sobre la base ya preparada de Supabase.
-- Retira las restricciones adicionales de fase 3. Conserva tablas y registros.
BEGIN;

DROP TRIGGER IF EXISTS trg_proteger_detalle_vendido ON farmacia.detalle_venta;
DROP TRIGGER IF EXISTS trg_proteger_sucursal_venta ON farmacia.venta;
DROP TRIGGER IF EXISTS trg_comprobar_venta_abierta ON farmacia.detalle_venta;

DROP FUNCTION IF EXISTS farmacia.proteger_detalle_vendido();
DROP FUNCTION IF EXISTS farmacia.proteger_sucursal_venta();
DROP FUNCTION IF EXISTS farmacia.comprobar_venta_abierta();

ALTER TABLE farmacia.producto
DROP CONSTRAINT IF EXISTS ck_producto_precio_venta_positivo;

CREATE OR REPLACE FUNCTION farmacia.finalizar_bitacora_venta()
RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog AS $$
DECLARE
    venta_id integer := (NEW.valores_despues_aud->>'id_venta')::integer;
    total_venta numeric;
    detalles bigint;
    cabecera jsonb;
BEGIN
    -- Lee el estado actual: el evento conserva una copia de la fila inicial.
    IF NOT EXISTS (
        SELECT 1 FROM farmacia.auditoria
        WHERE id_auditoria = NEW.id_auditoria
          AND valores_despues_aud->>'estado_bitacora' = 'PENDIENTE'
    ) THEN
        RETURN NULL;
    END IF;

    SELECT to_jsonb(v) INTO cabecera FROM farmacia.venta v
    WHERE v.id_venta = venta_id FOR UPDATE;
    cabecera := coalesce(cabecera, NEW.valores_despues_aud);

    -- Usa los precios historicos del detalle, nunca el precio actual del catalogo.
    SELECT count(*), coalesce(sum(cantidad_det::numeric * precio_venta_det), 0)
    INTO detalles, total_venta
    FROM farmacia.detalle_venta WHERE id_venta = venta_id;

    UPDATE farmacia.auditoria
    SET valores_despues_aud = cabecera || jsonb_build_object(
            'estado_bitacora', 'FINALIZADA',
            'transaccion_registro', NEW.valores_despues_aud->>'transaccion_registro',
            'total', total_venta, 'cantidad_detalles', detalles)
    WHERE id_auditoria = NEW.id_auditoria;
    -- Conserva el usuario y la fecha/hora capturados al insertar la cabecera.
    RETURN NULL;
END;
$$;

DROP TRIGGER IF EXISTS trg_auditar_stock ON farmacia.stock;

CREATE OR REPLACE FUNCTION farmacia.auditar_stock()
RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog AS $$
DECLARE
    nombre_anterior text;
    nombre_nuevo text;
BEGIN
    SELECT nombre_prod INTO nombre_anterior FROM farmacia.producto
    WHERE codigo_producto = OLD.codigo_producto;
    SELECT nombre_prod INTO nombre_nuevo FROM farmacia.producto
    WHERE codigo_producto = NEW.codigo_producto;

    INSERT INTO farmacia.auditoria (
        id_usuario, fecha_hora_aud, operacion_aud, entidad_aud,
        clave_registro_aud, valores_antes_aud, valores_despues_aud
    ) VALUES (
        farmacia.usuario_auditoria(false), clock_timestamp(), 'UPDATE', 'stock',
        NEW.id_sucursal::text || ':' || NEW.codigo_producto,
        to_jsonb(OLD) || jsonb_build_object('nombre_prod', nombre_anterior),
        to_jsonb(NEW) || jsonb_build_object('nombre_prod', nombre_nuevo)
    );
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_auditar_stock
AFTER UPDATE OF cantidad_stock ON farmacia.stock
FOR EACH ROW WHEN (OLD.cantidad_stock IS DISTINCT FROM NEW.cantidad_stock)
EXECUTE FUNCTION farmacia.auditar_stock();

CREATE OR REPLACE FUNCTION farmacia.descontar_stock_venta()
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

COMMIT;

SELECT c.relname AS tabla, t.tgname AS trigger
FROM pg_trigger t JOIN pg_class c ON c.oid = t.tgrelid
WHERE c.relnamespace = 'farmacia'::regnamespace AND NOT t.tgisinternal
ORDER BY c.relname, t.tgname;

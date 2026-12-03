-- Instalar una sola vez, despues de 07_bitacoras_precio_stock.sql.
-- Solo audita ventas nuevas; no reprocesa el historial.
-- Captura la nueva venta; el descuento de stock completa el total con cada detalle.
BEGIN;

CREATE FUNCTION farmacia.iniciar_bitacora_venta()
RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog AS $$
BEGIN
    INSERT INTO farmacia.auditoria (
        id_usuario, fecha_hora_aud, operacion_aud, entidad_aud,
        clave_registro_aud, valores_antes_aud, valores_despues_aud
    ) VALUES (
        farmacia.usuario_auditoria(true), clock_timestamp(), 'INSERT', 'venta',
        NEW.id_venta::text, NULL,
        to_jsonb(NEW) || jsonb_build_object(
            'estado_bitacora', 'PENDIENTE',
            'transaccion_registro', txid_current()::text,
            'total', NULL)
    );
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_iniciar_bitacora_venta
AFTER INSERT ON farmacia.venta
FOR EACH ROW EXECUTE FUNCTION farmacia.iniciar_bitacora_venta();

CREATE FUNCTION farmacia.finalizar_bitacora_venta()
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

CREATE CONSTRAINT TRIGGER trg_finalizar_bitacora_venta
AFTER INSERT ON farmacia.auditoria
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW
WHEN (NEW.entidad_aud = 'venta'
      AND NEW.valores_despues_aud->>'estado_bitacora' = 'PENDIENTE')
EXECUTE FUNCTION farmacia.finalizar_bitacora_venta();

COMMIT;

SELECT c.relname AS tabla, t.tgname AS trigger
FROM pg_trigger t JOIN pg_class c ON c.oid = t.tgrelid
WHERE t.tgname IN ('trg_iniciar_bitacora_venta',
    'trg_finalizar_bitacora_venta')
  AND c.relnamespace = 'farmacia'::regnamespace
ORDER BY c.relname, t.tgname;

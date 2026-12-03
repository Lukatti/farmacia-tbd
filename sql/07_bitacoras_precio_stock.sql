-- Instalar una sola vez. No modifica ni reprocesa operaciones históricas.
-- Contexto explícito para demostración SQL; NO autentica ni aplica permisos.
-- Las cuentas INACTIVAS pueden identificarse aquí, sin activarlas.
BEGIN;

ALTER TABLE farmacia.auditoria ALTER COLUMN id_usuario DROP NOT NULL;

CREATE FUNCTION farmacia.establecer_usuario_auditoria(p_id_usuario integer)
RETURNS void LANGUAGE plpgsql SET search_path = pg_catalog AS $$
BEGIN
    IF p_id_usuario IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM farmacia.usuario WHERE id_usuario = p_id_usuario
    ) THEN
        RAISE EXCEPTION 'No existe el usuario %', p_id_usuario USING ERRCODE = '23503';
    END IF;
    PERFORM set_config('farmacia.id_usuario', coalesce(p_id_usuario::text, ''), true);
END;
$$;

CREATE FUNCTION farmacia.usuario_auditoria(p_obligatorio boolean DEFAULT true)
RETURNS integer LANGUAGE plpgsql SET search_path = pg_catalog AS $$
DECLARE
    valor text := nullif(current_setting('farmacia.id_usuario', true), '');
    actor integer;
BEGIN
    IF valor IS NULL THEN
        IF p_obligatorio THEN
            RAISE EXCEPTION 'Indique el usuario con farmacia.establecer_usuario_auditoria dentro de la transaccion'
                USING ERRCODE = '28000';
        END IF;
        RETURN NULL;
    END IF;
    BEGIN
        actor := valor::integer;
    EXCEPTION WHEN invalid_text_representation OR numeric_value_out_of_range THEN
        RAISE EXCEPTION 'Identificador de usuario invalido' USING ERRCODE = '28000';
    END;
    IF NOT EXISTS (SELECT 1 FROM farmacia.usuario WHERE id_usuario = actor) THEN
        RAISE EXCEPTION 'No existe el usuario %', actor USING ERRCODE = '23503';
    END IF;
    RETURN actor;
END;
$$;

CREATE FUNCTION farmacia.auditar_precio_producto()
RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog AS $$
BEGIN
    INSERT INTO farmacia.auditoria (
        id_usuario, fecha_hora_aud, operacion_aud, entidad_aud,
        clave_registro_aud, valores_antes_aud, valores_despues_aud
    ) VALUES (
        farmacia.usuario_auditoria(true), clock_timestamp(), 'UPDATE', 'producto',
        NEW.codigo_producto,
        jsonb_build_object('codigo_producto', OLD.codigo_producto,
            'nombre_prod', OLD.nombre_prod, 'precio_venta_prod', OLD.precio_venta_prod),
        jsonb_build_object('codigo_producto', NEW.codigo_producto,
            'nombre_prod', NEW.nombre_prod, 'precio_venta_prod', NEW.precio_venta_prod)
    );
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_auditar_precio_producto
AFTER UPDATE ON farmacia.producto
FOR EACH ROW WHEN (OLD.precio_venta_prod IS DISTINCT FROM NEW.precio_venta_prod)
EXECUTE FUNCTION farmacia.auditar_precio_producto();

CREATE FUNCTION farmacia.auditar_stock()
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

COMMIT;

SELECT c.relname AS tabla, t.tgname AS trigger
FROM pg_trigger t JOIN pg_class c ON c.oid = t.tgrelid
WHERE t.tgrelid IN ('farmacia.producto'::regclass, 'farmacia.stock'::regclass)
  AND t.tgname IN ('trg_auditar_precio_producto', 'trg_auditar_stock')
ORDER BY c.relname;

-- Ejemplo de uso (ejecutar las tres sentencias en un mismo bloque):
-- BEGIN;
-- SELECT farmacia.establecer_usuario_auditoria(1);
-- UPDATE farmacia.producto SET precio_venta_prod = 10 WHERE codigo_producto = 'P001';
-- COMMIT;

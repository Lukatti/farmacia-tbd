-- Registro del bloque ya ejecutado y confirmado: 50 ventas antes y después.
-- NO volver a ejecutarlo sobre la base corregida.
BEGIN;
CREATE TABLE farmacia.respaldo_venta_antes_correccion AS
SELECT * FROM farmacia.venta;
ALTER TABLE farmacia.venta DROP COLUMN id_usuario_registro RESTRICT;
SELECT
    (SELECT count(*) FROM farmacia.respaldo_venta_antes_correccion) AS ventas_antes,
    (SELECT count(*) FROM farmacia.venta) AS ventas_despues;
COMMIT;

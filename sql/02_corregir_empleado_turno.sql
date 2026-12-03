-- Registro del bloque ya ejecutado y confirmado: 10 asignaciones antes y después.
-- NO volver a ejecutarlo sobre la base corregida.
BEGIN;
CREATE TABLE farmacia.respaldo_empleado_turno_antes_correccion AS
SELECT * FROM farmacia.empleado_turno;
ALTER TABLE farmacia.empleado_turno DROP CONSTRAINT uq_empleado_turno;
ALTER TABLE farmacia.empleado_turno DROP COLUMN id_sucursal RESTRICT;
ALTER TABLE farmacia.empleado_turno
ADD CONSTRAINT uq_empleado_turno UNIQUE
    (id_empleado, id_turno, fecha_inicio_et, fecha_fin_et);
COMMENT ON TABLE farmacia.empleado_turno IS
'Asignaciones de turnos. La sucursal se consulta mediante empleado; no conserva historial de traslados.';
SELECT
    (SELECT count(*) FROM farmacia.respaldo_empleado_turno_antes_correccion) AS asignaciones_antes,
    (SELECT count(*) FROM farmacia.empleado_turno) AS asignaciones_despues;
COMMIT;

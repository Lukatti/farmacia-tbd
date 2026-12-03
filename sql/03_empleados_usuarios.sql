-- Ejecutar completo una sola vez. Cuentas de demostración inactivas.
BEGIN;

UPDATE farmacia.usuario
SET id_empleado = 1
WHERE id_usuario = 1 AND nombre_usuario = 'admin_demo'
  AND id_empleado IS NULL;

INSERT INTO farmacia.rol (nombre_rol, desc_rol)
VALUES ('Farmaceutico', 'Consulta de productos e inventario; permisos por implementar')
ON CONFLICT (nombre_rol) DO NOTHING;

INSERT INTO farmacia.usuario
    (nombre_usuario, contrasena_hash, estado_usuario, id_empleado, id_rol)
SELECT datos.nombre_usuario, datos.hash, 'INACTIVO', datos.id_empleado, r.id_rol
FROM (VALUES
    ('carlos_mendoza_demo', 'pbkdf2_sha256$260000$304731c9e36f133cb7469ca593330a3a$dy6cmO5yXp9dLqRNDNc7d7s46+rxnhzgGSZCj/VA390=', 2),
    ('beatriz_salinas_demo', 'pbkdf2_sha256$260000$1ddf01ce038b7556ca2462740dd18e8e$wgx2/0yg3x+od7KPayM3OiLDzGfVHGWgKq2sJXe6UK8=', 3)
) AS datos(nombre_usuario, hash, id_empleado)
CROSS JOIN farmacia.rol r
WHERE r.nombre_rol = 'Farmaceutico';

-- UNIQUE existente impide dos usuarios para un mismo empleado.
-- NOT NULL obliga a que cada usuario tenga empleado.
ALTER TABLE farmacia.usuario
    ALTER COLUMN id_empleado SET NOT NULL;

-- La FK inversa obliga a que cada empleado tenga usuario.
-- Se comprueba al COMMIT: permite crear empleado y usuario en una transacción.
ALTER TABLE farmacia.empleado
    ADD CONSTRAINT empleado_debe_tener_usuario_fk
    FOREIGN KEY (id_empleado)
    REFERENCES farmacia.usuario (id_empleado)
    DEFERRABLE INITIALLY DEFERRED;

COMMIT;

SELECT e.id_empleado, e.nombre_emp, u.nombre_usuario,
       u.estado_usuario, r.nombre_rol
FROM farmacia.empleado e
JOIN farmacia.usuario u ON u.id_empleado = e.id_empleado
JOIN farmacia.rol r ON r.id_rol = u.id_rol
ORDER BY e.id_empleado;

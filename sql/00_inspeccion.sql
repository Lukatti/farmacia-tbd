-- Inspección de solo lectura. Ejecutar en la base actual y conservar los resultados.
-- No devuelve contraseñas ni hashes de usuarios.
BEGIN READ ONLY;

SELECT table_schema, table_name, column_name, data_type, is_nullable,
       column_default, is_identity
FROM information_schema.columns
WHERE table_schema = 'farmacia'
ORDER BY table_name, ordinal_position;

SELECT c.relname AS tabla, con.conname AS restriccion,
       pg_catalog.pg_get_constraintdef(con.oid) AS definicion
FROM pg_catalog.pg_constraint con
JOIN pg_catalog.pg_class c ON c.oid = con.conrelid
JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'farmacia'
ORDER BY c.relname, con.conname;

SELECT c.relname AS tabla, t.tgname AS trigger,
       pg_catalog.pg_get_triggerdef(t.oid) AS definicion
FROM pg_catalog.pg_trigger t
JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid
JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'farmacia' AND NOT t.tgisinternal
ORDER BY c.relname, t.tgname;

SELECT c.relname AS tabla, c.relrowsecurity AS rls_activo,
       c.relforcerowsecurity AS rls_forzado
FROM pg_catalog.pg_class c
JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'farmacia' AND c.relkind = 'r'
ORDER BY c.relname;

SELECT schemaname, tablename, policyname, roles, cmd, qual, with_check
FROM pg_catalog.pg_policies WHERE schemaname = 'farmacia'
ORDER BY tablename, policyname;

SELECT grantee, table_name, privilege_type
FROM information_schema.table_privileges
WHERE table_schema = 'farmacia'
ORDER BY grantee, table_name, privilege_type;

-- Estas consultas usan los nombres de tablas/columnas del anexo de fase 2.
SELECT e.id_empleado, count(u.id_usuario) AS cantidad_usuarios
FROM farmacia.empleado e
LEFT JOIN farmacia.usuario u ON u.id_empleado = e.id_empleado
GROUP BY e.id_empleado
HAVING count(u.id_usuario) <> 1
ORDER BY e.id_empleado;

SELECT id_usuario, id_empleado FROM farmacia.usuario WHERE id_empleado IS NULL;

SELECT codigo_producto, precio_venta_prod
FROM farmacia.producto WHERE precio_venta_prod <= 0;

SELECT id_sucursal, codigo_producto, cantidad_stock
FROM farmacia.stock WHERE cantidad_stock < 0;

SELECT 'empleado' AS tabla, count(*) AS filas FROM farmacia.empleado
UNION ALL SELECT 'usuario', count(*) FROM farmacia.usuario
UNION ALL SELECT 'venta', count(*) FROM farmacia.venta
UNION ALL SELECT 'detalle_venta', count(*) FROM farmacia.detalle_venta
UNION ALL SELECT 'stock', count(*) FROM farmacia.stock
UNION ALL SELECT 'auditoria', count(*) FROM farmacia.auditoria;

COMMIT;

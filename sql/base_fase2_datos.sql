-- Datos originales: 46 ventas y 116 detalles. No son una copia de Supabase.
BEGIN;
SET LOCAL search_path = farmacia, pg_catalog;
DO $carga$
DECLARE nombre text; ocupado boolean;
BEGIN
       FOREACH nombre IN ARRAY ARRAY['ciudad', 'sucursal', 'cargo', 'empleado', 'ciudad_farmaceutico',
'salario', 'cliente', 'turno', 'empleado_turno', 'categoria', 'producto', 'laboratorio', 'medicamento',
'monodroga', 'medicamento_monodroga', 'descuento', 'rol', 'usuario', 'venta', 'detalle_venta', 'stock',
'auditoria'] LOOP
        EXECUTE format('SELECT EXISTS (SELECT 1 FROM farmacia.%I)', nombre) INTO ocupado;
        IF ocupado THEN
            RAISE EXCEPTION 'La tabla % ya contiene datos. Carga cancelada.', nombre;
        END IF;
    END LOOP;
END;
$carga$;
INSERT INTO ciudad (id_ciudad, nombre_ciudad) VALUES
    (1, 'Cochabamba'),
    (2, 'La Paz'),
    (3, 'Santa Cruz');

INSERT INTO sucursal (id_sucursal, nombre_sucursal, direccion_sucursal, telefono_sucursal, id_ciudad)
VALUES
    (1, 'Farmacia Central', 'Calle Aroma 120', '4000101', 1),
    (2, 'Farmacia Norte', 'Av. America 450', '4000102', 1),
    (3, 'Farmacia Miraflores', 'Av. Busch 210', '2000103', 2),
    (4, 'Farmacia Equipetrol', 'Av. San Martin 330', '3000104', 3);

INSERT INTO cargo (id_cargo, nombre_cargo, desc_cargo, sueldo_base_cargo) VALUES
    (1, 'Farmaceutico', 'Responsable tecnico por ciudad', 5000),
    (2, 'Encargado de Farmacia', 'Gestion de sucursal', 4200),
    (3, 'Cajero', 'Atencion y registro de ventas', 3300);

INSERT INTO empleado (id_empleado, nombre_emp, direccion_emp, fecha_nac_emp, fecha_ingreso_emp,
telefono_emp, titulo_emp, id_sucursal, id_cargo) VALUES
      (1, 'Ana Rojas', 'Direccion ficticia 1', '1990-05-15', '2025-01-02', '70001001', 'Licenciatura en
Farmacia', 1, 1),
      (2, 'Carlos Mendoza', 'Direccion ficticia 2', '1990-05-15', '2025-01-02', '70001002', 'Licenciatura
en Farmacia', 3, 1),
     (3, 'Beatriz Salinas', 'Direccion ficticia 3', '1990-05-15', '2025-01-02', '70001003', 'Licenciatura
en Farmacia', 4, 1),
    (4, 'Daniel Torrico', 'Direccion ficticia 4', '1990-05-15', '2025-01-02', '70001004', NULL, 1, 3),
    (5, 'Lucia Vargas', 'Direccion ficticia 5', '1990-05-15', '2025-01-02', '70001005', NULL, 2, 3),
    (6, 'Mario Flores', 'Direccion ficticia 6', '1990-05-15', '2025-01-02', '70001006', NULL, 3, 3),
    (7, 'Sofia Perez', 'Direccion ficticia 7', '1990-05-15', '2025-01-02', '70001007', NULL, 4, 3),
    (8, 'Elena Castillo', 'Direccion ficticia 8', '1990-05-15', '2025-01-02', '70001008', NULL, 1, 2),
    (9, 'Pablo Quiroga', 'Direccion ficticia 9', '1990-05-15', '2025-01-02', '70001009', NULL, 2, 2),
    (10, 'Rosa Fernandez', 'Direccion ficticia 10', '1990-05-15', '2025-01-02', '70001010', NULL, 3, 2),
    (11, 'Diego Suarez', 'Direccion ficticia 11', '1990-05-15', '2025-01-02', '70001011', NULL, 4, 2);

INSERT INTO ciudad_farmaceutico (id_ciudad, id_empleado) VALUES
    (1, 1),
    (2, 2),
    (3, 3);

INSERT INTO salario (id_salario, id_empleado, anio_sal, mes_sal, sueldo_base_sal, monto_antiguedad_sal,
bonos_sal, descuentos_sal, fecha_elab_sal, fecha_cobro_sal) VALUES
    (1, 1, 2026, 8, 5000, 0, 200, 100, '2026-08-28', '2026-08-30'),
    (2, 2, 2026, 8, 5000, 0, 200, 100, '2026-08-28', '2026-08-30'),
    (3, 3, 2026, 8, 5000, 0, 200, 100, '2026-08-28', '2026-08-30'),
    (4, 4, 2026, 8, 3300, 0, 200, 100, '2026-08-28', '2026-08-30'),
    (5, 5, 2026, 8, 3300, 0, 200, 100, '2026-08-28', '2026-08-30'),
    (6, 6, 2026, 8, 3300, 0, 200, 100, '2026-08-28', '2026-08-30'),
    (7, 7, 2026, 8, 3300, 0, 200, 100, '2026-08-28', '2026-08-30'),
    (8, 8, 2026, 8, 4200, 0, 200, 100, '2026-08-28', '2026-08-30'),
    (9, 9, 2026, 8, 4200, 0, 200, 100, '2026-08-28', '2026-08-30'),
    (10, 10, 2026, 8, 4200, 0, 200, 100, '2026-08-28', '2026-08-30'),

   (11, 11, 2026, 8, 4200, 0, 200, 100, '2026-08-28', '2026-08-30'),
   (12, 1, 2026, 9, 5000, 0, 200, 100, '2026-09-28', '2026-09-30'),
   (13, 2, 2026, 9, 5000, 0, 200, 100, '2026-09-28', '2026-09-30'),
   (14, 3, 2026, 9, 5000, 0, 200, 100, '2026-09-28', '2026-09-30'),
   (15, 4, 2026, 9, 3300, 0, 200, 100, '2026-09-28', '2026-09-30'),
   (16, 5, 2026, 9, 3300, 0, 200, 100, '2026-09-28', '2026-09-30'),
   (17, 6, 2026, 9, 3300, 0, 200, 100, '2026-09-28', '2026-09-30'),
   (18, 7, 2026, 9, 3300, 0, 200, 100, '2026-09-28', '2026-09-30'),
   (19, 8, 2026, 9, 4200, 0, 200, 100, '2026-09-28', '2026-09-30'),
   (20, 9, 2026, 9, 4200, 0, 200, 100, '2026-09-28', '2026-09-30'),
   (21, 10, 2026, 9, 4200, 0, 200, 100, '2026-09-28', '2026-09-30'),
   (22, 11, 2026, 9, 4200, 0, 200, 100, '2026-09-28', '2026-09-30');

INSERT INTO cliente (id_cliente, nombres_cli, apellidos_cli, telefono_cli, direccion_cli) VALUES
    (1, 'Valeria', 'Mamani', '71002001', 'Direccion ficticia cliente 1'),
    (2, 'Jorge', 'Vargas', '71002002', 'Direccion ficticia cliente 2'),
    (3, 'Paola', 'Rojas', '71002003', 'Direccion ficticia cliente 3'),
    (4, 'Luis', 'Choque', '71002004', 'Direccion ficticia cliente 4'),
    (5, 'Andrea', 'Flores', '71002005', 'Direccion ficticia cliente 5'),
    (6, 'Miguel', 'Quispe', '71002006', 'Direccion ficticia cliente 6');

INSERT INTO turno (id_turno, nombre_turno, hora_inicio_turno, hora_fin_turno) VALUES
    (1, 'Manana', '08:00', '14:00'),
    (2, 'Tarde', '14:00', '20:00'),
    (3, 'Noche', '20:00', '08:00');

INSERT INTO empleado_turno (id_empleado_turno,     id_empleado,   id_turno,   id_sucursal,   fecha_inicio_et,
fecha_fin_et) VALUES
    (1, 4, 1, 1, '2026-09-01', '2026-09-10'),
    (2, 4, 2, 1, '2026-09-11', '2026-09-20'),
    (3, 4, 3, 1, '2026-09-21', '2026-09-30'),
    (4, 4, 1, 1, '2026-08-01', '2026-08-31'),
    (5, 5, 1, 2, '2026-08-01', '2026-08-31'),
    (6, 6, 1, 3, '2026-08-01', '2026-08-31'),
    (7, 7, 1, 4, '2026-08-01', '2026-08-31'),
    (8, 5, 2, 2, '2026-09-01', '2026-09-30'),
    (9, 6, 2, 3, '2026-09-01', '2026-09-30'),
    (10, 7, 2, 4, '2026-09-01', '2026-09-30');

INSERT INTO categoria (id_categoria, nombre_categoria) VALUES
    (1, 'Analgesicos'),
    (2, 'Antialergicos'),
    (3, 'Cuidado digestivo'),
    (4, 'Higiene y primeros auxilios');

INSERT INTO producto (codigo_producto, nombre_prod, desc_prod, presentacion_prod, precio_compra_prod,
precio_venta_prod, id_categoria) VALUES
    ('P001', 'Paracetamol 500 mg', 'Producto ficticio para el trabajo', 'Caja de 20 tabletas', 8, 12, 1),
    ('P002', 'Ibuprofeno 400 mg', 'Producto ficticio para el trabajo', 'Caja de 20 tabletas', 12, 18, 1),
    ('P003', 'Loratadina 10 mg', 'Producto ficticio para el trabajo', 'Caja de 10 tabletas', 10, 15, 2),
    ('P004', 'Omeprazol 20 mg', 'Producto ficticio para el trabajo', 'Caja de 14 capsulas', 14, 21, 3),
     ('P005', 'Paracetamol con cafeina', 'Producto ficticio para el trabajo', 'Caja de 10 tabletas', 13,
20, 1),
    ('P006', 'Cetirizina 10 mg', 'Producto ficticio para el trabajo', 'Caja de 10 tabletas', 11, 17, 2),
    ('P007', 'Alcohol 70 por ciento', 'Higiene', 'Frasco de 250 ml', 7, 11, 4),
    ('P008', 'Gasas esteriles', 'Primeros auxilios', 'Paquete de 10 unidades', 6, 10, 4);

INSERT INTO laboratorio (id_laboratorio, nombre_lab, telefono_lab, pais_origen_lab) VALUES
    (1, 'Laboratorio Andino Demo', '4000301', 'Bolivia'),
    (2, 'Laboratorio Valle Demo', '4000302', 'Bolivia');

INSERT INTO medicamento (codigo_producto, fecha_venc_med, accion_terap_med, id_laboratorio) VALUES
    ('P001', '2028-12-31', 'Analgesico', 1),
    ('P002', '2028-12-31', 'Analgesico', 2),
    ('P003', '2028-12-31', 'Antialergico', 1),
    ('P004', '2028-12-31', 'Cuidado digestivo', 2),
    ('P005', '2028-12-31', 'Analgesico', 1),
    ('P006', '2028-12-31', 'Antialergico', 2);

INSERT INTO monodroga (id_monodroga, nombre_mono, desc_mono) VALUES
    (1, 'Paracetamol', 'Componente del catalogo de prueba'),
    (2, 'Ibuprofeno', 'Componente del catalogo de prueba'),
    (3, 'Loratadina', 'Componente del catalogo de prueba'),

    (4, 'Omeprazol', 'Componente del catalogo de prueba'),
    (5, 'Cafeina', 'Componente del catalogo de prueba'),
    (6, 'Cetirizina', 'Componente del catalogo de prueba');

INSERT INTO medicamento_monodroga (codigo_producto, id_monodroga) VALUES
    ('P001', 1),
    ('P002', 2),
    ('P003', 3),
    ('P004', 4),
    ('P005', 1),
    ('P005', 5),
    ('P006', 6);

INSERT INTO descuento (id_descuento, desc_descuento, porcentaje_desc, fecha_inicio_desc, fecha_fin_desc,
id_sucursal, codigo_producto) VALUES
    (1, 'Promocion agosto Central', 10, '2026-08-01', '2026-08-31', 1, 'P001'),
    (2, 'Promocion septiembre Norte', 5, '2026-09-01', '2026-09-30', 2, 'P003');

INSERT INTO rol (id_rol, nombre_rol, desc_rol) VALUES
    (1, 'Administrador', 'Administracion del sistema'),
    (2, 'Encargado de Farmacia', 'Gestion de su sucursal'),
    (3, 'Cajero', 'Registro de ventas');

INSERT INTO usuario (id_usuario, nombre_usuario, contrasena_hash, estado_usuario, id_empleado, id_rol)
VALUES
                                                                        (1,                  'admin_demo',
'pbkdf2_sha256$260000$rcWTJAFMmlweoNgMAYmnyg==$IEt3GSBvis6FOkZJkf4FmVksPkfHm312sOg1v7QmFkc=', 'INACTIVO',
NULL, 1),
                                                                      (2,                 'cajero_demo_1',
'pbkdf2_sha256$260000$bluqcq7bN8TEQv6oMMAEuw==$2xxh5m1UE0u4fzmSz7GGHa/15nXCL+bpncA05mU/+rU=', 'INACTIVO',
4, 3),
                                                                      (3,                 'cajero_demo_2',
'pbkdf2_sha256$260000$imwIhtJRU6ERwquHSNRx5Q==$RajbOhhH0BwkwNNii0jAKvzKwKnhI6ai39WRg4K35B4=', 'INACTIVO',
5, 3),
                                                                      (4,                 'cajero_demo_3',
'pbkdf2_sha256$260000$RLnTHuDsmIMWaeIx703uvw==$3HR+69ON9VTbtocF0JuVu3aCly5LS1IfBlJvtbkiHeQ=', 'INACTIVO',
6, 3),
                                                                      (5,                 'cajero_demo_4',
'pbkdf2_sha256$260000$up1epHrbRAtPTu9zDoBuJg==$CKWL7G75b5UiEKVaTxO+BFb5TPpAh/unejr/QrVBGVY=', 'INACTIVO',
7, 3),
                                                                   (6,                 'encargado_demo_1',
'pbkdf2_sha256$260000$5dyHHyZfwBUOMDZIXU7MDw==$IAbke649PY/dWEUhCa65AFnLW6z3zXI2BaztNcTYo0c=', 'INACTIVO',
8, 2),
                                                                   (7,                 'encargado_demo_2',
'pbkdf2_sha256$260000$SyW0PSudOxjcDkNAZuN2hg==$AFSknh7flWPQcY+BttVB8wKcoCYZpV6Y1XGFhpaYHT8=', 'INACTIVO',
9, 2),
                                                                   (8,                 'encargado_demo_3',
'pbkdf2_sha256$260000$fLacQfS0SB6KypYp80lGig==$RSsLNwCVzNDiM1mMylMUawy3BhDazkZ9S68e0DZRG2w=', 'INACTIVO',
10, 2),
                                                                   (9,                 'encargado_demo_4',
'pbkdf2_sha256$260000$GBDuj2kcRBO1Oy/cyX74sw==$kIYvIC2Xn04uen3VTDSHvTHAICBG4Mza6s5DNzaLD2o=', 'INACTIVO',
11, 2);

INSERT INTO venta (id_venta, fecha_venta, id_sucursal, id_empleado, id_cliente, id_usuario_registro)
VALUES
    (1, '2026-01-02 10:30:00', 1, 4, 1, 2),
    (2, '2026-01-06 10:30:00', 2, 5, 2, 3),
    (3, '2026-01-10 10:30:00', 3, 6, 1, 4),
    (4, '2026-01-14 10:30:00', 4, 7, 3, 5),
    (5, '2026-01-18 10:30:00', 1, 4, 4, 2),
    (6, '2026-01-22 10:30:00', 2, 5, 1, 3),
    (7, '2026-02-02 10:30:00', 3, 6, 2, 4),
    (8, '2026-02-06 10:30:00', 4, 7, 5, 5),
    (9, '2026-02-10 10:30:00', 1, 4, 1, 2),
    (10, '2026-02-14 10:30:00', 2, 5, 3, 3),
    (11, '2026-02-18 10:30:00', 3, 6, 1, 4),
    (12, '2026-02-22 10:30:00', 4, 7, 4, 5),
    (13, '2026-03-02 10:30:00', 1, 4, 2, 2),
    (14, '2026-03-06 10:30:00', 2, 5, 1, 3),
    (15, '2026-03-10 10:30:00', 3, 6, 5, 4),
    (16, '2026-03-14 10:30:00', 4, 7, 6, 5),
    (17, '2026-03-18 10:30:00', 1, 4, 2, 2),
    (18, '2026-03-22 10:30:00', 2, 5, 1, 3),
    (19, '2026-08-02 09:30:00', 1, 4, 1, 2),
    (20, '2026-08-06 09:30:00', 1, 4, 2, 2),

   (21, '2026-08-10 09:30:00', 1, 4, 3, 2),
   (22, '2026-08-14 09:30:00', 1, 4, 4, 2),
   (23, '2026-08-18 09:30:00', 1, 4, 5, 2),
   (24, '2026-08-22 09:30:00', 1, 4, NULL, 2),
   (25, '2026-08-02 09:30:00', 2, 5, 1, 3),
   (26, '2026-08-06 09:30:00', 2, 5, 2, 3),
   (27, '2026-08-10 09:30:00', 2, 5, 3, 3),
   (28, '2026-08-14 09:30:00', 2, 5, 4, 3),
   (29, '2026-08-18 09:30:00', 2, 5, 5, 3),
   (30, '2026-08-22 09:30:00', 2, 5, NULL, 3),
   (31, '2026-08-02 09:30:00', 3, 6, 1, 4),
   (32, '2026-08-06 09:30:00', 3, 6, 2, 4),
   (33, '2026-08-10 09:30:00', 3, 6, 3, 4),
   (34, '2026-08-14 09:30:00', 3, 6, 4, 4),
   (35, '2026-08-18 09:30:00', 3, 6, 5, 4),
   (36, '2026-08-22 09:30:00', 3, 6, NULL, 4),
   (37, '2026-08-02 09:30:00', 4, 7, 1, 5),
   (38, '2026-08-06 09:30:00', 4, 7, 2, 5),
   (39, '2026-08-10 09:30:00', 4, 7, 3, 5),
   (40, '2026-08-14 09:30:00', 4, 7, 4, 5),
   (41, '2026-08-18 09:30:00', 4, 7, 5, 5),
   (42, '2026-08-22 09:30:00', 4, 7, NULL, 5),
   (43, '2026-09-08 09:30:00', 1, 4, 1, 2),
   (44, '2026-09-08 15:30:00', 2, 5, 2, 3),
   (45, '2026-09-08 15:30:00', 3, 6, 3, 4),
   (46, '2026-09-08 15:30:00', 4, 7, 4, 5);

INSERT INTO detalle_venta (id_venta, codigo_producto, cantidad_det, precio_venta_det) VALUES
    (1, 'P007', 1, 11),
    (1, 'P008', 2, 10),
    (2, 'P007', 2, 11),
    (2, 'P008', 2, 10),
    (3, 'P007', 1, 11),
    (3, 'P008', 2, 10),
    (4, 'P007', 2, 11),
    (4, 'P008', 2, 10),
    (5, 'P007', 1, 11),
    (5, 'P008', 2, 10),
    (6, 'P007', 2, 11),
    (6, 'P008', 2, 10),
    (7, 'P007', 1, 11),
    (7, 'P008', 2, 10),
    (8, 'P007', 2, 11),
    (8, 'P008', 2, 10),
    (9, 'P007', 1, 11),
    (9, 'P008', 2, 10),
    (10, 'P007', 2, 11),
    (10, 'P008', 2, 10),
    (11, 'P007', 1, 11),
    (11, 'P008', 2, 10),
    (12, 'P007', 2, 11),
    (12, 'P008', 2, 10),
    (13, 'P007', 1, 11),
    (13, 'P008', 2, 10),
    (14, 'P007', 2, 11),
    (14, 'P008', 2, 10),
    (15, 'P007', 1, 11),
    (15, 'P008', 2, 10),
    (16, 'P007', 2, 11),
    (16, 'P008', 2, 10),
    (17, 'P007', 1, 11),
    (17, 'P008', 2, 10),
    (18, 'P007', 2, 11),
    (18, 'P008', 2, 10),
    (19, 'P001', 5, 10.80),
    (19, 'P007', 1, 11),
    (19, 'P008', 2, 10),
    (20, 'P001', 6, 10.80),
    (20, 'P007', 1, 11),
    (20, 'P008', 2, 10),
    (21, 'P001', 7, 10.80),
    (21, 'P007', 1, 11),
    (21, 'P008', 2, 10),
    (22, 'P001', 8, 10.80),
    (22, 'P007', 1, 11),
    (22, 'P008', 2, 10),
    (23, 'P001', 9, 10.80),

   (23, 'P007', 1, 11),
   (23, 'P008', 2, 10),
   (24, 'P001', 10, 10.80),
   (24, 'P007', 1, 11),
   (24, 'P008', 2, 10),
   (25, 'P002', 5, 18),
   (25, 'P007', 1, 11),
   (25, 'P008', 2, 10),
   (26, 'P002', 6, 18),
   (26, 'P007', 1, 11),
   (26, 'P008', 2, 10),
   (27, 'P002', 7, 18),
   (27, 'P007', 1, 11),
   (27, 'P008', 2, 10),
   (28, 'P002', 8, 18),
   (28, 'P007', 1, 11),
   (28, 'P008', 2, 10),
   (29, 'P002', 9, 18),
   (29, 'P007', 1, 11),
   (29, 'P008', 2, 10),
   (30, 'P002', 10, 18),
   (30, 'P007', 1, 11),
   (30, 'P008', 2, 10),
   (31, 'P003', 5, 15),
   (31, 'P007', 1, 11),
   (31, 'P008', 2, 10),
   (32, 'P003', 6, 15),
   (32, 'P007', 1, 11),
   (32, 'P008', 2, 10),
   (33, 'P003', 7, 15),
   (33, 'P007', 1, 11),
   (33, 'P008', 2, 10),
   (34, 'P003', 8, 15),
   (34, 'P007', 1, 11),
   (34, 'P008', 2, 10),
   (35, 'P003', 9, 15),
   (35, 'P007', 1, 11),
   (35, 'P008', 2, 10),
   (36, 'P003', 10, 15),
   (36, 'P007', 1, 11),
   (36, 'P008', 2, 10),
   (37, 'P004', 5, 21),
   (37, 'P007', 1, 11),
   (37, 'P008', 2, 10),
   (38, 'P004', 6, 21),
   (38, 'P007', 1, 11),
   (38, 'P008', 2, 10),
   (39, 'P004', 7, 21),
   (39, 'P007', 1, 11),
   (39, 'P008', 2, 10),
   (40, 'P004', 8, 21),
   (40, 'P007', 1, 11),
   (40, 'P008', 2, 10),
   (41, 'P004', 9, 21),
   (41, 'P007', 1, 11),
   (41, 'P008', 2, 10),
   (42, 'P004', 10, 21),
   (42, 'P007', 1, 11),
   (42, 'P008', 2, 10),
   (43, 'P003', 2, 15),
   (43, 'P008', 1, 10),
   (44, 'P003', 2, 14.25),
   (44, 'P008', 1, 10),
   (45, 'P003', 2, 15),
   (45, 'P008', 1, 10),
   (46, 'P003', 2, 15),
   (46, 'P008', 1, 10);

INSERT INTO stock (id_sucursal, codigo_producto, cantidad_stock) VALUES
    (1, 'P001', 455),
    (1, 'P002', 500),
    (1, 'P003', 498),
    (1, 'P004', 500),
    (1, 'P005', 500),
    (1, 'P006', 500),
    (1, 'P007', 489),
    (1, 'P008', 477),

   (2, 'P001', 500),
   (2, 'P002', 455),
   (2, 'P003', 498),
   (2, 'P004', 500),
   (2, 'P005', 500),
   (2, 'P006', 500),
   (2, 'P007', 484),
   (2, 'P008', 477),
   (3, 'P001', 500),
   (3, 'P002', 500),
   (3, 'P003', 453),
   (3, 'P004', 500),
   (3, 'P005', 500),
   (3, 'P006', 500),
   (3, 'P007', 490),
   (3, 'P008', 479),
   (4, 'P001', 500),
   (4, 'P002', 500),
   (4, 'P003', 498),
   (4, 'P004', 455),
   (4, 'P005', 500),
   (4, 'P006', 500),
   (4, 'P007', 486),
   (4, 'P008', 479);

INSERT   INTO   auditoria   (id_auditoria,   id_usuario,   fecha_hora_aud, operacion_aud, entidad_aud,
clave_registro_aud, valores_antes_aud, valores_despues_aud) VALUES
         (1, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '1:P001', NULL, '{"id_sucursal": 1,
"codigo_producto": "P001", "cantidad_stock": 455}'),
         (2, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '1:P002', NULL, '{"id_sucursal": 1,
"codigo_producto": "P002", "cantidad_stock": 500}'),
         (3, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '1:P003', NULL, '{"id_sucursal": 1,
"codigo_producto": "P003", "cantidad_stock": 498}'),
         (4, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '1:P004', NULL, '{"id_sucursal": 1,
"codigo_producto": "P004", "cantidad_stock": 500}'),
         (5, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '1:P005', NULL, '{"id_sucursal": 1,
"codigo_producto": "P005", "cantidad_stock": 500}'),
         (6, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '1:P006', NULL, '{"id_sucursal": 1,
"codigo_producto": "P006", "cantidad_stock": 500}'),
         (7, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '1:P007', NULL, '{"id_sucursal": 1,
"codigo_producto": "P007", "cantidad_stock": 489}'),
         (8, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '1:P008', NULL, '{"id_sucursal": 1,
"codigo_producto": "P008", "cantidad_stock": 477}'),
         (9, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '2:P001', NULL, '{"id_sucursal": 2,
"codigo_producto": "P001", "cantidad_stock": 500}'),
        (10, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '2:P002', NULL, '{"id_sucursal": 2,
"codigo_producto": "P002", "cantidad_stock": 455}'),
        (11, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '2:P003', NULL, '{"id_sucursal": 2,
"codigo_producto": "P003", "cantidad_stock": 498}'),
        (12, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '2:P004', NULL, '{"id_sucursal": 2,
"codigo_producto": "P004", "cantidad_stock": 500}'),
        (13, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '2:P005', NULL, '{"id_sucursal": 2,
"codigo_producto": "P005", "cantidad_stock": 500}'),
        (14, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '2:P006', NULL, '{"id_sucursal": 2,
"codigo_producto": "P006", "cantidad_stock": 500}'),
        (15, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '2:P007', NULL, '{"id_sucursal": 2,
"codigo_producto": "P007", "cantidad_stock": 484}'),
        (16, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '2:P008', NULL, '{"id_sucursal": 2,
"codigo_producto": "P008", "cantidad_stock": 477}'),
        (17, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '3:P001', NULL, '{"id_sucursal": 3,
"codigo_producto": "P001", "cantidad_stock": 500}'),
        (18, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '3:P002', NULL, '{"id_sucursal": 3,
"codigo_producto": "P002", "cantidad_stock": 500}'),
        (19, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '3:P003', NULL, '{"id_sucursal": 3,
"codigo_producto": "P003", "cantidad_stock": 453}'),
        (20, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '3:P004', NULL, '{"id_sucursal": 3,
"codigo_producto": "P004", "cantidad_stock": 500}'),
        (21, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '3:P005', NULL, '{"id_sucursal": 3,
"codigo_producto": "P005", "cantidad_stock": 500}'),
        (22, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '3:P006', NULL, '{"id_sucursal": 3,
"codigo_producto": "P006", "cantidad_stock": 500}'),
        (23, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '3:P007', NULL, '{"id_sucursal": 3,
"codigo_producto": "P007", "cantidad_stock": 490}'),
        (24, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '3:P008', NULL, '{"id_sucursal": 3,
"codigo_producto": "P008", "cantidad_stock": 479}'),
        (25, 1, '2026-10-06 12:00:00-04', 'INSERT', 'stock', '4:P001', NULL, '{"id_sucursal": 4,
"codigo_producto": "P001", "cantidad_stock": 500}'),

        (26, 1, '2026-10-06 12:00:00-04', 'INSERT',      'stock',   '4:P002',   NULL,   '{"id_sucursal":   4,
"codigo_producto": "P002", "cantidad_stock": 500}'),
        (27, 1, '2026-10-06 12:00:00-04', 'INSERT',      'stock',   '4:P003',   NULL,   '{"id_sucursal":   4,
"codigo_producto": "P003", "cantidad_stock": 498}'),
        (28, 1, '2026-10-06 12:00:00-04', 'INSERT',      'stock',   '4:P004',   NULL,   '{"id_sucursal":   4,
"codigo_producto": "P004", "cantidad_stock": 455}'),
        (29, 1, '2026-10-06 12:00:00-04', 'INSERT',      'stock',   '4:P005',   NULL,   '{"id_sucursal":   4,
"codigo_producto": "P005", "cantidad_stock": 500}'),
        (30, 1, '2026-10-06 12:00:00-04', 'INSERT',      'stock',   '4:P006',   NULL,   '{"id_sucursal":   4,
"codigo_producto": "P006", "cantidad_stock": 500}'),
        (31, 1, '2026-10-06 12:00:00-04', 'INSERT',      'stock',   '4:P007',   NULL,   '{"id_sucursal":   4,
"codigo_producto": "P007", "cantidad_stock": 486}'),
        (32, 1, '2026-10-06 12:00:00-04', 'INSERT',      'stock',   '4:P008',   NULL,   '{"id_sucursal":   4,
"codigo_producto": "P008", "cantidad_stock": 479}');

-- Sincronizar identidades tras insertar identificadores explicitos.
DO $identidades$
DECLARE c record; secuencia text; mayor bigint;
BEGIN
    FOR c IN SELECT table_name, column_name FROM information_schema.columns
        WHERE table_schema = 'farmacia' AND is_identity = 'YES' LOOP
        secuencia := pg_get_serial_sequence(format('farmacia.%I', c.table_name), c.column_name);
        EXECUTE format('SELECT max(%I) FROM farmacia.%I', c.column_name, c.table_name) INTO mayor;
        IF mayor IS NOT NULL THEN PERFORM setval(secuencia::regclass, mayor, true); END IF;
    END LOOP;
END;
$identidades$;
COMMIT;

# CADENA DE FARMACIAS
## Fase 3 — Implementación de triggers y bitácoras

Universidad Mayor de San Simón

Facultad de Ciencias y Tecnología

Carreras de Ingeniería Informática e Ingeniería de Sistemas

Materia: Taller de Base de Datos · Semestre II/2026

Docente: Ing. Boris Marcelo Calamocha Navia

Grupo 5

Integrantes:

- Arteaga Apaza Lais Tamar
- Iporre Medrano Sebastian Lucas
- Patrick Andrw Trillo Bazoalto

Cochabamba — Bolivia · Noviembre de 2026

## Contenido

1. Introducción.
2. Requerimientos funcionales y no funcionales.
3. Modelo entidad-relación y modelo lógico con los cambios realizados.
4. Modelo físico y generación del script de la base de datos corregida.
5. Motor de base de datos.
6. Datos de prueba y proceso de preparación.
7. Scripts de triggers y bitácoras, implementación y evidencias de ejecución.

Anexos A–F.

## 1. Introducción

El proyecto desarrolla una base de datos para una cadena de farmacias con sucursales en distintas ciudades. Integra personal, turnos, clientes, productos, medicamentos, inventario y ventas. La fase 3 incorpora mecanismos automáticos para conservar la integridad del inventario, validar precios y registrar el historial de las operaciones.

El trabajo implementa los seis mecanismos del enunciado: control de stock al registrar detalles de venta; descuento automático del inventario; validación de precios mayores que cero; bitácora de ventas; bitácora de cambios de precios; y bitácora de cambios de stock.

Se mantiene el diseño de fase 2 con las correcciones realizadas en Venta, Empleado_Turno y la relación Empleado–Usuario. Las bitácoras reutilizan Auditoria y conservan información histórica en campos JSONB. Las operaciones se ejecutaron desde el editor SQL de Supabase y los resultados se documentan con las capturas obtenidas durante las pruebas.

El objetivo es demostrar el funcionamiento de los mecanismos solicitados y presentar el modelo corregido, su implementación física, los datos de prueba y los resultados de aceptación y rechazo.

## 2. Requerimientos funcionales y no funcionales

### 2.1 Requerimientos funcionales

| Código | Requerimiento solicitado | Implementación y comprobación |
| --- | --- | --- |
| RF01 | Impedir que un detalle de venta supere el stock de la sucursal donde se realiza la venta. | Validación antes de insertar el detalle; rechazo de cantidad excesiva y de producto sin inventario. |
| RF02 | Descontar automáticamente del inventario la cantidad de cada nuevo detalle. | Actualización después de insertar; comprobación del descuento exacto y ausencia de descuento adicional en el intento rechazado. |
| RF03 | Exigir precio de venta de producto mayor que cero al registrar o modificar el precio. | Trigger BEFORE INSERT/UPDATE; pruebas de precio cero, negativo y positivo. |
| RF04 | Registrar cada nueva venta con usuario, fecha/hora, acción, identificador y total. | Captura del actor y cálculo del total; tres pruebas correctas del bloque de ventas. |
| RF05 | Registrar producto, nombre, precio anterior/nuevo, fecha/hora y usuario al modificar un precio. | Trigger AFTER UPDATE que registra únicamente cambios reales. |
| RF06 | Registrar sucursal, producto y nombre, cantidad anterior/nueva, fecha/hora y usuario cuando esté disponible. | Trigger de Stock; se probaron cambios de cantidad con y sin actor y descuento originado por una venta. |

### 2.2 Requerimientos no funcionales

| Código | Requerimiento | Aplicación en el proyecto |
| --- | --- | --- |
| RNF01 | Integridad de los datos. | PK, FK, UNIQUE, NOT NULL y CHECK, junto con las validaciones automáticas de precios y cantidades. |
| RNF02 | Coherencia transaccional. | Los errores rechazan la operación; las pruebas reversibles usan BEGIN/ROLLBACK para no conservar datos temporales. |
| RNF03 | Trazabilidad. | Auditoria almacena acción, fecha y hora, identificador del registro y valores históricos anteriores/nuevos. |
| RNF04 | Conservación de la información previa. | Se respaldaron las tablas corregidas y no se reprocesaron las ventas históricas con los nuevos triggers. |
| RNF05 | Evidencias reproducibles. | Se conservan scripts de instalación y prueba, resultados esperados y capturas reales de ejecución. |
| RNF06 | Presentación legible y centralizada. | Documento organizado en los siete apartados del enunciado, modelos legibles y demostración de la base y scripts en una sola laptop. |

## 3. Modelo entidad-relación y modelo lógico con los cambios realizados

### 3.1 Correcciones incorporadas

**Venta.** Se eliminó id_usuario_registro. La venta conserva al empleado vendedor mediante id_empleado. El usuario ejecutor se registra en Auditoria; no se vuelve a crear una relación directa Venta–Usuario.

**Empleado_Turno.** Se eliminó id_sucursal. La sucursal se obtiene desde Empleado. La unicidad se define con id_empleado, id_turno, fecha_inicio_et y fecha_fin_et. Esta relación representa la sucursal actual del empleado; el modelo no incorpora historial de traslados.

**Empleado–Usuario.** Cada empleado tiene una cuenta y cada cuenta corresponde a un empleado. Usuario.id_empleado tiene NOT NULL, UNIQUE y FK. La FK inversa diferible desde Empleado hacia Usuario.id_empleado comprueba la existencia de la cuenta al finalizar la transacción. Se completaron las asociaciones hasta obtener 11 empleados y 11 usuarios.

**Auditoria.** Se conserva la tabla existente y se permite NULL en id_usuario para registrar movimientos de stock cuando el actor no esté disponible. La FK a Usuario se mantiene. Las funciones de bitácora de precios y ventas exigen un usuario existente.

**Catálogo existente.** Permiso y Rol_Permiso forman parte de las correcciones ya realizadas a la base y se conservan en el modelo. La fase 3 se centra en los seis mecanismos del enunciado; no se implementan controles adicionales de acceso por rol.

### 3.2 Espacio para el modelo entidad-relación

<div class="placeholder">INSERTAR AQUÍ EL MODELO ENTIDAD-RELACIÓN ACTUALIZADO<br/>Responsables: integrantes del equipo<br/>Usar una hoja completa o un anexo desplegable si es necesario para que sea legible.</div>

**Indicaciones para elaborar el gráfico ER.** Tomar como base el gráfico de fase 2, representar las entidades del modelo lógico y sus relaciones, y reflejar las correcciones de la sección 3.1. Marcar cardinalidades y participación opcional donde corresponda. El ER representa entidades y relaciones; los tipos de datos detallados se muestran en el modelo físico.

| Relación | Cardinalidad o criterio para el gráfico |
| --- | --- |
| Ciudad–Sucursal | Una sucursal pertenece a una ciudad; una ciudad puede tener varias sucursales. |
| Sucursal–Empleado y Cargo–Empleado | Cada empleado tiene una sucursal y un cargo. |
| Ciudad–Ciudad_Farmaceutico–Empleado | Como máximo un responsable registrado por ciudad; un empleado puede aparecer en varias responsabilidades según las restricciones del esquema. |
| Empleado–Salario | Un empleado puede tener varios salarios; un salario pertenece a un empleado. |
| Empleado–Empleado_Turno–Turno | La asignación une empleado y turno e incluye fechas. No conectar Empleado_Turno directamente con Sucursal. |
| Categoria–Producto | Cada producto pertenece a una categoría. |
| Producto–Medicamento | Medicamento es una extensión opcional del producto y comparte su clave. |
| Laboratorio–Medicamento | Cada medicamento pertenece a un laboratorio. |
| Medicamento–Medicamento_Monodroga–Monodroga | Relación muchos a muchos mediante tabla intermedia. |
| Sucursal–Stock–Producto | Stock identifica existencias por la pareja sucursal/producto. |
| Sucursal–Venta y Empleado–Venta | Cada venta pertenece a una sucursal y a un empleado. |
| Cliente–Venta | La venta puede tener cliente o admitir NULL. |
| Venta–Detalle_Venta–Producto | Cada detalle pertenece a una venta y a un producto. Una cabecera puede registrarse antes de incorporar sus detalles. |
| Sucursal–Descuento–Producto | Cada descuento corresponde a una sucursal y producto. |
| Empleado–Usuario | Uno a uno obligatorio en ambos sentidos, comprobado mediante restricciones. |
| Rol–Usuario | Cada usuario tiene un rol; un rol puede tener varios usuarios. |
| Rol–Rol_Permiso–Permiso | Muchos a muchos mediante Rol_Permiso. |
| Usuario–Auditoria | Una entrada puede tener cero o un usuario; un usuario puede tener muchas entradas. |

No dibujar relaciones de clave foránea desde Auditoria hacia Venta, Producto o Stock: sus identificadores se conservan como texto y JSONB, sin esas FK. Las tablas respaldo_venta_antes_correccion y respaldo_empleado_turno_antes_correccion son auxiliares de migración, no entidades del negocio. Para las relaciones de uno a muchos, el esquema permite cero registros hijos salvo las reglas adicionales descritas.

### 3.3 Modelo lógico actualizado

Notación: PK = clave primaria; FK = clave foránea; UQ = unicidad. Se conserva la notación escrita utilizada en fase 2.

- Ciudad(PK id_ciudad, nombre_ciudad).
- Sucursal(PK id_sucursal, nombre_sucursal, direccion_sucursal, telefono_sucursal, FK id_ciudad).
- Cargo(PK id_cargo, nombre_cargo, desc_cargo, sueldo_base_cargo).
- Empleado(PK id_empleado, nombre_emp, direccion_emp, fecha_nac_emp, fecha_ingreso_emp, telefono_emp, titulo_emp, FK id_sucursal, FK id_cargo). Además, id_empleado referencia de forma diferida a Usuario.id_empleado.
- Ciudad_Farmaceutico(PK/FK id_ciudad, FK id_empleado).
- Salario(PK id_salario, FK id_empleado, anio_sal, mes_sal, sueldo_base_sal, monto_antiguedad_sal, bonos_sal, descuentos_sal, total_ganado_sal, total_cobrar_sal, fecha_elab_sal, fecha_cobro_sal).
- Cliente(PK id_cliente, nombres_cli, apellidos_cli, telefono_cli, direccion_cli).
- Turno(PK id_turno, nombre_turno, hora_inicio_turno, hora_fin_turno).
- Empleado_Turno(PK id_empleado_turno, FK id_empleado, FK id_turno, fecha_inicio_et, fecha_fin_et); UQ(id_empleado, id_turno, fecha_inicio_et, fecha_fin_et).
- Categoria(PK id_categoria, nombre_categoria).
- Producto(PK codigo_producto, nombre_prod, desc_prod, presentacion_prod, precio_compra_prod, precio_venta_prod, FK id_categoria).
- Laboratorio(PK id_laboratorio, nombre_lab, telefono_lab, pais_origen_lab).
- Medicamento(PK/FK codigo_producto, fecha_venc_med, accion_terap_med, FK id_laboratorio).
- Monodroga(PK id_monodroga, nombre_mono, desc_mono).
- Medicamento_Monodroga(PK/FK codigo_producto, PK/FK id_monodroga).
- Stock(PK/FK id_sucursal, PK/FK codigo_producto, cantidad_stock).
- Venta(PK id_venta, fecha_venta, FK id_sucursal, FK id_empleado, FK id_cliente).
- Detalle_Venta(PK/FK id_venta, PK/FK codigo_producto, cantidad_det, precio_venta_det).
- Descuento(PK id_descuento, desc_descuento, porcentaje_desc, fecha_inicio_desc, fecha_fin_desc, FK id_sucursal, FK codigo_producto).
- Rol(PK id_rol, nombre_rol, desc_rol).
- Usuario(PK id_usuario, nombre_usuario, contrasena_hash, estado_usuario, FK/UQ id_empleado NOT NULL, FK id_rol).
- Auditoria(PK id_auditoria, FK id_usuario NULL, fecha_hora_aud, operacion_aud, entidad_aud, clave_registro_aud, valores_antes_aud, valores_despues_aud).
- Permiso(PK id_permiso, UQ codigo_permiso, descripcion_permiso).
- Rol_Permiso(PK/FK id_rol, PK/FK id_permiso).

## 4. Modelo físico y generación del script de la base de datos corregida

### 4.1 Espacio para el modelo físico

<div class="placeholder">INSERTAR AQUÍ EL MODELO FÍSICO ACTUALIZADO<br/>Tablas, columnas, tipos de datos, PK, FK y relaciones<br/>Responsables: integrantes del equipo.</div>

**Indicaciones para elaborar el gráfico físico.** Dibujar las tablas implementadas en el esquema farmacia, con todas sus columnas y sus tipos PostgreSQL. Marcar PK, FK, UNIQUE y NOT NULL y conectar las FK con las columnas realmente referenciadas. Usar como referencia sql/fase3_estructura_corregida.sql, incluido también en la sección 4.4. Las vistas pueden representarse separadas de las tablas.

| Elemento | Detalle que debe verse o anotarse |
| --- | --- |
| Venta | Sin id_usuario_registro; id_cliente es opcional y fecha_venta es timestamp without time zone. |
| Empleado_Turno | Sin id_sucursal; UQ sobre empleado, turno y fechas. |
| Usuario | id_empleado integer NOT NULL UNIQUE con FK a Empleado. |
| Empleado | FK inversa de id_empleado a Usuario.id_empleado, DEFERRABLE INITIALLY DEFERRED. Se puede anotar aparte para evitar confundirla con una segunda relación conceptual. |
| Stock | PK compuesta por id_sucursal y codigo_producto; cantidad_stock integer no negativa. |
| Detalle_Venta | PK compuesta por id_venta y codigo_producto; cantidad positiva; precio unitario histórico numeric(10,2). |
| Producto | precio_venta_prod numeric(10,2), NOT NULL; el trigger exige un valor mayor que cero. |
| Auditoria | id_auditoria bigint IDENTITY; id_usuario integer nullable; fecha_hora_aud timestamptz; acción INSERT/UPDATE/DELETE; valores anteriores/nuevos JSONB. |
| Salario | total_ganado_sal y total_cobrar_sal son columnas generadas STORED. |
| Medicamento | Su PK codigo_producto también es FK hacia Producto. |
| Medicamento_Monodroga y Rol_Permiso | PK compuestas por sus dos FK. |

La cuenta de una bitácora puede faltar en el esquema físico, pero las funciones exigen actor para ventas y precios. No agregar columnas total_venta ni estado_bitacora a Venta: el total y el estado del registro se almacenan dentro de valores_despues_aud de Auditoria.

### 4.2 Scripts entregados y orden de uso

| Archivo | Finalidad |
| --- | --- |
| fase3_instalacion_completa.sql | Instalar en una base vacía la estructura de fase 2, datos originales, correcciones y mecanismos de fase 3. |
| fase3_estructura_corregida.sql | Referencia de definición de las 24 tablas y restricciones finales para dibujar el modelo físico. No incluye carga ni triggers. |
| 01_corregir_venta.sql y 02_corregir_empleado_turno.sql | Registro de las migraciones de Venta y Empleado_Turno. |
| 03_empleados_usuarios.sql y 04_catalogo_permisos.sql | Correcciones ya aplicadas a cuentas y catálogo existente. |
| 05_trigger_precio.sql | Validación del precio. |
| 06_triggers_stock.sql | Control y descuento de existencias. |
| 07_bitacoras_precio_stock.sql | Contexto del actor y bitácoras de precios y stock. |
| 08_bitacora_ventas.sql | Registro de ventas y finalización del total. |
| 10_ajustar_al_enunciado.sql | Aplicar en la base existente la revisión de los mecanismos de fase 3. |
| Archivos de prueba de los bloques 05–08 | Casos de aceptación y rechazo descritos en la sección 7. |

El archivo de instalación completa se ejecuta una sola vez en una base vacía. No debe ejecutarse sobre la base ya preparada de Supabase. Primero carga el historial y sus saldos netos; después incorpora las correcciones y los triggers, evitando descontar nuevamente las ventas históricas. La instalación completa se ejecutó correctamente en PostgreSQL 18 en una base temporal separada, sin modificar Supabase.

Los scripts de migración individuales conservan el registro de las correcciones efectuadas; no se deben repetir sobre tablas ya corregidas. La definición física de referencia organiza directamente el estado final; la instalación completa reproduce el proceso de creación, carga y corrección que se verificó.

### 4.3 Conservación de datos durante las correcciones

Antes de retirar columnas se crearon las tablas de respaldo de Venta y Empleado_Turno. Las consultas de Supabase mostraron 50 ventas antes y después y 10 asignaciones antes y después. Se conservaron los identificadores y relaciones comerciales que continúan en el modelo.

![Figura 1. Conservación de 50 ventas durante la corrección.](evidencias/01_ventas_conservadas.png)

![Figura 2. Conservación de 10 asignaciones de turnos durante la corrección.](evidencias/02_turnos_conservados.png)

### 4.4 Definición SQL de las tablas y restricciones finales

El siguiente DDL sirve de referencia para el gráfico físico. El archivo fase3_instalacion_completa.sql contiene además índices, vistas, carga de datos y funciones y triggers de la fase.

```sql
-- Referencia para dibujar el modelo físico corregido.
-- Para instalar con datos y triggers usar fase3_instalacion_completa.sql.
BEGIN;
CREATE SCHEMA farmacia;
SET LOCAL search_path = farmacia, pg_catalog;

CREATE TABLE ciudad (
    id_ciudad integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nombre_ciudad varchar(100) NOT NULL CHECK (btrim(nombre_ciudad) <> '')
);

CREATE TABLE sucursal (
    id_sucursal integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nombre_sucursal varchar(100) NOT NULL CHECK (btrim(nombre_sucursal) <> ''),
    direccion_sucursal varchar(200) NOT NULL,
    telefono_sucursal varchar(20),
    id_ciudad integer NOT NULL REFERENCES ciudad ON DELETE RESTRICT
);

CREATE TABLE cargo (
    id_cargo integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nombre_cargo varchar(100) NOT NULL UNIQUE,
    desc_cargo varchar(255),
    sueldo_base_cargo numeric(10,2) NOT NULL CHECK (sueldo_base_cargo >= 0)
);

CREATE TABLE empleado (
    id_empleado integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nombre_emp varchar(100) NOT NULL,
    direccion_emp varchar(200),
    fecha_nac_emp date NOT NULL,
    fecha_ingreso_emp date NOT NULL,
    telefono_emp varchar(20),
    titulo_emp varchar(100),
    id_sucursal integer NOT NULL REFERENCES sucursal ON DELETE RESTRICT,
    id_cargo integer NOT NULL REFERENCES cargo ON DELETE RESTRICT,
    CONSTRAINT ck_empleado_fechas CHECK (fecha_ingreso_emp >= fecha_nac_emp)
);

CREATE TABLE ciudad_farmaceutico (
    id_ciudad integer PRIMARY KEY REFERENCES ciudad ON DELETE RESTRICT,
    id_empleado integer NOT NULL REFERENCES empleado ON DELETE RESTRICT
);

CREATE TABLE salario (
    id_salario integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    id_empleado integer NOT NULL REFERENCES empleado ON DELETE RESTRICT,
    anio_sal smallint NOT NULL CHECK (anio_sal > 0),
    mes_sal smallint NOT NULL CHECK (mes_sal BETWEEN 1 AND 12),
    sueldo_base_sal numeric(10,2) NOT NULL CHECK (sueldo_base_sal >= 0),
    monto_antiguedad_sal numeric(10,2) NOT NULL DEFAULT 0 CHECK (monto_antiguedad_sal >= 0),
    bonos_sal numeric(10,2) NOT NULL DEFAULT 0 CHECK (bonos_sal >= 0),
    descuentos_sal numeric(10,2) NOT NULL DEFAULT 0 CHECK (descuentos_sal >= 0),
    total_ganado_sal numeric(12,2) GENERATED ALWAYS AS
        (sueldo_base_sal + monto_antiguedad_sal + bonos_sal) STORED,
    total_cobrar_sal numeric(12,2) GENERATED ALWAYS AS
        (sueldo_base_sal + monto_antiguedad_sal + bonos_sal - descuentos_sal) STORED,
    fecha_elab_sal date NOT NULL,
    fecha_cobro_sal date,
    CONSTRAINT uq_salario_periodo UNIQUE (id_empleado, anio_sal, mes_sal),
    CONSTRAINT ck_salario_pago CHECK (fecha_cobro_sal IS NULL OR fecha_cobro_sal >= fecha_elab_sal)
);

CREATE TABLE cliente (
    id_cliente integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nombres_cli varchar(100) NOT NULL,
    apellidos_cli varchar(100) NOT NULL,
    telefono_cli varchar(20),
    direccion_cli varchar(200)
);

CREATE TABLE turno (
    id_turno integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nombre_turno varchar(100) NOT NULL,
    hora_inicio_turno time NOT NULL,
    hora_fin_turno time NOT NULL,
    CONSTRAINT ck_turno_duracion CHECK (hora_inicio_turno <> hora_fin_turno)
);

CREATE TABLE empleado_turno (
    id_empleado_turno integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    id_empleado integer NOT NULL REFERENCES empleado ON DELETE RESTRICT,
    id_turno integer NOT NULL REFERENCES turno ON DELETE RESTRICT,
    fecha_inicio_et date NOT NULL,
    fecha_fin_et date NOT NULL,
    CONSTRAINT ck_empleado_turno_periodo CHECK (fecha_inicio_et <= fecha_fin_et),
    CONSTRAINT uq_empleado_turno UNIQUE
        (id_empleado, id_turno, fecha_inicio_et, fecha_fin_et)
);

CREATE TABLE categoria (
    id_categoria integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nombre_categoria varchar(100) NOT NULL UNIQUE
);

CREATE TABLE producto (
    codigo_producto varchar(20) PRIMARY KEY CHECK (btrim(codigo_producto) <> ''),
    nombre_prod varchar(100) NOT NULL,
    desc_prod varchar(255),
    presentacion_prod varchar(100) NOT NULL,
    precio_compra_prod numeric(10,2) NOT NULL CHECK (precio_compra_prod >= 0),
    precio_venta_prod numeric(10,2) NOT NULL CHECK (precio_venta_prod >= 0),
    id_categoria integer NOT NULL REFERENCES categoria ON DELETE RESTRICT
);

CREATE TABLE laboratorio (
    id_laboratorio integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nombre_lab varchar(100) NOT NULL,
    telefono_lab varchar(20),
    pais_origen_lab varchar(100) NOT NULL
);

CREATE TABLE medicamento (
    codigo_producto varchar(20) PRIMARY KEY REFERENCES producto ON DELETE RESTRICT,
    fecha_venc_med date NOT NULL,
    accion_terap_med varchar(200) NOT NULL,
    id_laboratorio integer NOT NULL REFERENCES laboratorio ON DELETE RESTRICT
);

CREATE TABLE monodroga (
    id_monodroga integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nombre_mono varchar(100) NOT NULL UNIQUE,
    desc_mono varchar(255)
);

CREATE TABLE medicamento_monodroga (
    codigo_producto varchar(20) NOT NULL REFERENCES medicamento ON DELETE RESTRICT,
    id_monodroga integer NOT NULL REFERENCES monodroga ON DELETE RESTRICT,
    PRIMARY KEY (codigo_producto, id_monodroga)
);

CREATE TABLE stock (
    id_sucursal integer NOT NULL REFERENCES sucursal ON DELETE RESTRICT,
    codigo_producto varchar(20) NOT NULL REFERENCES producto ON DELETE RESTRICT,
    cantidad_stock integer NOT NULL DEFAULT 0 CHECK (cantidad_stock >= 0),
    PRIMARY KEY (id_sucursal, codigo_producto)
);

CREATE TABLE descuento (
    id_descuento integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    desc_descuento varchar(255) NOT NULL,
    porcentaje_desc numeric(5,2) NOT NULL CHECK (porcentaje_desc > 0 AND porcentaje_desc <= 100),
    fecha_inicio_desc date NOT NULL,
    fecha_fin_desc date NOT NULL,
    id_sucursal integer NOT NULL REFERENCES sucursal ON DELETE RESTRICT,
    codigo_producto varchar(20) NOT NULL REFERENCES producto ON DELETE RESTRICT,
    CONSTRAINT ck_descuento_periodo CHECK (fecha_inicio_desc <= fecha_fin_desc)
);

CREATE TABLE rol (
    id_rol integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nombre_rol varchar(100) NOT NULL UNIQUE,
    desc_rol varchar(255)
);

CREATE TABLE usuario (
    id_usuario integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nombre_usuario varchar(50) NOT NULL UNIQUE,
    contrasena_hash varchar(255) NOT NULL,
    estado_usuario varchar(20) NOT NULL DEFAULT 'ACTIVO'

       CHECK (estado_usuario IN ('ACTIVO', 'INACTIVO')),
   id_empleado integer NOT NULL UNIQUE REFERENCES empleado ON DELETE RESTRICT,
   id_rol integer NOT NULL REFERENCES rol ON DELETE RESTRICT
);

CREATE TABLE venta (
    id_venta integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    fecha_venta timestamp without time zone NOT NULL,
    id_sucursal integer NOT NULL REFERENCES sucursal ON DELETE RESTRICT,
    id_empleado integer NOT NULL REFERENCES empleado ON DELETE RESTRICT,
    id_cliente integer REFERENCES cliente ON DELETE RESTRICT
);

CREATE TABLE detalle_venta (
    id_venta integer NOT NULL REFERENCES venta ON DELETE RESTRICT,
    codigo_producto varchar(20) NOT NULL REFERENCES producto ON DELETE RESTRICT,
    cantidad_det integer NOT NULL CHECK (cantidad_det > 0),
    precio_venta_det numeric(10,2) NOT NULL CHECK (precio_venta_det >= 0),
    PRIMARY KEY (id_venta, codigo_producto)
);

CREATE TABLE auditoria (
    id_auditoria bigint GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    id_usuario integer REFERENCES usuario ON DELETE RESTRICT,
    fecha_hora_aud timestamp with time zone NOT NULL DEFAULT CURRENT_TIMESTAMP,
    operacion_aud varchar(20) NOT NULL CHECK (operacion_aud IN ('INSERT', 'UPDATE', 'DELETE')),
    entidad_aud varchar(100) NOT NULL,
    clave_registro_aud varchar(255) NOT NULL,
    valores_antes_aud jsonb,
    valores_despues_aud jsonb
);

CREATE TABLE farmacia.permiso (
    id_permiso integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    codigo_permiso varchar(80) NOT NULL UNIQUE,
    descripcion_permiso text NOT NULL
);

CREATE TABLE farmacia.rol_permiso (
    id_rol integer NOT NULL REFERENCES farmacia.rol(id_rol) ON DELETE RESTRICT,
    id_permiso integer NOT NULL REFERENCES farmacia.permiso(id_permiso) ON DELETE RESTRICT,
    PRIMARY KEY (id_rol, id_permiso)
);

ALTER TABLE empleado
ADD CONSTRAINT empleado_debe_tener_usuario_fk
FOREIGN KEY (id_empleado) REFERENCES usuario(id_empleado)
DEFERRABLE INITIALLY DEFERRED;
COMMIT;
```

## 5. Motor de base de datos

Se mantiene PostgreSQL, alojado en Supabase, igual que en fase 2. No se realizó un cambio de motor. PostgreSQL permite implementar las claves, restricciones, transacciones, funciones PL/pgSQL y triggers utilizados en el proyecto.

SQL es el lenguaje de las instrucciones y PL/pgSQL permite escribir la lógica de las funciones. Supabase proporciona el alojamiento y el editor desde el cual se ejecutaron los scripts; no sustituye a PostgreSQL como motor.

La identidad del usuario de negocio se indica dentro de cada transacción con establecer_usuario_auditoria(id_usuario). Este valor identifica al responsable en las pruebas SQL; no representa un inicio de sesión de la aplicación. Las cuentas de demostración permanecen inactivas. La fecha de la venta usa la hora local America/La_Paz, mientras que la bitácora guarda timestamp with time zone.

La demostración se organiza en una sola laptop, con acceso a la base, los scripts ordenados y el documento. El enunciado no exige cambiar de motor ni instalar un motor distinto.

## 6. Datos de prueba y proceso de preparación

### 6.1 Origen y método de llenado

Se reutilizaron los datos sintéticos del proyecto de fase 2, preparados con apoyo de IA y organizados según las dependencias entre tablas. Son datos de demostración académica: ciudades, sucursales, cargos, empleados, clientes, productos, medicamentos y operaciones comerciales de 2026.

La carga sigue este orden: catálogos y sucursales; personal y turnos; productos, laboratorios y composición de medicamentos; cuentas; ventas y detalles; existencias y registros históricos de ejemplo. En la instalación completa, las correcciones de cuentas se aplican después de cargar la base original y los triggers se instalan al terminar la carga histórica.

Se recuperó el SQL de estructura y datos del anexo del documento de fase 2 y se incorporaron los scripts de corrección y los mecanismos implementados. La instalación completa se comprobó en una base temporal de PostgreSQL 18. No se atribuyen al archivo original los registros adicionales que aparecieron posteriormente en Supabase.

### 6.2 Datos observados y datos reproducibles

| Conjunto | Supabase: inspección de la sesión | Instalación desde el documento de fase 2, con correcciones |
| --- | --- | --- |
| Empleados | 11 | 11 |
| Usuarios | 11 después de las correcciones | 11 después de las correcciones |
| Ventas | 50 | 46 |
| Detalles de venta | 124 | 116 |
| Filas de stock | 32 | 32 |
| Asignaciones de turno | 10 | 10 |
| Auditoría histórica de ejemplo | 32 | 32 |

La diferencia de ventas y detalles corresponde a que la base usada durante la sesión contiene registros adicionales al anexo original. El SQL entregado reproduce los datos disponibles en el documento; no constituye una exportación exacta de la base actual de Supabase.

![Figura 3. Conteos observados en Supabase antes de incorporar las nuevas bitácoras.](evidencias/04_inspeccion.png)

### 6.3 Coherencia de las pruebas

Cada venta conserva la sucursal, el empleado y los precios unitarios de sus detalles. El saldo original de inventario ya descuenta las ventas históricas, por lo que no se vuelven a procesar con los triggers nuevos. Las 32 filas antiguas de Auditoria son ejemplos cargados previamente; las evidencias de automatización corresponden a las pruebas de la sección 7.

Las pruebas usan transacciones que finalizan con ROLLBACK. Esto permite comprobar cambios de precio, descuento de existencias y registros de bitácora sin conservar datos temporales. Las secuencias IDENTITY pueden avanzar aunque una prueba se revierta; los saltos no implican pérdida de registros.

Los archivos 05_prueba_precio_final.sql, 06_prueba_stock_final.sql y 06_prueba_stock_adicional_final.sql agregan el contexto de usuario requerido al repetir las pruebas sobre la instalación final. Los archivos originales se conservan como registro de los casos ejecutados antes de instalar todos los mecanismos. Los bloques 07 y 08 ya incluyen la preparación del actor en sus pruebas.

## 7. Scripts de triggers y bitácoras, implementación y evidencias de ejecución

### 7.1 Correspondencia con los seis mecanismos solicitados

| Mecanismo | Tablas y funciones principales | Resultado documentado |
| --- | --- | --- |
| Control de stock | Detalle_Venta; validar_stock_venta | Cantidad excesiva y producto sin inventario rechazados. |
| Actualización automática de inventario | Detalle_Venta y Stock; descontar_stock_venta | Descuento exacto de una unidad y rechazo sin descuento adicional. |
| Validación del precio | Producto; validar_precio_producto | Precio cero y negativo rechazados; positivo aceptado. |
| Bitácora de ventas | Venta y Auditoria; iniciar_bitacora_venta y finalizar_bitacora_venta | Usuario original, acción, identificador y total comprobados. |
| Bitácora de precios | Producto y Auditoria; auditar_precio_producto | Valores anterior/nuevo y usuario comprobados; precio sin cambio no genera registro. |
| Bitácora de stock | Stock y Auditoria; auditar_stock | Cambio de cantidades con y sin actor y movimiento de venta comprobados. |

La inspección de Supabase confirma siete triggers para los seis mecanismos solicitados. La bitácora de ventas utiliza dos triggers para capturar al usuario y completar el total.

![Figura 4. Triggers instalados para los seis mecanismos de la fase 3.](evidencias/13_triggers_requeridos.png)

### 7.2 Control de stock y descuento automático

validar_stock_venta se ejecuta antes del INSERT de Detalle_Venta. Verifica cantidad positiva, existencia de la venta, existencia de inventario para su sucursal/producto y disponibilidad suficiente. Si falla, genera un error e impide insertar el detalle. descontar_stock_venta se ejecuta después del INSERT y resta las unidades vendidas. El descuento forma parte de la misma transacción.

El alcance de estos triggers corresponde al INSERT de Detalle_Venta solicitado en el enunciado. Al insertar un detalle también se completa el total almacenado en la bitácora de esa venta.

| Prueba | Resultado compartido |
| --- | --- |
| Venta válida | Correcto: descontó exactamente una unidad. |
| Stock insuficiente | Correcto: rechazado sin descuento adicional. |
| Producto sin inventario | Correcto: rechazado sin crear detalle. |

### 7.3 Validación del precio de venta

validar_precio_producto y trg_validar_precio_producto actúan antes de insertar un producto o actualizar su precio. Un precio nulo genera error de obligatoriedad y un precio menor o igual que cero genera error de validación.

| Caso ejecutado | Resultado comprobado |
| --- | --- |
| UPDATE de P001 con precio cero | Rechazado por el mensaje esperado del trigger. |
| UPDATE de P001 con precio negativo | Rechazado por el mensaje esperado del trigger. |
| INSERT de un producto temporal con precio cero | Rechazado por el mensaje esperado del trigger. |
| UPDATE de P001 con precio 25,50 | Aceptado y verificado antes de ROLLBACK. |

Resultado proporcionado durante la sesión, transcrito de la salida JSON:

```text
Correcto: UPDATE cero y negativo rechazados, INSERT cero rechazado y precio positivo aceptado
```

No se dispone de una captura de esa prueba original; se conserva su resultado textual y el script reproducible. La captura de la inspección confirma la presencia del trigger de validación. El rechazo de nulos está implementado, pero no se presenta como un caso probado en esta salida.

### 7.4 Bitácoras de precios y stock

La tabla Auditoria almacena id_usuario, fecha_hora_aud, operacion_aud, entidad_aud, clave_registro_aud y los JSONB de valores anteriores/nuevos. El contexto del actor se configura con establecer_usuario_auditoria y se consulta mediante usuario_auditoria. El valor dura únicamente la transacción y se valida que el usuario exista.

Para un cambio real de precio, auditar_precio_producto guarda código, nombre y precios anterior/nuevo con acción UPDATE. Una actualización que mantiene el precio no genera evento. Para Stock, auditar_stock guarda sucursal, código, nombre y cantidades anteriores/nuevas; admite actor nulo cuando no está disponible. También se ejecuta cuando el inventario cambia por un detalle vendido.

![Figura 5. Triggers de las bitácoras de precios y stock instalados.](evidencias/08_triggers_bitacoras.png)

| Prueba | Resultado |
| --- | --- |
| Cambio de precio con usuario | Correcto. |
| Precio sin cambios no genera registro | Correcto. |
| Cambio de stock con usuario | Correcto. |
| Stock sin usuario disponible | Correcto. |
| Precio sin usuario rechazado | Correcto. |
| Usuario inexistente rechazado | Correcto. |

![Figura 6. Seis pruebas de bitácoras de precios y stock correctas.](evidencias/09_pruebas_bitacoras.png)

El trigger de Stock se ejecuta después de UPDATE de cantidad_stock y registra únicamente los cambios reales de cantidad.

### 7.5 Bitácora de registro de ventas

Al insertar una venta, iniciar_bitacora_venta guarda inmediatamente el usuario ejecutor, fecha y hora, acción INSERT e identificador. El registro queda pendiente dentro de la transacción. finalizar_bitacora_venta es un constraint trigger diferible que completa el total desde SUM(cantidad_det * precio_venta_det) una vez incorporados los detalles.

El cálculo utiliza el precio histórico del detalle y conserva al actor original aunque cambie el contexto SQL. Cada INSERT posterior de detalle actualiza el total registrado para la venta.

Al registrar una venta se indica el usuario ejecutor. Su total se calcula con los detalles disponibles y se completa con cada nuevo detalle insertado. Una cabecera que aún no tiene detalles queda con total cero.

| Prueba | Resultado |
| --- | --- |
| Venta sin usuario rechazada | Correcto. |
| Venta registrada con total y usuario original | Correcto. |
| Descuento de venta genera bitácora de stock | Correcto. |

La prueba fuerza la ejecución del trigger diferido mediante SET CONSTRAINTS antes de consultar los resultados y termina con ROLLBACK. Los resultados de las tres comprobaciones se verificaron también sobre la revisión de los scripts en PostgreSQL 18 temporal.

### 7.6 Ejemplo de uso para registrar una venta

El siguiente bloque muestra el flujo de demostración sobre los datos originales. El usuario 2 corresponde al cajero de la sucursal 1 y el empleado 4 es su vendedor. Al terminar se revierte la operación para no conservar datos de ejemplo. Para una operación real se confirma la transacción con COMMIT y el trigger diferido completa la bitácora.

```sql
BEGIN;
SELECT farmacia.establecer_usuario_auditoria(2);
DO $$
DECLARE nueva_venta integer;
BEGIN
    INSERT INTO farmacia.venta (fecha_venta, id_sucursal, id_empleado, id_cliente)
    VALUES (CURRENT_TIMESTAMP AT TIME ZONE 'America/La_Paz', 1, 4, 1)
    RETURNING id_venta INTO nueva_venta;

    INSERT INTO farmacia.detalle_venta
        (id_venta, codigo_producto, cantidad_det, precio_venta_det)
    SELECT nueva_venta, codigo_producto, 1, precio_venta_prod
    FROM farmacia.producto WHERE codigo_producto = 'P001';
END;
$$;
SET CONSTRAINTS farmacia.trg_finalizar_bitacora_venta IMMEDIATE;
SELECT id_usuario, fecha_hora_aud, operacion_aud,
       clave_registro_aud, valores_despues_aud
FROM farmacia.auditoria
WHERE entidad_aud = 'venta'
ORDER BY id_auditoria DESC LIMIT 1;
ROLLBACK;
```

### 7.7 Scripts completos de instalación de los mecanismos

Los siguientes bloques contienen los seis mecanismos solicitados. La revisión se comprobó en PostgreSQL 18 temporal y se aplicó en Supabase mediante 10_ajustar_al_enunciado.sql. La figura de inspección de esta sección muestra los siete triggers instalados. Para crear otra base se utiliza fase3_instalacion_completa.sql.

### 7.7.1 Validación de precio

**Archivo: 05_trigger_precio.sql**

```sql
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
```

### 7.7.2 Control y descuento de inventario

**Archivo: 06_triggers_stock.sql**

```sql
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
```

### 7.7.3 Bitácoras de precios y stock

**Archivo: 07_bitacoras_precio_stock.sql**

```sql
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
```

### 7.7.4 Bitácora de ventas

**Archivo: 08_bitacora_ventas.sql**

```sql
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
```

### 7.8 Archivos de prueba

Los siguientes archivos se incluyen en la carpeta sql del paquete de entrega.

- Validación de precios. `05_prueba_precio_final.sql`
- Control de stock. `06_prueba_stock_final.sql` y `06_prueba_stock_adicional_final.sql`
- Bitácoras de precios y stock. `07_prueba_bitacoras.sql`
- Bitácora de ventas. `08_prueba_bitacora_ventas.sql`

### 7.9 Fuentes y material de entrega

- Trabajo 3 - Practica Triggers y Bitacoras.pdf: enunciado de fase 3 y estructura de los siete apartados.
- Trabajo_Farmacias_Fase2.docx.pdf: diseño anterior, estructura SQL y datos sintéticos originales.
- Scripts del proyecto: correcciones y bloques de implementación 05–08.
- Capturas reales de Supabase compartidas por el grupo y resultados textuales de la prueba original de precios.

El material entregado incluye el informe editable, su PDF, el SQL de instalación completa y los scripts de prueba. Antes de imprimir deben insertarse los gráficos ER y físico en los espacios de las secciones 3.2 y 4.1, verificando que sus textos y relaciones sean legibles. La presentación se realiza con todos los integrantes y la base y scripts en una sola laptop, conforme al enunciado.

## Anexos

### Anexo A. Corrección de Venta

```sql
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
```

### Anexo B. Corrección de Empleado_Turno

```sql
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
```

### Anexo C. Empleados y usuarios

```sql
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
```

### Anexo D. Catálogo y asignación de permisos

```sql
-- Catálogo y asignación de permisos de negocio.
-- Este script NO aplica todavía controles de acceso a tablas o funciones.
BEGIN;

CREATE TABLE farmacia.permiso (
    id_permiso integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    codigo_permiso varchar(80) NOT NULL UNIQUE,
    descripcion_permiso text NOT NULL
);

CREATE TABLE farmacia.rol_permiso (
    id_rol integer NOT NULL REFERENCES farmacia.rol(id_rol) ON DELETE RESTRICT,
    id_permiso integer NOT NULL REFERENCES farmacia.permiso(id_permiso) ON DELETE RESTRICT,
    PRIMARY KEY (id_rol, id_permiso)
);

INSERT INTO farmacia.permiso (codigo_permiso, descripcion_permiso) VALUES
('usuarios.administrar', 'Administrar cuentas de empleados'),
('roles.administrar', 'Administrar roles y asignaciones de permisos'),
('productos.consultar', 'Consultar productos y precios'),
('productos.administrar', 'Crear y modificar datos del catálogo'),
('precios.modificar', 'Modificar precios de venta'),
('ventas.registrar', 'Registrar ventas'),
('ventas.consultar', 'Consultar ventas'),
('stock.consultar', 'Consultar existencias'),
('stock.ajustar', 'Realizar ajustes de inventario con motivo'),
('bitacoras.consultar', 'Consultar el historial de operaciones'),
('reportes.consultar', 'Consultar reportes comerciales');

-- Administrador: todos los permisos del catálogo actual.
INSERT INTO farmacia.rol_permiso (id_rol, id_permiso)
SELECT r.id_rol, p.id_permiso
FROM farmacia.rol r CROSS JOIN farmacia.permiso p
WHERE r.nombre_rol = 'Administrador';

-- Encargado: operaciones de su sucursal; alcance pendiente de implementar.
INSERT INTO farmacia.rol_permiso (id_rol, id_permiso)
SELECT r.id_rol, p.id_permiso
FROM farmacia.rol r CROSS JOIN farmacia.permiso p
WHERE r.nombre_rol = 'Encargado de Farmacia'
  AND p.codigo_permiso IN (
    'productos.consultar', 'ventas.registrar', 'ventas.consultar',
    'stock.consultar', 'stock.ajustar', 'bitacoras.consultar', 'reportes.consultar'
  );

INSERT INTO farmacia.rol_permiso (id_rol, id_permiso)
SELECT r.id_rol, p.id_permiso
FROM farmacia.rol r CROSS JOIN farmacia.permiso p
WHERE r.nombre_rol = 'Cajero'
  AND p.codigo_permiso IN ('productos.consultar', 'ventas.registrar', 'stock.consultar');

INSERT INTO farmacia.rol_permiso (id_rol, id_permiso)
SELECT r.id_rol, p.id_permiso
FROM farmacia.rol r CROSS JOIN farmacia.permiso p
WHERE r.nombre_rol = 'Farmaceutico'
  AND p.codigo_permiso IN ('productos.consultar', 'stock.consultar');

COMMENT ON TABLE farmacia.rol_permiso IS
'Permisos de negocio asignados. Su cumplimiento y el alcance por sucursal requieren controles de acceso adicionales.';

COMMIT;

SELECT r.nombre_rol, count(rp.id_permiso) AS cantidad_permisos,
       string_agg(p.codigo_permiso, ', ' ORDER BY p.codigo_permiso) AS permisos
FROM farmacia.rol r
LEFT JOIN farmacia.rol_permiso rp ON rp.id_rol = r.id_rol
LEFT JOIN farmacia.permiso p ON p.id_permiso = rp.id_permiso
GROUP BY r.id_rol, r.nombre_rol
ORDER BY r.nombre_rol;
```

### Anexo E. Trigger de validación de precios

```sql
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
```

### Anexo F. Prueba de validación de precios

La prueba está disponible en el archivo `05_prueba_precio.sql`. Los casos y sus resultados se documentan en la sección 7.3.

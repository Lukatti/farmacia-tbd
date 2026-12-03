"""Campos de los formularios y relaciones ya definidas en el esquema farmacia."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    name: str
    label: str
    kind: str = 'text'
    required: bool = True
    reference: str | None = None
    minimum: int | float | None = None
    maximum: int | float | None = None
    choices: tuple[str, ...] = ()
    max_length: int | None = None


@dataclass(frozen=True)
class Entity:
    title: str
    key: tuple[str, ...]
    fields: tuple[Field, ...]
    label_field: str
    allow_create: bool = True
    allow_delete: bool = True
    extra_columns: tuple[str, ...] = ()


ENTITIES = {
    'sucursal': Entity('Sucursales', ('id_sucursal',), (
        Field('nombre_sucursal', 'Nombre de sucursal', max_length=100),
        Field('direccion_sucursal', 'Dirección', max_length=200),
        Field('telefono_sucursal', 'Teléfono', required=False, max_length=20),
        Field('id_ciudad', 'Ciudad', reference='ciudad'),
    ), 'nombre_sucursal'),
    'empleado': Entity('Empleados', ('id_empleado',), (
        Field('nombre_emp', 'Nombre completo', max_length=100),
        Field('direccion_emp', 'Dirección', required=False, max_length=200),
        Field('fecha_nac_emp', 'Fecha de nacimiento', kind='date'),
        Field('fecha_ingreso_emp', 'Fecha de ingreso', kind='date'),
        Field('telefono_emp', 'Teléfono', required=False, max_length=20),
        Field('titulo_emp', 'Título', required=False, max_length=100),
        Field('id_sucursal', 'Sucursal', reference='sucursal'),
        Field('id_cargo', 'Cargo', reference='cargo'),
    ), 'nombre_emp'),
    'producto': Entity('Productos', ('codigo_producto',), (
        Field('codigo_producto', 'Código de producto', max_length=20),
        Field('nombre_prod', 'Nombre de producto', max_length=100),
        Field('desc_prod', 'Descripción', required=False, max_length=255),
        Field('presentacion_prod', 'Presentación', max_length=100),
        Field('precio_compra_prod', 'Precio de compra (Bs)', kind='money', minimum=0),
        Field('precio_venta_prod', 'Precio de venta (Bs)', kind='money', minimum=0.01),
        Field('id_categoria', 'Categoría', reference='categoria'),
    ), 'nombre_prod'),
    'medicamento': Entity('Medicamentos', ('codigo_producto',), (
        Field('codigo_producto', 'Producto', reference='producto'),
        Field('fecha_venc_med', 'Fecha de vencimiento', kind='date'),
        Field('accion_terap_med', 'Acción terapéutica', max_length=200),
        Field('id_laboratorio', 'Laboratorio', reference='laboratorio'),
    ), 'codigo_producto'),
    'stock': Entity('Inventario', ('id_sucursal', 'codigo_producto'), (
        Field('id_sucursal', 'Sucursal', reference='sucursal'),
        Field('codigo_producto', 'Producto', reference='producto'),
        Field('cantidad_stock', 'Cantidad disponible', kind='integer', minimum=0),
    ), 'codigo_producto'),
    'cliente': Entity('Clientes', ('id_cliente',), (
        Field('nombres_cli', 'Nombres', max_length=100),
        Field('apellidos_cli', 'Apellidos', max_length=100),
        Field('telefono_cli', 'Teléfono', required=False, max_length=20),
        Field('direccion_cli', 'Dirección', required=False, max_length=200),
    ), 'nombres_cli'),
    'descuento': Entity('Descuentos', ('id_descuento',), (
        Field('desc_descuento', 'Descripción', max_length=255),
        Field('porcentaje_desc', 'Porcentaje (%)', kind='money', minimum=0.01, maximum=100),
        Field('fecha_inicio_desc', 'Fecha de inicio', kind='date'),
        Field('fecha_fin_desc', 'Fecha de fin', kind='date'),
        Field('id_sucursal', 'Sucursal', reference='sucursal'),
        Field('codigo_producto', 'Producto', reference='producto'),
    ), 'desc_descuento'),
    'salario': Entity('Planillas salariales', ('id_salario',), (
        Field('id_empleado', 'Empleado', reference='empleado'),
        Field('anio_sal', 'Año', kind='integer', minimum=1, maximum=32767),
        Field('mes_sal', 'Mes', kind='integer', minimum=1, maximum=12),
        Field('sueldo_base_sal', 'Sueldo base (Bs)', kind='money', minimum=0),
        Field('monto_antiguedad_sal', 'Antigüedad (Bs)', kind='money', minimum=0),
        Field('bonos_sal', 'Bonos (Bs)', kind='money', minimum=0),
        Field('descuentos_sal', 'Descuentos (Bs)', kind='money', minimum=0),
        Field('fecha_elab_sal', 'Fecha de elaboración', kind='date'),
        Field('fecha_cobro_sal', 'Fecha de cobro', kind='date', required=False),
    ), 'id_salario', extra_columns=('total_ganado_sal', 'total_cobrar_sal')),
    'usuario': Entity('Usuarios', ('id_usuario',), (
        Field('nombre_usuario', 'Nombre de usuario', max_length=50),
        Field('estado_usuario', 'Estado', kind='choice', choices=('ACTIVO', 'INACTIVO')),
        Field('id_empleado', 'Empleado', reference='empleado'),
        Field('id_rol', 'Rol', reference='rol'),
        Field('password', 'Contraseña nueva', kind='password', required=False),
    ), 'nombre_usuario', allow_create=False, allow_delete=False),
}

# Identificadores y SQL definidos por la aplicación, fuera de los valores de los formularios.
LOOKUPS = {
    'ciudad': 'SELECT id_ciudad AS id, nombre_ciudad AS label FROM farmacia.ciudad ORDER BY nombre_ciudad',
    'sucursal': 'SELECT id_sucursal AS id, nombre_sucursal AS label FROM farmacia.sucursal ORDER BY nombre_sucursal',
    'cargo': 'SELECT id_cargo AS id, nombre_cargo AS label FROM farmacia.cargo ORDER BY nombre_cargo',
    'categoria': 'SELECT id_categoria AS id, nombre_categoria AS label FROM farmacia.categoria ORDER BY nombre_categoria',
    'laboratorio': 'SELECT id_laboratorio AS id, nombre_lab AS label FROM farmacia.laboratorio ORDER BY nombre_lab',
    'producto': "SELECT codigo_producto AS id, codigo_producto || ' · ' || nombre_prod AS label FROM farmacia.producto ORDER BY codigo_producto",
    'empleado': 'SELECT id_empleado AS id, nombre_emp AS label FROM farmacia.empleado ORDER BY nombre_emp',
    'rol': 'SELECT id_rol AS id, nombre_rol AS label FROM farmacia.rol ORDER BY nombre_rol',
}

COLUMN_LABELS = {
    'id_sucursal': 'N.º sucursal', 'id_empleado': 'N.º empleado', 'id_cliente': 'N.º cliente',
    'id_usuario': 'N.º usuario', 'id_descuento': 'N.º descuento', 'id_salario': 'N.º planilla',
    'total_ganado_sal': 'Total ganado (Bs)', 'total_cobrar_sal': 'Total a cobrar (Bs)',
}
for entity in ENTITIES.values():
    for field in entity.fields:
        COLUMN_LABELS.setdefault(field.name, field.label)

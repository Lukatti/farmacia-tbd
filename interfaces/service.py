"""Operaciones de las interfaces sobre el modelo PostgreSQL de las fases anteriores."""
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date, datetime, time
from decimal import Decimal, ROUND_HALF_UP
import base64
import hashlib
import secrets
from zoneinfo import ZoneInfo

import psycopg
from psycopg import sql
from psycopg.rows import dict_row

from interfaces.catalog import ENTITIES, LOOKUPS


@dataclass(frozen=True)
class SaleLine:
    code: str
    quantity: int
    discount_id: int | None = None
    expected_price: Decimal | None = None


def hash_password(password: str) -> str:
    if not password:
        raise ValueError('Escribe una contraseña para la cuenta.')
    salt = secrets.token_hex(16)
    iterations = 260000
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), iterations)
    return f'pbkdf2_sha256${iterations}${salt}${base64.b64encode(digest).decode()}'


class PharmacyService:
    def __init__(self, dsn: str):
        self.dsn = dsn

    @contextmanager
    def write(self, actor: int, connection=None):
        if connection is not None:
            with connection.transaction():
                connection.execute("SET LOCAL TIME ZONE 'America/La_Paz'")
                connection.execute('SELECT farmacia.establecer_usuario_auditoria(%s)', (actor,))
                yield connection
        else:
            with psycopg.connect(self.dsn, row_factory=dict_row, connect_timeout=6, prepare_threshold=None) as conn:
                conn.execute("SET LOCAL TIME ZONE 'America/La_Paz'")
                conn.execute('SELECT farmacia.establecer_usuario_auditoria(%s)', (actor,))
                yield conn

    def query(self, query, params=()):
        with psycopg.connect(self.dsn, row_factory=dict_row, connect_timeout=6, prepare_threshold=None) as conn:
            return conn.execute(query, params).fetchall()

    def choices(self, name):
        return {row['id']: row['label'] for row in self.query(LOOKUPS[name])}

    def users(self):
        return self.query('''SELECT u.id_usuario, u.nombre_usuario, u.estado_usuario,
            e.nombre_emp, e.id_empleado, e.id_sucursal, r.nombre_rol
            FROM farmacia.usuario u JOIN farmacia.empleado e USING (id_empleado)
            JOIN farmacia.rol r USING (id_rol) ORDER BY u.id_usuario''')

    def rows(self, name):
        entity = ENTITIES[name]
        columns = list(entity.key)
        columns.extend(field.name for field in entity.fields if field.name not in columns and field.kind != 'password')
        columns.extend(entity.extra_columns)
        query = sql.SQL('SELECT {} FROM {} ORDER BY {}').format(
            sql.SQL(', ').join(map(sql.Identifier, columns)),
            sql.Identifier('farmacia', name),
            sql.SQL(', ').join(map(sql.Identifier, entity.key)),
        )
        return self.query(query)

    @staticmethod
    def keys(name, key):
        expected = len(ENTITIES[name].key)
        values = key if isinstance(key, tuple) else (key,)
        if len(values) != expected:
            raise ValueError('Identificador de registro incompleto.')
        return values

    @staticmethod
    def where_key(name):
        return sql.SQL(' AND ').join(sql.SQL('{} = %s').format(sql.Identifier(k)) for k in ENTITIES[name].key)

    def save(self, name, values, key, actor, connection=None):
        entity = ENTITIES[name]
        allowed = {field.name for field in entity.fields}
        if not values or set(values) - allowed:
            raise ValueError('Los campos enviados no corresponden al formulario.')
        values = dict(values)
        password = values.pop('password', None)
        if password:
            values['contrasena_hash'] = hash_password(password)
        if key is not None:
            for column in entity.key:
                values.pop(column, None)
        if not values:
            raise ValueError('Completa los datos del registro.')
        if key is None and not entity.allow_create:
            raise ValueError('La cuenta se crea desde el formulario de empleados.')
        with self.write(actor, connection) as conn:
            if key is None:
                statement = sql.SQL('INSERT INTO {} ({}) VALUES ({}) RETURNING {}').format(
                    sql.Identifier('farmacia', name),
                    sql.SQL(', ').join(map(sql.Identifier, values)),
                    sql.SQL(', ').join(sql.Placeholder() for _ in values),
                    sql.SQL(', ').join(map(sql.Identifier, entity.key)),
                )
                result = conn.execute(statement, list(values.values())).fetchone()
            else:
                assignments = sql.SQL(', ').join(sql.SQL('{} = %s').format(sql.Identifier(k)) for k in values)
                statement = sql.SQL('UPDATE {} SET {} WHERE {} RETURNING {}').format(
                    sql.Identifier('farmacia', name), assignments, self.where_key(name),
                    sql.SQL(', ').join(map(sql.Identifier, entity.key)),
                )
                result = conn.execute(statement, [*values.values(), *self.keys(name, key)]).fetchone()
                if result is None:
                    raise ValueError('El registro ya no existe. Actualiza el listado.')
            keys = tuple(result[k] for k in entity.key)
            return keys[0] if len(keys) == 1 else keys

    def delete(self, name, key, actor, connection=None):
        if not ENTITIES[name].allow_delete:
            raise ValueError('Puedes cambiar el estado de la cuenta desde Editar.')
        with self.write(actor, connection) as conn:
            result = conn.execute(sql.SQL('DELETE FROM {} WHERE {}').format(
                sql.Identifier('farmacia', name), self.where_key(name)), self.keys(name, key))
            if result.rowcount != 1:
                raise ValueError('El registro ya no existe. Actualiza el listado.')

    def create_employee(self, values, username, password, role, state, actor, connection=None):
        if not username.strip():
            raise ValueError('Escribe el nombre de usuario del empleado.')
        hashed = hash_password(password)
        with self.write(actor, connection) as conn:
            employee = self.save('empleado', values, None, actor, connection=conn)
            conn.execute('''INSERT INTO farmacia.usuario
                (nombre_usuario, contrasena_hash, estado_usuario, id_empleado, id_rol)
                VALUES (%s,%s,%s,%s,%s)''', (username.strip(), hashed, state, employee, role))
            return employee

    def delete_employee(self, key, actor, connection=None):
        with self.write(actor, connection) as conn:
            conn.execute('DELETE FROM farmacia.usuario WHERE id_empleado=%s', (key,))
            self.delete('empleado', key, actor, connection=conn)

    def sale_products(self, branch):
        return self.query('''SELECT p.codigo_producto, p.nombre_prod, p.precio_venta_prod,
            coalesce(s.cantidad_stock,0) AS cantidad_stock
            FROM farmacia.producto p LEFT JOIN farmacia.stock s
            ON s.codigo_producto=p.codigo_producto AND s.id_sucursal=%s
            ORDER BY p.nombre_prod''', (branch,))

    def branch_employees(self, branch):
        return self.query('SELECT id_empleado,nombre_emp FROM farmacia.empleado WHERE id_sucursal=%s ORDER BY nombre_emp', (branch,))

    def discounts(self, branch, code, when):
        return self.query('''SELECT id_descuento,desc_descuento,porcentaje_desc FROM farmacia.descuento
            WHERE id_sucursal=%s AND codigo_producto=%s
              AND %s BETWEEN fecha_inicio_desc AND fecha_fin_desc ORDER BY id_descuento''', (branch,code,when))

    @staticmethod
    def unit_price(price, percentage=Decimal('0')):
        return (Decimal(price) * (1 - Decimal(percentage)/100)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    def create_sale(self, actor, branch, employee, client, when, lines, connection=None):
        if not lines:
            raise ValueError('Agrega al menos un producto para registrar la venta.')
        if len({line.code for line in lines}) != len(lines):
            raise ValueError('Cada producto debe aparecer una sola vez en el carrito.')
        with self.write(actor, connection) as conn:
            seller = conn.execute('SELECT id_sucursal FROM farmacia.empleado WHERE id_empleado=%s', (employee,)).fetchone()
            if seller is None or seller['id_sucursal'] != branch:
                raise ValueError('Selecciona un empleado de la sucursal de la venta.')
            # La fecha elegida y la hora local se guardan en la cabecera existente.
            now = datetime.now(ZoneInfo('America/La_Paz'))
            timestamp = datetime.combine(when, now.time().replace(tzinfo=None))
            sale = conn.execute('''INSERT INTO farmacia.venta
                (fecha_venta,id_sucursal,id_empleado,id_cliente) VALUES (%s,%s,%s,%s)
                RETURNING id_venta''', (timestamp,branch,employee,client)).fetchone()['id_venta']
            for line in sorted(lines, key=lambda row: row.code):
                if not isinstance(line.quantity, int) or isinstance(line.quantity, bool) or line.quantity <= 0:
                    raise ValueError('La cantidad vendida debe ser un entero mayor que cero.')
                product = conn.execute('SELECT precio_venta_prod FROM farmacia.producto WHERE codigo_producto=%s', (line.code,)).fetchone()
                if product is None:
                    raise ValueError('Uno de los productos ya no está disponible en el catálogo.')
                percentage = Decimal('0')
                if line.discount_id is not None:
                    discount = conn.execute('''SELECT porcentaje_desc FROM farmacia.descuento
                        WHERE id_descuento=%s AND id_sucursal=%s AND codigo_producto=%s
                          AND %s BETWEEN fecha_inicio_desc AND fecha_fin_desc''',
                        (line.discount_id,branch,line.code,when)).fetchone()
                    if discount is None:
                        raise ValueError('El descuento elegido ya no corresponde al producto y fecha. Actualiza el carrito.')
                    percentage = discount['porcentaje_desc']
                price = self.unit_price(product['precio_venta_prod'], percentage)
                if line.expected_price is not None and price != line.expected_price:
                    raise ValueError('Cambió un precio del carrito. Quita ese producto y vuelve a agregarlo.')
                # Los triggers existentes comprueban y descuentan las existencias.
                conn.execute('''INSERT INTO farmacia.detalle_venta
                    (id_venta,codigo_producto,cantidad_det,precio_venta_det) VALUES (%s,%s,%s,%s)''',
                    (sale,line.code,line.quantity,price))
            return sale

    def sales(self, branch=None):
        query = '''SELECT v.id_venta,v.fecha_venta,s.nombre_sucursal,e.nombre_emp,
            concat_ws(' ',c.nombres_cli,c.apellidos_cli) AS cliente,
            coalesce(sum(d.cantidad_det*d.precio_venta_det),0) AS total
            FROM farmacia.venta v JOIN farmacia.sucursal s USING(id_sucursal)
            JOIN farmacia.empleado e USING(id_empleado)
            LEFT JOIN farmacia.cliente c USING(id_cliente)
            LEFT JOIN farmacia.detalle_venta d USING(id_venta)'''
        params=()
        if branch is not None:
            query+=' WHERE v.id_sucursal=%s'
            params=(branch,)
        query+=' GROUP BY v.id_venta,s.nombre_sucursal,e.nombre_emp,c.nombres_cli,c.apellidos_cli ORDER BY v.id_venta DESC'
        return self.query(query,params)

    def sale_details(self, sale):
        return self.query('''SELECT d.codigo_producto,p.nombre_prod,d.cantidad_det,d.precio_venta_det,
            d.cantidad_det*d.precio_venta_det AS subtotal FROM farmacia.detalle_venta d
            JOIN farmacia.producto p USING(codigo_producto) WHERE d.id_venta=%s ORDER BY d.codigo_producto''', (sale,))

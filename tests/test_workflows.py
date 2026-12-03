"""Pruebas de operaciones con transacciones revertidas; Supabase requiere activación explícita."""
import unittest
import os
from urllib.parse import urlsplit
from datetime import date
from decimal import Decimal
from pathlib import Path
from dotenv import dotenv_values
import psycopg
from psycopg.rows import dict_row

from interfaces.service import PharmacyService, SaleLine


class PharmacyWorkflows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dsn = dotenv_values(Path(__file__).parents[1] / '.env')['DATABASE_URL']
        host=urlsplit(cls.dsn).hostname or ''
        local=host in ('localhost','127.0.0.1') and urlsplit(cls.dsn).port==54339
        remote=host.endswith(('.supabase.com','.supabase.co')) and os.getenv('FARMACIA_TEST_SUPABASE')=='1'
        if not (local or remote):
            raise unittest.SkipTest('Supabase requiere FARMACIA_TEST_SUPABASE=1; cada prueba termina con ROLLBACK.')

    def setUp(self):
        self.conn = psycopg.connect(self.dsn, row_factory=dict_row,connect_timeout=10,
            options='-c statement_timeout=15000 -c lock_timeout=3000')
        self.addCleanup(self.conn.close)
        self.addCleanup(self.conn.rollback)
        self.service = PharmacyService(self.dsn)
        self.actor = self.conn.execute('SELECT min(id_usuario) AS id FROM farmacia.usuario').fetchone()['id']
        self.conn.execute('SELECT farmacia.establecer_usuario_auditoria(%s)', (self.actor,))
        self.base = self.conn.execute('''
            SELECT s.*, p.precio_venta_prod, e.id_empleado
            FROM farmacia.stock s JOIN farmacia.producto p USING (codigo_producto)
            JOIN farmacia.empleado e ON e.id_sucursal=s.id_sucursal
            WHERE s.cantidad_stock > 5
            ORDER BY s.id_sucursal, s.codigo_producto, e.id_empleado LIMIT 1
        ''').fetchone()

    def test_sale_updates_stock_total_and_audits(self):
        sale = self.service.create_sale(self.actor, self.base['id_sucursal'],
            self.base['id_empleado'], None, date.today(),
            [SaleLine(self.base['codigo_producto'], 2)], connection=self.conn)
        self.conn.execute('SET CONSTRAINTS farmacia.trg_finalizar_bitacora_venta IMMEDIATE')
        stock = self.conn.execute('SELECT cantidad_stock FROM farmacia.stock WHERE id_sucursal=%s AND codigo_producto=%s',
            (self.base['id_sucursal'], self.base['codigo_producto'])).fetchone()['cantidad_stock']
        self.assertEqual(stock, self.base['cantidad_stock'] - 2)
        audit = self.conn.execute("SELECT * FROM farmacia.auditoria WHERE entidad_aud='venta' AND clave_registro_aud=%s", (str(sale),)).fetchone()
        self.assertEqual(Decimal(str(audit['valores_despues_aud']['total'])), self.base['precio_venta_prod'] * 2)
        self.assertEqual(audit['id_usuario'], self.actor)

    def test_insufficient_stock_rolls_back_header(self):
        before = self.conn.execute('SELECT count(*) AS n FROM farmacia.venta').fetchone()['n']
        with self.assertRaises(psycopg.Error):
            self.service.create_sale(self.actor, self.base['id_sucursal'],
                self.base['id_empleado'], None, date.today(),
                [SaleLine(self.base['codigo_producto'], self.base['cantidad_stock'] + 1)], connection=self.conn)
        after = self.conn.execute('SELECT count(*) AS n FROM farmacia.venta').fetchone()['n']
        self.assertEqual(before, after)

    def test_employee_is_created_with_user_and_can_be_deleted_as_pair(self):
        values = dict(nombre_emp='Empleado temporal de prueba', direccion_emp='',
            fecha_nac_emp=date(1990,1,1), fecha_ingreso_emp=date(2026,1,1),
            telefono_emp='', titulo_emp='', id_sucursal=self.base['id_sucursal'],
            id_cargo=1)
        employee = self.service.create_employee(values, 'empleado_prueba_fase4', 'clave-temporal', 3, 'INACTIVO',
            self.actor, connection=self.conn)
        self.conn.execute('SET CONSTRAINTS farmacia.empleado_debe_tener_usuario_fk IMMEDIATE')
        account = self.conn.execute('SELECT * FROM farmacia.usuario WHERE id_empleado=%s', (employee,)).fetchone()
        self.assertTrue(account['contrasena_hash'].startswith('pbkdf2_sha256$'))
        self.assertNotIn('clave-temporal', account['contrasena_hash'])
        self.service.save('usuario',dict(estado_usuario='ACTIVO',password='otra-clave-temporal'),
            account['id_usuario'],self.actor,connection=self.conn)
        changed=self.conn.execute('SELECT estado_usuario,contrasena_hash FROM farmacia.usuario WHERE id_usuario=%s',
            (account['id_usuario'],)).fetchone()
        self.assertEqual(changed['estado_usuario'],'ACTIVO')
        self.assertNotEqual(changed['contrasena_hash'],account['contrasena_hash'])
        self.conn.execute('SET CONSTRAINTS farmacia.empleado_debe_tener_usuario_fk DEFERRED')
        before=self.conn.execute('SELECT count(*) AS n FROM farmacia.empleado').fetchone()['n']
        with self.assertRaises(psycopg.errors.UniqueViolation):
            self.service.create_employee(values,'empleado_prueba_fase4','clave-temporal',3,'INACTIVO',
                self.actor,connection=self.conn)
        self.assertEqual(before,self.conn.execute('SELECT count(*) AS n FROM farmacia.empleado').fetchone()['n'])
        self.service.delete_employee(employee, self.actor, connection=self.conn)
        self.assertIsNone(self.conn.execute('SELECT 1 FROM farmacia.empleado WHERE id_empleado=%s',(employee,)).fetchone())

    def test_invalid_price_is_rejected_by_database(self):
        with self.assertRaises(psycopg.errors.CheckViolation):
            self.service.save('producto', {'precio_venta_prod': Decimal('0')},
                self.base['codigo_producto'], self.actor, connection=self.conn)
        self.assertEqual(self.conn.execute('SELECT precio_venta_prod FROM farmacia.producto WHERE codigo_producto=%s',
            (self.base['codigo_producto'],)).fetchone()['precio_venta_prod'], self.base['precio_venta_prod'])

    def test_salary_generated_totals(self):
        key = self.service.save('salario', dict(id_empleado=self.base['id_empleado'],
            anio_sal=2099, mes_sal=1, sueldo_base_sal=Decimal('2000'),
            monto_antiguedad_sal=Decimal('100'), bonos_sal=Decimal('50'), descuentos_sal=Decimal('20'),
            fecha_elab_sal=date(2099,1,31), fecha_cobro_sal=None), None,self.actor,connection=self.conn)
        row=self.conn.execute('SELECT total_ganado_sal,total_cobrar_sal FROM farmacia.salario WHERE id_salario=%s',(key,)).fetchone()
        self.assertEqual(row['total_ganado_sal'],Decimal('2150'))
        self.assertEqual(row['total_cobrar_sal'],Decimal('2130'))

    def test_referenced_branch_is_not_deleted(self):
        with self.assertRaises((psycopg.errors.ForeignKeyViolation, psycopg.errors.RestrictViolation)):
            self.service.delete('sucursal', self.base['id_sucursal'],self.actor,connection=self.conn)
        self.assertIsNotNone(self.conn.execute('SELECT 1 FROM farmacia.sucursal WHERE id_sucursal=%s',
            (self.base['id_sucursal'],)).fetchone())

    def test_discount_is_applied_and_expired_discount_rolls_back(self):
        discount = self.service.save('descuento', dict(desc_descuento='Descuento temporal',
            porcentaje_desc=Decimal('10'), fecha_inicio_desc=date(2026,1,1),
            fecha_fin_desc=date(2026,12,31), id_sucursal=self.base['id_sucursal'],
            codigo_producto=self.base['codigo_producto']),None,self.actor,connection=self.conn)
        sale=self.service.create_sale(self.actor,self.base['id_sucursal'],self.base['id_empleado'],
            None,date(2026,12,2),[SaleLine(self.base['codigo_producto'],1,discount)],connection=self.conn)
        price=self.conn.execute('SELECT precio_venta_det FROM farmacia.detalle_venta WHERE id_venta=%s',(sale,)).fetchone()['precio_venta_det']
        self.assertEqual(price,self.service.unit_price(self.base['precio_venta_prod'],10))
        before=self.conn.execute('SELECT count(*) AS n FROM farmacia.venta').fetchone()['n']
        with self.assertRaises(ValueError):
            self.service.create_sale(self.actor,self.base['id_sucursal'],self.base['id_empleado'],
                None,date(2027,1,1),[SaleLine(self.base['codigo_producto'],1,discount)],connection=self.conn)
        self.assertEqual(before,self.conn.execute('SELECT count(*) AS n FROM farmacia.venta').fetchone()['n'])

    def test_second_line_failure_reverts_first_line_stock_and_audits(self):
        second=self.conn.execute("SELECT codigo_producto FROM farmacia.producto WHERE codigo_producto>%s ORDER BY codigo_producto LIMIT 1",(self.base['codigo_producto'],)).fetchone()['codigo_producto']
        before=self.conn.execute('SELECT count(*) AS n FROM farmacia.auditoria').fetchone()['n']
        with self.assertRaises(psycopg.Error):
            self.service.create_sale(self.actor,self.base['id_sucursal'],self.base['id_empleado'],None,date.today(),
                [SaleLine(self.base['codigo_producto'],1),SaleLine(second,1000000)],connection=self.conn)
        stock=self.conn.execute('SELECT cantidad_stock FROM farmacia.stock WHERE id_sucursal=%s AND codigo_producto=%s',
            (self.base['id_sucursal'],self.base['codigo_producto'])).fetchone()['cantidad_stock']
        self.assertEqual(stock,self.base['cantidad_stock'])
        self.assertEqual(before,self.conn.execute('SELECT count(*) AS n FROM farmacia.auditoria').fetchone()['n'])

    def test_catalog_crud_and_composite_inventory_key(self):
        save=lambda name,values,key=None:self.service.save(name,values,key,self.actor,connection=self.conn)
        branch=save('sucursal',dict(nombre_sucursal='Sucursal temporal',direccion_sucursal='Prueba',telefono_sucursal='',id_ciudad=1))
        product=save('producto',dict(codigo_producto='FASE4-PRUEBA',nombre_prod='Producto temporal',desc_prod='',
            presentacion_prod='Caja',precio_compra_prod=Decimal('10'),precio_venta_prod=Decimal('15'),id_categoria=1))
        save('medicamento',dict(codigo_producto=product,fecha_venc_med=date(2028,1,1),accion_terap_med='Prueba',id_laboratorio=1))
        key=save('stock',dict(id_sucursal=branch,codigo_producto=product,cantidad_stock=20))
        save('stock',dict(cantidad_stock=25),key)
        row=self.conn.execute('SELECT cantidad_stock FROM farmacia.stock WHERE id_sucursal=%s AND codigo_producto=%s',key).fetchone()
        self.assertEqual(row['cantidad_stock'],25)
        for name,identifier in [('stock',key),('medicamento',product),('producto',product),('sucursal',branch)]:
            self.service.delete(name,identifier,self.actor,connection=self.conn)
        client=save('cliente',dict(nombres_cli="O'Connor",apellidos_cli='Prueba',telefono_cli='',direccion_cli=''))
        save('cliente',dict(nombres_cli='Nombre editado'),client)
        self.assertEqual(self.conn.execute('SELECT nombres_cli FROM farmacia.cliente WHERE id_cliente=%s',(client,)).fetchone()['nombres_cli'],'Nombre editado')
        self.service.delete('cliente',client,self.actor,connection=self.conn)

    def test_unknown_column_cannot_be_written(self):
        with self.assertRaises(ValueError):
            self.service.save('producto', {'columna_inventada': 1}, self.base['codigo_producto'],self.actor,connection=self.conn)

if __name__=='__main__':
    unittest.main()

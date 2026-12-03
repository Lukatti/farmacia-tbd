"""Recorre formularios y listados sin modificar los datos de demostración."""
import unittest
import os
from urllib.parse import urlsplit
from pathlib import Path
from dotenv import dotenv_values
from streamlit.testing.v1 import AppTest

class InterfaceScreens(unittest.TestCase):
    def test_all_sections_and_actions_render(self):
        dsn=dotenv_values(Path(__file__).parents[1]/'.env').get('DATABASE_URL','')
        host=urlsplit(dsn).hostname or ''
        local=host in ('localhost','127.0.0.1') and urlsplit(dsn).port==54339
        remote=host.endswith(('.supabase.com','.supabase.co')) and os.getenv('FARMACIA_TEST_SUPABASE')=='1'
        if not (local or remote):
            self.skipTest('Requiere base local o FARMACIA_TEST_SUPABASE=1')
        app=AppTest.from_file(str(Path(__file__).parents[1]/'interfaces/app.py'),default_timeout=60).run()
        areas={
            'Farmacias y empleados': {'Sucursales':'sucursal','Empleados':'empleado'},
            'Productos e inventario': {'Productos':'producto','Medicamentos':'medicamento','Inventario':'stock'},
            'Administración': {'Clientes':'cliente','Descuentos':'descuento','Planillas salariales':'salario','Usuarios':'usuario'},
        }
        count=0
        for area,sections in areas.items():
            app.radio(key='area').set_value(area).run()
            for title,name in sections.items():
                app.radio(key=f'section_{area}').set_value(title).run()
                for action in app.radio(key=f'action_{name}').options:
                    with self.subTest(section=title,action=action):
                        app.radio(key=f'action_{name}').set_value(action).run()
                        self.assertFalse(app.exception,[x.message for x in app.exception])
                        self.assertFalse(app.error,[x.value for x in app.error])
                        count+=1
        app.radio(key='area').set_value('Ventas').run()
        for action in ('Registrar venta','Consultar ventas'):
            app.radio(key='sale_action').set_value(action).run()
            self.assertFalse(app.exception,[x.message for x in app.exception])
            self.assertFalse(app.error,[x.value for x in app.error])
            count+=1
        print(f'Pantallas verificadas: {count}')

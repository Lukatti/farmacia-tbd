"""Capturas reales de las pantallas; no envía formularios de escritura a la base."""
from pathlib import Path
import argparse
import sys
from dotenv import dotenv_values
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from interfaces.service import PharmacyService
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--url',default='http://127.0.0.1:8501')
parser.add_argument('--browser-path',default=None)
args=parser.parse_args()
out=ROOT/'docs/fase4/parte2/evidencias'
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    launch={'headless':True}
    if args.browser_path:
        launch['executable_path']=args.browser_path
    browser=p.chromium.launch(**launch)
    page=browser.new_page(viewport={'width':1440,'height':1100},device_scale_factor=1)
    page.set_default_timeout(60000)
    def settled():
        page.get_by_test_id('stApp').locator('xpath=self::*[@data-test-script-state="notRunning"]').wait_for()
        assert page.get_by_test_id('stException').count()==0,'Error en la aplicación'
        assert page.get_by_test_id('stAlert').filter(has_text='No se pudo').count()==0,'Error de consulta'
    page.goto(args.url)
    page.get_by_role('heading',name='Sucursales',exact=True).wait_for()
    settled()
    assert page.get_by_text('Supabase',exact=True).count()>0,'Las evidencias deben usar Supabase'
    def choose(group,text):
        page.get_by_role('radiogroup',name=group,exact=True).get_by_text(text,exact=True).click()
        page.wait_for_timeout(250)
        settled()
    screens=[('Farmacias y empleados','Sucursales','01_sucursales','Consultar'),
        ('Farmacias y empleados','Empleados','02_empleados','Registrar'),
        ('Productos e inventario','Productos','03_productos','Registrar'),
        ('Productos e inventario','Medicamentos','04_medicamentos','Registrar'),
        ('Productos e inventario','Inventario','05_inventario','Consultar'),
        ('Administración','Clientes','08_clientes','Consultar'),
        ('Administración','Descuentos','09_descuentos','Registrar'),
        ('Administración','Planillas salariales','10_salarios','Consultar'),
        ('Administración','Usuarios','11_usuarios','Editar')]
    for area,title,filename,action in screens:
        choose('Área',area)
        choose('Sección',title)
        page.get_by_role('heading',name=title,exact=True).wait_for()
        choose('Acción',action)
        page.set_viewport_size({'width':1440,'height':1400 if title=='Empleados' else 1100})
        page.screenshot(path=str(out/f'{filename}.png'),full_page=True)
        print('Captura:',filename,flush=True)
    choose('Área','Ventas')
    page.get_by_role('button',name='Agregar al carrito',exact=True).click()
    page.get_by_text('Total de la venta',exact=True).wait_for()
    settled()
    page.screenshot(path=str(out/'06_registrar_venta.png'),full_page=True)
    # El carrito solo vive en la sesión. No se pulsa Registrar venta.
    choose('Acción de ventas','Consultar ventas')
    page.get_by_role('heading',name='Ventas',exact=True).wait_for()
    settled()
    service=PharmacyService(dotenv_values(ROOT/'.env')['DATABASE_URL'])
    selected=next((r['id_venta'] for r in service.sales() if service.sale_details(r['id_venta'])),None)
    if selected is not None:
        page.get_by_role('combobox',name='Venta para consultar',exact=True).click()
        page.get_by_role('option',name=f'Venta N.º {selected}',exact=True).click()
        page.get_by_role('heading',name=f'Detalle de la venta N.º {selected}',exact=True).wait_for()
        settled()
    page.screenshot(path=str(out/'07_consultar_venta.png'),full_page=True)
    print('Capturas de ventas completadas; no se guardó ninguna venta.',flush=True)
    browser.close()

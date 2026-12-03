"""Aplicación local de la fase 4. Ejecutar desde la raíz con python -m streamlit."""
from datetime import date, datetime
from decimal import Decimal
import os
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
import pandas as pd
import psycopg
import streamlit as st

from interfaces.catalog import ENTITIES, COLUMN_LABELS
from interfaces.service import PharmacyService, SaleLine

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')
TODAY = datetime.now(ZoneInfo('America/La_Paz')).date()
AREAS = {
    'Farmacias y empleados': ['Sucursales', 'Empleados'],
    'Productos e inventario': ['Productos', 'Medicamentos', 'Inventario'],
    'Ventas': [],
    'Administración': ['Clientes', 'Descuentos', 'Planillas salariales', 'Usuarios'],
}
ENTITY_BY_TITLE = {entity.title: name for name, entity in ENTITIES.items()}

st.set_page_config(page_title='Cadena de Farmacias', page_icon=':material/local_pharmacy:', layout='wide')
st.markdown('''<style>
.block-container {max-width:1280px;padding-top:2rem;}
[data-testid="stSidebar"] {border-right:1px solid #dbe5e9;}
div[data-testid="stForm"] {background:white;border:1px solid #dbe5e9;border-radius:12px;padding:1.3rem;}
[data-testid="stMetricValue"] {font-size:1.7rem;}
</style>''', unsafe_allow_html=True)


def show_error(error):
    if isinstance(error, ValueError):
        message = str(error)
    elif isinstance(error, psycopg.OperationalError):
        message = 'No se pudo conectar con la base. Revisa la conexión configurada y vuelve a intentarlo.'
    elif isinstance(error, (psycopg.errors.ForeignKeyViolation, psycopg.errors.RestrictViolation)):
        message = 'La operación afecta datos relacionados. Revisa las referencias; los registros con historial deben conservarse.'
    elif isinstance(error, psycopg.errors.UniqueViolation):
        message = 'Ya existe un registro con esos datos. Revisa el código, usuario o período seleccionado.'
    elif isinstance(error, psycopg.errors.NotNullViolation):
        message = 'Completa todos los campos obligatorios.'
    elif isinstance(error, psycopg.errors.CheckViolation):
        primary = error.diag.message_primary or ''
        message = primary if primary.startswith(('El ', 'La ', 'Stock ', 'No existe')) else 'Revisa los importes, cantidades y fechas del formulario.'
    elif isinstance(error, psycopg.errors.InvalidAuthorizationSpecification):
        message = 'Selecciona un usuario de operación para registrar el cambio.'
    else:
        message = 'No se pudo completar la operación. Comprueba los datos y la estructura de la base.'
    st.error(message)


def saved(message):
    st.cache_data.clear()
    st.session_state['flash_message'] = message
    st.rerun()


@st.cache_data(ttl=15, show_spinner=False)
def reference_options(dsn, name):
    return PharmacyService(dsn).choices(name)


def display_rows(rows, entity_name=None):
    if not rows:
        st.info('No hay registros para mostrar con estos filtros.')
        return
    frame = pd.DataFrame(rows)
    if entity_name is not None:
        for field in ENTITIES[entity_name].fields:
            if field.reference and field.name in frame:
                choices = reference_options(service.dsn, field.reference)
                frame[field.name] = frame[field.name].map(lambda value: choices.get(value, value))
        frame = frame.rename(columns=COLUMN_LABELS)
    for column in frame:
        if any(isinstance(value, Decimal) for value in frame[column] if value is not None):
            frame[column] = frame[column].map(lambda value: float(value) if isinstance(value, Decimal) else value)
    st.dataframe(frame, hide_index=True, width='stretch')


def row_key(name, row):
    values = tuple(row[column] for column in ENTITIES[name].key)
    return values[0] if len(values) == 1 else values


def select_record(name, rows, action):
    labels = {}
    for row in rows:
        key = row_key(name, row)
        description = str(row.get(ENTITIES[name].label_field, key))
        if name == 'salario':
            people = reference_options(service.dsn, 'empleado')
            description = f"{people.get(row['id_empleado'])} · {row['mes_sal']:02d}/{row['anio_sal']}"
        elif name == 'stock':
            branches = reference_options(service.dsn, 'sucursal')
            description = f"{branches.get(row['id_sucursal'])} · {row['codigo_producto']}"
        elif name == 'cliente':
            description = f"{row['nombres_cli']} {row['apellidos_cli']}"
        labels[key] = f'{description} · {key}'
    chosen = st.selectbox('Seleccionar registro', list(labels), format_func=labels.get, key=f'record_{name}_{action}')
    return next(row for row in rows if row_key(name, row) == chosen)


def form_fields(name, record, prefix):
    values = {}
    columns = st.columns(2)
    for index, field in enumerate(ENTITIES[name].fields):
        old = record.get(field.name)
        disabled = bool(record) and (field.name in ENTITIES[name].key or (name == 'usuario' and field.name == 'id_empleado'))
        label = field.label + (' *' if field.required and not disabled else '')
        key = f'{prefix}_{field.name}'
        with columns[index % 2]:
            if field.reference:
                choices = reference_options(service.dsn, field.reference)
                options = [None, *choices]
                value = st.selectbox(label, options, index=options.index(old) if old in options else 0,
                    format_func=lambda item, labels=choices: labels.get(item, 'Seleccionar…'),
                    disabled=disabled, key=key)
            elif field.kind == 'date':
                default = old if record else (None if not field.required else TODAY)
                if not record and field.name == 'fecha_nac_emp':
                    default = date(1995, 1, 1)
                value = st.date_input(label, value=default, min_value=date(1900,1,1), max_value=date(2200,12,31), key=key)
            elif field.kind in ('integer', 'money'):
                default = old if old is not None else 0
                if not record and field.name == 'anio_sal': default = TODAY.year
                if not record and field.name == 'mes_sal': default = TODAY.month
                if field.kind == 'money':
                    lower = float(field.minimum) if field.minimum is not None else None
                    upper = float(field.maximum) if field.maximum is not None else None
                    default = max(float(default), lower) if lower is not None else float(default)
                    value = Decimal(str(st.number_input(label, min_value=lower, max_value=upper,
                        value=default, step=0.01, format='%.2f', key=key)))
                else:
                    lower = field.minimum
                    default = max(int(default), int(lower)) if lower is not None else int(default)
                    value = st.number_input(label, min_value=lower, max_value=field.maximum, value=default, step=1, key=key)
            elif field.kind == 'choice':
                value = st.selectbox(label, field.choices, index=field.choices.index(old) if old in field.choices else 0, key=key)
            else:
                value = st.text_input(label, value='' if field.kind == 'password' else str(old or ''),
                    type='password' if field.kind == 'password' else 'default', max_chars=field.max_length,
                    disabled=disabled, key=key)
                if field.kind != 'password': value = value.strip()
            values[field.name] = value
    return values


def validate_fields(name, values):
    missing = [field.label for field in ENTITIES[name].fields
        if field.required and values.get(field.name) in (None, '')]
    if missing:
        raise ValueError('Completa los campos: ' + ', '.join(missing) + '.')


def entity_page(name):
    entity = ENTITIES[name]
    st.title(entity.title)
    rows = service.rows(name)
    actions = ['Consultar']
    if entity.allow_create: actions.append('Registrar')
    if rows: actions.append('Editar')
    if rows and entity.allow_delete: actions.append('Eliminar')
    action = st.radio('Acción', actions, horizontal=True, key=f'action_{name}')
    if action == 'Consultar':
        search = st.text_input('Buscar en el listado', placeholder='Escribe un nombre, código o dato…', key=f'search_{name}')
        filtered = rows
        if name == 'stock':
            branches = reference_options(service.dsn, 'sucursal')
            selected = st.selectbox('Sucursal del inventario', [None,*branches],
                format_func=lambda value: branches.get(value,'Todas las sucursales'), key='inventory_branch')
            if selected is not None: filtered=[r for r in filtered if r['id_sucursal']==selected]
        if search:
            # Buscar también por los nombres que se presentan en las relaciones.
            mappings = {f.name: reference_options(service.dsn, f.reference) for f in entity.fields if f.reference}
            def matches(row):
                parts = [str(value) for value in row.values()]
                parts.extend(str(labels.get(row.get(column),'')) for column,labels in mappings.items())
                return search.casefold() in ' '.join(parts).casefold()
            filtered = [row for row in filtered if matches(row)]
        st.caption(f'{len(filtered)} registros')
        display_rows(filtered, name)
        if name == 'usuario':
            st.caption('Las cuentas nuevas se registran junto con el empleado. Para desactivar una cuenta, cambia su estado en Editar.')
        return
    record = select_record(name, rows, action) if action in ('Editar','Eliminar') else {}
    key = row_key(name, record) if record else None
    if action == 'Eliminar':
        display_rows([record], name)
        with st.form(f'delete_{name}_{key}'):
            confirmed = st.checkbox('Confirmo que deseo eliminar este registro')
            submitted = st.form_submit_button('Eliminar registro', type='primary')
        if submitted:
            if not confirmed:
                st.error('Marca la confirmación para eliminar el registro.')
            else:
                try:
                    if name == 'empleado': service.delete_employee(key, actor)
                    else: service.delete(name,key,actor)
                    saved('Registro eliminado.')
                except (psycopg.Error, ValueError) as error: show_error(error)
        return
    prefix=f'{name}_{action}_{key}'
    with st.form(prefix):
        st.caption('Los campos con * son obligatorios.')
        values = form_fields(name,record,prefix)
        account = None
        if name == 'empleado' and not record:
            st.subheader('Cuenta del empleado')
            st.caption('El empleado y su cuenta se guardan juntos.')
            username = st.text_input('Nombre de usuario *', max_chars=50, key=f'{prefix}_username')
            password = st.text_input('Contraseña *', type='password', key=f'{prefix}_new_password')
            roles = reference_options(service.dsn,'rol')
            role = st.selectbox('Rol *',list(roles),format_func=roles.get,key=f'{prefix}_role')
            state = st.selectbox('Estado de la cuenta', ['ACTIVO','INACTIVO'],key=f'{prefix}_state')
            account=(username,password,role,state)
        submitted = st.form_submit_button('Guardar cambios' if record else 'Registrar', type='primary')
    if submitted:
        try:
            validate_fields(name,values)
            if account is not None:
                service.create_employee(values,*account,actor)
            else:
                service.save(name,values,key,actor)
            saved('Cambios guardados.' if record else 'Registro creado correctamente.')
        except (psycopg.Error, ValueError) as error: show_error(error)


def sale_page():
    st.title('Ventas')
    action = st.radio('Acción de ventas', ['Registrar venta','Consultar ventas'], horizontal=True,key='sale_action')
    branches = reference_options(service.dsn,'sucursal')
    if not branches:
        st.info('Registra una sucursal para comenzar.');return
    if action == 'Consultar ventas':
        branch = st.selectbox('Sucursal', [None,*branches], format_func=lambda value:branches.get(value,'Todas las sucursales'),key='sales_filter')
        rows = service.sales(branch)
        display_rows([{ 'N.º venta':r['id_venta'],'Fecha':r['fecha_venta'],'Sucursal':r['nombre_sucursal'],
            'Empleado':r['nombre_emp'],'Cliente':r['cliente'] or 'Sin cliente','Total (Bs)':r['total']} for r in rows])
        if rows:
            sale = st.selectbox('Venta para consultar', [r['id_venta'] for r in rows],format_func=lambda value:f'Venta N.º {value}',key='sale_detail')
            st.subheader(f'Detalle de la venta N.º {sale}')
            details = service.sale_details(sale)
            display_rows([{'Código':r['codigo_producto'],'Producto':r['nombre_prod'],'Cantidad':r['cantidad_det'],
                'Precio unitario (Bs)':r['precio_venta_det'],'Subtotal (Bs)':r['subtotal']} for r in details])
        return
    left,right=st.columns(2)
    branch=left.selectbox('Sucursal de la venta',list(branches),format_func=branches.get,key='sale_branch')
    when=right.date_input('Fecha de la venta',value=TODAY,key='sale_date')
    context=(branch,str(when))
    if st.session_state.get('cart_context')!=context:
        st.session_state['cart']=[]
        st.session_state['cart_context']=context
    cart=st.session_state.setdefault('cart',[])
    employees={r['id_empleado']:r['nombre_emp'] for r in service.branch_employees(branch)}
    if not employees:
        st.info('Esta sucursal necesita un empleado antes de registrar ventas.');return
    employee=left.selectbox('Empleado vendedor',list(employees),format_func=employees.get,key=f'seller_{branch}')
    clients=service.rows('cliente')
    client_labels={r['id_cliente']:f"{r['nombres_cli']} {r['apellidos_cli']}" for r in clients}
    client=right.selectbox('Cliente', [None,*client_labels],format_func=lambda value:client_labels.get(value,'Venta sin cliente'),key='sale_client')
    st.subheader('Agregar productos')
    products=service.sale_products(branch)
    if not products:
        st.info('Registra productos antes de comenzar una venta.');return
    product_map={p['codigo_producto']:p for p in products}
    code=st.selectbox('Producto',list(product_map),format_func=lambda value:f"{value} · {product_map[value]['nombre_prod']} · disponibles: {product_map[value]['cantidad_stock']}",key=f'sale_product_{branch}')
    product=product_map[code]
    discounts={d['id_descuento']:d for d in service.discounts(branch,code,when)}
    with st.form(f'add_cart_{branch}_{code}_{when}'):
        col1,col2=st.columns(2)
        quantity=col1.number_input('Cantidad',min_value=1,value=1,step=1,key=f'qty_{branch}_{code}')
        discount=col2.selectbox('Descuento', [None,*discounts],format_func=lambda value:'Sin descuento' if value is None else f"{discounts[value]['desc_descuento']} · {discounts[value]['porcentaje_desc']}%",key=f'discount_{branch}_{code}')
        added=st.form_submit_button('Agregar al carrito')
    if added:
        percentage=discounts[discount]['porcentaje_desc'] if discount is not None else Decimal('0')
        price=service.unit_price(product['precio_venta_prod'],percentage)
        if any(row['code']==code for row in cart):
            st.error('El producto ya está en el carrito. Quítalo para cambiar su cantidad o descuento.')
        else:
            cart.append({'code':code,'name':product['nombre_prod'],'quantity':int(quantity),
                'discount_id':discount,'price':str(price)})
            st.rerun()
    st.subheader('Carrito de venta')
    if not cart:
        st.info('Agrega los productos que vas a vender.')
    else:
        display_rows([{'Código':r['code'],'Producto':r['name'],'Cantidad':r['quantity'],
            'Precio unitario (Bs)':Decimal(r['price']),'Subtotal (Bs)':Decimal(r['price'])*r['quantity']} for r in cart])
        total=sum((Decimal(r['price'])*r['quantity'] for r in cart),Decimal('0'))
        st.metric('Total de la venta',f'Bs {total:,.2f}')
        c1,c2=st.columns([3,1])
        remove=c1.selectbox('Producto para quitar', [r['code'] for r in cart],key='cart_remove')
        if c2.button('Quitar producto',key='remove_product'):
            st.session_state['cart']=[r for r in cart if r['code']!=remove]
            st.rerun()
    if st.button('Registrar venta',type='primary',disabled=not cart,key='confirm_sale'):
        try:
            lines=[SaleLine(r['code'],r['quantity'],r['discount_id'],Decimal(r['price'])) for r in cart]
            sale=service.create_sale(actor,branch,employee,client,when,lines)
            st.session_state['cart']=[]
            saved(f'Venta N.º {sale} registrada correctamente.')
        except (psycopg.Error,ValueError) as error: show_error(error)


st.sidebar.title('Cadena de Farmacias')
st.sidebar.caption(os.getenv('DATABASE_LABEL','Base de farmacias'))
dsn=os.getenv('DATABASE_URL','')
if not dsn or 'USUARIO:CONTRASENA' in dsn:
    st.title('Conectar la base de farmacias')
    st.info('Completa DATABASE_URL en el archivo .env y reinicia la aplicación. Encontrarás los pasos en README.md.')
    st.stop()
service=PharmacyService(dsn)
try:
    users=service.users()
except psycopg.Error as error:
    st.title('Conexión con la base')
    show_error(error)
    st.stop()
if not users:
    st.error('La base necesita las cuentas de empleados de la fase anterior.')
    st.stop()
user_labels={u['id_usuario']:f"{u['nombre_usuario']} · {u['nombre_emp']}" for u in users}
actor=st.sidebar.selectbox('Usuario de operación',list(user_labels),format_func=user_labels.get,key='operation_user')
area=st.sidebar.radio('Área',list(AREAS),key='area')
st.sidebar.divider()
if st.sidebar.button('Actualizar datos',icon=':material/refresh:'):
    st.cache_data.clear();st.rerun()
if 'flash_message' in st.session_state:
    st.success(st.session_state.pop('flash_message'))
try:
    if area=='Ventas':
        sale_page()
    else:
        section=st.radio('Sección',AREAS[area],horizontal=True,key=f'section_{area}')
        entity_page(ENTITY_BY_TITLE[section])
except psycopg.Error as error:
    show_error(error)

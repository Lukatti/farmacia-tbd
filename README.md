# Cadena de Farmacias — Fase 4

Interfaces en Python y Streamlit sobre el esquema PostgreSQL `farmacia` de las fases anteriores.

## Pantallas

- Sucursales y empleados (el empleado se registra con su cuenta).
- Productos, medicamentos e inventario por sucursal.
- Ventas: carrito, descuentos vigentes, registro y consulta de detalles.
- Clientes, descuentos, planillas salariales y usuarios.

Los formularios permiten registrar, consultar, editar y eliminar según las relaciones del modelo. Las ventas se registran y consultan; las cuentas se crean con los empleados y se desactivan desde Usuarios. PostgreSQL conserva sus triggers, bitácoras, claves y cálculos salariales. El selector de usuario identifica al responsable de las operaciones; no es un inicio de sesión.

## Preparar Python

Desde la raíz del repositorio, con Python 3.11 o posterior:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Si tu distribución no incluye `venv`/`pip`, instala el paquete de Python correspondiente antes de crear el entorno. El entorno `.venv` de esta computadora ya está preparado.

## Opción A: base local de demostración

Requiere Docker con Compose. Crea `.env` a partir de `.env.example` y usa estas entradas, reemplazando la contraseña por una elegida para la base local (si tiene caracteres especiales, codifícalos en la URL):

```dotenv
LOCAL_DB_PASSWORD=CAMBIAR_CLAVE_LOCAL
DATABASE_URL=postgresql://postgres:CAMBIAR_CLAVE_LOCAL@127.0.0.1:54339/farmacia
DATABASE_LABEL=Demostración local
```

```bash
docker compose up -d db
./iniciar.sh
```

Abre **http://127.0.0.1:8501**. El primer inicio de PostgreSQL carga `sql/fase3_instalacion_completa.sql` en un volumen nuevo. Los siguientes inicios conservan los datos. Para detener la base sin borrarlos: `docker compose stop db`. Para detener Streamlit: Ctrl+C en su terminal.

Esta copia se reconstruye del SQL del repositorio; no sincroniza los datos actuales de Supabase. Sus ventas iniciales pueden diferir de las que ya registraron en línea.

## Opción B: base existente en Supabase

1. Copia la conexión PostgreSQL desde **Connect** en tu proyecto Supabase. Usa una conexión accesible desde tu red; el pooler de sesión puede servir cuando la conexión directa requiere IPv6.
2. Configura `DATABASE_URL` en `.env` con esa conexión y `sslmode=require`. Cambia `DATABASE_LABEL=Supabase`.
3. Inicia `./iniciar.sh`. No necesitas iniciar Docker para esta opción.

La aplicación espera el esquema corregido y los mecanismos de la fase 3 ya instalados. No ejecuta migraciones ni carga datos al conectarse. Las operaciones de los formularios sí modifican la base seleccionada. No compartas `.env`, contraseñas ni conexiones dentro de capturas.

## Comprobaciones

Las pruebas usan la conexión de `.env` y revierten sus transacciones. Por defecto solo permiten la base local (puerto 54339). Para probar Supabase hay que activar explícitamente la opción indicada abajo.

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Para ejecutar las pruebas contra Supabase de forma explícita:

```bash
FARMACIA_TEST_SUPABASE=1 .venv/bin/python -m unittest discover -s tests -v
```

Para generar también la comparación del contenido de las tablas y los archivos de resultados, usa `.venv/bin/python scripts/verificar_supabase.py`.

Cada prueba de operaciones termina con `ROLLBACK`: no conserva los registros de prueba. Las secuencias de identificadores pueden avanzar y dejar saltos, aunque se reviertan las filas. Las pruebas usan datos de referencia del proyecto de las fases anteriores.

Se verifican 36 vistas y diez flujos: catálogo e inventario, empleado/cuenta, ventas/bitácoras, descuento vigente o vencido, venta fallida completa, precio inválido, salario calculado y relaciones que impiden borrar historial. Una prueba también comprueba que no se escriban campos ajenos a los formularios.

## Archivos principales

- `interfaces/app.py`: navegación y formularios.
- `interfaces/catalog.py`: campos y referencias del modelo.
- `interfaces/service.py`: consultas y transacciones parametrizadas.
- `tests/`: comprobaciones automáticas sobre PostgreSQL y las vistas.
- `docs/fase4/parte2/`: informe y capturas de las interfaces.
- `docs/fase4/parte1/`: investigación ya elaborada.

El código se comprobó inicialmente con PostgreSQL 18 local. La verificación definitiva usa PostgreSQL 17.11 en Supabase, Python 3.13 y las versiones fijadas en `requirements.txt`. Los resultados están en `docs/fase4/parte2/pruebas_supabase.txt` y `verificacion_supabase.json`.

## Capturas y exposición

La guía está en `docs/fase4/guia_exposicion.txt`. Las capturas se obtienen de la aplicación conectada a Supabase sin enviar formularios de escritura. Para regenerarlas, instala `requirements-dev.txt`, prepara Chromium con Playwright y ejecuta:

```bash
.venv/bin/python -m playwright install chromium
.venv/bin/python scripts/capturar_interfaces.py
```

El script admite `--browser-path` para indicar un Chromium ya instalado. Para regenerar el informe HTML: `python3 scripts/generar_informe_interfaces.py`; la conversión a Word y PDF utiliza LibreOffice. El informe en Word incluye las imágenes incrustadas y puede compartirse por separado.

El informe único de entrega está en `docs/fase4/informe_fase4.docx` y `docs/fase4/informe_fase4.pdf`: reúne las dos partes con portada, contenido y numeración comunes. La fuente se genera con `scripts/unificar_informe_fase4.py`.

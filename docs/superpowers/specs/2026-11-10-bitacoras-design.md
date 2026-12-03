# Bitácoras — diseño aprobado

El usuario aprobó indicar explícitamente el usuario desde SQL para la demostración. No representa autenticación. Se reutiliza Auditoria y se conservan sus filas.

Precio: UPDATE real registra código, nombre y precio anterior/nuevo; requiere un usuario existente. Stock: INSERT, UPDATE real y DELETE registran sucursal, producto, nombre y cantidades; puede faltar usuario. Se quita NOT NULL de auditoria.id_usuario, conservando su FK. No se infiere el actor del vendedor ni se activan cuentas inactivas.

Alternativas: Supabase Auth aporta identidad autenticada pero requiere configuración adicional; contexto explícito permite continuar la demostración SQL actual y fue elegido por el usuario.

Venta: total al cierre de la transacción; cabecera y detalles deben crearse en una sola transacción. Se implementará en un bloque posterior, después de verificar precios y stock. No reprocesar ventas históricas.

Los permisos efectivos y la protección frente al propietario SQL siguen pendientes.

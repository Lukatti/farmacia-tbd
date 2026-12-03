# Prueba de bloqueo entre dos ventas

Estado: ejecutada por el usuario; captura de los dos resultados correctos incorporada en el informe, figura 15. No ejecutar simultáneamente otras pruebas ni operaciones de la aplicación.

1. Abrir el editor SQL de la misma base Supabase en dos ventanas del navegador.
2. En A pegar `sql/09_concurrencia_A.sql`; en B pegar `sql/09_concurrencia_B.sql`.
3. Ejecutar A completo. Mientras sigue ejecutándose (espera 30 segundos), ejecutar B completo.
4. B debe mostrar: «Correcto: segundo intento bloqueado; no se conservó su venta».
5. A debe terminar: «Ventana A finalizada: venta y descuento revertidos».
6. Conservar ambas capturas. Si B no detecta bloqueo, la prueba no está confirmada: comprobar superposición y conexiones independientes.

A intenta vender todo el saldo disponible. B ve el saldo confirmado anterior, pero el trigger no puede descontarlo porque A mantiene el bloqueo. B usa lock_timeout de dos segundos y revierte su intento. A revierte después su venta. Las secuencias pueden avanzar, aunque los datos se reviertan. Si ocurre un error que deja abierta la transacción, ejecutar ROLLBACK en esa conexión.

Esta prueba comprueba exclusión durante una venta en curso, no la reevaluación después de un COMMIT ajeno. Una prueba completa de sobreventa debe confirmar A en una base de prueba aislada y comprobar que B despierta y rechaza por stock insuficiente. Esa comprobación sigue pendiente y no debe darse por ejecutada a partir de este caso reversible.

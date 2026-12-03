# Plan de bitácoras

> Ejecutar con la habilidad executing-plans, por bloques verificables.

**Objetivo:** agregar auditoría automática sin modificar el historial existente.

**Diseño:** ../specs/2026-11-10-bitacoras-design.md

**Tecnología:** PostgreSQL, PL/pgSQL, contexto local de transacción.

- [ ] Escribir prueba reversible de precio, stock, usuario ausente e identidad inválida.
- [ ] Ejecutar prueba antes de instalar: debe faltar la función de contexto. Ejecución pendiente en Supabase; no hay PostgreSQL local.
- [ ] Crear funciones de contexto y triggers de precios/stock en sql/07_bitacoras_precio_stock.sql.
- [ ] Instalar y ejecutar sql/07_prueba_bitacoras.sql en Supabase; conservar resultado real.
- [ ] Preparar registro diferido de ventas y su prueba, tras comprobar el primer bloque.

Revisar: cambios sin diferencia no generan auditoría; rollback revierte auditoría; stock sin actor admite NULL; actor inválido nunca se acepta; nombres históricos se guardan en JSONB.

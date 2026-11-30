# Backup real de Neon y staging — 2026-11-30

**Estado:** backup lógico de producción **verificado** y restore **verificado en
staging Neon**. Producción no fue restaurada ni modificada.
**Secretos:** este documento no incluye URLs de conexión, usuarios, contraseñas
ni hosts. Los valores viven solo en `products/dovexo/.env`, ignorado por Git.

## 1. Variables verificadas

En `products/dovexo/.env` (local, ignorado por Git):

- `NEON_DATABASE_URL`: conexión Neon **directa**, sin pooler y con SSL.
- `STAGING_DATABASE_URL`: conexión Neon **directa**, sin pooler y con SSL.
- `NEON_API_KEY`: usada solo para consultar la API de Neon.

No se imprimieron sus valores.

## 2. Proyecto productivo

| Campo | Valor |
| --- | --- |
| Project ID | `holy-flower-84441386` |
| Nombre | `saas-gestion-db` |
| Región | `aws-sa-east-1` |
| PostgreSQL | 18 |
| Branch | `main` (default) |
| Endpoint de `NEON_DATABASE_URL` | coincide con este proyecto |

Verificación de contenido, en transacción de solo lectura:

- 3 tenants, 3 usuarios, 3 clientes, 2 órdenes de trabajo y 3 planes.
- Existe el tenant demo `servicios-demo`.
- Alembic: `e5f6a7b8c9d0`.
- La API de producción responde `health/ready` **200**.

Conclusión: `NEON_DATABASE_URL` corresponde al proyecto productivo de DOVEXO.

## 3. Proyecto staging

| Campo | Valor |
| --- | --- |
| Project ID | `cool-firefly-86270063` |
| Nombre | `neon-carmine-flower` |
| Región | `aws-us-east-1` |
| PostgreSQL | 18 |
| Branch | `main` (default) |
| Endpoint de `STAGING_DATABASE_URL` | coincide con este proyecto |

**Independencia:** el Project ID es distinto del productivo, la región es
distinta y los endpoints no son compartidos. No es una branch del proyecto de
producción.

Se creó una base nueva **`dovexo_staging_restore`** dentro de este proyecto. La
base existente `neondb` no se modificó, para no mezclar el schema `neon_auth`.

## 4. Backup de producción

- Herramienta: `pg_dump` **18.2** portable. El cliente 17.11 falló porque el
  servidor es PostgreSQL 18.
- Comando: dump custom, `--no-owner --no-privileges`, contra
  `NEON_DATABASE_URL`; conexión de solo lectura.
- Archivo: `products/dovexo/.local/backups/prod/20261130_112010/dovexo_prod.dump`.
- Tamaño: **122.284 bytes**.
- SHA-256: `fee0fe8cc7381341131bfd77d8500d5dc2f16d1992e98fb6d26ca41a0c5641af`.
- `pg_restore --list`: **242 entradas TOC**, exit 0.
- ACL restringida al usuario local; `.local/` ignorado por Git. No se publicó ni
  se subió como artifact.

## 5. Restore en staging

Ejecutado en `cool-firefly-86270063` / `dovexo_staging_restore`, con
`pg_restore` 18.2 y `--no-owner --no-privileges --exit-on-error`; sin `--clean`
porque la base estaba vacía. `neondb` quedó intacta.

Verificación en staging:

- 32 tablas en `public`.
- 56 FKs, 0 no validadas.
- Alembic: `e5f6a7b8c9d0`.
- Conteos: 3 tenants, 3 usuarios, 3 clientes, 2 órdenes, 2 solicitudes,
  1 presupuesto, 2 ítems, 1 pago, 1 turno y 3 planes.
- Sin huérfanos en `quote_items`, `work_orders`, `memberships`, `payments` ni
  `appointments`.
- `whatsapp_configs`: 0 filas.
- `automation_rules` activas: 0 (la única fila fue desactivada en staging).
- La API local staging levantó contra la base restaurada en el puerto 8003:
  `GET /api/v1/health/ready` → **200 `{"status":"ready"}`**.
- `EMAIL_PROVIDER=console`; sin credenciales de Resend, Meta ni WhatsApp; no se
  inició worker. No se envió ningún email, WhatsApp ni comunicación real.

**Datos:** el restore contiene datos de producción; quedan solo en la base
staging privada de Neon y en el dump local restringido. No se expusieron en la
web, en un artifact ni en documentación.

## 6. Estado

- Backup real de producción: **verificado**.
- Restore de ese backup en un proyecto Neon independiente: **verificado**.
- Producción: **sin escrituras, sin migraciones y sin restore**.
- Workflow de GitHub: no ejecutado; el backup se hizo localmente con el secreto
  de `.env`. La configuración de `NEON_DATABASE_URL` en GitHub sigue pendiente.
- Restore en producción: **no permitido y no ejecutado**.

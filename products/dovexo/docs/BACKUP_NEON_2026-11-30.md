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

## 6. Estado del backup/restore

- Backup real de producción: **verificado**.
- Restore de ese backup en un proyecto Neon independiente: **verificado**.
- En la ventana de backup/restore, producción quedó **sin escrituras, sin
  migraciones y sin restore**. Después se aplicaron las dos migraciones de
  precios autorizadas (sección 7).
- Workflow de GitHub: los workflows `backup.yml` y `restore-staging.yml` se
  actualizaron a `postgres:18` para coincidir con el servidor; **no se
  ejecutaron**. El backup se hizo localmente con el secreto de `.env`. Faltan
  `NEON_DATABASE_URL` y `STAGING_DATABASE_URL` en GitHub.
- Restore en producción: **no permitido y no ejecutado**.

## 7. Backup pre-migración y migraciones de precios (2026-11-30)

Con autorización expresa se ejecutaron **solo** `ad1d19f0512b` y luego
`f3a7c1d9e5b2` en la base de producción. Antes se generó un segundo backup:

- Archivo: `products/dovexo/.local/backups/prod/20261130_pre_migration/dovexo_prod_pre_migration.dump`.
- Tamaño: **122.284 bytes**; **242 entradas TOC**.
- SHA-256: `d7384c7a472fa509a1b1bb8ea13079bbd259912e9d392a0df0a2e04e914e8dad`.
- ACL restringida y `.local/` ignorado por Git; no se publicó.

Resultado:

- Precheck: `alembic current` `e5f6a7b8c9d0`; head `f3a7c1d9e5b2`; cadena
  `e5f6a7b8c9d0 → ad1d19f0512b → f3a7c1d9e5b2`.
- `ad1d19f0512b`: exit 0; precios temporales 19.900/39.900/64.900, cupos v2 y
  snapshot demo 39.900.
- `f3a7c1d9e5b2`: exit 0; precios oficiales **29.900/59.900/99.900**, cupos v2,
  sin `ai_monthly_tokens` y snapshot demo **59.900**.
- `alembic current` final: **`f3a7c1d9e5b2 (head)`**.
- Conteos de negocio antes y después: idénticos; 0 huérfanos.
- Hash de 18 tablas de negocio contra el staging pre-migración: 0 diferencias.
- Tests pertinentes: **15 passed** (`test_migration_plan_pricing.py`,
  `test_billing.py` y `test_pricing_sources.py`, PostgreSQL local temporal).
- `health/ready` de producción: **200**. La verificación autenticada de
  `/api/v1/plans`, `/api/v1/subscription` y `/settings/billing` se hizo después
  del deploy, con la cuenta demo y logout al terminar.

No se restauró producción. Después de las migraciones se hizo `git push origin
main` (commit `7adc433`); Vercel desplegó web y API con estado **success**. La
landing productiva responde **200** con 29.900/59.900/99.900 y sin los importes
viejos; la API responde `health/ready` **200**. Los endpoints autenticados y el
panel quedaron verificados.

### 7.1 Backup posterior a las migraciones (2026-12-01)

Se generó un backup nuevo de producción después de las migraciones y del deploy:

- Archivo: `products/dovexo/.local/backups/prod/20261201_post_migration/dovexo_prod_post_migration.dump`.
- Tamaño: **123.259 bytes**; **242 entradas TOC**.
- SHA-256: `1c0f882b36a3e86a3173700767a42d6ee33a3d75188ae5b4e21c2af295b5bc3a`.
- ACL restringida y `.local/` ignorado por Git; no se publicó.
- No se restauró este backup; el restore manual verificado sigue siendo el del
  dump pre-migración en staging.

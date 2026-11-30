# Backup real de Neon y staging — 2026-11-30

**Estado:** backup lógico de producción **verificado**; restore en Neon **no
ejecutado** y pendiente de autorización.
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
- La API de producción `https://saas-gestion-api.vercel.app` responde
  `health/ready` **200**.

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

Inspección de la base staging, en modo solo lectura:

- 0 tablas en el schema `public`.
- No hay tablas de DOVEXO ni datos de clientes.
- El schema `neon_auth` tiene 9 tablas y **1 fila** en `project_config`; el resto
  está vacío. Es configuración interna de Neon Auth, no información de DOVEXO.
- No se modificó ningún dato de staging.

**Recomendación:** no restaurar sobre `neondb` para no mezclar el schema
`neon_auth`. Crear una **base nueva** `dovexo_staging_restore` dentro de este
proyecto staging y restaurar allí; deja `neondb` intacto.

## 4. Backup de producción

- Herramienta: `pg_dump` **18.2** portable. El cliente 17.11 local falló porque
  el servidor es PostgreSQL 18.
- Comando: dump custom, `--no-owner --no-privileges`, contra
  `NEON_DATABASE_URL`; conexión de solo lectura.
- Archivo: `products/dovexo/.local/backups/prod/20261130_112010/dovexo_prod.dump`.
- Tamaño: **122.284 bytes**.
- SHA-256: `fee0fe8cc7381341131bfd77d8500d5dc2f16d1992e98fb6d26ca41a0c5641af`.
- `pg_restore --list`: **242 entradas TOC**, exit 0.
- El archivo tiene ACL restringida al usuario local y está bajo `.local/`,
  ignorado por Git. **No se subió como artifact ni se publicó.**
- No se restauró ni se abrió su contenido en esta tarea.

## 5. Restore en staging

No ejecutado. Antes de hacerlo:

1. Crear la base `dovexo_staging_restore` en `cool-firefly-86270063` (no en
   `neondb`).
2. Restaurar el dump allí; no usar `--clean` sobre `neondb`.
3. Levantar la API staging con `EMAIL_PROVIDER=console`, sin credenciales de
   Resend/Meta/WhatsApp y sin workers de envío.
4. Verificar tablas, FKs, Alembic, conteos, relaciones y `health/ready`.
5. Confirmar que no se enviarán emails ni WhatsApp reales.

El restore queda **pendiente de autorización expresa**.

## 6. Alcance de lo ejecutado y lo no ejecutado

Ejecutado el 2026-11-30:

- Lectura de metadatos de Neon (proyectos, regiones, versión y branch).
- Consultas de conteo y `alembic_version` en producción, en transacción de solo
  lectura.
- `pg_dump` custom de producción y las tres verificaciones locales del archivo
  (tamaño, SHA-256 y `pg_restore --list`).
- Inspección de solo lectura del proyecto staging.

**No ejecutado:** restore en staging, migraciones, `alembic upgrade`, escrituras
en producción o staging, `git push` y deploy.

Con el dump generado y verificado, el P0 de backup queda **en curso**: falta el
restore autorizado en staging y la comparación de conteos para darlo por
cerrado. Un dump que nunca se restauró no prueba que sirva.

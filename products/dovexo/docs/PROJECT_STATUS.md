# Estado del proyecto

**Última actualización:** 2026-11-30 (migraciones `ad1d19f0512b` +
`f3a7c1d9e5b2` aplicadas en la base de producción; **web y API desplegadas** y
landing con precios oficiales; backup real y restore en staging verificados;
automatización por GitHub pendiente)
**Fase:** preventa / customer discovery activa (GO_TO_MARKET) + precios oficiales
29.900/59.900/99.900 con cupos v2 (ADR-029) **aplicados en la base de producción
y desplegados el 2026-11-30** + exportación CSV por tenant (ADR-028) + paquete de
readiness comercial, con **backup real de producción verificado y restaurado en
staging el 2026-11-30, sin restore de producción**, y recorrido E2E local. La
landing de producción ya muestra los precios oficiales. Base técnica:
Hito 2 completo + PWA, app móvil Android DOVEXO, portal del cliente, dashboard
operativo, automatizaciones, IA con Groq, suscripciones, panel global, WhatsApp,
importador CSV/XLSX, exportación CSV, onboarding y reset de demo (pilot-ready).
La landing v7 “secciones por rol, sello y sistema compartido” sigue desplegada en
producción desde el 2026-11-24, con los precios anteriores.

## Sesión 2026-11-30 — migraciones de precios aplicadas en producción

Con autorización expresa del fundador se ejecutaron **solo** las dos migraciones
de precios en la base de producción de DOVEXO, en este orden:

1. `ad1d19f0512b` — exit 0. Dejó los precios temporales 19.900/39.900/64.900,
   los cupos v2 1/1/100, 3/5/1.000 y 5/20/10.000 y el snapshot demo en 39.900.
2. `f3a7c1d9e5b2` — exit 0. Dejó los precios oficiales **29.900/59.900/99.900**,
   los mismos cupos v2, **sin `ai_monthly_tokens`** y el snapshot demo en
   **59.900**.

Precheck: `alembic current` era `e5f6a7b8c9d0`, el head era `f3a7c1d9e5b2` y la
cadena era `e5f6a7b8c9d0 → ad1d19f0512b → f3a7c1d9e5b2`. Antes de escribir se
generó un backup nuevo de producción: **122.284 bytes**, SHA-256
`d7384c7a472fa509a1b1bb8ea13079bbd259912e9d392a0df0a2e04e914e8dad` y **242
entradas TOC**, en `.local/backups/prod/20261130_pre_migration/`, con ACL
restringida y fuera de Git.

Verificación final:

- `alembic current` = **`f3a7c1d9e5b2 (head)`**; `alembic heads` = lo mismo.
- Planes: Starter 29.900, Professional 59.900, Business 99.900.
- Límites: 1/1/100, 3/5/1.000 y 5/20/10.000; **0 planes con
  `ai_monthly_tokens`**.
- Suscripción demo `servicios-demo`/`professional`: `price_snapshot` **59.900**.
- Conteos antes y después idénticos: 3 tenants, 3 usuarios, 3 membresías, 3
  clientes, 2 solicitudes, 2 órdenes, 1 presupuesto, 2 ítems, 1 pago, 1 turno, 3
  planes, 3 suscripciones, 3 invitaciones, 159 `audit_logs` y 0 en las tablas
  vacías. **0 huérfanos** en presupuestos, órdenes, membresías, pagos y turnos.
- Hash de 18 tablas de negocio comparado contra el staging restaurado
  pre-migración: **0 diferencias**. Las suscripciones quedaron semánticamente
  iguales; solo cambiaron `plans` y el `updated_at` esperado.
- Esquema sin cambios: **32 tablas, 56 FKs, 0 no validadas**.
- `GET /api/v1/health/ready` de producción: **200**. En ese momento
  `/api/v1/plans` sin autenticación respondía **401**; la verificación con sesión
  se hizo después del deploy.
- Tests: `uv run pytest tests/test_migration_plan_pricing.py
  tests/test_billing.py tests/test_pricing_sources.py -q` → **15 passed**
  (PostgreSQL local temporal, no producción).

Las migraciones no incluyeron push, deploy ni restore. Después se hizo el deploy
autorizado (ver siguiente sección).

## Sesión 2026-11-30 — deploy a producción y verificación

Se hizo `git push origin main` del commit `7adc433` y Vercel desplegó los dos
proyectos productivos:

- `saas-gestion-web`: deployment **success**.
- `saas-gestion-api`: deployment **success**.
- `https://saas-gestion-web.vercel.app/`: **200**; el HTML contiene
  **29.900 / 59.900 / 99.900** y ya no contiene 19.900 / 39.900 / 64.900.
- `https://saas-gestion-api.vercel.app/api/v1/health/ready`: **200**.
- Verificación autenticada con `demo@saasgestion.com`:
  - `GET /api/v1/plans`: 29.900/59.900/99.900; límites 1/1/100, 3/5/1.000 y
    5/20/10.000; sin `ai_monthly_tokens`.
  - `GET /api/v1/subscription`: Professional 59.900, `price_snapshot` 59.900,
    estado `active`.
  - `/settings/billing`: Professional 59.900, Starter 29.900 y Business 99.900;
    uso 1/3 usuarios de oficina, 1/5 técnicos y 2/1.000 órdenes; sin override.
  - Sesión cerrada con logout al terminar.
- No se restauró producción.

## Sesión 2026-11-30 — backup real de producción y restore verificado en staging

- `NEON_DATABASE_URL`, `STAGING_DATABASE_URL` y `NEON_API_KEY` están presentes
  en `products/dovexo/.env` (ignorado por Git). **No se imprimieron valores** y
  este documento no incluye cadenas de conexión.
- **Producción:** proyecto identificado por metadatos de Neon, región de
  Sudamérica, PostgreSQL 18, branch `main`; el endpoint de `NEON_DATABASE_URL`
  coincide. Lectura en transacción de solo lectura: **3 tenants, 3 usuarios,
  3 clientes, 2 órdenes, 3 planes**, tenant demo `servicios-demo` y Alembic
  `e5f6a7b8c9d0`. `health/ready` de la API de producción respondió **200**.
- **Staging:** proyecto Neon **independiente** (ID y región distintos, PostgreSQL
  18), no es una branch de producción; el endpoint de `STAGING_DATABASE_URL`
  coincide. Se creó la base nueva **`dovexo_staging_restore`**; la base `neondb`
  quedó intacta.
- **Backup:** `pg_dump` **18.2** portable; el cliente 17.11 local falló porque el
  servidor es PostgreSQL 18. Dump custom de producción de **122.284 bytes**,
  SHA-256 `fee0fe8cc7381341131bfd77d8500d5dc2f16d1992e98fb6d26ca41a0c5641af` y
  **242 entradas TOC** en `pg_restore --list`. Archivo local en
  `products/dovexo/.local/backups/prod/20261130_112010/dovexo_prod.dump`, con ACL
  restringida y bajo `.local/`, ignorado por Git. **No se publicó.**
- **Restore:** `pg_restore` **18.2** en `dovexo_staging_restore`, sin `--clean`
  porque la base estaba vacía, con `--no-owner --no-privileges
  --exit-on-error`; exit 0. Verificación en staging: **32 tablas, 56 FKs, 0 no
  validadas, Alembic `e5f6a7b8c9d0`**, conteos de 3 tenants / 3 usuarios / 3
  clientes / 2 órdenes / 2 solicitudes / 1 presupuesto / 2 ítems / 1 pago / 1
  turno / 3 planes, **0 huérfanos**, `whatsapp_configs` 0 y `automation_rules`
  activas 0. La API local levantó contra la base restaurada en el puerto **8003**
  y `GET /api/v1/health/ready` respondió **200 `{"status":"ready"}`**.
  `EMAIL_PROVIDER=console`, sin credenciales de envío y sin worker: no se envió
  nada real.
- En la ventana de backup/restore **no se ejecutó** ninguna migración; después,
  con autorización expresa, se aplicaron `ad1d19f0512b` + `f3a7c1d9e5b2` (ver
  sección anterior). No hubo `git push` ni deploy; producción **no se restauró**,
  solo se migraron los datos de planes y el snapshot demo. El P0 de backup queda
  con **evidencia manual completa** (backup real + restore en staging); **no se
  cierra del todo** mientras el criterio exija el workflow con artifact:
  `NEON_DATABASE_URL` sigue pendiente en GitHub y `restore-staging.yml` no se
  ejecutó.
- Los workflows `backup.yml` y `restore-staging.yml` se actualizaron a
  `postgres:18` para que `pg_dump`/`pg_restore` coincidan con el servidor. **No se
  ejecutaron**: faltan los secrets `NEON_DATABASE_URL` y `STAGING_DATABASE_URL`
  en GitHub. Detalle completo en
  [`BACKUP_NEON_2026-11-30.md`](BACKUP_NEON_2026-11-30.md).

## Sesión 2026-11-28 — precios oficiales locales, backup y E2E local

Resumen de lo verificado, separando **local** de **producción**. Nada de esta
sesión se aplicó en Neon ni se desplegó.

### Precios oficiales y migraciones

- **Precios oficiales aprobados:** Starter **29.900**, Professional **59.900** y
  Business **99.900** ARS/mes ([ADR-029](DECISIONS.md), que supera a ADR-027
  **solo en precios**).
- **Cupos v2 sin cambios** (ADR-027): oficina/técnicos/órdenes nuevas por mes de
  **1/1/100**, **3/5/1.000** y **5/20/10.000**. La IA está incluida, sin tokens
  ni cuota comercial por plan.
- **Código local:** `apps/web/src/lib/brand.ts`, la landing y `/settings/billing`
  muestran 29.900/59.900/99.900; se retiró el override de display de facturación.
- **Migraciones:** `ad1d19f0512b` y `f3a7c1d9e5b2` (`align_official_plan_pricing`)
  se aplican **en una sola secuencia**; la segunda corrige los importes que la
  primera había dejado en 19.900/39.900/64.900 y fija el snapshot demo en
  Professional 59.900. Tres tests en
  `apps/api/tests/test_migration_plan_pricing.py`.
- **Estado de producción al 2026-11-28:** `GET /api/v1/plans` ya devolvía
  **29.900/59.900/99.900** y la suscripción demo tenía `price_snapshot` **59.900**;
  la **landing de producción** seguía con **19.900/39.900/64.900** y la base
  conservaba `max_users` 1/5/20 y `ai_monthly_tokens`. **El 2026-11-30 se aplicaron
  las dos migraciones en la base de producción:** los cupos y la ausencia de
  `ai_monthly_tokens` ya están corregidos; el deploy se completó el mismo día.
- **Tests:** backend **247 passed** (suite completa en una corrida aislada, sin
  otro pytest en paralelo; 243 en el corte de G-03 a G-06 y 247 al cerrar B-6,
  con 4 tests nuevos de cupos en invitaciones), frontend **335 passed** y build
  de **33 rutas**. La migración `f3a7c1d9e5b2` tiene 3 tests y el test cruzado
  `brand.ts`/migración suma 2; `test_invitations.py` tiene 25 tests.
  **`scripts/verify.ps1` completo se reejecutó y terminó “Todo OK”**
  (backend, frontend, build y mobile install).
- **En esa sesión no se aplicó ninguna migración en Neon ni se desplegó.** La
  secuencia se aplicó y se desplegó en producción el 2026-11-30, con autorización
  expresa. El backup real y el restore en staging se verificaron el mismo día.

### Backup y restore

- `scripts/backup-restore-rehearsal.ps1` se ejecutó en local con PostgreSQL
  portable y datos ficticios: **PASS**, 32/32 tablas con conteos iguales, 56 FKs y
  0 no validadas, dump de **97.667 bytes**, SHA-256
  `ae93330a033d1a9958d2e0188959a248c45af3e57f79422bac315dde7e3fd837`, 240
  entradas en `pg_restore --list` y `health/ready` 200. `scripts/verify-restore.ps1`
  también pasó. Reporte en
  `.local/backups/rehearsal/20261128_181117/report.md` (no versionado).
- **Neon se verificó el 2026-11-30:** el endpoint de `NEON_DATABASE_URL`
  corresponde a producción y se generó un dump real de 122.284 bytes con SHA-256
  y 242 entradas TOC (ver "Sesión 2026-11-30"). Ese dump **se restauró en
  staging** (`dovexo_staging_restore`): 32 tablas, 56 FKs, Alembic
  `e5f6a7b8c9d0`, conteos coincidentes y `health/ready` 200. Siguen faltando el
  secreto `NEON_DATABASE_URL` en GitHub, un artifact del workflow y ejecutar
  `restore-staging.yml`; **producción no se restauró**.
- **Restore a staging:** se agregó `.github/workflows/restore-staging.yml`
  (solo `workflow_dispatch`, fail-closed, binding del artifact por nombre y
  SHA-256, `--single-transaction` en el modo `clean`). **Validado en sintaxis, no
  ejecutado** contra Neon ni staging; el restore del 2026-11-30 se hizo a mano con
  `pg_restore` 18.2.
- **Staging local:** `scripts/staging-local.ps1` y
  [`LOCAL_STAGING.md`](LOCAL_STAGING.md) preparan `saas_gestion_e2e` de forma
  idempotente sobre el PostgreSQL portable; probado sobre esa base
  (`f3a7c1d9e5b2`, 32 tablas). No es staging de Neon y no imprime la clave local.
- Runbook: [`BACKUP_STAGING_RUNBOOK.md`](BACKUP_STAGING_RUNBOOK.md).

### Onboarding y E2E local

- Recorrido completo en local (base `saas_gestion_e2e`, API 8000, web 3000):
  registro 201, onboarding 4/4, importación de 3 clientes (preview y commit 200),
  solicitud → orden `WO-2026-0001` → técnico asignado → turno 201, PWA del técnico
  (iniciar, material, nota, foto, finalizar), presupuesto `QT-2026-0001` por
  54.450, envío y aprobación pública 200, pago 201, portal generado y usado, y
  solicitud nueva 201 visible para el dueño. Plan local en Professional 59.900 sin
  cobro.
- **G-01 (invitación de equipo) corregido y verificado en navegador:** aceptación
  de `viewer.e2e.dovexo@example.com` 200, sesión en `/orders`, recarga persistente
  y cookie refresh `HttpOnly`.
- **Gaps:** G-02 (email y links manuales) sigue **abierto (P1)**. G-03, G-04, G-05
  y G-06 quedaron **corregidos y verificados** el 2026-11-28:
  - G-03: en navegador, la orden `WO-2026-0003` sin `scheduled_at` no muestra
    “Cambiar estado a Programada” y sí el aviso con enlace a `/agenda`.
  - G-04: por API local, al finalizar la orden la solicitud devuelve `closed` si
    no quedan otras órdenes abiertas (M-3).
  - G-05: por API local, el tenant nuevo devuelve su nombre en `GET /onboarding`
    (no “Mi Empresa”).
  - G-06: en navegador, la opción vacía del selector dice “Quitar asignación”.
- Detalle completo en
  [`GO_TO_MARKET/PILOT_E2E_LOCAL_2026-11-28.md`](GO_TO_MARKET/PILOT_E2E_LOCAL_2026-11-28.md).
- **No se probó** email real, producción, Neon, backup dentro del E2E, APK,
  aislamiento entre tenants ni carga.

### Seguridad (2026-11-28)

- La auditoría encontró **A-1, M-1, B-1, B-5, M-2, M-3 y B-6**, todos
  **corregidos** en local. A-1, M-1 y B-5 están reflejados en el endurecimiento
  del workflow de restore; B-1 en el script de staging local; M-2 eliminó el
  `refresh_token` del JSON de aceptación manteniendo la cookie HttpOnly; M-3
  cierra la solicitud solo si no quedan otras órdenes abiertas y registra
  `service_request_closed` con actor.
- **B-6 corregido (2026-11-28):** `accept_invitation` revalida el cupo del plan
  que corresponde al rol antes de crear la membresía
  (`_assert_role_seat_available` → `assert_can_invite_user` /
  `assert_can_invite_technician`). El conteo excluye la propia invitación
  (`exclude_invitation_id`), porque en ese momento sigue pendiente aunque esté
  consumiendo el lugar que el invitado ocupa. Sin cupo la respuesta es **403**
  con mensaje explícito y **no** se crea usuario, membresía ni queda la
  invitación a medio aceptar. Cubierto con 4 tests nuevos (último cupo
  disponible, plan degradado, técnico que no consume cupo de oficina y cupo de
  técnico ocupado) en `apps/api/tests/test_invitations.py`, que suma **25**.
- B-2/B-3/B-4 son de severidad baja y no se tocaron.
- No se re-auditó producción en esta sesión.

### Shortlist comercial

La depuración de la lista de contacto del Sales Agent quedó documentada en
[`DOVEXO_SHORTLIST_2026-11-28.md`](../../../sales-agent/docs/GO_TO_MARKET/DOVEXO_SHORTLIST_2026-11-28.md):
**11 empresas** (7 capa A + 4 capa B), con Prof Instalaciones SRL retirada por
tamaño/marca, un duplicado real (Refrigeración Pastoriza, leads 45/46), 21 de las
70 mal clasificadas o fuera de ICP y ningún WhatsApp verificado. Es preselección
para revisión humana, no una lista de contactos aprobados.

## Resumen

La aplicación corre de punta a punta: registro, login, refresh de sesión,
creación de empresa, aislamiento por tenant, clientes, solicitudes, órdenes de
trabajo, presupuestos con PDF y aprobación pública, agenda, asignación de
técnicos, pagos, dashboard operativo, PWA para técnicos, app móvil Android
DOVEXO para técnicos y clientes, portal del cliente, invitaciones de equipo,
automatizaciones con notificaciones, asistente de IA, planes y suscripciones,
panel global del SaaS, configuración de WhatsApp Cloud API, importador de clientes
desde CSV y XLSX con vista previa, onboarding de cuatro pasos, reset del tenant
demo y exportación CSV de clientes, órdenes, presupuestos y pagos.

Desde el 2026-11-14 la etapa activa es **preventa / customer discovery**: el
paquete comercial está en `docs/GO_TO_MARKET/` (21 prospectos verificados con
fuente, guion de entrevista, guion de demo, programa de pilotos y borradores de
contacto), a la espera de la aprobación del fundador para enviar mensajes.

El frontend y la API están desplegados en Vercel. La base PostgreSQL está en
Neon (plan Free, región `gru1`). La demo ya no depende de una máquina local ni
de un túnel. La empresa es **ARVOKTA** y el producto **DOVEXO**; el dominio
propio está pendiente.

## Readiness comercial (2026-11-28)

Se preparó el paquete de readiness para revisión del fundador en `docs/` y
`docs/GO_TO_MARKET/`:

- `COMMERCIAL_READINESS_2026-11-28.md` — diagnóstico por estado, checklist P0/P1,
  responsables y evidencia.
- `PILOT_ONBOARDING.md` — proceso de 12 pasos para un piloto.
- `PRICING_MIGRATION_PREFLIGHT.md` — preflight de la migración de precios; debe
  actualizarse a la secuencia de dos revisiones de ADR-029.
- `PILOT_E2E_LOCAL_2026-11-28.md` — recorrido E2E local y gaps abiertos.
- `SALES_PROCESS_2026-11-28.md`, `ACTIVATION_CHECKLIST.md`,
  `MANUAL_PAYMENT_PROCEDURE.md`, `DEMO_MATERIAL.md` e `INCIDENT_PROCESS.md` —
  operación comercial, activación, cobro manual, demo e incidentes.
- `LEGAL_COUNSEL_BRIEF.md` — preguntas para el abogado.
- `PILOT_AGREEMENT_DRAFT.md` — borrador de acuerdo de piloto.
- `docs/SUPPORT_POLICY_DRAFT.md` — política de soporte propuesta.

**Este paquete no resuelve los bloqueos. Solo los deja explícitos.**

| Área | Estado al 2026-11-30 |
|---|---|
| Producción web/API y demo | **VERIFICADO** (200; landing y panel operativos) |
| Exportación CSV | **VERIFICADO** en producción (2026-11-27) |
| Precios | **DESPLEGADO Y VERIFICADO**: base, landing, `/api/v1/plans`, `/api/v1/subscription` y `/settings/billing` con 29.900/59.900/99.900, cupos v2, sin `ai_monthly_tokens`; demo 59.900; Alembic `f3a7c1d9e5b2` |
| Legal | **BLOQUEADO**: `/privacy` y `/terms` online con “Borrador a revisar por asesor legal”; sin región ni retención definitivas |
| Soporte | **BLOQUEADO**: `hola@arvokta.com` pendiente de activación; no hay buzón verificado ni canal formal; la FAQ está en la landing, no hay `/faq` |
| Backups | **EN CURSO**: dump real de producción **generado y verificado** el 2026-11-30 (122.284 bytes, SHA-256 y 242 entradas TOC) y **restore verificado en staging** sobre `dovexo_staging_restore` (32 tablas, 56 FKs, 0 huérfanas, Alembic `e5f6a7b8c9d0`, conteos coincidentes y `health/ready` 200); ensayo local PASS. Falta automatizar: `NEON_DATABASE_URL` en GitHub, un artifact del workflow y ejecutar `restore-staging.yml`. **Producción no se restauró** |
| Onboarding | **VERIFICADO EN LOCAL**: registro, onboarding de 4 pasos, importador, orden, presupuesto, pago y portal recorridos sobre `saas_gestion_e2e`; gaps G-01 y G-03 a G-06 corregidos, solo G-02 abierto; **no se creó un tenant real de prueba en producción** |
| Cobro | **PENDIENTE**: sin Mercado Pago, sin cobro automático y sin facturación de suscripciones |
| Pilotos | **PENDIENTE**: 21 prospectos y 0 entrevistas; 0 clientes pagos |
| Eliminación de datos | **PENDIENTE**: la exportación CSV no cubre el borrado del tenant |

La secuencia `ad1d19f0512b` → `f3a7c1d9e5b2` se aplicó en la base de producción
el 2026-11-30 con autorización expresa; el deploy de web y API se completó y la
landing productiva ya muestra los valores oficiales. Falta la verificación
autenticada de `/api/v1/plans` y del panel. Tampoco hay que publicar canales de
soporte inexistentes ni afirmar cumplimiento legal.

**Conclusión:** se puede seguir con demos y entrevistas. No se debe aceptar un
cliente pago ni cargar datos reales de terceros hasta cerrar los P0 de
`COMMERCIAL_READINESS_2026-11-28.md`.

## Exportación CSV (2026-11-27)

Implementada, verificada localmente y verificada en producción. Documentada en
ADR-028 y `CHANGELOG.md`. Cierra la brecha de portabilidad que marcó la auditoría
externa del 2026-11-26 (ver `GO_TO_MARKET/AUDIT_RESPONSE_2026-11-26.md`).

- **Endpoints:** `GET /api/v1/exports/customers.csv`,
  `/exports/orders.csv`, `/exports/quotes.csv` y `/exports/payments.csv`.
- **Permisos:** `owner`, `admin` y `dispatcher`. `viewer` y `technician` reciben
  403. La consulta filtra siempre por el tenant de la membresía validada, no por
  un `tenant_id` del cliente.
- **Formato:** CSV UTF-8 con BOM (`EF BB BF`) para que Excel abra los acentos,
  cabeceras en español y fechas en `America/Argentina/Buenos_Aires`. Los importes
  salen con `Decimal` y 2 decimales; no se usa `float`.
- **Neutralización solo en la salida:** los valores que empiezan con `=`, `+`, `-`,
  `@`, tab, CR o LF se prefijan igual que en `errors.csv` del importador. Los datos
  persistidos no se modifican.
- **Streaming:** la respuesta se genera en streaming, sin cargar el tenant entero
  en memoria.
- **Auditoría:** cada descarga registra `export_downloaded` en `audit_logs` con
  actor, recurso y conteo de filas.
- **CORS:** se expone `Content-Disposition` para que la web pueda leer el nombre
  del archivo (`clientes-2026-11-27.csv`).
- **Web:** ruta `/settings/export` con cuatro tarjetas (clientes, órdenes,
  presupuestos y pagos) y descarga directa con el nombre que fija el backend.

Verificación (local, 2026-11-27):

```text
Backend  ruff / format / basedpyright -> OK; pytest 232 passed
         (incluye permisos por rol, aislamiento por tenant, BOM, cabeceras,
          fechas, Decimal 2, neutralización solo en salida y auditoría)
Frontend lint / typecheck -> OK; test 317/317; build OK (/settings/export)
```

**Verificado en producción (2026-11-27):** con `demo@saasgestion.com`, los cuatro
endpoints respondieron 200, con `Content-Disposition` correcto
(`clientes-2026-11-27.csv`), BOM `EF BB BF` y contenido válido. En la web,
`/settings/export` mostró las cuatro tarjetas y descargó
`clientes-2026-11-27.csv` (573 bytes, 5 líneas) sin errores de consola.

**Verificado en producción el 2026-11-27:** el 403 de `technician` está
confirmado. El login de `tecnico@saasgestion.com` devolvió rol `technician` y
`GET /api/v1/exports/customers.csv` respondió 403 con cuerpo vacío, mientras que
la misma descarga con owner (`demo@saasgestion.com`) siguió respondiendo 200 y la
web siguió descargando el archivo.

**Verificado solo por tests locales:** el 403 de `viewer` y el aislamiento entre
dos tenants. No se probaron contra producción.

## Precios de lanzamiento v2 y cupos separados (2026-11-24)

**Nota 2026-11-28:** los **importes** de esta sección (19.900/39.900/64.900)
quedaron superados por ADR-029; los **cupos v2** de oficina/técnicos/órdenes y la
IA sin tokens siguen vigentes. La base de producción se migró y el deploy se
completó el **2026-11-30**: ya tiene 29.900/59.900/99.900, los cupos v2 y la
landing productiva muestra los precios oficiales. Ver "Sesión 2026-11-30",
"Sesión 2026-11-28" y [`DECISIONS.md`](DECISIONS.md) ADR-029.

Implementado en código y verificado localmente. Documentado en ADR-027,
`CHANGELOG.md`, `GO_TO_MARKET/PLANES_EXPLICADOS.md` y
`GO_TO_MARKET/PRICING_VALIDATION.md` §1.

- **Precios:** Starter $19.900/mes (1 usuario de oficina, 1 técnico, 100 órdenes
  nuevas/mes); Professional $39.900 (3, 5 y 1.000); Business $64.900 (5, 20 y
  10.000). Antes eran $29.900 / $59.900 / $99.900 con usuarios y técnicos
  igualados en 1/5/20.
- **Cupos separados:** `max_users` cuenta solo usuarios de oficina
  (`owner`/`admin`/`dispatcher`/`viewer`) e incluye al dueño;
  `max_technicians` cuenta solo técnicos. Un técnico no consume cupo de oficina.
  Las invitaciones pendientes reservan cupo. `billing/detail` devuelve
  `users_count` y `technicians_count` por separado.
- **IA sin tokens públicos:** el asistente está incluido en los tres planes, sin
  costo aparte. Se mantiene el límite mensual por empresa igual para todos
  (`ai_monthly_token_limit`, 200.000 por defecto), medido internamente; al
  alcanzarlo responde 429 hasta el mes siguiente y el resto del sistema sigue
  funcionando. `/settings/billing` muestra el uso de usuarios, técnicos y
  órdenes, no el de IA.
- **Landing:** `apps/web/src/lib/brand.ts` pasa a los precios y cupos nuevos; la
  sección de precios y las respuestas de FAQ aclaran usuarios de oficina,
  técnicos aparte e IA incluida con límite mensual.
- **Dashboard:** el shell de la app pasa a ancho completo (sin `max-w-7xl`) y la
  tarjeta de plan actual usa el precio de lista del plan, para que no queden
  franjas laterales ni el precio viejo en `/settings/billing`. La grilla de KPIs
  y las tarjetas usan 3 columnas desde 1280 px y `min-w-0`, para que el panel no
  se corte en notebooks con zoom o escalado.
- **Deploy 2026-11-24:** web `saas-gestion-web` y API `saas-gestion-api` en
  producción. La landing muestra 19.900/39.900/64.900; el dashboard usa ancho
  completo; `/settings/billing` muestra el catálogo nuevo con un override de
  display porque la base de Neon sigue con los valores viejos.
- **Migración de planes (histórica):** `ad1d19f0512b`
  (`update_plan_pricing_and_demo_snapshot`) carga estos valores en `plans`, quita
  `ai_monthly_tokens` de los límites y actualiza el snapshot de precio del tenant
  demo a Professional, con `downgrade` completo. **Se aplicó en producción el
  2026-11-30** como primer paso, seguida por `f3a7c1d9e5b2`, que restauró los
  importes oficiales 29.900/59.900/99.900. Los **cupos v2** de esta migración
  siguen vigentes.
- **Cobro automático:** pendiente. Cambiar de plan sigue siendo un cambio de
  `plan_id` y `price_snapshot`, sin pasarela ni facturación.

Verificación (local, 2026-11-24, según los agentes de implementación):

```text
Backend  ruff / format / basedpyright -> OK; pytest 207 passed
         (incluye test_billing.py: uso de oficina y técnicos por separado, y
          test_invitations.py: el técnico no consume cupo de oficina)
Frontend lint 0 errores (4 warnings preexistentes); typecheck OK;
         test 284/284; build 32 rutas
```

**Verificado en producción (2026-11-24):** landing con 19.900/39.900/64.900 y
sin los precios viejos; `/settings/billing` con 1/3/5 usuarios de oficina,
1/5/20 técnicos y 100/1.000/10.000 órdenes; dashboard sin overflow a 1536 y 1920
px; API desplegada. **Actualización 2026-11-30:** la base de producción se migró
a los precios oficiales, cupos v2 y sin `ai_monthly_tokens`; el deploy de web y
API se completó y la landing productiva muestra 29.900/59.900/99.900. El override
de facturación ya se retiró en el código local.

## Landing v7 — secciones por rol y sistema compartido (2026-11-23)

Implementada y verificada localmente. Documentada en ADR-026, `CHANGELOG.md`,
`DEMO_READINESS.md` y `DESIGN_SYSTEM.md` §17. **No desplegada.**

- **Hero:** sin eyebrow, tags ni microcopy; sin `overflow-hidden`. El presupuesto
  se muestra aprobado desde el primer paint y el sello es rectangular, integrado y legible.
- **Producto:** panel sticky de 680 px, agenda con dos turnos + orden pendiente,
  sin nota de motion ni rótulos “01/04”.
- **Secciones nuevas:** La oficina, El técnico (PWA con offline), El cliente
  (portal + sello) y Control/seguridad. La landing pasa de 6 a 10 secciones
  (~9.984 px de alto).
- **Migración:** carpeta + preview de `clientes.xlsx` + resumen de errores +
  archivo flotante; el auto-drop sigue funcionando.
- **Motion:** `mk-scroll-reveal` con `animation-timeline: view()`; hero, pinned,
  WebGL y carpeta conservan sus momentos. Reduced motion deja todo visible.
- **Sistema compartido:** `--ds-*`, `app-shell`, dashboard, login, PageHeader,
  presupuesto público y tokens de Expo pasan a paper/ink/panel/señal y
  Bricolage/Epilogue/Plex. El dashboard del tenant demo se verificó en navegador.
- **Demo:** botón “Reiniciar demo” en `/admin` para platform admins.
- **Figma:** el archivo sigue en v6; el MCP Starter agotó el rate limit antes de
  crear la v7 y la variante `Aprobado` (`FIGMA_STORYBOARD.md`).

Verificación (local, 2026-11-23):

```text
Backend  ruff / format / basedpyright -> OK; pytest 203 passed
Frontend lint 0 errores (4 warnings); typecheck OK; test 281/281; build 28 rutas
Mobile   tsc --noEmit -> OK
Lighthouse mobile  -> 99 / 100 / 100 / 100; LCP 1.2 s; TBT 120 ms; CLS 0
Lighthouse desktop -> 100 / 100 / 100 / 100; LCP 0.3 s; TBT 0 ms; CLS 0
Axe 4.14           -> 0 violaciones WCAG 2.2 AA en 1440 y 390
Playwright         -> sin overflow de 320 a 1920; hero, pinned, sello,
                      auto-drop y dashboard con demo verificados. Se corrigieron
                      min-width de producto, agenda, precios y migración.
```

**Pendiente:** deploy, QA visual en producción, Figma v7, APK nuevo con los
tokens y los P0 de `DEMO_READINESS.md` (backups, email, WhatsApp/Mercado Pago,
APK físico y E2E).

## Landing v6 — full-bleed, motion y WebGL (2026-11-23)

Remake sobre la v5. Documentada en ADR-025, `FIGMA_STORYBOARD.md` y
`DESIGN_SYSTEM.md` §16. **No desplegada.**

- **Layout full-bleed:** 1600 px con gutters de 20–32 px en header, hero,
  producto, migración, precios, FAQ y CTA. El panel del hero entra completo
  desde 1024.
- **Texto:** `TextReveal` con IntersectionObserver propio; hero con `mk-line` y
  `mk-rise`; sin títulos ocultos si el observer no dispara.
- **Hero:** `QuoteDemo` se auto-aprueba a los 2.6 s, sello, tilt de 4° y click;
  el sello se oculta en mobile/tablet.
- **Producto:** secuencia pinned de cuatro pasos con paneles live, sticky de
  620 px y escena Three.js propia (terreno de líneas + cuatro nodos). Sin
  marquesina ni progress line.
- **Migración:** glass folder con auto-drop de un archivo, además de hover/click.
- **Figma:** archivo `DOVEXO Landing v6 — Storyboard` con variables, text styles,
  componente Quote Panel, frames de hero/pinned/mobile y notas de motion:
  https://www.figma.com/design/DcjgOeLHZ980LjHFuPtz55
- **Originkit:** sigue bloqueado por el límite diario; no hay archivos en el repo.

Verificación (local, 2026-11-23):

```text
pnpm lint          -> 0 errores (5 warnings, 2 <img> del componente de carpetas)
pnpm typecheck     -> OK
pnpm test          -> 281/281
pnpm build         -> 28 rutas
Lighthouse mobile  -> 100 / 100 / 100 / 100; LCP 1.2 s; TBT 60 ms; CLS 0
Lighthouse desktop -> 100 / 100 / 100 / 100; LCP 0.3 s; TBT 0 ms; CLS 0
Axe 4.14           -> 0 violaciones WCAG 2.2 AA en 1440 y 390
Playwright         -> sin overflow de 360 a 1440; auto-aprobación, sello,
                      pinned sticky y auto-drop verificados.
```

**Pendiente:** deploy a Vercel, QA visual en producción, variante `Aprobado` en
Figma (el MCP Starter cortó por rate limit) y componentes Originkit cuando se
resetee la cuota.

## Landing v5 — Anubi + Better Stack (2026-11-23)

Remake visual completo y verificado localmente. Documentado en ADR-024,
`docs/ORIGINKIT_INTEGRATION.md` y `DESIGN_REFERENCES.md`. **No desplegado.**

- **Tipografía:** Bricolage Grotesque para cuerpo/UI, Epilogue para titulares e
  IBM Plex Mono para etiquetas. Boska deja de cargarse en la landing.
- **Paleta:** off-white `#F7F7F5`, negro `#0F0F0F`, paneles `#0B0C14`, naranja
  de señal `#E4572E`; sin violeta.
- **Hero:** titular Epilogue grande, tags de módulos y `QuoteDemo`, un
  presupuesto real en HTML que se aprueba en el lugar. Sin captura de dashboard,
  halo, teléfono flotante ni marquesina.
- **Producto:** cuatro secciones con paneles oscuros de UI live desde
  `demoOperation` (solicitud, agenda, presupuesto y cobros). Se retiran
  `OrderRail`, `ProductTour` y `OperationalTicker`.
- **Migración:** `glass-folder-cards` local con carpeta de vidrio, arte en canvas
  y archivos de ejemplo. Se monta con lazy loading.
- **Precios, FAQ y CTA:** retematizados con la nueva tipografía y tokens.
- **Originkit:** 12 componentes pedidos; el CLI consumió las 3 descargas diarias
  en un lote sin escribir archivos y el endpoint devuelve 429. Quedan pendientes.

Verificación (local, 2026-11-23):

```text
pnpm lint          -> 0 errores (5 warnings; incluye 2 <img> del componente
                      de carpetas y 3 preexistentes)
pnpm typecheck     -> OK
pnpm test          -> 281/281
pnpm build         -> 28 rutas
Lighthouse mobile  -> 100 / 100 / 100 / 100; LCP 1.2 s; TBT 60 ms; CLS 0
Lighthouse desktop -> 100 / 100 / 100 / 100; LCP 0.3 s; TBT 0 ms; CLS 0
Axe 4.14           -> 0 violaciones WCAG 2.2 AA en 1440 y 390
Playwright         -> aprobación del presupuesto y apertura de la carpeta OK;
                      sin overflow de 360 a 1440; sin errores de consola.
```

**Pendiente:** descargar los Originkit cuando se resetee la cuota, deploy a
Vercel y QA visual en producción.

## Landing v4 — “El expediente vivo” (2026-11-22)

Implementada y verificada localmente. Documentada en ADR-022, `LANDING_REDESIGN.md`
§10 y `DESIGN_SYSTEM.md` §14. **No desplegada todavía.**

- **Boska** self-hosted para titulares editoriales; Archivo para cuerpo y UI;
  Geist Mono para IDs. Tokens `mk-foil-*` y clases `mk-display`, `mk-foil-surface`,
  `mk-foil-sheen`, `mk-rise` y `mk-fade`.
- **Hero nuevo** (`hero-dossier.tsx` + `foil-seal.tsx`): panel real del tenant
  demo recortado a la zona visible (35 KB), tarjeta de presupuesto aprobada,
  sello iridiscente y teléfono del técnico. `100svh`; el producto asoma en 360
  y 390. Sin chrome falso ni caption bajo la imagen.
- **`OrderRail`** sticky/scroll-linked con cuatro estaciones y roles; estado
  activo por scroll + `requestAnimationFrame`; en mobile el visual queda sticky.
- **`ProductTour`** absorbe la lista de módulos, elimina el chrome de browser y
  usa capturas `*-v4.webp` recapturadas sin scrollbar. Tabs en grilla de dos
  filas en mobile; lista de módulos oculta en mobile para no alargar la página.
- **Migración**: nueva sección “De la planilla a DOVEXO”, marcada como ejemplo.
- **Truth pass:** se quita la cuota de tokens de IA por plan (el backend aplica
  un límite global), “prueba de 14 días” pasa a “acceso de evaluación”, se
  corrige la respuesta de privacidad y la tabla de precios se oculta en mobile.
- **Motion v4.1:** Framer Motion para el crossfade y progreso del rail, la pill
  de tabs y el conteo de migración. CSS para la entrada por líneas, halo
  iridiscente, sello, teléfono flotante y tira operativa; el dossier queda fuera
  de Motion para no demorar el LCP. Sin GSAP/Lenis/Three.js en la landing.
  `prefers-reduced-motion` verificado. Detalle en ADR-023 y
  `LANDING_REDESIGN.md` §10.

Verificación (local, 2026-11-22):

```text
pnpm lint          -> 0 errores (2 warnings preexistentes de React Hook Form)
pnpm typecheck     -> OK
pnpm test          -> 281/281
pnpm build         -> 28 rutas
Lighthouse mobile  -> 83 / 100 / 100 / 100; LCP sintético 4.8 s sobre el
                      panel del hero (LCP observado 318 ms); TBT 40 ms; CLS 0
Lighthouse desktop -> 99 / 100 / 100 / 100; LCP 0.9 s; TBT 0 ms; CLS 0
Axe 4.14           -> 0 violaciones WCAG 2.2 AA en 1440 y 390
Motion             -> hero/rail/tabs/migración con Framer Motion; CSS en
                      halo/sello/teléfono/ticker; reduced motion verificado
Playwright         -> sin overflow de 360 a 1920; gutters alineados;
                      tabs 2x3 en 390; hero con producto visible.
```

**Pendiente:** deploy a Vercel, QA visual en producción y recaptura del tour
cuando cambie la UI del panel.

## Hecho y verificado

### Entorno

- [x] Repositorio Git inicializado con remoto `origin`.
- [x] `AGENTS.md`, documentación base y `.env.example`.
- [x] OpenCode: agentes, skills, comandos y Context7 MCP.
- [x] Node 24 vía `fnm`, Python 3.12 vía `uv`.
- [x] PostgreSQL 17.11 portable en `127.0.0.1:55432` para desarrollo local.
- [x] PostgreSQL administrado en Neon para la demo pública.
- [x] API FastAPI desplegada en Vercel con runtime Python 3.12.
- [x] CI en GitHub Actions para backend y frontend.
- [x] Scripts de backup, restore y healthcheck.

### Backend

- [x] FastAPI + SQLAlchemy 2 async + Pydantic v2 + Alembic.
- [x] Modelos: `tenants`, `users`, `memberships`, `refresh_tokens`, `customers`,
  `service_requests`, `work_orders`, `work_order_events`, `work_order_materials`,
  `work_order_attachments`, `quotes`, `quote_items`, `quote_events`,
  `appointments`, `payments`, `automation_rules`, `automation_executions`,
  `notifications`, `ai_usage_logs`, `plans`, `subscriptions`, `whatsapp_configs`,
  `whatsapp_messages`, `customer_access_tokens`, `device_tokens`,
  `email_deliveries`, `invitations` y `portal_settings` en `tenants`.
- [x] Modelos del bloque 2026-11-11: `import_jobs` (job de importación con
  `tenant_id`, `status`, `summary`, `rows_json`, `errors_json`, `created_by`,
  `applied_at`) y `onboarding_state` (columna JSONB nullable en `tenants`).
- [x] Migraciones: `84e62c6788cb`, `ba3b1d3acd4d`, `50e8c050aada`,
  `de0e021aa0ca`, `51fc582e7593`, `5ffb8399d836`, `c0cc7ae032ee`,
  `76aba18b0e16`, `a1b2c3d4e5f6`, `b2c3d4e5f6a7` y `c3d4e5f6a7b8` (aplicadas en
  Neon).
- [x] Migraciones del bloque 2026-11-11: `d4e5f6a7b8c9` (`import_jobs`) y
  `e5f6a7b8c9d0` (`tenants.onboarding_state`). Aplicadas en Neon; `alembic current`
  = `e5f6a7b8c9d0` (head). Verificadas localmente: upgrade, downgrade y `alembic
  check` sin drift.
- [x] Auth: registro, login, refresh rotativo, logout, `/me`.
- [x] Argon2id, JWT de acceso, cookies `HttpOnly`.
- [x] Multi-tenancy por `X-Tenant-ID` validado contra membresía.
- [x] Clientes, solicitudes, órdenes, transiciones y auditoría.
- [x] Presupuestos con `Decimal`, ítems históricos, PDF y token público.
- [x] Revocación del enlace público de presupuesto y rate limit en aprobación.
- [x] Límite de órdenes por mes del plan aplicado en creación y conversión.
- [x] Agenda, conflictos, reprogramación y asignación de técnicos.
- [x] Pagos manuales, parciales, anulación y recálculo de estado.
- [x] Dashboard summary y dashboard operativo (`/dashboard/operations`):
  turnos de hoy, órdenes atrasadas, sin técnico, presupuestos por vencer y
  trabajos finalizados con saldo.
- [x] PWA de técnicos: órdenes asignadas, transiciones, notas, materiales y
  fotos con validación de tipo/tamaño.
- [x] Auth móvil para técnicos: login, refresh rotativo y logout sin cookies.
- [x] Invitaciones de equipo con token hasheado, expiración, reenvío, revocación
  y aceptación; límites de usuarios/técnicos con lock y **revalidación del cupo
  al aceptar** (B-6, 2026-11-28).
- [x] Email transaccional con proveedor `console` y Resend opcional; registro de
  envíos e idempotencia. Sin dominio verificado no hay entrega productiva.
- [x] Portal del cliente: acceso seguro generado desde la ficha del cliente,
  envío por email o enlace copiable, token hasheado, revocación, resumen,
  solicitudes, órdenes, turnos, presupuestos, pagos y aprobación/rechazo.
- [x] `dev_token` deshabilitado en producción.
- [x] Revocación de sesión de portal por versión: revocar o regenerar el acceso
  invalida los JWT de portal ya emitidos.
- [x] Consumo atómico del token de portal (un solo uso ante verificaciones
  concurrentes).
- [x] Escape HTML de nombres y enlaces en emails transaccionales.
- [x] Reenvío de invitación con idempotencia por token; invitaciones vencidas
  liberan cupo.
- [x] Validación de `Origin` al aceptar invitaciones y `Referrer-Policy:
  no-referrer` en el portal.
- [x] IP real para rate limiting: `X-Real-IP` y `X-Forwarded-For` solo se leen
  con `TRUST_PROXY_HEADERS=true` (default `false`; desde 2026-11-18, ADR-019).
  Reemplaza la confianza implícita en ambas cabeceras descrita antes.
- [x] Direcciones de cliente expuestas al técnico.
- [x] Push con Expo para asignación y cambio de estado, sin revertir la
  operación si falla el envío.
- [x] Idempotencia móvil con `client_request_id` en notas, materiales y fotos.
- [x] Trial de suscripción de 14 días.
- [x] Automatizaciones: reglas por evento, condiciones, acciones `notify` y
  `notify_user`, ejecuciones idempotentes e historial. `send_whatsapp` queda
  `skipped` hasta configurar credenciales.
- [x] Notificaciones in-app con lectura individual y masiva.
- [x] Asistente de IA: proveedor determinista local, Groq/OpenAI-compatible y
  Ollama opcionales, cuotas y registro de uso.
- [x] Groq configurado en producción con `openai/gpt-oss-120b` y fallback
  determinista si se agota la cuota externa.
- [x] Planes, suscripción con precio histórico, uso y límites.
- [x] Panel global: métricas agregadas, empresas y cambio de suscripción.
- [x] WhatsApp Cloud API: configuración cifrada, webhook con firma HMAC,
  idempotencia y envío de texto. Sin credenciales reales no está probado
  end-to-end.
- [x] Rate limiting compartido en PostgreSQL con fallback en memoria.
- [x] Lockout de login por email/IP y revocación de familia de refresh tokens.
- [x] Auditoría de auth, admin, presupuestos y pagos en `audit_logs`.
- [x] Validación de `Origin` en endpoints con cookie.
- [x] Request ID, logs estructurados y `TrustedHostMiddleware`.
- [x] `/docs`, `/redoc` y `/openapi.json` ocultos en producción.
- [x] Cabeceras de seguridad HTTP.
- [x] Health checks `/api/v1/health/live` y `/ready`.
- [x] Importador de clientes CSV y XLSX (`/api/v1/imports/customers/*`):
  - Vista previa con validación por fila, duplicados contra la base y dentro del
    archivo, y errores por línea.
  - Commit idempotente: un job aplicado devuelve el mismo resultado sin crear
    clientes nuevos. Solo se crean filas válidas y no duplicadas.
  - Descarga `errors.csv` con línea, datos y error.
  - Roles: `owner`, `admin`, `dispatcher`. Técnicos y viewers no pueden importar.
  - Límites: 2 MB, 500 filas. XLSX: 1000 entradas comprimidas, 20 MB
    descomprimidos y razón de compresión máxima 100 (anti zip-bomb). Se valida
    la firma del archivo (magic bytes) antes de parsear.
  - Neutralización de fórmulas (`=`, `+`, `-`, `@`, tab, CR, LF) **solo en el
    `errors.csv` de salida**; los datos persistidos no se modifican.
  - Lock de la fila de tenant en el commit para serializar importaciones.
  - Rate limit: 30 previews y 30 commits por ventana.
- [x] Onboarding de cuatro pasos (`/api/v1/onboarding`):
  - `GET`, `PATCH` (merge parcial; el horario se reemplaza completo) y
    `POST /complete`. Solo `owner` y `admin`.
  - Progreso guardado en `tenants.onboarding_state`.
  - Límites: 16 KB serializado, 20 servicios, precio máximo
    `999999999999.99`, horas en formato `HH:MM`, zona horaria y moneda validadas.
  - Lock de la fila de tenant en lectura y escritura.
- [x] Reset del tenant demo (`POST /api/v1/admin/demo/reset`):
  - Solo platform admin (`is_platform_admin` o email en
    `PLATFORM_ADMIN_EMAILS`). Un usuario común recibe 403.
  - Opera únicamente sobre el tenant con slug `servicios-demo`. No toca otros
    tenants (test de aislamiento).
  - Limpia datos de negocio y conserva `audit_logs`. Registra `demo_reset` con
    IP y conteos.
  - Seed versionado en `apps/api/app/seed/demo.py`, idempotente, con un turno
    futuro: mañana a las 10:00 hora argentina (13:00 UTC), según `_tomorrow_at`.
  - Rate limit: 10 resets por ventana. Lock de la fila del tenant demo.
- [x] Botón “Reiniciar demo” en `/admin` para platform admins (2026-11-23):
  llama al endpoint existente, muestra los conteos del seed e invalida las
  queries de admin y dashboard.
- [x] Exportación CSV por tenant (`/api/v1/exports/*.csv`, 2026-11-27):
  - `GET /api/v1/exports/customers.csv`, `/exports/orders.csv`,
    `/exports/quotes.csv` y `/exports/payments.csv`.
  - Roles `owner`, `admin` y `dispatcher`; `viewer` y `technician` reciben 403.
  - Filtra por el tenant de la membresía validada; aislamiento cubierto por tests.
  - CSV UTF-8 con BOM, cabeceras en español, fechas en
    `America/Argentina/Buenos_Aires` e importes con `Decimal` de 2 decimales.
  - Neutralización de fórmulas solo en la salida; los datos persistidos no se
    modifican. Respuesta en streaming.
  - Cada descarga registra `export_downloaded` en `audit_logs`.
  - Web en `/settings/export` con cuatro tarjetas; `Content-Disposition` expuesto
    por CORS para leer el nombre del archivo.
- [x] Migración `f3a7c1d9e5b2` (`align_official_plan_pricing`, 2026-11-28):
  alinea los precios oficiales 29.900/59.900/99.900 y el `price_snapshot` demo en
  Professional 59.900, con `downgrade`. Se aplica **después** de
  `ad1d19f0512b` y no reemplaza los cupos v2 de ADR-027. Verificada localmente
  (upgrade, downgrade y coherencia) con 3 tests en
  `apps/api/tests/test_migration_plan_pricing.py`. **Aplicada en la base de
  producción el 2026-11-30**; Alembic final `f3a7c1d9e5b2`.
- [x] Ensayo local de backup/restore (`scripts/backup-restore-rehearsal.ps1` y
  `scripts/verify-restore.ps1`) con PostgreSQL portable y datos ficticios,
  documentado en [`BACKUP_STAGING_RUNBOOK.md`](BACKUP_STAGING_RUNBOOK.md). **No es
  un backup de Neon.**
- [x] Backup real de producción **generado y verificado** el 2026-11-30: dump
  custom de 122.284 bytes, SHA-256 y 242 entradas TOC, guardado en `.local/`.
- [x] Restore del dump real **verificado en staging** el 2026-11-30 sobre
  `dovexo_staging_restore` (`pg_restore` 18.2, exit 0): 32 tablas, 56 FKs, 0 no
  validadas, Alembic `e5f6a7b8c9d0`, conteos coincidentes, 0 huérfanos y
  `health/ready` 200 en el puerto 8003. `neondb` intacta; **producción no se
  restauró**. Ver [`BACKUP_NEON_2026-11-30.md`](BACKUP_NEON_2026-11-30.md).
- [x] Workflow manual `.github/workflows/restore-staging.yml` (2026-11-28) para
  restaurar un artifact de backup en staging, con guardas fail-closed y
  verificación de SHA-256. **No ejecutado** contra Neon ni staging; el restore del
  2026-11-30 se hizo a mano.
- [x] `scripts/staging-local.ps1` + [`LOCAL_STAGING.md`](LOCAL_STAGING.md) para
  preparar `saas_gestion_e2e` de forma idempotente; probado sobre esa base
  (`f3a7c1d9e5b2`, 32 tablas), sin imprimir la clave local.
- [x] 179 pruebas pytest al cierre del bloque 2026-11-11. La cifra vigente es
  247 (2026-11-28, al cerrar B-6 con 4 tests de revalidación de cupos en
  invitaciones; 243 al cierre de G-03 a G-06; 235 al cierre anterior).

### Frontend

- [x] Next.js 16.4.5 + React 19 + TypeScript estricto + Tailwind 4.
- [x] Landing pública de producto con identidad **DOVEXO** (nombre histórico: Arreglo; ADR-016).
- [x] Hero oscuro full-bleed con Three.js isométrico lazy, scanlines, tarjetas
  flotantes y contadores. _(Estado del 2026-11-09. Desde 2026-11-18 la landing v2
  quitó scanlines y Marquee y usa la escena isométrica propia en desktop; ver la sección nueva.)_
- [x] GSAP ScrollTrigger con recorrido fijado, Lenis smooth scroll, marquee,
  tilt 3D y Motion para microinteracciones. _(Marquee eliminado el 2026-11-18;
  `journey.tsx` usa ScrollTrigger con scrub y stagger.)_
- [x] Design system inicial: Button, Card, Badge, Input, PageHeader, EmptyState,
  Skeleton, StatCard, ProgressRing, Dialog, Tabs, Tooltip y DropdownMenu.
- [x] Panel con command palette (`⌘K`), notificaciones en popover y dashboard
  renovado con hero oscuro, anillos de salud operativa y actividad reciente.
- [x] Clientes con búsqueda, avatares, estados y confirmación de archivado.
- [x] Órdenes con vista de tablero por estado y vista de tabla.
- [x] Presupuestos con métricas, filtros por estado y tabla renovada.
- [x] Pagos con métricas de total, cantidad y ticket promedio.
- [x] Agenda con cabecera de día, timeline y estados.
- [x] Solicitudes con métricas, prioridad, origen y conversión a orden.
- [x] Registro, login y cierre de sesión con identidad DOVEXO.
- [x] Contexto de autenticación con refresh automático y selector de empresa.
- [x] Dashboard con métricas reales y centro de operaciones accionable.
- [x] Clientes, solicitudes, órdenes y detalle con historial.
- [x] Presupuestos, PDF y página pública `/q/[token]` rediseñada.
- [x] Agenda, pagos y asignación de técnicos.
- [x] PWA `/tech` y `/tech/orders/[id]` con manifest, service worker y offline.
- [x] Filtros por estado en la PWA del técnico.
- [x] Automatizaciones y notificaciones con campana y contador.
- [x] Asistente `/assistant` con preguntas rápidas y estado honesto del proveedor.
- [x] Facturación `/settings/billing` con plan, uso y cambio de plan.
- [x] Panel global `/admin` para platform admins.
- [x] WhatsApp `/settings/whatsapp` con configuración, mensajes y envío.
- [x] Navegación por rol; técnicos usan su propio shell.
- [x] Cliente API tipado, TanStack Query, React Hook Form + Zod.
- [x] Landing con dataset único de demo (`demo-data.ts`), IDs y estados
  coherentes, 27 tests de integridad y copy honesto.
- [x] Identidad DOVEXO/ARVOKTA en landing, login, panel, PWA y páginas legales.
- [x] Sección Equipo con invitaciones, reenvío, revocación y aceptación pública.
- [x] Detalle de cliente con acceso al portal: enviar por email o copiar enlace.
- [x] Importador en `/settings/import`: carga de archivo, vista previa con
  errores y duplicados, confirmación, descarga de `errors.csv` y estados de
  error y carga.
- [x] Onboarding en `/onboarding`: asistente de cuatro pasos (empresa, servicios
  y horarios, equipo, primeros datos) con progreso guardado y reanudable.
- [x] Checklist de inicio en el dashboard (`OnboardingChecklist`).
- [x] Vitest con 335 pruebas al 2026-11-28 (326 al cierre anterior; 317 al
  2026-11-27; 284 al 2026-11-24; 281 al 2026-11-18; 210 al cierre del bloque
  2026-11-11).
- [x] Exportación CSV en `/settings/export`: cuatro tarjetas (clientes, órdenes,
  presupuestos y pagos), descarga con el nombre que fija el backend y estados de
  error y carga.
- [x] Precios oficiales 29.900/59.900/99.900 en la landing local y en
  `/settings/billing`, con el override de display de facturación retirado
  (2026-11-28). **La landing de producción sigue con los valores anteriores: no
  se desplegó.**

### App móvil

- [x] Expo SDK 58 + React Native 0.88 + Expo Router + TypeScript estricto.
- [x] Android primero, package `com.dovexo.mobile`, scheme `dovexo` (histórico: `com.arreglo.mobile`).
- [x] Experiencia de técnico: login, trabajos, filtros, detalle, transiciones,
  llamada, dirección, notas, materiales, fotos, historial y logout.
- [x] Experiencia de cliente: login por email o teléfono, demo, resumen,
  solicitud, órdenes, turnos, presupuestos, pagos y detalle con ítems.
- [x] Cola offline persistente para notas, materiales y fotos con idempotencia.
- [x] Registro de push con Expo, tolerante a fallos.
- [x] Tokens en `expo-secure-store`; refresh rotativo persistido.
- [x] `pnpm exec tsc --noEmit`, `expo export --platform android` y
  `expo-doctor` 20/20.
- [x] APK release arm64 generado en GitHub Actions (release `mobile-apk-6`,
  31.8 MB, identidad DOVEXO; incluye el single-flight de refresh).
- [x] AAB firmado con keystore de release generado y verificado en GitHub
  Actions (artifact `dovexo-android-aab`, 36 MB).
- [ ] APK instalado y probado en un dispositivo físico.
- [ ] AAB subido a Google Play y prueba interna.

### Verificación ejecutada (histórica, 2026-11-10)

Estos números son del cierre previo al bloque 2026-11-11. Para el estado actual,
ver "Verificación del bloque 2026-11-11".

```text
ruff check          -> All checks passed
ruff format --check -> 143 files already formatted
basedpyright        -> 0 errors, 0 warnings, 0 notes
pytest              -> 127 passed
pnpm lint           -> sin errores
pnpm typecheck      -> sin errores
pnpm test           -> 130 passed
pnpm build          -> 27 rutas generadas
expo-doctor         -> 20/20 checks passed
scripts/verify.ps1  -> Todo OK
Android APK         -> mobile-apk-5 (DOVEXO, debug)
Android AAB         -> artifact dovexo-android-aab (release, 36 MB)
```

Flujo probado en navegador contra Vercel + Neon: registro, clientes, solicitud,
orden, presupuesto, aprobación pública, agenda, pago y dashboard. También se
verificó que la aprobación pública dispara una automatización y crea una
notificación in-app.

### Verificación del despliegue 24/7

```text
GET https://saas-gestion-api.vercel.app/api/v1/health/live  -> 200
GET https://saas-gestion-api.vercel.app/api/v1/health/ready -> 200
GET https://saas-gestion-api.vercel.app/docs                -> 404
GET https://saas-gestion-api.vercel.app/openapi.json        -> 404
POST /api/v1/auth/login (demo)                              -> 200 + X-Request-ID
GET /api/v1/quotes/{id}/pdf                                 -> 200 application/pdf
GET /api/v1/plans                                           -> 3 planes
GET /api/v1/subscription                                    -> Professional active
GET /api/v1/admin/metrics (fundador)                        -> 200
SELECT count(*) FROM audit_logs                             -> 1
SELECT count(*) FROM rate_limit_buckets                     -> 1
SELECT count(*) FROM auth_attempts                          -> 1
POST /api/v1/auth/mobile/login (técnico)                    -> 200, 1 tenant technician
POST /api/v1/auth/mobile/refresh                            -> 200, token rotado
POST /api/v1/auth/mobile/logout                             -> 204
GET  /api/v1/portal/servicios-demo                          -> 200, demo_available=true
POST /api/v1/portal/servicios-demo/auth/demo                -> 200, Carlos Gomez
GET  /api/v1/portal/servicios-demo/summary                  -> 200
GET  /api/v1/portal/servicios-demo/orders|quotes|appointments|payments -> 200
GET  /api/v1/dashboard/operations (demo)                    -> 200
GET  /api/v1/team (demo)                                    -> 200, 2 miembros
POST /api/v1/team/invitations (demo)                        -> 201, email_status=console
POST /api/v1/customers/{id}/portal-access (demo)            -> 200, email_status=not_sent
POST /api/v1/portal/servicios-demo/auth/verify              -> 200, Carlos Gomez
GET  /api/v1/portal/servicios-demo/me (JWT portal)          -> 200, Carlos Gomez
POST /api/v1/customers/{id}/portal-access/revoke (demo)     -> 204
GET  /api/v1/portal/servicios-demo/me (mismo JWT)           -> 401, sesión revocada
GET  https://saas-gestion-web.vercel.app/portal/servicios-demo -> 200, meta referrer no-referrer
POST /api/v1/portal/servicios-demo/auth/request             -> 200, dev_token ausente
```

### Verificación del bloque 2026-11-11 (importador, onboarding y reset de demo)

El bloque se commiteó en `3e3ff21` y se desplegó en Vercel (API + web). Verificación contra
Vercel + Neon con evidencia HTTP real:

```text
GET /api/v1/health/ready                            -> 200
GET /api/v1/health/live                             -> 200
POST /api/v1/auth/login (demo owner)                -> 200
GET /api/v1/team                                    -> 200, 2 miembros

# Importador CSV
POST /api/v1/imports/customers/preview              -> 200 {total:4, valid:3, invalid:1}
POST /api/v1/imports/customers/commit               -> 200 {created:3, skipped_invalid:1}
GET  /api/v1/customers?query=devops.csv             -> 200
GET  /api/v1/imports/{job_id}/errors.csv            -> 200
DELETE /api/v1/customers/{id}  (x3 de prueba)       -> 204 x3
Consulta posterior devops.csv                        -> 0

# Importador XLSX (archivo real generado con openpyxl)
POST /api/v1/imports/customers/preview              -> 200 {total:2, valid:2}
  (no 422 "Librería XLSX no disponible": openpyxl y defusedxml ya están en
   apps/api/requirements.txt)

# phone persistido exacto sin apóstrofo: +54 11 4000-9001 (verificado en customers)
# errors.csv línea 5: '+54 11 4000-9004 (neutralización solo en salida, correcto)

# Onboarding
GET  /api/v1/onboarding                              -> 200
PATCH /api/v1/onboarding  timezone=Cordoba           -> 200 (aplicado)
PATCH /api/v1/onboarding  timezone=Buenos_Aires      -> 200 (restaurado)
POST  /api/v1/onboarding/complete                    -> 200

# Reset de demo (founder@saasgestion.com, platform admin)
POST /api/v1/admin/demo/reset                        -> 200 {customers:3, service_requests:2,
                                                      work_orders:2, quotes:1, appointments:1, payments:1}
GET  /api/v1/onboarding (demo post-reset)            -> 200, completed=false, step 1
GET  /api/v1/service-requests | work-orders | quotes |
  appointments | payments | customers                -> 200 todos

# Portal y dashboard
POST /api/v1/portal/servicios-demo/auth/demo         -> 200
GET  /api/v1/portal/servicios-demo/summary           -> 200
GET  /api/v1/dashboard/operations                    -> 200

# Web
GET  /                                              -> 200
GET  /onboarding                                    -> 200
GET  /settings/import                               -> 200
```

Tests (reportados por backend y frontend; suites locales no re-ejecutadas por QA por
falta de PostgreSQL local en esta sesión):

| Área | Archivos de test |
|---|---|
| Importador (API) | `apps/api/tests/test_imports.py` |
| Onboarding (API) | `apps/api/tests/test_onboarding.py` |
| Reset de demo (API) | `apps/api/tests/test_demo_reset.py` |
| Importador (web) | `apps/web/src/lib/import-utils.test.ts`, `apps/web/src/components/imports/customer-import.test.tsx` |
| Onboarding (web) | `apps/web/src/lib/onboarding-utils.test.ts`, `apps/web/src/components/onboarding/onboarding-wizard.test.tsx` |

Backend: `ruff check` OK, `ruff format --check` OK (158 files), `basedpyright` 0 errores.
Frontend: `pnpm lint`, `pnpm typecheck`, `pnpm test` OK (210 tests).

Cobertura de tests: validación de tipo, tamaño, firma y ratio de XLSX; límite de 500 filas;
duplicados contra la base y en el archivo; commit idempotente; aislamiento entre tenants;
permisos por rol (técnico y viewer no importan; `dispatcher` sí); neutralización solo en
`errors.csv`; sanitización de nombre de archivo; reset solo para platform admin, sin tocar
otros tenants, con idempotencia y con `audit_logs` preservados.

Nota local: el PostgreSQL portable de desarrollo (`127.0.0.1:55432`) no pudo iniciarse en
esta sesión por un conflicto de `sharing violation` en `postgres.log` en Windows. Eso no
afecta la producción (Neon) ni el despliegue en Vercel.

El refresh de sesión cross-site se verificó recargando el dashboard después del
login. El asistente devolvió `QT-2026-0002` con datos reales de Neon. Las
migraciones `b2c3d4e5f6a7` y `c3d4e5f6a7b8` quedaron aplicadas en Neon y la API
se redesplegó el 2026-11-11.

## Verificación de la auditoría externa (2026-11-15)

Una auditoría externa del 2026-11-14 reportó cuatro hallazgos. Verificación con evidencia:

| Hallazgo | Verificación 2026-11-15 | Estado |
|---|---|---|
| IDs de orden duplicados en la landing (OT-0141/OT-0142) | El HTML desplegado no contiene esos IDs; usa `OT-2026-0001..0003` desde `apps/web/src/lib/marketing/demo-data.ts` | No reproducible en el deploy actual; cerrado |
| Identidad "Arreglo" en la release del APK | `mobile-apk-4` y `mobile-apk-5` ya se llaman "DOVEXO Android APK (debug)"; solo la release histórica `mobile-apk-3` conserva el título viejo | Corregido en la release actual |
| Enlace de descarga del APK roto | Las 3 releases tienen `app-release.apk` adjunto (30.819.479 bytes); el enlace roto era el mirror de tmpfiles.org que escribía `mirror-apk.yml`. Workflow eliminado y links actualizados a `mobile-apk-5`. SHA-256: `437FE51EA5284EBD5F9FCE740DA738610B7A9142017CF8096A4BD078AD6EE3D3` | Corregido |
| Credenciales de demo expuestas (P0-D) | La demo usa datos ficticios, tiene reset por API y rate limiting, pero las credenciales son públicas en landing y docs | Decidido 2026-11-17: se mantiene abierta con aviso visible "datos de ejemplo" en el panel del tenant `servicios-demo`; credenciales de plataforma fuera de docs comerciales |

**Hallazgo propio (backup):** las 6 corridas del workflow `Database backup`
figuran "success" pero **no producen artifact**: `NEON_DATABASE_URL` no está
configurada y el workflow salía con warning. No hay backups desde el 2026-11-10.
El workflow ahora **falla** si falta el secreto (2026-11-15); el fundador debe
configurar `NEON_DATABASE_URL` en GitHub. **Actualización 2026-11-30:** se generó
y verificó a mano un dump real de producción (ver
[`BACKUP_NEON_2026-11-30.md`](BACKUP_NEON_2026-11-30.md)); el workflow de GitHub
sigue sin secreto y sin artifact.

**Verificación local integral (2026-11-15):** `scripts/verify.ps1` salió con
código 0 con la suite completa: ruff check OK, ruff format OK (158 archivos),
basedpyright 0 errores, pytest 179 pruebas en tres chunks (71 + 56 + 52, todas
en 100 %), ESLint OK, TypeScript OK, Vitest 210 pruebas (24 archivos),
`next build` 28 rutas y `tsc` móvil OK. Se agregó al script el chunk de
`test_demo_reset.py`, `test_imports.py` y `test_onboarding.py`, que faltaba.

## Rediseño visual integral (2026-11-18)

Ejecutado sobre la rama `feat/frontend-redesign` según `MEJORA_FRONTEND.txt`.
Documentos: `DESIGN_AUDIT.md`, `DESIGN_SYSTEM.md`, `LANDING_REDESIGN.md`,
`DASHBOARD_REDESIGN.md`, `PWA_REDESIGN.md`, `MOBILE_REDESIGN.md`.

- **Design system:** tokens nuevos (primary `#315EFB`, deep, teal, violet,
  estados), tipografía, radios, sombras y motion en `globals.css`; los 13
  componentes de `components/ui/` migrados; stories de Button, Card, Badge,
  Input y StatCard; Storybook build OK.
- **Landing:** hero nuevo con mockups reales (panel, teléfono, notificación),
  ilustración isométrica 2D, escena Three.js lazy, credenciales demo
  colapsadas, fila de confianza y secciones rediseñadas (beneficios
  alternados, tour de 6 tabs, pricing accesible, trust strip, FAQ, CTA y
  footer).
- **Dashboard:** P0 de overflow mobile corregido (390 px sin scroll lateral,
  medido con Playwright), KPIs accionables sin duplicar, hero compacto,
  checklist y shell con tokens.
- **Módulos:** clientes (tabla + ficha con tabs y timeline), órdenes y
  solicitudes (tabla, kanban, detalle con timeline), presupuestos y pagos
  (detalle en dos columnas con PDF, métricas de cobro), agenda (día, semana y
  equipo con detección de conflictos), automatizaciones/asistente/panel global
  y configuración/onboarding.
- **PWA del técnico:** guard de rol (403 explicado), home y detalle,
  indicadores offline/sincronización, fotos y materiales; loading con shell.
- **Portal y presupuesto público:** home priorizada, aprobación simple, bug de
  vencimiento civil corregido, sumas de dinero en centavos, token fuera de la
  URL.
- **App Android:** tokens TS, tabs por rol, pestaña de pagos, bottom sheets,
  skeletons y sync offline; `tsc` OK.
- **Backend:** fix aislado en `AIUsageItem` (`from_attributes`) para que
  `/api/v1/ai/usage` no devuelva 500; sin cambios de contrato.
- **Verificación:** `scripts/verify.ps1` (backend ruff/basedpyright/pytest,
  frontend lint/typecheck/tests/build, móvil tsc) y `build-storybook` OK.
  Vitest: 281 pruebas en 35 archivos. Build: 28 rutas.
- **Producción:** en esta entrada no se había desplegado. El deploy se hizo el
  2026-11-18 (ver "Landing v2, hardening y deploy"). Siguen pendientes el QA
  visual de las 8 resoluciones en todas las rutas, la auditoría formal de
  a11y/performance y la prueba en Android físico.

## Landing v2, hardening y deploy (2026-11-18)

Detalle completo en `CHANGELOG.md` (entrada del mismo día). Resumen con el
estado de cada punto:

| Punto | Estado | Evidencia |
|---|---|---|
| Héroe isométrico propio (Three.js en desktop, SVG en mobile) | Implementado y desplegado | Commit `4b27ea0`; ADR-020; `hero-scene.tsx`, `hero-fallback.tsx` |
| Nitidez y watermark | Resuelto: sin badge y sin runtime de terceros | El render 2x de Spline quedó en el historial (ADR-018) |
| Tour de producto con capturas reales del tenant demo | Implementado y desplegado | `apps/web/public/product-tour/*.webp` |
| GSAP ScrollTrigger en `journey.tsx` con reduced motion | Implementado; stagger verificado en producción | Commit `4ed02eb`; pasos con `opacity 0 → 1` al hacer scroll |
| 10 hallazgos de auditoría de backend | Corregidos y desplegados (API); cliente móvil corregido y APK `mobile-apk-6` generado | `SECURITY_AUDIT.md` §8; `MOBILE_BUILD.md` |
| `/ai/usage` devolvía 500 | Corregido (commit `85239e0`); producción 200 | Evidencia de la API abajo |
| `TRUST_PROXY_HEADERS` en producción | Configurado en Vercel (API) | ADR-019 |
| `WHATSAPP_APP_SECRET` en producción | **No configurado**: webhook responde 503 a propósito | ADR-019; `KNOWN_ISSUES.md` |

**Verificación de `scripts/verify.ps1` (2026-11-18):** salida "Todo OK",
código 0, duración 608 s. ruff OK; format OK (160 archivos); basedpyright 0
errores; pytest **203 pasadas** (incluye `test_security_hardening.py`, 21
pruebas); ESLint OK; TypeScript OK; Vitest **281 pasadas**; build de **28
rutas**; `tsc` móvil OK.

**Deploy a producción (2026-11-18):**

| Proyecto | Deployment | Target | Alias |
|---|---|---|---|
| API | `saas-gestion-gc9224fim` | Production (Ready) | `https://saas-gestion-api.vercel.app` |
| Web | `saas-gestion-evispxp11` | Production (Ready) | `https://saas-gestion-web.vercel.app` |

Evidencia de la API (HTTP):

```text
GET  /api/v1/health/live                       -> 200
GET  /api/v1/health/ready                      -> 200
POST /api/v1/auth/login (demo)                 -> 200
GET  /api/v1/ai/usage                          -> 200
POST /api/v1/ai/chat (técnico)                 -> 403
POST /api/v1/auth/refresh (Origin web)         -> 401 (origen permitido, sin token)
POST /api/v1/auth/refresh (Origin evil/prefijo)-> 403
POST /api/v1/webhooks/whatsapp (sin secreto)   -> 503 (esperado, fail-closed)
GET  /api/v1/dashboard/operations              -> 200
GET  /api/v1/team, /customers, /quotes,
     /subscription, /notifications             -> 200
GET  /api/v1/quotes/{id}/pdf                   -> 200
```

Evidencia de la web (HTTP y navegador):

```text
GET  /                                  -> 200 (héroe propio y product-tour presentes)
GET  /login                             -> 200
Login demo -> /dashboard                -> OK, sin errores de consola
GET  /tech                              -> 200
GET  /portal/servicios-demo             -> 200
GET  /privacy, /terms, /onboarding,
     /settings/import                   -> 200
```

**No verificado en esta entrada:** medición de peso y LCP del héroe propio, Lighthouse,
auditoría de a11y, comportamiento en dispositivos de gama baja, prueba del
APK con el cliente de refresh corregido, y flujo WhatsApp end-to-end (sigue sin
credenciales de Meta).

## Landing v3 — “Oficio en orden” (2026-11-20)

Rediseño de la landing sobre la rama de trabajo, con una dirección de arte
propia: papel, tinta y una sola señal. Detalle en `CHANGELOG.md` y ADR-021.

- **Tipografía:** Archivo (Omnibus-Type, Buenos Aires) con eje de ancho para
  etiquetas. Se carga una sola familia en la landing; `.mk-root` acota el cuerpo
  y el color. La familia display pasa a Archivo en todo el producto y Space
  Grotesk deja de cargarse.
- **Paleta:** papel `#F3F0E6`, tinta `#123B31`, señal `#D9541E`, línea `#D8D2C2`.
  El naranja no se usa como fondo de botón: marca folios, reglas, focos y sellos.
- **Héroe:** claro, con “El oficio, en orden.”, captura real de
  `public/product-tour/dashboard.webp` al 175 % y dos llamadas numeradas. Se
  retiran Three.js, GSAP y Lenis de la landing.
- **Recorrido:** `OrderRail` reemplaza `Journey` y `FeaturesBento` con cuatro
  estaciones y la misma `OT-2026-0001`; `ModuleIndex` lista ocho módulos
  operativos. `TrustStrip` sale de la página.
- **Cabecera:** papel opaco de 64 px, sin `border-b` ni `backdrop-blur`. Es el
  fix del borde que se veía al scrollear sobre secciones claras.
- **Tour, precios, FAQ y CTA final:** retematizados; sin resplandor azul, con
  sello “Recomendado” y tabla de límites con hairlines. El copy de la prueba de
  14 días dejó de decir “en implementación”: se activa al registrarse.

**Verificación (local, 2026-11-20):** `pnpm typecheck` OK; `pnpm lint` OK con 2
warnings preexistentes de React Hook Form; `pnpm test` 281/281; `pnpm build` OK
con 32 rutas. QA visual con Playwright en curso al cierre de esta entrada.

**Pendiente:** deploy a Vercel y QA visual en producción; las capturas del tour
siguen mostrando el scrollbar interno de la app (se recortan por CSS, no se
recapturaron).

## Demo pública

- Frontend: https://saas-gestion-web.vercel.app
- API: https://saas-gestion-api.vercel.app
- Base de datos: Neon PostgreSQL (`gru1`, plan Free).
- Admin demo: `demo@saasgestion.com` / `Demo12345!`.
- Técnico demo: `tecnico@saasgestion.com` / `Tecnico12345!`.
- Cliente demo del portal: empresa `servicios-demo`, `carlos@example.com`.
- APK Android de prueba: https://github.com/manuysys/SAAS_GESTION_APP/releases/tag/mobile-apk-6
  (asset directo `app-release.apk`, SHA-256 en `docs/MOBILE_BUILD.md`)

Ver `docs/DEMO.md`. La demo ya no depende de esta máquina. Limitación: el plan
Free de Neon y el plan Hobby de Vercel tienen límites de uso y cold starts.

## Pendiente

- [x] Exportación CSV de clientes, órdenes, presupuestos y pagos (hecho el
  2026-11-27; ver "Exportación CSV"). Incluye presupuestos, además de lo que pedía
  la auditoría.
- [ ] Cerrar el resto de los hallazgos de la auditoría externa del 2026-11-26:
  legal con abogado (región, retención, exportación y eliminación), soporte con
  tiempos y backup real con restauración probada; ver
  `docs/GO_TO_MARKET/AUDIT_RESPONSE_2026-11-26.md`. La contradicción del trial, la
  copy de cobros y la exportación CSV ya están resueltas.
- [ ] Resolver los bloqueos del readiness comercial del 2026-11-28
  (`docs/GO_TO_MARKET/COMMERCIAL_READINESS_2026-11-28.md`): deploy de precios,
  legal, soporte, automatización del backup, alta de un tenant real de prueba y
  eliminación de datos.
- [ ] Definir, activar y verificar el canal de soporte antes de publicarlo. Hoy
  `hola@arvokta.com` figura como pendiente en `brand.ts` y no hay evidencia de
  buzón activo (`docs/SUPPORT_POLICY_DRAFT.md`).
- [ ] Crear un tenant real de prueba en producción y recorrer el onboarding de
  cuatro pasos con acompañamiento (`docs/GO_TO_MARKET/PILOT_ONBOARDING.md`). El
  recorrido completo ya se verificó en local; en producción no se ejecutó todavía.
- [ ] Cerrar G-02 del E2E local (ver
  `docs/GO_TO_MARKET/PILOT_E2E_LOCAL_2026-11-28.md`): email y links de invitación,
  portal y presupuesto manuales (P1). G-01, G-03, G-04, G-05 y G-06 quedaron
  corregidos y verificados el 2026-11-28.
- [ ] Implementar la eliminación de datos de un tenant. La exportación CSV ya
  está; el borrado no.
- [x] Aplicar `ad1d19f0512b` + `f3a7c1d9e5b2` en la base de producción
  (2026-11-30): precios oficiales, cupos v2, sin `ai_monthly_tokens` y snapshot
  demo 59.900; Alembic `f3a7c1d9e5b2`; 15 tests pertinentes passed.
- [x] Desplegar web y API y verificar la landing productiva con los precios
  oficiales (2026-11-30; 200 y sin importes viejos).
- [x] Verificar `/api/v1/plans`, `/api/v1/subscription` y `/settings/billing` con
  sesión después del deploy (2026-11-30): 29.900/59.900/99.900, cupos v2 y sin
  override; sesión cerrada al terminar.
- [x] Desplegar la landing v7 y el dashboard a Vercel (hecho el 2026-11-24).
  QA visual de precios y ancho del dashboard en 1536/1920; falta el recorrido
  completo de 1440/1024/1124/390/360, sello, oficina/técnico/cliente, pinned,
  WebGL y carpeta.
- [ ] Crear la v7 en Figma y la variante `Aprobado` del `Quote Panel` cuando se
  resetee el rate limit del MCP Starter; ver `FIGMA_STORYBOARD.md`.
- [ ] Resolver los P0 de `DEMO_READINESS.md` antes de una demo pública:
  backups, email/Resend, WhatsApp/Mercado Pago, APK físico y E2E.
- [ ] Recorrer el flujo completo del APK v7 ya instalado (técnico, cliente,
  fotos, offline y push) en el Android físico. La app abrió y el deep link
  `/tech` mostró el login; falta la interacción completa.
- [ ] Descargar los 12 componentes Originkit cuando se resetee la cuota diaria
  y montar `/labs/originkit`; ver `docs/ORIGINKIT_INTEGRATION.md`.
- [ ] Autorizar y enviar los primeros mensajes a prospectos (borradores en
  `docs/GO_TO_MARKET/OUTREACH_DRAFTS_2026-11-14.md`; requiere aprobación del
  fundador).
- [ ] Entrevistas a clientes (8-12 planificadas; 0 realizadas).
- [ ] Instalar el APK en un Android real y recorrer técnico, cliente, fotos y
  offline.
- [ ] Publicar en Google Play con keystore de release, ficha, privacidad y data
  safety.
- [ ] Entregar magic links del portal por email o WhatsApp.
- [ ] WhatsApp end-to-end con número y credenciales de Meta.
- [ ] Cobros reales con Mercado Pago y webhooks.
- [ ] Enforcement completo de límites por plan en todos los endpoints.
- [ ] Recordatorios automáticos programados (cron/worker).
- [ ] Modo de solo lectura de la demo o reset programado (el reset manual ya existe).
- [ ] Prueba E2E en navegador del importador, el onboarding y el reset contra Vercel + Neon.
- [ ] Automatizar el backup: configurar `NEON_DATABASE_URL` en GitHub para que el
  workflow genere artifacts propios y ejecutar `restore-staging.yml`; el restore
  manual del dump real ya se verificó en staging el 2026-11-30. Ver
  `BACKUP_NEON_2026-11-30.md` y `BACKUP_RESTORE.md`.
- [ ] Comprar dominio (investigación en `docs/GO_TO_MARKET/BRAND_DOMAIN_RESEARCH.md`),
  configurar Resend y política de privacidad.
- [ ] Configurar `WHATSAPP_APP_SECRET` en Vercel (API, Production). Sin él, el
  webhook de WhatsApp responde 503 (ADR-019).
- [ ] Agregar lock en `revoke_refresh_token` (logout), que hoy solo se bloquea
  en la rotación.
- [ ] Agregar test de reuso de refresh fuera de la ventana de gracia de 10 s.
- [ ] Compilar un APK nuevo para incluir el single-flight de refresh de
  `apps/mobile/src/lib/api.ts`.

## Próximo paso concreto

Antes de ejecutar, revisar `docs/GO_TO_MARKET/COMMERCIAL_READINESS_2026-11-28.md`
y decidir las autorizaciones pendientes (automatización del backup, canal de
soporte y revisión legal). Las migraciones y el deploy de precios ya se
completaron.

1. Configurar `NEON_DATABASE_URL` en GitHub y ejecutar una vez
   `restore-staging.yml` para dejar el backup/restore automatizado.
2. Revisar los conteos, la demo y el panel después del deploy; base, landing,
   `/plans`, `/subscription` y `/settings/billing` ya verificados.
3. El backup previo y el restore en staging están verificados; falta automatizar
   el ciclo en GitHub.
4. Revisar y aprobar la shortlist de 11 del Sales Agent, definir la base de
   contacto lícita y luego coordinar las primeras entrevistas. `P-002` sigue sin
   resultado documentado.
5. Probar el APK `mobile-apk-6` en un dispositivo Android real y corregir lo que
   falle. Ya incluye el cliente de refresh corregido.
6. Registrar `dovexo.com.ar` (libre según RDAP 2026-11-15), verificarlo en Resend
   y configurar `EMAIL_FROM` para cerrar G-02.
7. Subir el AAB firmado a Google Play Console y crear la prueba interna.

## Limitaciones conocidas

- Neon Free y Vercel Hobby tienen límites de almacenamiento, conexiones y
  ejecución; no son un entorno productivo con SLA.
- Sin credenciales de Meta ni Mercado Pago. Groq está configurado en producción
  con fallback determinista.
- El rate limiting usa PostgreSQL con fallback en memoria; para varias instancias
  conviene Redis/Upstash o el WAF del proveedor.
- Las fotos de técnicos se guardan como `BYTEA` en PostgreSQL; migrar a S3 en
  producción.
- El asistente responde con Groq y cae a intenciones deterministas si se agota
  la cuota; el modo determinista no es un LLM.
- `send_whatsapp` en automatizaciones queda `skipped` hasta configurar WhatsApp.
- La suscripción se crea en modo `trialing` de 14 días, pero todavía no se cobra.
  El cobro automático, el prorrateo y la facturación de los planes siguen
  pendientes (ADR-027).
- Los precios oficiales 29.900/59.900/99.900 están en `apps/web/src/lib/brand.ts`,
  en la base de producción y en la landing productiva desde el 2026-11-30
  (`f3a7c1d9e5b2`): cupos v2 y sin `ai_monthly_tokens`; demo 59.900.
  `/api/v1/plans`, `/api/v1/subscription` y `/settings/billing` quedaron
  verificados con sesión.
- Los cold starts de Vercel pueden agregar latencia a la primera request.
- Falta RLS, 2FA y recuperación de contraseña con email.
- El APK `mobile-apk-6` usa firma de debug; el AAB firmado con release existe
  como artifact, pero todavía no se subió a Play.
- Resend está implementado, pero sin dominio verificado el proveedor productivo
  no puede entregar. En producción se usa `console` y el enlace se copia a mano.
- `dev_token` está deshabilitado en producción; el login demo del portal sigue
  disponible solo para `servicios-demo`.
- Push requiere `eas projectId` y un development build; no se probó en
  dispositivo.
- El importador XLSX usa `openpyxl` y `defusedxml`, ya presentes en
  `apps/api/requirements.txt` (resuelto el 2026-11-11; ver "Verificación del bloque 2026-11-11").
- El webhook de WhatsApp está cerrado sin `WHATSAPP_APP_SECRET` (503). Eso es
  intencional, pero significa que WhatsApp no recibe eventos hasta configurar el
  secreto.
- El héroe isométrico propio no tiene watermark. Spline quedó sin uso desde el
  2026-11-19; el código y el poster se conservan para una eventual vuelta con Hobby.
- `revoke_refresh_token` (logout) no toma lock; solo la rotación lo hace.
- La ventana de gracia de refresh (10 s) acepta un token ya rotado dentro de ese
  plazo sin revocar la familia (ADR-019).
- El reset de demo solo lo ejecuta un platform admin. `demo@saasgestion.com` no es
  platform admin, así que no puede resetear la demo. El botón “Reiniciar demo”
  existe en `/admin`, pero solo lo ve un platform admin.
- El importador solo crea clientes. No importa órdenes asociadas (pendiente del
  Hito 9).
- Los `import_jobs` guardan datos personales en `rows_json` y no tienen política de
  retención automática ni endpoint de borrado. Solo se eliminan con el reset de la demo.
- Las pruebas de dispositivo (Android físico) siguen pendientes. El recorrido E2E
  se verificó en local, no contra producción.
- El dump real de producción del 2026-11-30 está generado, verificado y
  **restaurado en staging** (32 tablas, 56 FKs, Alembic `e5f6a7b8c9d0`, conteos
  coincidentes y `health/ready` 200). Falta la automatización por GitHub; y
  **restaurar producción** no se probó ni se debe probar.
- **No se creó un tenant real de prueba en producción.** El único tenant
  conocido es `servicios-demo`; el registro, el onboarding y el importador se
  recorrieron completos en local sobre `saas_gestion_e2e`, pero no con un cliente
  real.
- **Email y links siguen manuales (G-02).** El proveedor es `console`; invitación
  y acceso al portal se copian a mano. No prometer entrega por correo.
- **Gaps del E2E local:** G-01, G-03, G-04, G-05 y G-06 quedaron corregidos y
  verificados el 2026-11-28. Sigue abierto **G-02**: email y links de invitación,
  portal y presupuesto se copian a mano.
- **No hay canal de soporte formal ni buzón verificado.** `hola@arvokta.com`
  figura como pendiente en `brand.ts`; no publicarlo como operativo.
- **No hay eliminación de datos de un tenant.** La exportación CSV está
  verificada; el borrado no está implementado.

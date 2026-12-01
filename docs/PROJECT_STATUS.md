# Estado de ARVOKTA

**Última actualización:** 2026-11-30 (migraciones de precios aplicadas en la base
de producción; **web y API desplegadas** con la landing en precios oficiales;
backup real y restore en staging verificados; automatización por GitHub pendiente)
**Fase:** DOVEXO operativo en producción y en preparación comercial, con **precios
oficiales y cupos v2 aplicados y desplegados el 2026-11-30**, y **backup real de
producción generado el 2026-11-30 y restaurado con éxito en el staging
independiente**, sin restore de producción; Sales Agent funcional en local con
campañas ICP completas, target list y shortlist de 11 empresas (7 capa A + 4 capa
B), sin contacto ejecutado; NEXVIO en Fase 0/1 local, en un repositorio
independiente.
**Auditoría vigente:** [`COMPANY_AUDIT_2026-11-28.md`](COMPANY_AUDIT_2026-11-28.md)
**Backlog ejecutable:** [`BACKLOG.md`](BACKLOG.md)
**Accesos y decisiones pendientes:** [`ACCESS_REQUIRED_2026-12-01.md`](ACCESS_REQUIRED_2026-12-01.md)

## Resumen

| Producto | Estado | Puede mostrar/demostrar | Puede aceptar un cliente pago |
|---|---|---|---|
| **DOVEXO** | Producción, con precios oficiales y cupos v2 **en la base y desplegados** el 2026-11-30; backup real restaurado en staging | Sí: web, API, demo, registro, onboarding e importador | **No** hasta automatizar el backup, legal y soporte, alta real y acuerdo de piloto |
| **Sales Agent** | Local, uso interno | Sí: dataset, target list, shortlist de 11 y CRM | No aplica: no se vende |
| **NEXVIO** | Local, repo independiente | Solo local | **No**: sin producción, sin módulos financieros, sin validación |

**Hecho central:** la empresa no tiene evidencia de ingresos recurrentes ni de
clientes pagos. DOVEXO tiene 21 prospectos investigados, **0 entrevistas
realizadas** y **0 pilotos firmados**. El problema principal no es de producto:
es comercial y de envoltorio operativo.

## Sesión 2026-11-30 — migraciones de precios en producción

Con autorización expresa se ejecutaron **solo** `ad1d19f0512b` y
`f3a7c1d9e5b2` en la base de producción, en ese orden. Precheck:
`alembic current` `e5f6a7b8c9d0`, head `f3a7c1d9e5b2`, cadena
`e5f6a7b8c9d0 → ad1d19f0512b → f3a7c1d9e5b2`. Backup previo: **122.284 bytes**,
SHA-256 `d7384c7a472fa509a1b1bb8ea13079bbd259912e9d392a0df0a2e04e914e8dad`,
242 entradas TOC.

- `ad1d19f0512b`: exit 0; precios temporales 19.900/39.900/64.900, cupos v2 y
  snapshot demo 39.900.
- `f3a7c1d9e5b2`: exit 0; precios oficiales **29.900/59.900/99.900**, cupos
  1/1/100, 3/5/1.000 y 5/20/10.000, **0 planes con `ai_monthly_tokens`** y
  snapshot demo **59.900**.
- `alembic current` final: **`f3a7c1d9e5b2 (head)`**.
- Conteos antes y después idénticos; 0 huérfanos; hashes de 18 tablas de negocio
  iguales al staging pre-migración; suscripciones semánticamente iguales. Esquema
  sin cambios: 32 tablas, 56 FKs y 0 no validadas.
- `health/ready` de producción **200**; `/api/v1/plans` sin autenticación **401**
  (no se inició sesión para no escribir tokens).
- Tests pertinentes: **15 passed** (`test_migration_plan_pricing.py`,
  `test_billing.py` y `test_pricing_sources.py`, PostgreSQL local temporal).
- Las migraciones no incluyeron push, deploy ni restore. El deploy autorizado se
  hizo después.

## Sesión 2026-11-30 — deploy a producción y verificación

- `git push origin main` del commit `7adc433`; la integración de Vercel desplegó
  los dos proyectos.
- `Vercel - saas-gestion-web`: **success**; `Vercel - saas-gestion-api`:
  **success** (estados del commit en GitHub).
- `https://saas-gestion-web.vercel.app/`: **200**; contiene 29.900 / 59.900 /
  99.900 y ya no contiene 19.900 / 39.900 / 64.900.
- `https://saas-gestion-api.vercel.app/api/v1/health/ready`: **200**.
- Verificación autenticada con `demo@saasgestion.com`: `/api/v1/plans` con
  29.900/59.900/99.900 y cupos v2; `/api/v1/subscription` Professional 59.900;
  `/settings/billing` con los tres precios y límites 1/3, 1/5 y 2/1.000. Sesión
  cerrada al terminar.
- Sin restore de producción.

## Sesión 2026-11-30 — backup real de producción y restore verificado en staging

Lo verificado, separando producción, staging y local:

| Área | Hecho verificado | Alcance |
|---|---|---|
| Variables | `NEON_DATABASE_URL`, `STAGING_DATABASE_URL` y `NEON_API_KEY` presentes en `products/dovexo/.env` (ignorado por Git); no se imprimieron valores | Local |
| Producción | Proyecto Neon de Sudamérica, PostgreSQL 18, branch `main`; el endpoint de `NEON_DATABASE_URL` coincide. Lectura de solo lectura: 3 tenants, 3 usuarios, 3 clientes, 2 órdenes, 3 planes, demo `servicios-demo` y Alembic `e5f6a7b8c9d0`; `health/ready` de la API 200 | Producción, solo lectura |
| Staging | Proyecto Neon **independiente** (ID y región distintos), PostgreSQL 18, branch `main`; no es branch de producción. Base nueva `dovexo_staging_restore`; `neondb` quedó intacta | Staging, sin escrituras sobre `neondb` |
| Backup | `pg_dump` 18.2 portable (el cliente 17.11 falló contra un servidor PG18): dump custom de producción de **122.284 bytes**, SHA-256 `fee0fe8cc7381341131bfd77d8500d5dc2f16d1992e98fb6d26ca41a0c5641af` y **242 entradas TOC**. Archivo local con ACL restringida en `.local/backups/prod/20261130_112010/`, ignorado por Git | **No se publicó** |
| Restore | `pg_restore` 18.2 sobre `dovexo_staging_restore`, sin `--clean` porque la base estaba vacía, `--no-owner --no-privileges --exit-on-error`, exit 0. Verificación: 32 tablas, 56 FKs, 0 no validadas, Alembic `e5f6a7b8c9d0`, conteos de 3 tenants / 3 usuarios / 3 clientes / 2 órdenes / 2 solicitudes / 1 presupuesto / 2 ítems / 1 pago / 1 turno / 3 planes, 0 huérfanos, `whatsapp_configs` 0 y `automation_rules` activas 0. API local en el puerto 8003 con `health/ready` 200 contra la base restaurada. `EMAIL_PROVIDER=console`, sin worker ni envíos | Staging, base nueva |

En la ventana de backup/restore no se ejecutaron migraciones; después, con
autorización expresa, se aplicaron `ad1d19f0512b` + `f3a7c1d9e5b2` (ver sección
anterior). No hubo `git push` ni deploy. Producción **no se restauró**; solo se
migraron planes y el snapshot demo. Con el backup y el restore verificados a
mano, el P0 de backup queda con **evidencia manual completa**; **no se cierra del
todo** si el criterio exige el workflow con artifact: los workflows se
actualizaron a `postgres:18`, pero faltan los secrets `NEON_DATABASE_URL` y
`STAGING_DATABASE_URL` en GitHub y `restore-staging.yml` no se ejecutó. Detalle en
[`BACKUP_NEON_2026-11-30.md`](../products/dovexo/docs/BACKUP_NEON_2026-11-30.md).

## Sesión 2026-11-28

Lo verificado en esta sesión, separando explícitamente local de producción:

| Área | Hecho verificado | Alcance |
|---|---|---|
| Precios | Oficiales **29.900 / 59.900 / 99.900** con cupos v2 (1/1/100, 3/5/1.000, 5/20/10.000) e IA sin tokens por plan. Landing y `/settings/billing` locales alineados; override de billing retirado | **Base y landing de producción actualizadas el 2026-11-30**; web/API desplegadas |
| Migraciones | `ad1d19f0512b` + `f3a7c1d9e5b2`, en una sola secuencia; 3 tests de migración en `test_migration_plan_pricing.py` | **Aplicadas en producción y desplegadas el 2026-11-30** |
| Tests | Backend **247 passed** (suite completa en corrida aislada; 243 en el corte de G-03 a G-06 y 4 tests nuevos al cerrar B-6); frontend **335 passed** con build de **33 rutas**; migración `f3a7c1d9e5b2` con 3 tests y test cruzado `brand.ts`/migración con 2; 25 tests en `test_invitations.py`. `ruff`, `basedpyright`, lint y typecheck OK; `scripts/verify.ps1` completo OK (backend, frontend, build y mobile install) | Local |
| Backup/restore | Ensayo `scripts/backup-restore-rehearsal.ps1` PASS: 32/32 tablas con conteos iguales, 56 FKs, 0 no validadas, dump de 97.667 bytes, SHA-256 `ae93330a033d1a9958d2e0188959a248c45af3e57f79422bac315dde7e3fd837`, 240 entradas TOC, `health/ready` 200. `verify-restore.ps1` también pasó. Workflow `restore-staging.yml` manual validado en sintaxis y **no ejecutado**; `staging-local.ps1` idempotente sobre `saas_gestion_e2e` | PostgreSQL portable con datos ficticios; **no es un backup de Neon** |
| Onboarding/E2E | Registro 201, onboarding 4/4, importación de 3 clientes, solicitud → orden → turno, PWA del técnico, presupuesto 54.450, aprobación pública, pago, portal y solicitud nueva. G-01, G-03, G-04, G-05 y G-06 corregidos y verificados (navegador o API local); **solo G-02 sigue abierto** | **Solo local**, base `saas_gestion_e2e`; no producción |
| Seguridad | **A-1, M-1, B-1, B-5, M-2, M-3 y B-6 corregidos.** M-2: la aceptación de invitación ya no devuelve `refresh_token` en el JSON y mantiene la cookie `HttpOnly`. M-3: la solicitud se cierra solo si no quedan otras órdenes abiertas, con `service_request_closed` en auditoría. B-6: al aceptar una invitación se revalidan los cupos del plan según el rol, excluyendo la propia invitación del conteo de pendientes; sin cupo responde 403 y no crea usuario, membresía ni deja la invitación a medio aceptar (4 tests nuevos; 25 en `test_invitations.py`). B-2/B-3/B-4 son bajos y no se tocaron | Local; sin cambios en producción |
| Sales Agent | Target de **70 candidatas = 70 empresas = 70 leads**; **71 leads** en total por un lead extra fuera de target; 38 jobs de enriquecimiento de target (30 `completed` / 8 `failed`), 29 empresas enriquecidas; **shortlist local de 11** (7 capa A + 4 capa B); auditoría de calidad read-only con **244 flags** y **209 tests backend** | Local; **sin envíos** y sin verificación telefónica |

Consecuencia operativa: la **base de producción** ya tiene precios oficiales
29.900 / 59.900 / 99.900, cupos v2 y ningún `ai_monthly_tokens` desde el
2026-11-30; la demo tiene `price_snapshot` 59.900. La **landing de producción**
ya muestra 29.900 / 59.900 / 99.900 y no los importes viejos. La migración
`f3a7c1d9e5b2` está aplicada y desplegada; `/api/v1/plans`,
`/api/v1/subscription` y `/settings/billing` quedaron verificados con sesión. El
backup real y el restore en staging ya están verificados. Ver ADR-006 en
[`DECISIONS.md`](DECISIONS.md) y ADR-029 en
[`products/dovexo/docs/DECISIONS.md`](../products/dovexo/docs/DECISIONS.md).

## DOVEXO

Producto comercial de gestión para empresas de servicios técnicos. Está
desplegado en Vercel y Neon. El estado técnico detallado vive en
[`products/dovexo/docs/PROJECT_STATUS.md`](../products/dovexo/docs/PROJECT_STATUS.md).

- Frontend: https://saas-gestion-web.vercel.app (200)
- API: https://saas-gestion-api.vercel.app (health live/ready 200)
- Base: Neon PostgreSQL, región `gru1`, plan Free. Sin SLA; staging Neon
  independiente (`neon-carmine-flower`) para el restore verificado.
- Demo: `demo@saasgestion.com`; tenant `servicios-demo`.

### Verificado

- Web, API y login demo responden en producción.
- La exportación CSV de clientes, órdenes, presupuestos y pagos está cerrada y
  verificada en producción el 2026-11-27.
- Registro, onboarding de cuatro pasos e importador CSV/XLSX están implementados
  en código y cubiertos por tests, y el recorrido completo de punta a punta se
  verificó **en local** sobre `saas_gestion_e2e` (ver
  [`PILOT_E2E_LOCAL_2026-11-28.md`](../products/dovexo/docs/GO_TO_MARKET/PILOT_E2E_LOCAL_2026-11-28.md)).
- La **base de producción** se migró el 2026-11-30 a los precios oficiales
  29.900 / 59.900 / 99.900, cupos v2 y sin `ai_monthly_tokens`; Alembic
  `f3a7c1d9e5b2`. **Web y API se desplegaron** y la landing productiva ya muestra
  esos importes, sin los valores viejos. `/api/v1/plans`,
  `/api/v1/subscription` y `/settings/billing` quedaron verificados con sesión.
- El ensayo local de backup/restore con PostgreSQL portable pasó (32/32 tablas,
  56 FKs validadas, dump de 97.667 bytes, SHA-256 registrado). No es un backup de
  Neon.
- El 2026-11-30 se generó y verificó un **dump real de producción**
  (122.284 bytes, SHA-256 `fee0fe8c…c1af`, 242 entradas TOC), guardado solo en
  `.local/`. No se publicó y **se restauró con éxito en staging**; producción no
  se restauró.
- El restore del dump real en el staging Neon independiente
  (`dovexo_staging_restore`) se verificó el 2026-11-30: 32 tablas, 56 FKs, 0 no
  validadas, Alembic `e5f6a7b8c9d0`, conteos coincidentes, 0 huérfanos y
  `health/ready` 200. Falta la automatización por GitHub.
- Se agregó el workflow manual `restore-staging.yml` para restaurar un artifact de
  backup en staging, con guardas fail-closed y verificación de SHA-256; **validado
  en sintaxis y no ejecutado**. `scripts/staging-local.ps1` prepara
  `saas_gestion_e2e` de forma idempotente (probado, `f3a7c1d9e5b2`, 32 tablas).
- Los gaps G-01, G-03, G-04, G-05 y G-06 del E2E local quedaron corregidos y
  verificados el 2026-11-28; G-02 sigue abierto.
- En seguridad, A-1, M-1, B-1, B-5, M-2, M-3 y **B-6** quedaron corregidos en
  local. B-6 revalida los cupos del plan al aceptar una invitación, excluye la
  propia invitación del conteo de pendientes y responde 403 sin crear usuario ni
  membresía parcial. B-2/B-3/B-4 siguen abiertos por ser de severidad baja.
- `/privacy` y `/terms` están online.

### Bloqueos para aceptar un cliente pago

1. **Precios: verificado, sin bloqueo.** Base, landing, `/api/v1/plans`,
   `/api/v1/subscription` y `/settings/billing` responden con 29.900 / 59.900 /
   99.900 y cupos v2; la demo tiene `price_snapshot` 59.900.
2. **Legal en borrador:** `/privacy` y `/terms` muestran “Borrador a revisar por
   asesor legal”; faltan razón social, región, retención, eliminación y
   jurisdicción.
3. **Soporte inexistente:** la FAQ dice que no hay canal formal ni tiempos.
   Verificado el 2026-11-30: `arvokta.com` no resuelve (NXDOMAIN) y no tiene MX;
   `saasgestion.com` tampoco publica MX. **No hay buzón operativo demostrable.**
   Se retiró el email muerto de la landing, el footer y las páginas legales.
4. **Backup con restore verificado, automatización pendiente:** el dump real de
   producción está verificado y **se restauró con éxito en el staging Neon
   independiente** (`dovexo_staging_restore`) el 2026-11-30: 32 tablas, 56 FKs,
   Alembic `e5f6a7b8c9d0`, conteos coincidentes, 0 huérfanos y `health/ready` 200.
   Falta la automatización: `NEON_DATABASE_URL` en GitHub, el workflow
   `Database backup` generando artifacts y `restore-staging.yml` ejecutado. **No
   se restauró producción.**
5. **Alta real no probada:** el recorrido completo se verificó en local, pero
   nunca se creó un tenant real de prueba en producción para repetirlo con
   registro, onboarding, importación, equipo, presupuesto, orden, pago y
   exportación.
6. **Sin eliminación de datos de tenant:** la exportación CSV no cubre el
   derecho de eliminación.
7. **Sin acuerdo de piloto ni cobro definido:** la suscripción nace `trialing` y
   no hay cobro automático; el circuito manual está documentado
   (`GO_TO_MARKET/MANUAL_PAYMENT_PROCEDURE.md`) pero no ejecutado.

**Regla:** no cobrar ni cargar datos reales de terceros hasta cerrar los P0 de
DOVEXO del [`BACKLOG.md`](BACKLOG.md). Se puede seguir haciendo demos y
entrevistas.

### Pendientes técnicos relevantes

- Automatizar el backup: configurar `NEON_DATABASE_URL` en GitHub para que el
  workflow genere artifacts y ejecutar `restore-staging.yml`; el restore manual
  del dump real ya está verificado en staging el 2026-11-30. Las migraciones
  `ad1d19f0512b` + `f3a7c1d9e5b2` ya se aplicaron en la base de producción; falta
  desplegar el código sin override.
- Activar dominio, Resend y recuperación de contraseña con email; hoy los enlaces
  de invitación y portal se copian a mano (gap G-02 del E2E local).
- Configurar WhatsApp/Meta y Mercado Pago cuando exista decisión comercial.
- Probar el APK/AAB en Android real y publicar en Play.
- Migrar fotos de `BYTEA` a S3/R2; evaluar RLS y 2FA.
- Crear staging y monitoreo de errores/uptime.
- Cerrar G-02 del E2E local (email y links manuales). G-03, G-04, G-05 y G-06
  quedaron corregidos y verificados el 2026-11-28.
- B-6 quedó corregido el 2026-11-28 (revalidación de cupos al aceptar una
  invitación), junto con M-2 y M-3. B-2/B-3/B-4 siguen abiertos por severidad
  baja.

### Documentos de readiness comercial

El paquete de preparación comercial de DOVEXO quedó documentado en:

- [`COMMERCIAL_READINESS_2026-11-28.md`](../products/dovexo/docs/GO_TO_MARKET/COMMERCIAL_READINESS_2026-11-28.md)
  — estado por área y checklist P0 antes de aceptar clientes.
- [`PILOT_ONBOARDING.md`](../products/dovexo/docs/GO_TO_MARKET/PILOT_ONBOARDING.md)
  — alta de un piloto.
- [`PRICING_MIGRATION_PREFLIGHT.md`](../products/dovexo/docs/GO_TO_MARKET/PRICING_MIGRATION_PREFLIGHT.md)
  — preflight ejecutado el 2026-11-30; queda como registro del procedimiento.
- [`PILOT_E2E_LOCAL_2026-11-28.md`](../products/dovexo/docs/GO_TO_MARKET/PILOT_E2E_LOCAL_2026-11-28.md)
  — recorrido E2E local completo y gaps abiertos.
- [`INCIDENT_PROCESS.md`](../products/dovexo/docs/GO_TO_MARKET/INCIDENT_PROCESS.md)
  — procedimiento de incidentes, sin simulacro ejecutado.
- [`SALES_PROCESS_2026-11-28.md`](../products/dovexo/docs/GO_TO_MARKET/SALES_PROCESS_2026-11-28.md)
  y [`ACTIVATION_CHECKLIST.md`](../products/dovexo/docs/GO_TO_MARKET/ACTIVATION_CHECKLIST.md)
  — proceso comercial y checklist de activación.
- [`MANUAL_PAYMENT_PROCEDURE.md`](../products/dovexo/docs/GO_TO_MARKET/MANUAL_PAYMENT_PROCEDURE.md)
  — circuito de cobro manual, documentado y no ejecutado.
- [`DEMO_MATERIAL.md`](../products/dovexo/docs/GO_TO_MARKET/DEMO_MATERIAL.md)
  — material de demo.
- [`LEGAL_COUNSEL_BRIEF.md`](../products/dovexo/docs/GO_TO_MARKET/LEGAL_COUNSEL_BRIEF.md)
  — preguntas para el abogado.
- [`PILOT_AGREEMENT_DRAFT.md`](../products/dovexo/docs/GO_TO_MARKET/PILOT_AGREEMENT_DRAFT.md)
  — borrador de acuerdo de piloto.
- [`SUPPORT_POLICY_DRAFT.md`](../products/dovexo/docs/SUPPORT_POLICY_DRAFT.md)
  — política de soporte propuesta, **sin aprobar ni publicar**.
- [`BACKUP_STAGING_RUNBOOK.md`](../products/dovexo/docs/BACKUP_STAGING_RUNBOOK.md)
  — runbook de backup y restore en staging.

Estos documentos **no cierran** los bloqueos: describen el trabajo pendiente.
La migración, el deploy y la verificación de precios ya se completaron; siguen
sin resolverse el legal, el soporte, la automatización del backup/restore (el
restore manual ya se verificó en staging el 2026-11-30) y el alta real de un
tenant.

## ARVOKTA Sales Agent

Sistema interno de prospección, investigación, scoring y CRM. No se vende: lo
usa ARVOKTA para conseguir oportunidades para DOVEXO. Es multiproducto, con
DOVEXO como primer producto configurado.

- API local: `http://localhost:8001` (200).
- Web local: `http://localhost:3001` (200).
- Base: SQLite `sales-agent/backend/data/arvokta.db`.
- Tests documentados: 209 backend, 158 frontend, build de 22 rutas.

### Verificado al cierre del 2026-11-28

- **6 campañas ICP por rubro terminadas: 36/36 search runs.** Son las campañas
  IDs 5 a 10, con rubros appliance, HVAC, gates, security, electrical e
  industrial.
- **417 empresas**, **64 con sitio web** y **25 enriquecidas** (estas últimas
  del lote anterior, no de estas campañas). Los rubros suman **421 asignaciones
  sectoriales** porque una empresa puede tener más de un rubro: no son 417 por
  rubro.
- **Target list: 70 candidatas = 70 empresas = 70 leads.** En la base hay **71
  leads**: el extra es el lead 2 (empresa 7, Servis Rosell), `new`, score 43,
  fuera de la target por no tener contacto ICP. La target son **68 leads nuevos
  + 2 existentes**; esos 2 (leads 1 y 3) figuran `replied` por mensajes inyectados
  en la simulación de consola, no por respuestas reales, y hay que normalizarlos.
  Posibles duplicados en target: 0; teléfonos y dominios duplicados: 0; empresas
  multi-rubro en target: 0.
- **Rubros de la target:** HVAC 21, seguridad 12, portones 4, electrodomésticos
  24 y eléctrico 9 (suma 70).
- **Scores:** 6 leads con 70 o más, 56 entre 50 y 69 y 9 con menos de 50.
- **Contactos en la target:** 29 emails, 88 teléfonos y 32 WhatsApp publicados.
  **Ningún WhatsApp de la campaña está verificado:** los 2 registros que figuraban
  como `verified` son números fijos, sin `verified_at` y con marcas de la prueba de
  consola; el resto son datos publicados.
- **Enriquecimiento de la target:** 38 jobs, **30 `completed` y 8 `failed`**;
  quedaron **29 empresas de la target enriquecidas**.
- **Distribución global por rubro:** appliance 84, HVAC 78, gates 43, security
  43, electrical 32 e industrial 6. Soporte informático sigue con 135 empresas,
  pero **ya no domina el total** de 417.
- **15 jobs fallidos históricos**, ajenos a las seis campañas: las seis
  completaron 36/36.
- **Shortlist local de 11 empresas** (7 capa A + 4 capa B), con detalle en
  `sales-agent/docs/GO_TO_MARKET/DOVEXO_SHORTLIST_2026-11-28.md`, para revisión
  humana. No implica aprobación ni contacto. **Prof Instalaciones SRL** fue
  retirada por tamaño/marca y no forma parte de la lista final.
- **Auditoría de calidad de la target (solo lectura):** CLI
  `app.tools.audit_dovexo_targets` y `sales-agent/docs/QUALITY_AUDIT.md`; detectó
  el duplicado de Refrigeración Pastoriza (leads 45/46), los 2 `replied` simulados
  y los 2 WhatsApp `verified` sin `verified_at`, con **244 flags**. No modifica
  datos ni envía nada.
- **Backend con 209 tests.** Frontend documentado con 158 tests y build de 22
  rutas. API y worker reiniciados con el código nuevo. WhatsApp sigue en modo
  consola (`configured=false`, `mode=console`): no se envió nada real.
- Se generó un mensaje para el lead 4 (HVAC); quedó `pending_approval`, sin
  enviar.

### Target lists

- `sales-agent/backend/data/dovexo_targets_2026-11-28.csv`: **70 filas**.
- `sales-agent/backend/data/dovexo_targets_top20_2026-11-28.csv`: **20 filas**.
- `sales-agent/backend/data/dovexo_shortlist_2026-11-28.csv`: **11 filas
  verificadas** (7 capa A + 4 capa B), sin Prof Instalaciones SRL. Detalle en
  `sales-agent/docs/GO_TO_MARKET/DOVEXO_SHORTLIST_2026-11-28.md`. El archivo es
  local y no se versiona.
- Ordenadas por score y confianza. Son **contactos publicados, no verificados**:
  no hay ningún WhatsApp verificado para la campaña.
- El top 20 incluye empresas grandes que requieren revisión humana antes de
  cualquier contacto.
- Los archivos son locales y **no se versionan**. No se envió nada.

### Pendientes

- Verificar manualmente los contactos de la shortlist y de la target; hoy no hay
  ningún WhatsApp verificado y no hubo llamadas ni mensajes.
- Definir una base de contacto lícita: los 21 prospectos de `PROSPECTS.csv`
  siguen con `contact_permission=none`.
- Revisar `P-002`: figura `Contacted` desde 2026-11-23 con próxima acción
  “Entrevista 2026-11-24 mediodía” y **sin resultado documentado**. No cuenta
  como entrevista realizada.
- Cargar credenciales de Meta, aprobar la plantilla de primer contacto, exponer
  el webhook por HTTPS y probar con un número autorizado.
- Ejecutar el primer lote de 10 a 15 contactos aprobados, medir respuestas y
  registrar bajas.
- Agregar paginación a oportunidades y exportar el dataset nacional.
- Reintentar solo los enriquecimientos fallidos que valga la pena; los 15 fallos
  históricos no son de las seis campañas.
- Configurar `FOUNDER_PHONE`; hoy las notificaciones quedan como no enviadas.

## NEXVIO

**NEXVIO es un repositorio independiente y no está en el monorepo ARVOKTA.**
Vive en `C:\Users\manuy\PROYECTOS_Y_ESTUDIOS\NEXVIO`, sin remote configurado y
sin relación de código, datos ni credenciales con DOVEXO o el Sales Agent.

- Commit local: `6298fb5` (`feat: bootstrap NEXVIO phase 1 SaaS foundation`).
- Árbol limpio; **sin remote**.
- API local: `http://localhost:8100` (health live/ready 200).
- Web local: `http://localhost:3100` (200).
- Alcance: auth, organizaciones, roles, clientes, proveedores, settings,
  auditoría y dashboard con conteos reales; importes financieros `null`.
- Tests documentados: 126 backend, 90 frontend, E2E 5/5, build de 16 rutas.
- **Sin módulos financieros, sin producción, sin staging, sin CI y sin datos
  reales.**

NEXVIO está en discovery. No se construyen módulos financieros ni se despliega a
producción hasta tener 5 entrevistas y 1 design partner, o una decisión explícita
del fundador (ver ADR-005 en [`DECISIONS.md`](DECISIONS.md)).

## Dependencias y bloqueos

| Bloqueo | Producto | Afecta | Acción necesaria | Responsable |
|---|---|---|---|---|
| Backup real de Neon y restore en staging | DOVEXO | Continuidad | Dump real y restore manual en staging **verificados** el 2026-11-30; falta configurar `NEON_DATABASE_URL` y `STAGING_DATABASE_URL` en GitHub para que el workflow genere artifacts y ejecutar `restore-staging.yml` | Fundador / devops |
| Precios oficiales | DOVEXO | Cobro y propuestas | **Cerrado**: base, landing, `/api/v1/plans`, `/api/v1/subscription` y `/settings/billing` verificados | — |
| Abogado para privacidad/términos | DOVEXO | Datos de terceros y cobro | Contratar revisión y definir razón social | Fundador |
| Buzón/ canal de soporte | DOVEXO | Atención al cliente | Activar y monitorear; publicar horarios | Fundador |
| Base de contacto lícita | Sales Agent | Primer lote de contacto | Definir permiso y registro; hoy `contact_permission=none` en los 21 prospectos | Fundador |
| Credenciales de Meta | DOVEXO / Sales Agent | WhatsApp real | Cuenta, tokens, plantilla y webhook HTTPS | Fundador |
| Dominio y Resend | DOVEXO | Email transaccional | Registrar dominio y verificar DNS | Fundador |
| Dispositivo Android y cuenta Play | DOVEXO | Mobile | Probar APK/AAB y publicar prueba interna | Fundador / QA |
| Fallos históricos del Sales Agent | Sales Agent | Cobertura del dataset | Revisar los 15 fallos y reintentar solo lo que valga la pena | Dev |
| CI y remoto de NEXVIO | NEXVIO | Continuidad | Configurar pipeline y repo privado | Fundador / dev |

## Estado comercial y foco

- **21 prospectos** verificados en `PROSPECTS.csv`, todos con
  `contact_permission=none`.
- **0 entrevistas** realizadas (`INTERVIEW_RESULTS.md`).
- `P-002` figura `Contacted` desde 2026-11-23 con una entrevista agendada para el
  2026-11-24 y **sin resultado documentado**: no se cuenta como entrevista
  realizada ni como interés validado.
- No constan demos realizadas ni pilotos firmados.
- **0 clientes pagos** documentados; no se pudo verificar la totalidad de las
  suscripciones de producción por falta de acceso administrativo.
- DOVEXO tiene producto suficiente para una demo, pero no validación comercial.
- El Sales Agent tiene **70 candidatas contactables**, una **shortlist local de
  11** (7 capa A + 4 capa B) y 71 leads, pero **no hay prospección real
  ejecutada**: no se envió ningún mensaje real a terceros.

**Foco 2026-11-28 / 2026-12:** conseguir los primeros clientes de DOVEXO. El
Sales Agent se usa como infraestructura para entrevistas y pipeline. NEXVIO queda
en discovery. Ver ADR-005.

## Prioridades

1. **P0 DOVEXO, en este orden:** automatizar el backup (workflow con artifact y
   `restore-staging.yml`) → **migraciones, deploy y verificación de precios ya
   completados** → soporte, legal, alta real de tenant, eliminación de datos,
   acuerdo de piloto, cobro manual, entrevistas/demos y piloto firmado.
2. **P0 Sales Agent:** aprobar la shortlist de 11, resolver la base de contacto
   lícita, verificar contactos, WhatsApp real, primer lote y medición de
   respuestas.
3. **P1:** dominio/email, recuperación de contraseña, cobro automático, staging,
   monitoreo, E2E automatizado, mobile, S3, 2FA, FAQ e incidentes; paginación,
   exportación nacional, métricas, verificación de contactos y fallos históricos;
   CI y discovery de NEXVIO.
4. **P2:** crecimiento y módulos nuevos, solo después de los P0.

El detalle con criterios de aceptación está en [`BACKLOG.md`](BACKLOG.md).

## Reestructuración del repositorio (2026-11-27)

- La raíz pasó a ser **ARVOKTA**.
- DOVEXO se movió a `products/dovexo/` conservando su historial (`git mv`).
- Se creó `sales-agent/` para el sistema interno.
- Se actualizaron los paths de CI, scripts, `.opencode` y documentación.
- Los deployments de DOVEXO requieren que Vercel apunte a
  `products/dovexo/apps/web` y `products/dovexo/apps/api`.
- NEXVIO **no** forma parte de este monorepo: es un repositorio independiente.

## Hitos verificados

- [x] Root directories de Vercel actualizados y deploy de DOVEXO verificado
  (2026-11-27): web production `kie45n9mj` Ready; API production `7r0gb50fp`
  Ready; landing con 19.900/39.900/64.900 y login demo `200`.
- [x] Fase 1 del Sales Agent: login, dashboard, productos, campañas, worker,
  seed de DOVEXO y tests (33 backend + 29 frontend).
- [x] Fase 2A: descubrimiento provincial OSM/Overpass, empresas, contactos, alta
  manual y deduplicación (70 backend + 53 frontend; búsqueda real con 5
  empresas).
- [x] Fase 2B: CSV, campañas con una corrida por provincia, revisión de
  duplicados y exportación CSV (84 backend + 75 frontend; campaña real de
  Buenos Aires con 5 empresas).
- [x] Scoring, mensajes, WhatsApp (consola/simulador), bot de respuestas y CRM
  (116 backend + 102 frontend; flujo local verificado; sin envíos reales).
- [x] Enriquecimiento web (Fase 3B): hechos con evidencia, procedencia de
  contactos, SSRF cerrado, lotes de hasta 50 y UI `/enrichment` (corte de esa
  fase: 157 backend + 158 frontend; 212 empresas y 37 con web).
- [x] Relevamiento nacional base: 24 provincias, 7 rubros, 212 empresas y 37 con
  web; reintento 4/4 en Formosa, Jujuy, Mendoza y Tierra del Fuego (+28
  empresas, 0 duplicados).
- [x] Campañas ICP por rubro del 2026-11-28: **36/36 search runs**, 417 empresas
  y 64 con web. Target list de 70 candidatas, 71 leads y 68 leads nuevos por
  CLI. Shortlist de 11 (7 capa A + 4 capa B). Sin envíos reales.
- [x] Precios oficiales 29.900/59.900/99.900 con cupos v2 e IA sin tokens,
  alineados en código local con landing, billing y migración `f3a7c1d9e5b2`
  (2026-11-28).
- [x] Migraciones `ad1d19f0512b` + `f3a7c1d9e5b2` **aplicadas en la base de
  producción** el 2026-11-30: precios oficiales, cupos 1/1/100, 3/5/1.000 y
  5/20/10.000, sin `ai_monthly_tokens`, demo 59.900 y Alembic
  `f3a7c1d9e5b2`; 15 tests pertinentes passed. **Web y API desplegadas; landing
  y panel con precios oficiales verificados.**
- [x] Ensayo local de backup/restore con PostgreSQL portable y datos ficticios:
  32/32 tablas, 56 FKs validadas, dump de 97.667 bytes y SHA-256 registrado
  (2026-11-28). **No reemplaza un backup de Neon.**
- [x] Backup lógico real de producción **generado, verificado y restaurado**:
  dump custom de 122.284 bytes, SHA-256
  `fee0fe8cc7381341131bfd77d8500d5dc2f16d1992e98fb6d26ca41a0c5641af`, 242
  entradas TOC y archivo local con ACL restringida (2026-11-30). **Restore
  verificado en staging.**
- [x] Restore del dump real en el staging Neon independiente
  (`dovexo_staging_restore`) con `pg_restore` 18.2, exit 0 (2026-11-30): **32
  tablas, 56 FKs, 0 no validadas, Alembic `e5f6a7b8c9d0`**, conteos coincidentes,
  0 huérfanos, `whatsapp_configs` 0, `automation_rules` activas 0 y `health/ready`
  200 en la API local del puerto 8003. `neondb` intacta; **producción no se
  restauró ni se modificó**. Falta la automatización por GitHub.
- [x] Recorrido E2E local completo de registro, onboarding, importación,
  presupuesto, orden, pago y portal sobre `saas_gestion_e2e`, con G-01
  (invitación de equipo) corregido y verificado en navegador (2026-11-28).
- [x] G-03 a G-06 del E2E local corregidos y verificados el 2026-11-28 (navegador
  y API local); G-02 sigue abierto.
- [x] B-6 corregido (2026-11-28): la aceptación de invitación revalida los cupos
  del plan por rol, excluye la propia invitación del conteo de pendientes y
  responde 403 sin crear usuario ni membresía parcial. 4 tests nuevos y 25 en
  `apps/api/tests/test_invitations.py`.
- [x] Workflow manual `restore-staging.yml` y `scripts/staging-local.ps1` +
  `LOCAL_STAGING.md` (2026-11-28). El workflow no se ejecutó contra Neon/staging.
- [x] Auditoría de calidad del Sales Agent: CLI read-only
  `app.tools.audit_dovexo_targets`, 244 flags y 209 tests backend.
- [x] Exportación CSV de DOVEXO verificada en producción el 2026-11-27.
- [x] NEXVIO Fase 0/1 local: 126 backend, 90 frontend, E2E 5/5, build de 16
  rutas; repo independiente `6298fb5`, sin remote.

## Qué no está verificado

- Que el backup se genere y restaure de forma **automática**: el 2026-11-30 se
  restauró a mano en staging (32 tablas, 56 FKs, conteos y Alembic coincidentes),
  pero el workflow de GitHub no se ejecutó ni generó artifact y
  `NEON_DATABASE_URL` sigue pendiente allí. Restaurar producción no se probó ni
  se debe probar.
- Que exista un buzón operativo: `arvokta.com` no resuelve (NXDOMAIN) y
  `saasgestion.com` no publica MX; verificado el 2026-11-30.
- Que haya un cliente pago: no consta, pero no se auditó toda la base de
  producción.
- El recorrido E2E de registro/onboarding/importación en **producción**: se
  verificó solo en local.
- La instalación y el uso del APK en un Android físico.
- El envío real de WhatsApp: solo existe el modo consola.
- Que los contactos de la target y de la shortlist tengan WhatsApp: no hay ningún
  WhatsApp verificado; los 2 registros que figuraban así no resistieron el control
  y el resto son publicados.
- Que la shortlist de 11 esté aprobada o que exista una base de contacto lícita:
  los 21 prospectos siguen con `contact_permission=none`.
- El workflow `restore-staging.yml`: no se ejecutó; el restore del 2026-11-30 se
  hizo a mano con `pg_restore` 18.2 contra el staging de Neon.
- Los tests de Sales Agent y NEXVIO: los conteos son los de la verificación de la
  sesión (209 backend, 158 frontend en Sales Agent; 126/90 y E2E 5/5 en NEXVIO);
  no se re-ejecutaron en esta actualización documental.
- Los conteos de backend 247 y frontend 335 de DOVEXO: provienen de las suites
  corridas en la sesión; `scripts/verify.ps1` completo **sí se reejecutó** y
  terminó con “Todo OK” (backend, frontend, build y mobile install).

## Regla

No declarar terminado un producto por compilar. Cada producto debe tener
persistencia, permisos, validaciones, pruebas y documentación propia. Un cliente
pago requiere, además, precios coherentes, legal revisado, soporte operativo,
backup con restore probado y automatizado, y un acuerdo firmado.

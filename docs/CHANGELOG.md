# Changelog de ARVOKTA

## 2026-11-30 — DOVEXO: deploy de precios a producción

- **Push:** `main` actualizado con el commit `7adc433`; la integración de Vercel
  desplegó `saas-gestion-web` y `saas-gestion-api`, ambos con estado **success**.
- **Landing:** `https://saas-gestion-web.vercel.app/` responde **200** y muestra
  29.900 / 59.900 / 99.900; ya no contiene 19.900 / 39.900 / 64.900.
- **API:** `https://saas-gestion-api.vercel.app/api/v1/health/ready` responde
  **200**. `/api/v1/plans`, `/api/v1/subscription` y `/settings/billing` se
  verificaron con sesión con 29.900/59.900/99.900 y cupos v2; sesión cerrada.
- **Backup:** workflows `backup.yml` y `restore-staging.yml` actualizados a
  `postgres:18`; no ejecutados por falta de secrets.
- **Soporte:** se retiró `hola@arvokta.com` de landing, footer y páginas legales
  porque el dominio no resuelve ni tiene MX; canal pendiente de activar.
- **Sin restore de producción.**

## 2026-11-30 — DOVEXO: migraciones de precios aplicadas en producción

- **DOVEXO, producción:** se ejecutaron solo `ad1d19f0512b` y luego
  `f3a7c1d9e5b2`, en ese orden, con autorización expresa. Ambas exit 0.
  `alembic current` pasó de `e5f6a7b8c9d0` a **`f3a7c1d9e5b2 (head)`**.
- **Precios y límites:** 29.900 / 59.900 / 99.900 ARS/mes; cupos 1/1/100,
  3/5/1.000 y 5/20/10.000; **0 planes con `ai_monthly_tokens`**; demo
  `price_snapshot` 59.900.
- **Integridad:** conteos antes/después idénticos, 0 huérfanos y hash de 18
  tablas de negocio igual al staging pre-migración. Backup pre-migración de
  122.284 bytes, SHA-256 `d7384c7a472fa509a1b1bb8ea13079bbd259912e9d392a0df0a2e04e914e8dad`
  y 242 entradas TOC.
- **Verificación:** `health/ready` de producción 200; `/api/v1/plans` sin
  autenticación 401 (no se inició sesión). Tests pertinentes: **15 passed**.
- **En la ejecución de las migraciones no hubo deploy ni push.** El deploy
  posterior está registrado en la entrada siguiente. Detalle en
  `products/dovexo/docs/BACKUP_NEON_2026-11-30.md`.

## 2026-11-30 — DOVEXO: backup real de producción y restore verificado en staging

- **DOVEXO, backup:** dump custom de producción con `pg_dump` 18.2 portable (el
  cliente 17.11 falló contra el servidor PostgreSQL 18) de **122.284 bytes**,
  SHA-256 `fee0fe8cc7381341131bfd77d8500d5dc2f16d1992e98fb6d26ca41a0c5641af` y
  **242 entradas TOC**. Archivo local con ACL restringida en
  `.local/backups/prod/20261130_112010/`, fuera de Git.
- **DOVEXO, producción:** verificación en solo lectura; 3 tenants, 3 usuarios,
  3 clientes, 2 órdenes, 3 planes, demo `servicios-demo`, Alembic
  `e5f6a7b8c9d0` y `health/ready` 200.
- **DOVEXO, staging:** proyecto Neon independiente (ID y región distintos). Se
  creó la base nueva `dovexo_staging_restore`; `neondb` quedó intacta.
- **DOVEXO, restore verificado:** `pg_restore` 18.2, sin `--clean`, exit 0.
  Resultado: **32 tablas, 56 FKs, 0 no validadas, Alembic `e5f6a7b8c9d0`**,
  conteos coincidentes (3 tenants, 3 usuarios, 3 clientes, 2 órdenes, 2
  solicitudes, 1 presupuesto, 2 ítems, 1 pago, 1 turno, 3 planes), 0 huérfanos,
  `whatsapp_configs` 0 y `automation_rules` activas 0. API local en el puerto
  8003 con `health/ready` 200. `EMAIL_PROVIDER=console`, sin worker ni envíos.
- **En esta ventana, sin restore de producción, migraciones ni deploy.** En esa
  ventana producción no se modificó. El P0 de backup queda con evidencia manual completa;
  falta la automatización (`NEON_DATABASE_URL` en GitHub, artifact del workflow y
  `restore-staging.yml`). Detalle en
  `products/dovexo/docs/BACKUP_NEON_2026-11-30.md` y `docs/BACKLOG.md`
  (P0-DOV-04).

## 2026-11-28 — B-6: revalidación de cupos al aceptar invitaciones

- **DOVEXO, B-6 corregido:** la aceptación de una invitación revalida el cupo del
  plan que corresponde al rol antes de crear la membresía y excluye la propia
  invitación del conteo de pendientes. Sin cupo responde **403** sin crear
  usuario, membresía ni dejar la invitación a medio aceptar; cubre la invitación
  emitida con cupo que se acepta después de una baja de plan o de otra aceptación
  que ocupó el lugar.
- **DOVEXO, tests:** 4 casos nuevos en `apps/api/tests/test_invitations.py`
  (último cupo disponible, plan degradado, técnico que no consume cupo de oficina
  y cupo de técnico ocupado). El archivo suma **25** y la suite backend queda en
  **247 passed**; frontend **335** y build de **33 rutas** sin cambios. `ruff` y
  `basedpyright` OK.
- **DOVEXO, seguridad:** quedan corregidos A-1, M-1, B-1, B-5, M-2, M-3 y B-6.
  B-2/B-3/B-4 siguen abiertos por severidad baja.
- **Sin deploy ni cambios en producción.** No se migró Neon ni se desplegó; no
  hay backup real de Neon, restore en staging, email real ni G-02 resuelto.

## 2026-11-28 — Correcciones G-03 a G-06, M-2/M-3 y auditoría de calidad

- **DOVEXO, E2E local:** G-03 (orden “Programada” sin turno), G-04 (solicitud
  “En curso” tras finalizar la orden), G-05 (onboarding con “Mi Empresa”) y G-06
  (etiqueta de técnico) corregidos y verificados el 2026-11-28. G-03 y G-06 en
  navegador; G-04 y G-05 por API local. G-01 ya estaba cerrado. Queda abierto
  **G-02 (P1)**: email y links de invitación, portal y presupuesto manuales.
- **DOVEXO, tests:** backend **243 passed** (suite completa aislada), frontend
  **335 passed**, build de **33 rutas**; migración `f3a7c1d9e5b2` con 3 tests y
  test cruzado `brand.ts`/migración con 2. `ruff`, `basedpyright`, lint y
  typecheck OK. No se reejecutó `scripts/verify.ps1`.
- **DOVEXO, backup/staging:** `.github/workflows/restore-staging.yml` manual,
  fail-closed, con binding de artifact y `--single-transaction`; validado en
  sintaxis y **no ejecutado** contra Neon ni staging. `scripts/staging-local.ps1`
  y `docs/LOCAL_STAGING.md` preparan `saas_gestion_e2e` de forma idempotente
  (probado, `f3a7c1d9e5b2`, 32 tablas), sin imprimir la clave local.
- **DOVEXO, seguridad:** A-1, M-1, B-1 y B-5 ya estaban corregidos. Se sumaron
  **M-2** —`POST /api/v1/public/invitations/{token}/accept` ya no devuelve
  `refresh_token` en el JSON y mantiene la cookie `HttpOnly`— y **M-3** —la
  solicitud se cierra solo si no quedan otras órdenes abiertas y registra
  `audit_service.record(action="service_request_closed", actor_user_id=...)` con
  metadata—. Ambos con tests de backend y frontend. **B-6** (revalidar cupos al
  aceptar la invitación) se corrigió después, en la misma fecha: ver la entrada
  superior. B-2/B-3/B-4 son bajos y no se tocaron.
- **Sales Agent:** CLI de auditoría read-only `app.tools.audit_dovexo_targets` y
  `docs/QUALITY_AUDIT.md`; **209 tests backend** y **244 flags**. Detectó el
  duplicado de Refrigeración Pastoriza, los 2 `replied` simulados y los 2 WhatsApp
  `verified` sin `verified_at`. Shortlist de 11 sin cambios y **sin envíos**.
- **Sin deploy ni cambios de precios en producción.** No se aplicó ninguna
  migración en Neon y no se desplegó.

## 2026-11-28 — Precios oficiales, backup local y shortlist de DOVEXO

- DOVEXO: precios oficiales **29.900 / 59.900 / 99.900** con cupos v2
  (1/1/100, 3/5/1.000, 5/20/10.000) e IA sin tokens en código local, landing y
  panel sin override. Secuencia `ad1d19f0512b` + `f3a7c1d9e5b2` con 3 tests de
  migración. **Sin migración en Neon y sin deploy.** La API de producción ya
  devuelve los precios oficiales y la demo tiene `price_snapshot` 59.900; la
  landing de producción sigue con 19.900/39.900/64.900 y la base conserva cupos
  viejos y `ai_monthly_tokens`. Se registra ADR-006 (transversal) y ADR-029
  (DOVEXO), que supera a ADR-027 solo en precios.
- Backup/restore: ensayo local PASS con datos ficticios (32/32 tablas, 56 FKs,
  dump de 97.667 bytes, SHA-256
  `ae93330a033d1a9958d2e0188959a248c45af3e57f79422bac315dde7e3fd837`, 240 TOC,
  health 200 y `verify-restore.ps1` OK). **No es un backup de Neon**; el secreto
  `NEON_DATABASE_URL` y el staging siguen pendientes.
- Onboarding: recorrido E2E local completo sobre `saas_gestion_e2e`, con G-01
  corregido y verificado en navegador; quedan 5 gaps (G-02 P1, G-03/04/05 P2,
  G-06 P3). Sin tenant real de producción. Tests: backend **235**, frontend
  **326**, build **33 rutas**.
- Sales Agent: target **70 candidatas = 70 empresas = 70 leads** y 71 leads
  totales; 38 jobs de enriquecimiento (30/8) y 29 empresas enriquecidas;
  duplicado Pastoriza (leads 45/46); **21 de las 70** mal clasificadas o fuera de
  ICP. **Shortlist de 11 (7 capa A + 4 capa B)**, con Prof Instalaciones retirada
  por tamaño/marca. Sin ningún WhatsApp verificado y sin envíos: los 2
  `replied` y los 2 “verificados” son artefactos de la consola. `P-002` sigue
  `Contacted` sin resultado y los 21 prospectos tienen `contact_permission=none`.
- Se agregaron los procedimientos comerciales, demo, incidentes y cobro manual;
  legal y soporte siguen pendientes. NEXVIO no recibió funcionalidades nuevas.
- **Corrección posterior (misma fecha):** de los 5 gaps de esta entrada, G-03,
  G-04, G-05 y G-06 quedaron corregidos y verificados; solo G-02 sigue abierto.
  Los conteos vigentes son backend **247** y frontend **335**. Ver la entrada
  superior.

## 2026-11-28 — Campañas ICP completas, target list y scoring por rubro

- Las seis campañas ICP por rubro del Sales Agent (IDs 5 a 10) completaron
  **36/36 search runs**. El dataset quedó en **417 empresas** (**64 con sitio
  web**) y **25 enriquecidas**.
- Se redujo el sesgo hacia soporte informático: appliance 84, HVAC 78, gates 43,
  security 43, electrical 32 e industrial 6; soporte informático sigue con 135
  empresas, pero ya no domina el total.
- Se generó la **target list local** de **70 candidatas DOVEXO contactables** y
  un **top 20** (`backend/data/dovexo_targets_2026-11-28.csv` y
  `dovexo_targets_top20_2026-11-28.csv`). Los archivos **no se versionan**, son
  contactos publicados y no verificados, y no se envió nada.
- **71 leads** (69 `new`, 2 `replied`); **68 los creó el CLI**
  `app.tools.build_dovexo_targets`. Scores: 6 con 70+, 56 con 50–69 y 9 con
  menos de 50.
- **Contactos:** 149 teléfonos, 48 emails y 32 WhatsApp; 114 empresas con
  teléfono, 40 con email y 22 con WhatsApp. De WhatsApp, 30 publicados y **2
  verificados manualmente**.
- Se agregaron **mensajes por rubro** (`SECTOR_HOOKS`) y **scoring de prioridad**
  (`priority_sectors`), explicable y sin datos inventados. Se generó un mensaje
  para el lead 4 (HVAC); quedó `pending_approval`, sin enviar.
- **Backend con 196 tests**; frontend documentado con 158 tests y build de 22
  rutas. API y worker reiniciados con el código nuevo.
- WhatsApp sigue en modo consola (`configured=false`, `mode=console`): **no se
  realizó ningún envío real**. Quedan 15 jobs fallidos históricos, ajenos a las
  seis campañas.
- Se actualizan `docs/PROJECT_STATUS.md`, `docs/COMPANY_AUDIT_2026-11-28.md`,
  `docs/BACKLOG.md`, `sales-agent/README.md`,
  `sales-agent/docs/IMPLEMENTATION_STATUS.md` y
  `sales-agent/docs/DECISIONS.md` (ADR-S015).
- **Corrección posterior (misma fecha):** los 2 leads `replied` y los 2 WhatsApp
  “verificados manualmente” de esta entrada son artefactos de la prueba de
  consola, no respuestas ni verificaciones humanas. La campaña no tiene ningún
  WhatsApp verificado. Detalle en la entrada superior y en
  `sales-agent/docs/GO_TO_MARKET/DOVEXO_SHORTLIST_2026-11-28.md`.

## 2026-11-28 — Auditoría de empresa y foco comercial en DOVEXO

- Se agrega [`COMPANY_AUDIT_2026-11-28.md`](COMPANY_AUDIT_2026-11-28.md) con el
  diagnóstico por producto en estados VERIFICADO / DOCUMENTADO / PENDIENTE /
  BLOQUEADO, evidencia, riesgos técnicos/comerciales/legales y diferencias con
  el corte inicial.
- Se agrega [`BACKLOG.md`](BACKLOG.md) con 14 ítems P0, 32 P1 y 17 P2, columnas
  de impacto, dependencias, dificultad, criterio de aceptación y estado.
- **DOVEXO:** se confirma que la web, la API y la demo responden, y que la
  exportación CSV está cerrada. Se confirma la divergencia de precios (landing
  19.900/39.900/64.900; API 29.900/59.900/99.900), el legal en borrador, la
  ausencia de canal de soporte, la falta de backup con restore probado y la
  falta de un alta real de tenant en producción. No se aplicó la migración
  `ad1d19f0512b` ni se modificó Neon.
- **Sales Agent:** al corte inicial de esa auditoría había 231 empresas, 38 con
  web, 25 enriquecidas, 171 contactos (104 teléfonos, 37 emails, 28 WhatsApp
  publicados y 2 verificados) y 484 hechos. Las seis campañas por rubro (IDs 5 a
  10) estaban activas con 28 búsquedas pendientes y 1 en ejecución: **no se
  declaran completas en ese corte**. Luego cerraron 36/36 y el dataset final se
  registra en la entrada superior. WhatsApp sigue en consola.
- **NEXVIO:** se documenta que es un repositorio independiente, fuera del
  monorepo, con commit local `6298fb5`, sin remote, sin CI y sin producción.
  API y web locales responden en 8100 y 3100.
- Se actualiza [`PROJECT_STATUS.md`](PROJECT_STATUS.md) con el estado real, los
  bloqueos, las dependencias y el foco en conseguir los primeros clientes de
  DOVEXO.
- Se registra la propuesta ADR-005 en [`DECISIONS.md`](DECISIONS.md): DOVEXO
  primero, Sales Agent como infraestructura interna y NEXVIO en discovery.
- Esta auditoría no modificó código, ni bases, ni migraciones, ni credenciales.
  No se envió ningún mensaje ni se creó ningún tenant. El árbol tenía documentos
  de DOVEXO sin versionar generados en paralelo; esta auditoría no los modificó.

## 2026-11-28 — Enriquecimiento web y relevamiento nacional del Sales Agent

- Se implementa la Fase 3B de ARVOKTA Sales Agent: enriquecimiento de sitios
  oficiales con hechos y evidencia. Se agregan `POST /companies/{id}/enrich`,
  `POST /companies/enrich` (lote de hasta 50), los endpoints de jobs
  `GET /companies/enrich/jobs[/{id}]` y el filtro `GET /companies?has_website=`.
- La migración `99fc0d443a3e` crea `company_facts` (compatible con SQLite) y
  queda aplicada en `data/arvokta.db`. Los hechos (`service`, `activity`,
  `locality`, `coverage`, `contact_page`, `description`) guardan valor, URL,
  título, extracto, confianza y fecha. Los contactos exponen su procedencia
  (`source_url`, `source_title`, `source_collected_at`, `source_confidence`,
  `verified_at`).
- Seguridad: solo HTTP/HTTPS públicos, bloqueo de loopback/redes
  privadas/link-local/metadata, redirecciones validadas (máximo 3), timeout de
  10 s, 1 MB por página, máximo 5 páginas y User-Agent identificable. Sin APIs
  pagas ni navegador headless. Un WhatsApp solo se registra desde un enlace
  explícito con teléfono y nunca queda verificado automáticamente.
- UI `/enrichment` con candidatos, selección de hasta 50, encolado de lotes y
  jobs con estado, intentos, errores y resultado. La ficha muestra hechos con
  fuente/confianza/fecha y distingue contactos “Publicado” de “Verificado
  manualmente”. Verificada en navegador, sin errores de consola.
- Resultado real del lote: 37 empresas con sitio web, 37 jobs iniciales y 1
  reenriquecimiento manual; 27 completados y 11 fallidos. 25 empresas con
  `last_enriched_at`, 24 con hechos/evidencia y 22 con contactos nuevos. Se
  agregaron 84 contactos (44 teléfonos, 17 emails, 23 WhatsApp); 484 hechos y
  67 fuentes web. Fallos: 3 HTTP 403, 4 DNS sin resolver, 2 `ConnectError`, 1
  HTTP 404 y Alpha Clima bloqueada por redirección a `0.0.0.0` (`unsafe`, sin
  reintento). No se inventaron datos.
- Baseline antes del enriquecimiento: 212 empresas, 37 con web, 18 emails, 56
  teléfonos y 6 WhatsApp. Después: 35 emails, 100 teléfonos y 29 WhatsApp;
  162 contactos publicados y 2 verificados manualmente.
- Relevamiento nacional: 24 provincias, 7 rubros y 24 búsquedas; 20 completadas
  y 4 fallidas por HTTP 502 de Overpass. El reintento de Formosa, Jujuy,
  Mendoza y Tierra del Fuego completó 4/4 (+2, +7, +10 y +9 empresas; +28 en
  total), con 0 duplicados. Total: 212 empresas, 37 con sitio web.
- Verificación (corte de esa fase): 157 tests backend; ruff y format OK;
  `alembic check` sin drift; 158 tests frontend; lint, typecheck y build de 22
  rutas.
- WhatsApp sigue sin credenciales reales (`configured=false`, `mode=console`);
  el simulador se verificó con un thread de prueba y no se envió nada real. No
  se activaron credenciales de Meta.
- No se modificó DOVEXO. Su exportación CSV sigue implementada; la auditoría
  externa pendiente queda en legal, soporte y backups.

## 2026-11-27 — Reestructuración a monorepo y comienzo del Sales Agent

- La raíz del repositorio pasa a ser **ARVOKTA**.
- DOVEXO se mueve a `products/dovexo/` con `git mv` para conservar historial.
- Se crea `sales-agent/` con la especificación, la estructura inicial y la
  documentación de empresa.
- Se agregan `AGENTS.md`, `README.md`, `package.json` y `docs/` a nivel ARVOKTA.
- Se actualizan los paths de CI, scripts, `.opencode` y documentación.
- Se implementa la Fase 1 de ARVOKTA Sales Agent: backend FastAPI + SQLite +
  Alembic, auth con cookie HttpOnly, productos, campañas, dashboard, worker
  persistente, seed de DOVEXO y frontend Next.js con login, dashboard, productos
  y campañas. 33 tests de backend y 29 de frontend; build de 19 rutas.
- Se implementa la Fase 2A: descubrimiento provincial con OpenStreetMap/Overpass,
  empresas, contactos, fuentes, deduplicación, alta manual y pantallas de
  búsqueda/prospectos/historial. 70 tests backend, 53 frontend y build de 20
  rutas. Búsqueda real de prueba: Córdoba/HVAC, límite 5, 5 empresas nuevas y 0
  duplicados.
- Se implementa la Fase 2B: importación CSV con preview/confirmación idempotente,
  campañas con una corrida por provincia, revisión de posibles duplicados y
  exportación CSV de empresas. 84 tests backend, 75 frontend y build de 20 rutas.
  Campaña real Buenos Aires/instalaciones eléctricas: 5 empresas nuevas, 0
  duplicados. Enriquecimiento, scoring, mensajes, WhatsApp y CRM quedan para las
  fases 3-5.
- Root directories de Vercel actualizados y deploy verificado: `saas-gestion-web`
  apunta a `products/dovexo/apps/web` y `saas-gestion-api` a
  `products/dovexo/apps/api`. Web production `kie45n9mj` Ready; API production
  `7r0gb50fp` Ready; API conectada a GitHub; landing con 19.900/39.900/64.900 y
  login demo `200` contra Vercel + Neon. Rama mergeada a `main`.

## 2026-11-27 — Oportunidades, scoring, WhatsApp y CRM del Sales Agent

- Se implementan oportunidades por empresa+producto, scoring determinístico
  explicable, mensajes de WhatsApp con aprobación humana, persistencia de
  conversaciones, respuestas automáticas a entrantes, CRM, actividades,
  supresiones y métricas reales.
- El provider de consola permite probar todo el flujo sin credenciales; el
  webhook de Meta valida token/HMAC y falla cerrado. No se enviaron mensajes
  reales a terceros.
- Se verificó localmente: empresa → oportunidad → score 68/80 → mensaje →
  aprobación → envío simulado → entrante → bot → thread → CRM/dashboard.
- 116 tests backend, 102 frontend, build de 21 rutas. La plantilla de primer
  contacto de Meta ya tiene soporte de código; faltan credenciales y la prueba
  real. El enriquecimiento de sitios queda pendiente.

## Producto DOVEXO

El historial detallado de DOVEXO se conserva en
[`products/dovexo/docs/CHANGELOG.md`](../products/dovexo/docs/CHANGELOG.md).

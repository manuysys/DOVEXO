# Estado de ARVOKTA

**Última actualización:** 2026-11-28
**Fase:** DOVEXO operativo en producción y en preparación comercial; Sales Agent
funcional en local con campañas ICP completas y target list lista, sin contacto
ejecutado; NEXVIO en Fase 0/1 local, en un repositorio independiente.
**Auditoría vigente:** [`COMPANY_AUDIT_2026-11-28.md`](COMPANY_AUDIT_2026-11-28.md)
**Backlog ejecutable:** [`BACKLOG.md`](BACKLOG.md)

## Resumen

| Producto | Estado | Puede mostrar/demostrar | Puede aceptar un cliente pago |
|---|---|---|---|
| **DOVEXO** | Producción | Sí: web, API, demo, registro, onboarding e importador | **No** hasta cerrar precios, legal, soporte, backups, alta real y acuerdo de piloto |
| **Sales Agent** | Local, uso interno | Sí: dataset, target list y CRM | No aplica: no se vende |
| **NEXVIO** | Local, repo independiente | Solo local | **No**: sin producción, sin módulos financieros, sin validación |

**Hecho central:** la empresa no tiene evidencia de ingresos recurrentes ni de
clientes pagos. DOVEXO tiene 21 prospectos investigados, **0 entrevistas
realizadas** y **0 pilotos firmados**. El problema principal no es de producto:
es comercial y de envoltorio operativo.

## DOVEXO

Producto comercial de gestión para empresas de servicios técnicos. Está
desplegado en Vercel y Neon. El estado técnico detallado vive en
[`products/dovexo/docs/PROJECT_STATUS.md`](../products/dovexo/docs/PROJECT_STATUS.md).

- Frontend: https://saas-gestion-web.vercel.app (200)
- API: https://saas-gestion-api.vercel.app (health live/ready 200)
- Base: Neon PostgreSQL, región `gru1`, plan Free. Sin SLA ni staging.
- Demo: `demo@saasgestion.com`; tenant `servicios-demo`.

### Verificado

- Web, API y login demo responden en producción.
- La exportación CSV de clientes, órdenes, presupuestos y pagos está cerrada y
  verificada en producción el 2026-11-27.
- Registro, onboarding de cuatro pasos e importador CSV/XLSX están implementados
  en código y cubiertos por tests.
- La landing muestra 19.900 / 39.900 / 64.900.
- `/privacy` y `/terms` están online.

### Bloqueos para aceptar un cliente pago

1. **Precios divergentes:** la API devuelve 29.900 / 59.900 / 99.900 y la
   suscripción demo tiene `price_snapshot` 59.900. La migración
   `ad1d19f0512b` existe pero **no está aplicada en Neon**. `/settings/billing`
   tiene un puente de display que oculta la diferencia.
2. **Legal en borrador:** `/privacy` y `/terms` muestran “Borrador a revisar por
   asesor legal”; faltan razón social, región, retención, eliminación y
   jurisdicción.
3. **Soporte inexistente:** la FAQ dice que no hay canal formal ni tiempos;
   `hola@arvokta.com` no tiene evidencia de buzón activo.
4. **Backups sin restore:** el workflow diario existe, pero
   `BACKUP_RESTORE.md` declara “Última restauración probada: Ninguna” y no hay
   evidencia de un backup real.
5. **Alta real no probada:** nunca se creó un tenant real de prueba en
   producción para recorrer registro, onboarding, importación, equipo,
   presupuesto, orden, pago y exportación.
6. **Sin eliminación de datos de tenant:** la exportación CSV no cubre el
   derecho de eliminación.
7. **Sin acuerdo de piloto ni cobro definido:** la suscripción nace `trialing` y
   no hay cobro automático ni circuito manual documentado.

**Regla:** no cobrar ni cargar datos reales de terceros hasta cerrar los P0 de
DOVEXO del [`BACKLOG.md`](BACKLOG.md). Se puede seguir haciendo demos y
entrevistas.

### Pendientes técnicos relevantes

- Aplicar `ad1d19f0512b` con backup previo y retirar el puente de display.
- Activar dominio, Resend y recuperación de contraseña con email.
- Configurar WhatsApp/Meta y Mercado Pago cuando exista decisión comercial.
- Probar el APK/AAB en Android real y publicar en Play.
- Migrar fotos de `BYTEA` a S3/R2; evaluar RLS y 2FA.
- Crear staging y monitoreo de errores/uptime.

### Documentos de readiness comercial

El paquete de preparación comercial de DOVEXO quedó documentado en:

- [`COMMERCIAL_READINESS_2026-11-28.md`](../products/dovexo/docs/GO_TO_MARKET/COMMERCIAL_READINESS_2026-11-28.md)
  — estado por área y checklist P0 antes de aceptar clientes.
- [`PILOT_ONBOARDING.md`](../products/dovexo/docs/GO_TO_MARKET/PILOT_ONBOARDING.md)
  — alta de un piloto.
- [`PRICING_MIGRATION_PREFLIGHT.md`](../products/dovexo/docs/GO_TO_MARKET/PRICING_MIGRATION_PREFLIGHT.md)
  — preflight de la migración de precios.
- [`LEGAL_COUNSEL_BRIEF.md`](../products/dovexo/docs/GO_TO_MARKET/LEGAL_COUNSEL_BRIEF.md)
  — preguntas para el abogado.
- [`PILOT_AGREEMENT_DRAFT.md`](../products/dovexo/docs/GO_TO_MARKET/PILOT_AGREEMENT_DRAFT.md)
  — borrador de acuerdo de piloto.
- [`SUPPORT_POLICY_DRAFT.md`](../products/dovexo/docs/SUPPORT_POLICY_DRAFT.md)
  — política de soporte propuesta, **sin aprobar ni publicar**.

Estos documentos **no cierran** los bloqueos: describen el trabajo pendiente.
Siguen sin resolverse los precios, el legal, el soporte, los backups y el alta
real de un tenant.

## ARVOKTA Sales Agent

Sistema interno de prospección, investigación, scoring y CRM. No se vende: lo
usa ARVOKTA para conseguir oportunidades para DOVEXO. Es multiproducto, con
DOVEXO como primer producto configurado.

- API local: `http://localhost:8001` (200).
- Web local: `http://localhost:3001` (200).
- Base: SQLite `sales-agent/backend/data/arvokta.db`.
- Tests documentados: 196 backend, 158 frontend, build de 22 rutas.

### Verificado al cierre del 2026-11-28

- **6 campañas ICP por rubro terminadas: 36/36 search runs.** Son las campañas
  IDs 5 a 10, con rubros appliance, HVAC, gates, security, electrical e
  industrial.
- **417 empresas**, **64 con sitio web** y **25 enriquecidas** (estas últimas
  del lote anterior, no de estas campañas).
- **70 candidatas DOVEXO contactables** en la target list local.
- **71 leads:** 69 `new` y 2 `replied`. **68 leads nuevos creados por el CLI**
  `app.tools.build_dovexo_targets`.
- **Scores:** 6 leads con 70 o más, 56 entre 50 y 69 y 9 con menos de 50.
- **Contactos:** 149 teléfonos, 48 emails y 32 WhatsApp. **114 empresas con
  teléfono, 40 con email y 22 con WhatsApp.** De WhatsApp, **30 están
  publicados y 2 verificados manualmente**.
- **Distribución por rubro:** appliance 84, HVAC 78, gates 43, security 43,
  electrical 32 e industrial 6. Soporte informático sigue con 135 empresas, pero
  **ya no domina el total** de 417.
- **15 jobs fallidos históricos**, ajenos a las seis campañas: las seis
  completaron 36/36.
- **Backend con 196 tests.** Frontend documentado con 158 tests y build de 22
  rutas. API y worker reiniciados con el código nuevo. WhatsApp sigue en modo
  consola (`configured=false`, `mode=console`): no se envió nada real.
- Se generó un mensaje para el lead 4 (HVAC); quedó `pending_approval`, sin
  enviar.

### Target lists

- `sales-agent/backend/data/dovexo_targets_2026-11-28.csv`: **70 filas**.
- `sales-agent/backend/data/dovexo_targets_top20_2026-11-28.csv`: **20 filas**.
- Ordenadas por score y confianza. Son **contactos publicados, no verificados**;
  solo 2 WhatsApp están confirmados manualmente.
- El top 20 incluye empresas grandes que requieren revisión humana antes de
  cualquier contacto.
- Los archivos son locales y **no se versionan**. No se envió nada.

### Pendientes

- Verificar manualmente los contactos de la target list; hoy solo hay 2 WhatsApp
  verificados.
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
| Autorización para migrar precios en Neon | DOVEXO | Cobro y propuestas | Aprobar migración después del backup | Fundador |
| Abogado para privacidad/términos | DOVEXO | Datos de terceros y cobro | Contratar revisión y definir razón social | Fundador |
| Buzón/ canal de soporte | DOVEXO | Atención al cliente | Activar y monitorear; publicar horarios | Fundador |
| `NEON_DATABASE_URL` y staging | DOVEXO | Backup y continuidad | Configurar secreto y destino de restore | Fundador / devops |
| Credenciales de Meta | DOVEXO / Sales Agent | WhatsApp real | Cuenta, tokens, plantilla y webhook HTTPS | Fundador |
| Dominio y Resend | DOVEXO | Email transaccional | Registrar dominio y verificar DNS | Fundador |
| Dispositivo Android y cuenta Play | DOVEXO | Mobile | Probar APK/AAB y publicar prueba interna | Fundador / QA |
| Fallos históricos del Sales Agent | Sales Agent | Cobertura del dataset | Revisar los 15 fallos y reintentar solo lo que valga la pena | Dev |
| CI y remoto de NEXVIO | NEXVIO | Continuidad | Configurar pipeline y repo privado | Fundador / dev |

## Estado comercial y foco

- **21 prospectos** verificados en `PROSPECTS.csv`.
- **0 entrevistas** realizadas (`INTERVIEW_RESULTS.md`).
- No constan demos realizadas ni pilotos firmados.
- **0 clientes pagos** documentados; no se pudo verificar la totalidad de las
  suscripciones de producción por falta de acceso administrativo.
- DOVEXO tiene producto suficiente para una demo, pero no validación comercial.
- El Sales Agent tiene **70 candidatas contactables** en la target list y 71
  leads, pero **no hay prospección real ejecutada**: no se envió ningún mensaje
  real a terceros.

**Foco 2026-11-28 / 2026-12:** conseguir los primeros clientes de DOVEXO. El
Sales Agent se usa como infraestructura para entrevistas y pipeline. NEXVIO queda
en discovery. Ver ADR-005.

## Prioridades

1. **P0 DOVEXO:** backup/restore, precios, soporte, legal, alta real de tenant,
   eliminación de datos, acuerdo de piloto, cobro manual, entrevistas/demos y
   piloto firmado.
2. **P0 Sales Agent:** verificar contactos, WhatsApp real, primer lote de
   contacto y medición de respuestas.
3. **P1:** dominio/email, recuperación de contraseña, cobro automático, staging,
   monitoreo, E2E, mobile, S3, 2FA, FAQ e incidentes; paginación, exportación
   nacional, métricas, verificación de contactos y fallos históricos; CI y
   discovery de NEXVIO.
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
  CLI. Sin envíos reales.
- [x] Exportación CSV de DOVEXO verificada en producción el 2026-11-27.
- [x] NEXVIO Fase 0/1 local: 126 backend, 90 frontend, E2E 5/5, build de 16
  rutas; repo independiente `6298fb5`, sin remote.

## Qué no está verificado

- Que la migración `ad1d19f0512b` esté aplicada en Neon: la API devuelve los
  precios viejos, pero no se consultó `alembic_version`.
- Que exista un backup real: no hay evidencia de corridas ni artifact.
- Que `hola@arvokta.com` reciba correo.
- Que haya un cliente pago: no consta, pero no se auditó toda la base de
  producción.
- El recorrido E2E de registro/onboarding/importación con un tenant real.
- La instalación y el uso del APK en un Android físico.
- El envío real de WhatsApp: solo existe el modo consola.
- Que los contactos de la target list tengan WhatsApp: solo 2 están verificados
  manualmente; el resto son publicados.
- Los tests de Sales Agent y NEXVIO: se tomaron los conteos de la verificación de
  la sesión (196 backend, 158 frontend), no se re-ejecutaron en esta auditoría.

## Regla

No declarar terminado un producto por compilar. Cada producto debe tener
persistencia, permisos, validaciones, pruebas y documentación propia. Un cliente
pago requiere, además, precios coherentes, legal revisado, soporte operativo,
backup con restore probado y un acuerdo firmado.

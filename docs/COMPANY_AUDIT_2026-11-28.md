# Auditoría de ARVOKTA — 2026-11-28

**Alcance:** estado real de DOVEXO, ARVOKTA Sales Agent y NEXVIO; riesgos;
backlog ejecutable con foco en conseguir los primeros clientes de DOVEXO.
**Corte:** cierre del 2026-11-28 (datos finales de la sesión).
**Commit de referencia:** `b4493b5` (`feat(sales-agent): add evidence-backed
website enrichment and batch jobs`).
**Método:** lectura de documentación y código, comprobaciones HTTP contra
producción y local, consultas de solo lectura a la base SQLite del Sales Agent
(`mode=ro`) y datos finales de la verificación de la sesión. Esta actualización
documental no modificó código, datos, migraciones ni credenciales. No se envió
ningún mensaje ni se creó ningún tenant.

**Documento operativo:** el backlog con criterios de aceptación vive en
[`BACKLOG.md`](BACKLOG.md).

---

## 1. Resumen ejecutivo

ARVOKTA tiene **un producto en producción** (DOVEXO), **una herramienta interna
con datos pero sin operación comercial** (Sales Agent) y **un producto en fase
local** (NEXVIO, repositorio independiente). La empresa **no tiene evidencia de
ingresos recurrentes ni de clientes pagos**.

| Producto | Estado general | Qué lo define | Qué falta para el objetivo |
|---|---|---|---|
| **DOVEXO** | Operativo en producción; no listo para aceptar un cliente pago | Web, API, demo, registro, onboarding, importador y exportación CSV funcionan | Precios unificados, legal revisado, soporte activo, backup con restore probado, alta real de tenant y piloto firmado |
| **Sales Agent** | Local; dataset completo y target list lista; sin prospección ejecutada | 417 empresas, 6 campañas ICP 36/36, 70 candidatas contactables, WhatsApp en consola | Verificar contactos, habilitar WhatsApp real y ejecutar el primer lote de contacto |
| **NEXVIO** | Fase 0/1 local; repositorio independiente | Auth, organizaciones, roles, clientes, proveedores, settings y auditoría; sin módulos financieros | CI, remoto, discovery con empresas y un MVP financiero acordado; no compite con DOVEXO todavía |

**Conclusión:** DOVEXO se puede **mostrar y entrevistar** hoy. **No se debe
cobrar ni cargar datos reales de terceros** hasta cerrar los P0 de precios,
legal, soporte, backups, alta de tenant y acuerdo de piloto. El cuello de
botella principal no es técnico: es comercial. Hay 21 prospectos investigados,
**0 entrevistas realizadas** y **0 clientes pagos documentados**. El Sales Agent
ya tiene **417 empresas, 70 candidatas y 71 leads**, pero **no ejecutó ningún
contacto real**; la target list es el insumo, no el resultado.

**Foco recomendado:** DOVEXO a clientes; Sales Agent como infraestructura para
conseguir entrevistas; NEXVIO en discovery, sin invertir en módulos financieros
ni producción. Ver la propuesta de decisión en
[`DECISIONS.md`](DECISIONS.md) (ADR-005).

---

## 2. Leyenda de estados

| Estado | Significado | Evidencia exigida |
|---|---|---|
| **VERIFICADO** | Se comprobó contra producción, local o con un comando registrado en esta auditoría. | URL y código HTTP, salida de comando, conteo de base o commit. |
| **DOCUMENTADO** | Existe código o documento, pero no se probó de punta a punta en el escenario real. | Ruta de código o documento, sin prueba final. |
| **PENDIENTE** | Se resuelve con trabajo interno y una decisión, sin depender de un tercero. | Plan concreto y criterio de aceptación. |
| **BLOQUEADO** | Depende de una credencial, cuenta, abogado, tercero o autorización del fundador. | Bloqueo identificado y acción externa necesaria. |

**Regla:** un ítem no sube de estado por tener código o un documento escrito.
Necesita la evidencia de la última columna del backlog.

---

## 3. DOVEXO

### 3.1 Diagnóstico por área

| Área | Estado | Evidencia | Lectura |
|---|---|---|---|
| Web de producción | **VERIFICADO** | `https://saas-gestion-web.vercel.app` respondió **200**; landing con 19.900/39.900/64.900 y `hola@arvokta.com` en el HTML. | Operativa. |
| API de producción | **VERIFICADO** | `https://saas-gestion-api.vercel.app/api/v1/health/live` → 200 `{"status":"ok"}`; `/health/ready` → 200 `{"status":"ready"}`. | Operativa y con base disponible. |
| Login demo | **VERIFICADO** | `POST /api/v1/auth/login` con `demo@saasgestion.com` → **200**; tenant `servicios-demo`, rol `owner`. | La demo es accesible. |
| Precios: landing | **VERIFICADO** | HTML de producción contiene 19.900 / 39.900 / 64.900. | Fuente comercial visible. |
| Precios: API y base | **VERIFICADO** | `GET /api/v1/plans` → Starter **29.900**, Professional **59.900**, Business **99.900**; `GET /api/v1/subscription` → Professional **59.900**, `price_snapshot` 59.900. | **Dos fuentes de verdad.** La migración no está aplicada. |
| Migración `ad1d19f0512b` | **VERIFICADO (en código) / NO APLICADA (evidencia indirecta)** | Archivo `apps/api/migrations/versions/ad1d19f0512b_update_plan_pricing_and_demo_snapshot.py`; carga 19.900/39.900/64.900 y límites nuevos. La API sigue devolviendo los valores viejos. | El código está listo; falta autorización y backup previo. No se consultó `alembic_version` en Neon. |
| Puente de display en `/settings/billing` | **DOCUMENTADO** | `apps/web/src/app/(app)/settings/billing/page.tsx` reemplaza precio y cupos visibles con `brand.ts` mientras la API mantiene el snapshot viejo. | Oculta la divergencia en la UI, no la resuelve. Es deuda técnica. |
| Registro público | **DOCUMENTADO** | `POST /api/v1/auth/register` y ruta `/register` (HTTP 200). Crea tenant, dueño y suscripción `trialing` con el plan `starter` de la base. | Implementado; no se creó un tenant real de prueba. |
| Onboarding | **DOCUMENTADO** | Asistente de cuatro pasos en `/onboarding` (HTTP 200); estado en `tenants.onboarding_state`; tests `test_onboarding.py`. | Implementado; falta recorrido E2E con alta real. |
| Importador CSV/XLSX | **DOCUMENTADO** | `/settings/import` (HTTP 200); `POST /imports/customers/preview` y `/commit`; tests de duplicados, errores y zip-bomb. | Implementado; falta prueba E2E final contra producción. |
| Exportación CSV | **VERIFICADO** | Cuatro endpoints `/api/v1/exports/{customers,orders,quotes,payments}.csv`; verificado en producción el 2026-11-27 con descarga real y 403 para técnico. Detalle en `docs/GO_TO_MARKET/AUDIT_RESPONSE_2026-11-26.md`. | Cerrado. No cubre eliminación de datos. |
| Legal: `/privacy` y `/terms` | **VERIFICADO (online) / PENDIENTE (contenido)** | Ambas rutas responden 200 y muestran “Borrador a revisar por asesor legal”. Privacidad dice que la región está “pendiente de confirmación definitiva”; términos dejan jurisdicción pendiente. | No declarar revisado ni conforme. |
| Soporte | **BLOQUEADO** | La FAQ (`apps/web/src/components/marketing/content.ts`) dice: “Todavía no definimos tiempos de respuesta ni un canal de soporte formal”. `hola@arvokta.com` figura en la marca sin evidencia de buzón activo. | No hay canal operativo. |
| Backups | **DOCUMENTADO / BLOQUEADO** | `.github/workflows/backup.yml` corre a las 05:00 UTC, usa `NEON_DATABASE_URL` y valida el dump con `pg_restore --list`. `docs/BACKUP_RESTORE.md` declara “Última restauración probada: **Ninguna**”. Sin `gh`, no se pudieron listar corridas. | El workflow existe; no hay evidencia de backup real ni restore. |
| Cobro | **PENDIENTE** | La suscripción nace `trialing`; no hay cobro automático, prorrateo ni facturación. `SAAS_BILLING.md` y ADR-027 lo dejan pendiente. | No hay ingreso verificable. |
| Email transaccional | **BLOQUEADO** | Resend implementado; sin dominio verificado ni `RESEND_API_KEY`, el proveedor productivo es `console`. | Invitaciones y enlaces se copian a mano. |
| WhatsApp / Meta | **BLOQUEADO** | Sin `WHATSAPP_APP_SECRET`, el webhook responde 503; sin credenciales no hay envío real. | Fuera del camino crítico del primer piloto. |
| Mercado Pago | **PENDIENTE / BLOQUEADO** | No hay credenciales ni webhook probado. | No prometer cobro automático. |
| App Android | **DOCUMENTADO / BLOQUEADO** | AAB firmado como artifact; APK de prueba con firma debug. No hay evidencia de instalación y recorrido en dispositivo físico. | No bloquea la venta web; sí la promesa mobile. |
| Seguridad y aislamiento | **DOCUMENTADO** | Tests de permisos, tenancy e IDOR; faltan RLS, 2FA y recuperación de contraseña con email. | Aceptable para demo; revisar antes de datos sensibles a escala. |
| Estado comercial | **VERIFICADO (documental)** | `PROSPECTS.csv`: **21 filas**; `INTERVIEW_RESULTS.md`: **0 entrevistas**; no hay evidencia de cliente pago. | El problema no es falta de producto: es falta de validación comercial. |
| Demo | **VERIFICADO (recursos) / PENDIENTE (recorrido)** | Login demo 200; `/register`, `/onboarding`, `/settings/import` y `/settings/export` devuelven 200. No se ejecutó el recorrido interactivo completo ni se grabó para el auditor. | Se puede ensayar; falta evidencia. |

### 3.2 Impacto de la divergencia de precios

La base conserva los planes viejos. Eso no es solo cosmético:

- **Precio:** un cobro o una propuesta contra la API puede usar 59.900 donde la
  landing promete 39.900.
- **Cupos:** el plan Professional viejo permite 5 usuarios y el nuevo 3; Business
  viejo permite 20 usuarios y el nuevo 5. Un cliente podría recibir un cupo
  distinto al publicado.
- **Snapshot:** la suscripción demo tiene `price_snapshot` 59.900; al migrar debe
  quedar en 39.900.
- **UI:** `/settings/billing` muestra los valores nuevos con un puente de
  display, así que la inconsistencia no se ve en pantalla pero sigue en los
  datos.

**No aplicar la migración sin backup previo y autorización escrita.** El orden
correcto es P0-DOV-04 → P0-DOV-01 del [`BACKLOG.md`](BACKLOG.md).

### 3.3 Qué falta para aceptar un cliente real

| # | Condición | Estado | Evidencia que falta |
|---|---|---|---|
| 1 | Una sola fuente de precios y límites | **BLOQUEADO** | `/api/v1/plans` con 19.900/39.900/64.900; puente retirado |
| 2 | Privacidad y términos revisados | **BLOQUEADO** | Documento final sin “Borrador”; revisión del abogado |
| 3 | Canal de soporte activo y monitoreado | **BLOQUEADO** | Correo real recibido y respondido; horarios publicados |
| 4 | Backup real y restore probado | **BLOQUEADO** | Artifact con SHA-256; restore en staging con conteos |
| 5 | Alta real de tenant probada | **PENDIENTE** | Registro, onboarding, importación, equipo y exportación |
| 6 | Eliminación de datos del tenant | **PENDIENTE** | Procedimiento o endpoint auditado y probado |
| 7 | Acuerdo de piloto firmado | **BLOQUEADO** | Documento firmado antes de cargar datos |
| 8 | Circuito de cobro manual definido | **PENDIENTE** | Condiciones, medio de pago y comprobante |
| 9 | Primeras entrevistas y piloto | **PENDIENTE** | 10 entrevistas, 3 demos, 1 piloto firmado |

El detalle operativo de este paquete está en
[`COMMERCIAL_READINESS_2026-11-28.md`](../products/dovexo/docs/GO_TO_MARKET/COMMERCIAL_READINESS_2026-11-28.md),
[`PILOT_ONBOARDING.md`](../products/dovexo/docs/GO_TO_MARKET/PILOT_ONBOARDING.md),
[`PRICING_MIGRATION_PREFLIGHT.md`](../products/dovexo/docs/GO_TO_MARKET/PRICING_MIGRATION_PREFLIGHT.md),
[`LEGAL_COUNSEL_BRIEF.md`](../products/dovexo/docs/GO_TO_MARKET/LEGAL_COUNSEL_BRIEF.md),
[`PILOT_AGREEMENT_DRAFT.md`](../products/dovexo/docs/GO_TO_MARKET/PILOT_AGREEMENT_DRAFT.md)
y [`SUPPORT_POLICY_DRAFT.md`](../products/dovexo/docs/SUPPORT_POLICY_DRAFT.md).
Ninguno cierra los bloqueos por sí solo.

---

## 4. ARVOKTA Sales Agent

### 4.1 Diagnóstico por área

| Área | Estado | Evidencia | Lectura |
|---|---|---|---|
| API local | **VERIFICADO** | `http://localhost:8001/api/v1/health` → 200 `{"status":"ok","service":"ARVOKTA Sales Agent"}`. API y worker reiniciados con el código nuevo. | Operativa. |
| Web local | **VERIFICADO** | `http://localhost:3001` → 200. | Operativa. |
| Tests y build | **VERIFICADO (sesión)** | Backend **196 tests**; frontend documentado **158 tests**; build de 22 rutas. | 196/158 es el corte vigente; no se re-ejecutaron en esta auditoría documental. |
| Campañas ICP | **VERIFICADO** | Seis campañas por rubro (IDs 5 a 10) terminaron **36/36 search runs**: appliance, HVAC, gates, security, electrical e industrial. | Completas; no quedan búsquedas pendientes de estas campañas. |
| Dataset | **VERIFICADO** | **417 empresas**, **64 con sitio web** y **25 enriquecidas** (estas últimas del lote anterior). | Base ampliada y ya no concentrada en un solo rubro. |
| Distribución por rubro | **VERIFICADO** | Appliance 84; HVAC 78; gates 43; security 43; electrical 32; industrial 6; soporte informático 135. | Soporte informático sigue siendo el mayor, pero **ya no domina** el total de 417. |
| Contactos | **VERIFICADO (conteo)** | **149 teléfonos, 48 emails y 32 WhatsApp**. **114 empresas con teléfono, 40 con email y 22 con WhatsApp**. De WhatsApp, **30 publicados y 2 verificados manualmente**. | Hay volumen y cobertura; la verificación sigue siendo mínima. |
| Target list | **VERIFICADO (archivos locales)** | `dovexo_targets_2026-11-28.csv` (70 filas) y `dovexo_targets_top20_2026-11-28.csv` (20 filas), ordenadas por score y confianza. | Lista operativa lista, pero son **contactos publicados, no verificados**. |
| Leads y scoring | **VERIFICADO** | **71 leads** (69 `new`, 2 `replied`); **68 creados por el CLI**. Scores: 6 con 70+, 56 con 50–69 y 9 con <50. | Pipeline priorizado y explicable. |
| Mensajes por rubro | **VERIFICADO (código) / PENDIENTE (envío)** | `SECTOR_HOOKS` elige una frase por rubro; scoring con `priority_sectors`. Se generó un mensaje para el lead 4 (HVAC) y quedó `pending_approval`. | Genera y prioriza; **no envía**. |
| WhatsApp | **VERIFICADO (consola) / BLOQUEADO (real)** | `configured=false`, `mode=console`; no hay credenciales de Meta; el webhook falla cerrado sin secreto. | Todo envío real está bloqueado. |
| Fallos históricos | **VERIFICADO** | **15 jobs fallidos históricos**, ajenos a las seis campañas, que completaron 36/36. | No se reintentaron con datos inventados. |
| Enriquecimiento | **VERIFICADO (resultado documentado)** | 37 jobs iniciales + 1 reenriquecimiento; 27 completados y 11 fallidos; 25 empresas con `last_enriched_at`; 24 con evidencia; 22 con contactos nuevos; 84 contactos nuevos. | Los fallos están documentados; no se inventaron datos. |
| Scoring, bot, CRM, supresiones | **DOCUMENTADO** | Implementados y cubiertos por tests según `IMPLEMENTATION_STATUS.md`; no se recorrió el flujo completo en esta auditoría. | Listos para operar cuando haya contacto. |

### 4.2 Lectura comercial

El Sales Agent **ya resolvió el problema de datos y de sesgo**: las seis campañas
ICP completaron 36/36, hay 417 empresas y la target list de 70 candidatas está
lista. El problema ahora es de **verificación y operación**:

1. La target list contiene contactos **publicados**, no verificados; solo 2
   WhatsApp están confirmados manualmente.
2. No hay credenciales de Meta: el envío real no existe.
3. Hay un mensaje `pending_approval` para el lead 4 y 71 leads; 2 figuran
   `replied`, pero **no hay envíos reales**.
4. El top 20 incluye empresas grandes que requieren revisión humana antes de
   cualquier contacto.
5. Los 15 jobs fallidos históricos no afectan las campañas, pero tampoco se
   reintentaron.

**Prioridad:** verificar los contactos de la target list → habilitar WhatsApp real
→ ejecutar 10 a 15 contactos aprobados → medir respuestas. Sin ese último paso,
417 empresas y 70 candidatas no generan ingresos.

### 4.3 Resultado final, sesgo y target list

- Las seis campañas por rubro **terminaron 36/36**. El dataset pasó de 212
  empresas documentadas a **417**, y de 37 a **64** con sitio web.
- El sesgo hacia soporte informático **se redujo**: sigue con 135 empresas, pero
  ahora hay 84 de appliance, 78 de HVAC, 43 de gates, 43 de security, 32 de
  electrical y 6 de industrial. Soporte informático ya no explica la mayoría del
  total.
- La **target list** tiene 70 filas y el top 20, 20 filas. Está ordenada por score
  y confianza; **no es una lista de contactos verificados**.
- Los archivos son locales, **no se versionan** y **no se envió nada**. El top 20
  requiere revisión humana por tamaño y por datos de contacto.
- Los **15 jobs fallidos históricos** son anteriores a estas campañas; las seis
  campañas completaron todas sus búsquedas.

---

## 5. NEXVIO

NEXVIO es un **repositorio independiente**, hermano de ARVOKTA en
`C:\Users\manuy\PROYECTOS_Y_ESTUDIOS\NEXVIO`. **No está dentro del monorepo** y no
comparte código, datos ni credenciales con DOVEXO o el Sales Agent.

| Área | Estado | Evidencia | Lectura |
|---|---|---|---|
| Repositorio | **VERIFICADO** | `git log` → `6298fb5 feat: bootstrap NEXVIO phase 1 SaaS foundation`; árbol limpio; **sin remote**. | Un solo commit local; punto único de pérdida. |
| API local | **VERIFICADO** | `http://localhost:8100/api/v1/health/live` → 200; `/health/ready` → 200. | Operativa. |
| Web local | **VERIFICADO** | `http://localhost:3100` → 200. | Operativa. |
| Alcance Fase 0/1 | **DOCUMENTADO** | `docs/IMPLEMENTATION_STATUS.md`: auth, organizaciones, roles, clientes, proveedores, settings, auditoría, dashboard con conteos reales e importes `null`. | Base sólida, sin negocio financiero todavía. |
| Tests y build | **DOCUMENTADO** | 126 backend, 90 frontend, E2E 5/5, build de 16 rutas; migraciones `fef5c2920670` y `2e2f34b0d9bf`. No se re-ejecutaron. | Corte local confiable, no productivo. |
| Módulos financieros | **PENDIENTE** | Solo placeholders “Próximamente”. | No hay producto vendible todavía. |
| CI | **PENDIENTE** | No configurado. | La calidad depende de scripts manuales. |
| Remoto y backup | **PENDIENTE** | Sin remote. | Riesgo de pérdida total del historial. |
| Producción | **NO EXISTE** | Sin deploy, sin staging, sin datos reales. | No presentar como producto disponible. |
| Discovery | **PENDIENTE** | No hay entrevistas ni design partner documentados. | El problema financiero no está validado. |

**Riesgo principal:** NEXVIO compite por tiempo y atención con DOVEXO, que es el
único producto con posibilidad de ingresos a corto plazo. Se recomienda
mantenerlo en discovery y no construir módulos financieros hasta tener 5
entrevistas y 1 design partner (P1-NX-03 y P1-NX-04), o una decisión explícita
del fundador.

---

## 6. Diferencias con el informe inicial

El “informe inicial” es el corte de hechos recibido al inicio de esta auditoría
(2026-11-28). Estas son las diferencias comprobadas:

| Punto | Informe inicial | Verificación final | Diferencia |
|---|---|---|---|
| Empresas del Sales Agent | 212 | **417** | +205 por las seis campañas ICP |
| Empresas con sitio web | 37 | **64** | +27 |
| HVAC | 60 | **78** | +18 por la campaña de HVAC |
| Instalaciones eléctricas | 6 | **32** | +26 por la campaña eléctrica |
| Soporte informático | 133 | **135** | +2; ya no domina el total de 417 |
| Empresas con teléfono | 65 | **114** | +49 |
| Empresas con email | 27 | **40** | +13 |
| WhatsApp | 29 publicados, 2 verificados | **30 publicados + 2 verificados = 32 contactos** | 22 empresas con WhatsApp; solo 2 verificados |
| Campañas segmentadas | 5 a 10 en ejecución | **6 campañas terminadas: 36/36 search runs** | Cerradas |
| Leads | 3 | **71** (69 `new`, 2 `replied`) | 68 creados por el CLI |
| Target list | No existía | **70 candidatas + top 20**, archivos locales | Lista operativa, no verificada |
| Tests backend | 157 | **196** | +39 |
| Precios | Landing distinta de API | **Confirmado**: landing 19.900/39.900/64.900; API 29.900/59.900/99.900 | Sigue abierto |
| Migración `ad1d19f0512b` | No aplicada en Neon | **Confirmado indirectamente**: la API devuelve los valores viejos | No se accedió a Neon para ver `alembic_version` |
| Legal | Borrador | **Confirmado**: banner en `/privacy` y `/terms` | Sigue abierto |
| `hola@arvokta.com` | Pendiente de activación | **Confirmado documentalmente**: la marca lo declara; no hay prueba de buzón | Sigue abierto |
| Backups | Sin evidencia | **Confirmado**: workflow existe, `BACKUP_RESTORE.md` dice “Ninguna” restauración | Sigue abierto |
| Exportación CSV | Verificada | **Confirmado** por documentación de producción del 2026-11-27 | Cerrado |
| GTM | 21 prospectos / 0 entrevistas | **Confirmado**: `PROSPECTS.csv` 21 filas; `INTERVIEW_RESULTS.md` 0 | Sigue abierto |
| Cliente pago | No consta | **No se pudo verificar en la base de producción**; no hay evidencia documental | Se mantiene “no consta”, no “0 comprobado” |
| NEXVIO | Repo local sin remote | **Confirmado**: `6298fb5`, sin remote, árbol limpio | Sin cambios |
| `main` | Limpio en `b4493b5` | Al inicio sí; al corte hay documentos de DOVEXO sin versionar generados en paralelo | No afectan esta auditoría; no se tocaron |

### 6.1 Correcciones al informe inicial

- **No** decir “212 empresas” como estado actual: al cierre hay **417**.
- **No** decir “los 29 WhatsApp están publicados”: hay **30 publicados y 2
  verificados**; el total de contactos de WhatsApp es 32.
- **No** decir “campañas en ejecución”: las seis terminaron **36/36**.
- **No** decir “target list verificada”: son **contactos publicados**; solo 2
  WhatsApp están confirmados manualmente.
- **No** decir “157 tests backend”: el corte vigente es **196**.
- **No** decir “la exportación CSV está pendiente”: está cerrada y verificada en
  producción.
- **No** decir “NEXVIO está en el monorepo”: es un repositorio independiente.

---

## 7. Riesgos

### 7.1 Técnicos

| ID | Riesgo | Prob. | Impacto | Mitigación | Backlog |
|---|---|---|---|---|---|
| R-T1 | Precios y cupos divergentes entre landing, API y base | Alta | Alto: cobro incorrecto y pérdida de confianza | Migrar con backup previo, quitar el puente y test de coherencia | P0-DOV-01, P1-DOV-12 |
| R-T2 | Sin backup real ni restauración probada | Alta | Crítico: pérdida irreversible de datos de clientes | Configurar secreto, ejecutar backup y restore en staging | P0-DOV-04 |
| R-T3 | Sin staging | Alta | Alto: migraciones y restores se prueban contra producción o no se prueban | Crear staging con datos ficticios | P1-DOV-06 |
| R-T4 | Fallos históricos del Sales Agent sin reintentar | Media | Medio: cobertura incompleta si se confunden con las campañas | Separar los 15 fallos históricos y reintentar solo lo que valga la pena | P1-SA-03 |
| R-T5 | Contactos sin verificar | Alta | Alto: mensajes a números equivocados y riesgo legal | Verificación manual de los 30 mejores | P0-SA-02 |
| R-T6 | NEXVIO sin CI ni remoto | Media | Medio: pérdida de historial y regresiones | CI y remoto privado | P1-NX-01, P1-NX-02 |
| R-T7 | Un solo tenant demo y reset manual | Media | Medio: demo frágil y datos de prueba mezclados | Tenant de prueba y reset controlado | P0-DOV-05 |
| R-T8 | Puente de display de precios como deuda | Media | Medio: la UI miente si la migración no se aplica | Retirarlo al migrar | P0-DOV-01 |

### 7.2 Comerciales

| ID | Riesgo | Prob. | Impacto | Mitigación | Backlog |
|---|---|---|---|---|---|
| R-C1 | 0 entrevistas y 0 clientes pagos | Alta | Crítico: no hay validación ni ingresos | Ejecutar 10 entrevistas, 3 demos y 1 piloto | P0-DOV-09 |
| R-C2 | Sin canal de soporte operativo | Alta | Alto: el primer cliente queda sin atención | Activar buzón y monitoreo | P0-DOV-03 |
| R-C3 | Sin circuito de cobro | Alta | Alto: no se puede convertir un piloto en ingreso | Definir cobro manual y probarlo | P0-DOV-08 |
| R-C4 | Dataset del Sales Agent sin contacto ejecutado | Alta | Alto: 417 empresas y 70 candidatas no generan pipeline solas | Primer lote de 10 a 15 contactos | P0-SA-04 |
| R-C5 | NEXVIO distrae del foco | Media | Medio: tiempo invertido sin ingresos | Discovery acotado y criterio de salida | P1-NX-03, P1-NX-04 |
| R-C6 | Propuesta de valor de DOVEXO no validada | Alta | Alto: se puede construir para un problema que no duele | Entrevistas con guion y registro de objeciones | P0-DOV-09 |

### 7.3 Legales

| ID | Riesgo | Prob. | Impacto | Mitigación | Backlog |
|---|---|---|---|---|---|
| R-L1 | Privacidad y términos en borrador | Alta | Alto: no se puede recibir datos de terceros con respaldo | Revisión de abogado y publicación final | P0-DOV-02 |
| R-L2 | Sin retención, eliminación ni acuerdo de tratamiento | Alta | Alto: incumplimiento y desconfianza | Definir retención, borrado y DPA | P0-DOV-02, P0-DOV-06, P0-DOV-07 |
| R-L3 | WhatsApp en frío o sin base de contacto lícita | Media | Alto: bloqueo de Meta y reclamos | Aprobación humana, supresiones y base lícita | P0-SA-03, P0-SA-04 |
| R-L4 | Transferencia internacional no documentada | Media | Medio: Vercel/Neon fuera del país | Redactar con abogado y declarar región | P0-DOV-02 |
| R-L5 | Correo publicado que no recibe | Alta | Medio: reclamos y derechos no atendidos | Activar o quitar el correo | P0-DOV-03, P1-DOV-01 |
| R-L6 | Datos de empresas/personas en el Sales Agent sin ciclo de vida | Media | Medio: retención indefinida | Política de retención y baja | P1-SA-09 |

---

## 8. Evidencia

### 8.1 URLs y respuestas

| Recurso | Resultado al 2026-11-28 |
|---|---|
| `https://saas-gestion-web.vercel.app` | 200; contiene 19.900, 39.900, 64.900 y `hola@arvokta.com` |
| `https://saas-gestion-web.vercel.app/privacy` | 200; “Borrador a revisar por asesor legal” |
| `https://saas-gestion-web.vercel.app/terms` | 200; “Borrador a revisar por asesor legal” |
| `https://saas-gestion-web.vercel.app/register` | 200 |
| `https://saas-gestion-web.vercel.app/onboarding` | 200 |
| `https://saas-gestion-web.vercel.app/settings/import` | 200 |
| `https://saas-gestion-web.vercel.app/settings/export` | 200 |
| `https://saas-gestion-web.vercel.app/pricing` | 404 (el precio vive en la landing) |
| `https://saas-gestion-web.vercel.app/demo` | 404 (la demo se accede por login) |
| `https://saas-gestion-api.vercel.app/api/v1/health/live` | 200 `{"status":"ok"}` |
| `https://saas-gestion-api.vercel.app/api/v1/health/ready` | 200 `{"status":"ready"}` |
| `POST /api/v1/auth/login` (demo) | 200; tenant `servicios-demo`, rol `owner` |
| `GET /api/v1/plans` (demo) | 200; 29.900 / 59.900 / 99.900 |
| `GET /api/v1/subscription` (demo) | 200; Professional 59.900; snapshot 59.900 |
| `http://localhost:8001/api/v1/health` | 200; Sales Agent |
| `http://localhost:3001` | 200; Sales Agent web |
| `http://localhost:8100/api/v1/health/live` | 200; NEXVIO |
| `http://localhost:8100/api/v1/health/ready` | 200; NEXVIO |
| `http://localhost:3100` | 200; NEXVIO web |

### 8.2 Documentos y código

- DOVEXO estado: `products/dovexo/docs/PROJECT_STATUS.md`.
- DOVEXO auditoría externa: `products/dovexo/docs/GO_TO_MARKET/AUDIT_RESPONSE_2026-11-26.md`.
- DOVEXO pilotos: `products/dovexo/docs/PILOT_READINESS.md` (14 hechos, 4 en
  curso, 1 pendiente, 1 bloqueado sobre 20 criterios al 2026-11-14).
- DOVEXO backups: `products/dovexo/docs/BACKUP_RESTORE.md`
  (“Última restauración probada: Ninguna”).
- DOVEXO entrevistas: `products/dovexo/docs/GO_TO_MARKET/INTERVIEW_RESULTS.md`
  (0 entrevistas).
- DOVEXO prospectos: `products/dovexo/docs/GO_TO_MARKET/PROSPECTS.csv`
  (21 filas).
- DOVEXO precios: `products/dovexo/apps/api/migrations/versions/ad1d19f0512b_update_plan_pricing_and_demo_snapshot.py`
  y `products/dovexo/apps/web/src/app/(app)/settings/billing/page.tsx`.
- Backups: `.github/workflows/backup.yml`.
- Sales Agent estado: `sales-agent/docs/IMPLEMENTATION_STATUS.md`.
- Sales Agent WhatsApp: `sales-agent/docs/WHATSAPP_SETUP.md`.
- Sales Agent mensajes por rubro: `sales-agent/backend/app/services/outreach.py`
  (`SECTOR_HOOKS`).
- Sales Agent scoring de prioridad: `sales-agent/backend/app/services/scoring.py`
  y `sales-agent/backend/app/core/constants.py` (`priority_sectors`).
- Sales Agent CLI: `sales-agent/backend/app/tools/build_dovexo_targets.py`.
- Target lists locales (no versionadas):
  `sales-agent/backend/data/dovexo_targets_2026-11-28.csv` (70 filas) y
  `sales-agent/backend/data/dovexo_targets_top20_2026-11-28.csv` (20 filas).
- NEXVIO estado: `C:\Users\manuy\PROYECTOS_Y_ESTUDIOS\NEXVIO\docs\IMPLEMENTATION_STATUS.md`
  (fuera del monorepo; no se enlaza para no romper el repo).
- Repositorio: `git log -1` → `b4493b5`; `git remote -v` → `origin`
  `https://github.com/manuysys/DOVEXO.git`.
- NEXVIO: `git log -1` → `6298fb5`; `git remote -v` vacío.

### 8.3 Conteos finales del Sales Agent

Verificación final de la sesión al 2026-11-28:

| Métrica | Valor |
|---|---:|
| Empresas | 417 |
| Con sitio web | 64 |
| Con `last_enriched_at` | 25 |
| Candidatas DOVEXO contactables | 70 |
| Teléfonos | 149 |
| Emails | 48 |
| WhatsApp | 32 |
| WhatsApp publicados | 30 |
| WhatsApp verificados | 2 |
| Empresas con teléfono | 114 |
| Empresas con email | 40 |
| Empresas con WhatsApp | 22 |
| Leads | 71 (69 `new`, 2 `replied`) |
| Leads creados por el CLI | 68 |
| Scores | 6 con 70+, 56 con 50–69, 9 con <50 |
| Mensajes `pending_approval` | 1 (lead 4, HVAC) |
| Campañas ICP | 6 (IDs 5 a 10) |
| Search runs de las 6 campañas | 36/36 completadas |
| Jobs pendientes / en ejecución | 0 / 0 |
| Jobs fallidos históricos | 15 |
| Target list | 70 filas |
| Target list top 20 | 20 filas |

### 8.4 Qué no se pudo verificar

| Punto | Motivo | Qué se usó en su lugar |
|---|---|---|
| Estado de `alembic_version` en Neon | No se dispone de credenciales de la base de producción en esta sesión | La API devuelve precios viejos y la suscripción demo 59.900: evidencia indirecta suficiente para afirmar que la migración no está aplicada |
| Corridas reales del workflow de backup | `gh` no está instalado | Lectura del workflow y de `BACKUP_RESTORE.md`; se afirma “sin evidencia”, no “no existe” |
| Envío real de WhatsApp | Sin credenciales de Meta | Documentación y estado `configured=false`, `mode=console` |
| Cantidad de clientes pagos | No se usó una cuenta platform admin para auditar todas las suscripciones | Documentación comercial: 0 entrevistas, 0 pilotos, 0 clientes pagos informados |
| Entrevistas realizadas | No hay registro | `INTERVIEW_RESULTS.md` dice 0; no se inventaron |
| Recorrido E2E de registro/onboarding/importación | No se creó un tenant real | Rutas 200 y tests documentados |
| Instalación y uso del APK en Android | Sin dispositivo | Documentación de `PILOT_READINESS.md` |
| Tests de Sales Agent y NEXVIO | No se re-ejecutaron para no alterar el entorno | Corte de la sesión: 196 backend, 158 frontend |
| Revisión legal | No hay abogado en esta sesión | Documentos y declaraciones del propio sitio |
| Buzón `hola@arvokta.com` | No se envía correo de prueba | `brand.ts` y `SUPPORT_POLICY_DRAFT.md` lo declaran pendiente |
| Verificación individual de la target list | No se llamó ni se escribió a ninguna empresa | Son contactos publicados; solo 2 WhatsApp verificados manualmente |
| Revisión del top 20 | No se evaluó empresa por empresa | Se advierte que incluye empresas grandes y requiere revisión humana |
| Estado de los documentos DOVEXO sin versionar | Fueron creados en paralelo durante la auditoría | Se listan como “en preparación”, no como fuente oficial |

---

## 9. Recomendación de los próximos 14 días

**Objetivo:** pasar de “producto que se puede mostrar” a “piloto firmado con
datos reales y soporte”.

### Semana 1 — cerrar la base operativa

1. Backup real + restore en staging (P0-DOV-04).
2. Aplicar precios y quitar el puente (P0-DOV-01).
3. Activar buzón/canal de soporte y publicar horarios (P0-DOV-03).
4. Enviar el brief al abogado y agendar revisión (P0-DOV-02).
5. Revisar los 15 fallos históricos y confirmar el cierre 36/36 (P0-SA-05,
   P1-SA-03).

### Semana 2 — preparar el primer cliente

6. Alta real de tenant de prueba y recorrido completo (P0-DOV-05).
7. Definir eliminación de datos y acuerdo de piloto (P0-DOV-06, P0-DOV-07).
8. Definir cobro manual (P0-DOV-08).
9. Verificar la target list de 70 candidatas y priorizar 30 (P0-SA-02).
10. Probar WhatsApp real con número autorizado (P0-SA-03).

### Semana 3 — ejecutar

11. Primer lote de 10 a 15 contactos aprobados (P0-SA-04).
12. 10 entrevistas, 3 demos y 1 piloto firmado (P0-DOV-09).
13. Registrar todo en `PROSPECTS.csv`, `INTERVIEW_RESULTS.md` y métricas.

### Métricas de salida

- 4 P0 de DOVEXO cerrados con evidencia (precios, legal, soporte, backup).
- 1 tenant de prueba recorrido de punta a punta.
- 1 acuerdo de piloto firmado.
- 70 candidatas revisadas; al menos 30 contactos verificados y 10 a 15
  contactos realizados.
- 1 WhatsApp real enviado y respondido en entorno controlado.
- 10 entrevistas y 3 demos documentadas.

**No** son resultados obtenidos: son criterios de trabajo. Si no se cumplen, el
estado sigue siendo “pendiente” y se explica por qué.

---

## 10. Backlog y seguimiento

El detalle ejecutable, con prioridad, dependencia, dificultad, criterio de
aceptación y estado, está en [`BACKLOG.md`](BACKLOG.md):

- **P0 (14):** DOVEXO precios, legal, soporte, backups, onboarding, eliminación,
  acuerdo, cobro, entrevistas/piloto; Sales Agent contactabilidad, WhatsApp real,
  primer lote y medición.
- **P1 (32):** dominio/email, recuperación de contraseña, cobro automático,
  staging, monitoreo, E2E, mobile, S3, 2FA, FAQ, incidentes; paginación,
  exportación nacional, reintentos de enriquecimiento y fallos históricos, UI de
  campañas, métricas y verificación de contactos; NEXVIO CI, remoto, discovery y
  staging.
- **P2 (17):** Play, automatizaciones, WhatsApp de negocio, BI, ERP, inventario;
  fuentes adicionales, IA opcional, móvil, deduplicación, mapas; módulos
  financieros y producción de NEXVIO.

**Regla de cierre:** ningún ítem pasa a Hecho sin la evidencia de su criterio de
aceptación. La auditoría no declara resueltos los precios, el soporte, el legal,
los backups ni el WhatsApp real.

> **Nota de actualización (2026-11-30):** esta auditoría es un registro histórico
> del 2026-11-28. Con posterioridad se aplicaron las migraciones de precios
> `ad1d19f0512b` + `f3a7c1d9e5b2` en la base de producción, se verificó el restore
> del backup real en staging y se desplegaron web/API; la landing productiva ya
> muestra los precios oficiales. El estado vigente está en
> [`PROJECT_STATUS.md`](PROJECT_STATUS.md) y [`BACKLOG.md`](BACKLOG.md).

# Decisiones de ARVOKTA

Registro de decisiones transversales. Las decisiones de cada producto viven en
su propia carpeta:

- DOVEXO: [`products/dovexo/docs/DECISIONS.md`](../products/dovexo/docs/DECISIONS.md)
- Sales Agent: [`sales-agent/docs/DECISIONS.md`](../sales-agent/docs/DECISIONS.md)

## ADR-001 — Monorepo ARVOKTA con productos separados

**Fecha:** 2026-11-27
**Estado:** aceptada

**Contexto:** ARVOKTA tenía un repositorio dedicado a DOVEXO. La empresa necesita
un espacio común para sus productos y para el sistema comercial interno, sin
mezclar código, datos ni credenciales.

**Decisión:** un monorepo con raíz `ARVOKTA`, productos en `products/` y el
sistema interno en `sales-agent/`. DOVEXO se movió con `git mv` para conservar
historial. Cada producto mantiene su propio `AGENTS.md`, documentación y
comandos. Los root directories de Vercel se actualizan a
`products/dovexo/apps/web` y `products/dovexo/apps/api`.

**Consecuencias:**

- Un solo historial y un solo lugar para la documentación de empresa.
- Los paths de CI, scripts, `.opencode` y documentación deben actualizarse.
- Los deployments de DOVEXO requieren actualizar Vercel antes de volver a
  desplegar desde `main`.
- El Sales Agent puede evolucionar sin tocar la lógica de DOVEXO.

## ADR-002 — Sales Agent con SQLite local, FastAPI y Next.js

**Fecha:** 2026-11-27
**Estado:** aceptada

**Contexto:** el Sales Agent es una herramienta interna de prospección y CRM. El
MVP debe funcionar en Windows sin Docker, sin servicios pagos y sin depender de
una base administrada.

**Decisión:** backend FastAPI + SQLAlchemy 2 + Alembic con SQLite local
(`sales-agent/backend/data/arvokta.db`), worker separado con cola persistente en
base, frontend Next.js App Router + Tailwind, autenticación propia con JWT y
Argon2id, sin registro público. Las fuentes de descubrimiento iniciales son
OpenStreetMap/Overpass, CSV y alta manual. La IA es opcional (Ollama) y existe un
motor determinístico.

**Consecuencias:**

- El MVP se puede ejecutar localmente sin Docker ni tarjetas.
- La base se puede migrar a PostgreSQL cambiando la URL y el driver.
- El worker y la API comparten el mismo esquema de trabajos.
- Las pruebas unitarias no dependen de internet; los proveedores externos se
  simulan.

## ADR-003 — WhatsApp interno con aprobación humana y modo consola

**Fecha:** 2026-11-27
**Estado:** aceptada

**Contexto:** el Sales Agent debe contactar empresas para DOVEXO desde el
teléfono del fundador. Las credenciales de Meta no están disponibles todavía y
no se deben hacer envíos en frío ni masivos.

**Decisión:** el primer contacto se genera como borrador, requiere aprobación
humana y se envía por Meta Cloud API cuando las credenciales estén configuradas.
Sin credenciales se usa un provider de consola que registra el mensaje como
simulado. El chatbot solo responde a mensajes entrantes y deriva a una persona;
no inicia conversaciones. El webhook de Meta valida token y firma HMAC y falla
cerrado. La confirmación de que un teléfono tiene WhatsApp es manual.

**Consecuencias:** el flujo se puede probar localmente sin cuentas pagas y sin
enviar mensajes reales. La plantilla de primer contacto, el número del fundador y
la prueba contra Meta quedan como pendientes de configuración. La regla de “sin
envíos automáticos” se interpreta como prohibición de envíos automáticos en frío
o masivos; las respuestas a entrantes están permitidas.

## ADR-004 — Investigación interna con fuentes gratuitas, evidencia y sin APIs pagas

**Fecha:** 2026-11-28
**Estado:** aceptada

**Contexto:** ARVOKTA investiga empresas para prospección y debe sostener esa
investigación con fuentes verificables, sin ampliar costos fijos ni presentar
inferencias como hechos.

**Decisión:** las herramientas internas de investigación (hoy el Sales Agent y su
Fase 3B) usan fuentes gratuitas y accesibles: OpenStreetMap/Overpass, CSV, alta
manual y sitios web públicos. No se contratan APIs pagas, pruebas con tarjeta ni
servicios de scraping agresivo. Cada dato recolectado conserva su fuente (URL),
fecha y evidencia; los hechos y contactos se distinguen de las hipótesis y de lo
verificado por una persona. El enriquecimiento web aplica las restricciones de
seguridad del producto (solo HTTP/HTTPS público, bloqueo de red interna,
redirecciones y tamaño acotados). El detalle de implementación vive en los ADR
del producto: ADR-S013 (hechos, procedencia y SSRF) y ADR-S014 (lotes, worker y
reintentos).

**Consecuencias:**

- La investigación se puede auditar y repetir sin depender de un proveedor pago.
- Un sitio que bloquea el acceso o depende de JavaScript puede quedar sin datos;
  se informa el error y no se completa con suposiciones.
- La cobertura es menor que la de un servicio pago, pero no agrega costos por
  consulta y la trazabilidad es explícita.
- Cualquier incorporación futura de una API paga requiere una decisión nueva y
  autorización explícita.

## ADR-005 — Foco comercial: DOVEXO primero, Sales Agent como infraestructura y NEXVIO en discovery

**Fecha:** 2026-11-28
**Estado:** propuesta — requiere aprobación del fundador

**Contexto:** ARVOKTA sostiene tres iniciativas con capacidad limitada: DOVEXO
en producción, el Sales Agent interno y NEXVIO en Fase 0/1 local. Al 2026-11-28
no hay evidencia de ingresos recurrentes ni de clientes pagos. DOVEXO tiene 21
prospectos investigados, 0 entrevistas realizadas y 0 pilotos firmados. El
Sales Agent tiene datos suficientes para contactar, pero no ejecutó prospección.
NEXVIO no tiene validación comercial, CI, remoto ni producción.

**Decisión propuesta:**

1. El objetivo primario del trimestre es conseguir los primeros clientes pagos
   de **DOVEXO**. Todo trabajo que no acerque una entrevista, una demo, un
   piloto o un cobro compite con ese objetivo.
2. El **Sales Agent** no se vende: se usa como infraestructura interna para
   segmentar, contactar y dar seguimiento. Solo se invierte en lo que desbloquee
   contacto, CRM o evidencia comercial.
3. **NEXVIO** queda en discovery y Fase 1. No se construyen módulos financieros
   ni se despliega a producción hasta cumplir un criterio de salida: al menos 5
   entrevistas de discovery y 1 design partner dispuesto a probar, o una
   decisión explícita del fundador de priorizarlo.
4. NEXVIO se mantiene como **repositorio independiente**, fuera del monorepo
   ARVOKTA, sin compartir código, datos ni credenciales con DOVEXO o el Sales
   Agent. No se integra al monorepo en esta etapa.

**Consecuencias:**

- Los P0 de DOVEXO (precios, legal, soporte, backups, alta real, eliminación,
  acuerdo de piloto y cobro manual) se ejecutan antes de aceptar datos reales o
  dinero.
- El Sales Agent se mide por entrevistas, demos y pilotos generados, no por
  cantidad de empresas descubiertas.
- NEXVIO no consume tiempo de implementación mientras DOVEXO no tenga un piloto
  activo o una decisión contraria.
- La decisión se revisa cuando exista al menos un cliente pago de DOVEXO o al
  cerrar el primer trimestre, lo que ocurra primero.
- Si el fundador no aprueba esta propuesta, el estado de NEXVIO y la asignación
  de tiempo deben quedar registrados en una decisión alternativa.

## ADR-006 — Precios oficiales de DOVEXO y regla de no producción

**Fecha:** 2026-11-28
**Estado:** aceptada; **base de producción migrada y web/API desplegadas el
2026-11-30**; landing con precios oficiales verificada.

**Contexto:** los precios de DOVEXO quedaron con tres valores distintos según
dónde se miraran (landing 19.900/39.900/64.900, API 29.900/59.900/99.900 y un
override de display en `/settings/billing`). La causa fue una decisión de
producto (ADR-027) aplicada en el código y la landing pero no en la base de
producción, y después revertida en el código sin cerrar el circuito. Al mismo
tiempo existe un ensayo local de backup/restore aprobado y todavía no hay
`NEON_DATABASE_URL` ni staging, así que cualquier migración en Neon sigue sin red
de seguridad.

**Decisión:**

1. Los precios oficiales de DOVEXO son **29.900 / 59.900 / 99.900 ARS/mes**
   (Starter / Professional / Business), con los cupos v2 de ADR-027: oficina,
   técnicos y órdenes nuevas por mes de 1/1/100, 3/5/1.000 y 5/20/10.000. La IA
   está incluida, sin cuota comercial por plan y sin tokens vendidos como unidad.
   El detalle y la secuencia de migraciones viven en el ADR-029 de DOVEXO:
   [`products/dovexo/docs/DECISIONS.md`](../products/dovexo/docs/DECISIONS.md).
2. **Actualización 2026-11-30:** la alineación de precios **se aplicó en la base
   de producción** con autorización expresa; se ejecutaron `ad1d19f0512b` y
   `f3a7c1d9e5b2` en ese orden. La base tiene 29.900 / 59.900 / 99.900, cupos v2,
   sin `ai_monthly_tokens` y demo 59.900. **Web y API se desplegaron** y la
   landing productiva ya muestra esos importes.
3. **Ningún documento de ARVOKTA puede afirmar** que **`/api/v1/plans` o
   `/settings/billing`** estén verificados con sesión mientras no se haga esa
   prueba; la landing pública sí fue verificada. La fuente de verdad de lo
   verificado es [`PROJECT_STATUS.md`](PROJECT_STATUS.md).
4. El ensayo local de backup/restore (`scripts/backup-restore-rehearsal.ps1`,
   PASS con datos ficticios) **no cuenta como backup de producción**. El workflow
   real de GitHub sigue pendiente; el 2026-11-30 se usó un backup manual de
   producción con restore verificado en un proyecto Neon independiente.

**Consecuencias:**

- No se cotiza contra la landing ni el panel de producción hasta el deploy;
  cualquier propuesta comercial usa los importes oficiales y aclara que el panel
  se actualiza con el próximo despliegue.
- No se aceptan clientes pagos ni datos de terceros por la vía de “ya está
  arreglado en el código”: el criterio es la evidencia en producción.
- Cualquier cambio de precios futuro necesita un ADR nuevo en DOVEXO y la misma
  secuencia: migración, verificación de API y panel, deploy y actualización de la
  landing en un solo movimiento.
- El orden de trabajo queda: backup real de Neon → restore en staging →
  autorización → migraciones `ad1d19f0512b` + `f3a7c1d9e5b2` → deploy y
  verificación. Las migraciones y el deploy se completaron el 2026-11-30; falta
  la verificación autenticada del panel.

# Problemas conocidos

## Cierre local 2026-11-28

> **Alcance:** esta sección se actualizó el 2026-11-30 e incluye producción,
> migraciones y deploy. Ver también `PROJECT_STATUS.md`.

- **Precios oficiales:** 29.900 / 59.900 / 99.900 ARS/mes, cupos v2
  (1/1/100, 3/5/1.000, 5/20/10.000) e IA sin tokens por plan. La landing y
  `/settings/billing` locales ya están alineados; el override de billing se
  retiró. Las migraciones `ad1d19f0512b` + `f3a7c1d9e5b2` **se aplicaron en la
  base de producción el 2026-11-30**: precios y cupos oficiales, sin tokens y
  demo 59.900; Alembic `f3a7c1d9e5b2`. **Web y API se desplegaron**: la landing,
  `/api/v1/plans`, `/api/v1/subscription` y `/settings/billing` quedaron
  verificados con 29.900/59.900/99.900 y cupos v2.
- **Backup/restore:** el ensayo local con PostgreSQL portable y datos ficticios
  pasó (32/32 tablas, 56 FKs validadas, dump de 97.667 bytes, SHA-256
  `ae93330a033d1a9958d2e0188959a248c45af3e57f79422bac315dde7e3fd837`,
  `health/ready` 200). **No es un backup de Neon.** El 2026-11-30 se generó un
  dump real de producción y **se restauró en staging** (`dovexo_staging_restore`):
  32 tablas, 56 FKs, 0 no validadas, Alembic `e5f6a7b8c9d0`, conteos coincidentes
  y `health/ready` 200. Los workflows se actualizaron a `postgres:18`; falta
  configurar `NEON_DATABASE_URL` y `STAGING_DATABASE_URL` en GitHub, generar un
  artifact y ejecutar `restore-staging.yml`.
- **E2E local:** registro, onboarding 4/4, importación, solicitud → orden →
  turno, PWA del técnico, presupuesto, aprobación, pago y portal verificados en
  `saas_gestion_e2e`. **G-01, G-03, G-04, G-05 y G-06 corregidos y verificados el
  2026-11-28** (navegador o API local según el caso; detalle en
  `GO_TO_MARKET/PILOT_E2E_LOCAL_2026-11-28.md` §3.5). Queda **un solo gap
  abierto**:
  - G-02 (P1): email/links de invitación, portal y presupuesto se copian a mano.
- **Restore de staging:** `.github/workflows/restore-staging.yml` (manual,
  fail-closed, binding del artifact por nombre y SHA-256 y `--single-transaction`
  en el modo `clean`) sigue **validado en sintaxis y no ejecutado**. El restore
  del 2026-11-30 se hizo a mano con `pg_restore` 18.2 sobre el staging de Neon.
- **Staging local:** `scripts/staging-local.ps1` y `docs/LOCAL_STAGING.md`
  preparan `saas_gestion_e2e` de forma idempotente sobre el PostgreSQL portable.
  Probado sobre esa base (`f3a7c1d9e5b2`, 32 tablas); no es staging de Neon y no
  imprime la clave local.
- **Seguridad (2026-11-28):** la auditoría de la sesión encontró A-1, M-1, B-1,
  B-5, M-2, M-3 y B-6; **todos quedaron corregidos**. A-1, M-1 y B-5 están
  reflejados en el endurecimiento del workflow de restore; B-1 en el script de
  staging local; M-2 eliminó el `refresh_token` del JSON de aceptación de
  invitación manteniendo la cookie HttpOnly; M-3 cierra la solicitud solo si no
  quedan otras órdenes abiertas y registra `service_request_closed` con actor.
  **B-6** hace que la aceptación de una invitación revalide el cupo del plan
  según el rol, sin contar la propia invitación; sin cupo responde **403** y no
  crea usuario ni membresía parcial. B-2/B-3/B-4 son de severidad baja y no se
  tocaron.
- **Sales Agent:** shortlist de **11** (7 capa A + 4 capa B), con Prof
  Instalaciones SRL retirada por tamaño/marca. **No hay ningún WhatsApp
  verificado**: los 2 que figuraban no resistieron el control; el resto es
  publicado. No se envió nada. `P-002` figura `Contacted` sin resultado
  documentado; no es una entrevista realizada.

## Readiness comercial (2026-11-28)

> El diagnóstico siguiente es el estado previo al cierre local. Algunas
> divergencias de precios ya se corrigieron en el árbol local; ver la sección
> anterior y `PROJECT_STATUS.md`.

Diagnóstico completo en
[`GO_TO_MARKET/COMMERCIAL_READINESS_2026-11-28.md`](GO_TO_MARKET/COMMERCIAL_READINESS_2026-11-28.md).
Los ítems que cambiaron se marcan abajo. Siguen sin resolverse **en producción**:
legal, soporte, verificación autenticada de precios, backup automatizado, alta
real de tenant y eliminación de datos. La **base y la landing** ya están
migradas/desplegadas.

- **Precios migrados y desplegados (actualizado 2026-11-30).** Los precios
  oficiales son 29.900/59.900/99.900 con cupos v2. La **base de producción** ya
  tiene esos importes, cupos v2, sin `ai_monthly_tokens`, demo 59.900 y Alembic
  `f3a7c1d9e5b2`; **web y API están desplegadas** y la landing productiva ya
  muestra los importes oficiales. `/api/v1/plans`, `/api/v1/subscription` y
  `/settings/billing` se verificaron con sesión el 2026-11-30. Preflight en
  [`GO_TO_MARKET/PRICING_MIGRATION_PREFLIGHT.md`](GO_TO_MARKET/PRICING_MIGRATION_PREFLIGHT.md).
- **Migración de producción:** ya ejecutada el 2026-11-30 con autorización
  expresa, solo `ad1d19f0512b` + `f3a7c1d9e5b2`. No ejecutar otras migraciones
  sin autorización nueva.
- **Legal en borrador (bloqueante).** `/privacy` y `/terms` están online pero
  muestran “Borrador a revisar por asesor legal”
  (`apps/web/src/components/marketing/legal-page.tsx`). La privacidad dice que
  la región está pendiente y que los plazos de backup se definirán antes del
  lanzamiento; los términos dejan la jurisdicción pendiente. **No afirmar
  cumplimiento legal.**
- **Soporte inexistente (bloqueante).** No hay canal formal, buzón verificado
  ni tiempos publicados. `hola@arvokta.com` está marcado como pendiente de
  activación en `apps/web/src/lib/brand.ts`. **No publicarlo** hasta probar
  recepción y respuesta. La FAQ está embebida en la landing; no hay `/faq`.
  Verificado el 2026-11-30: `arvokta.com` no resuelve (NXDOMAIN) y no tiene MX;
  `saasgestion.com` tampoco publica MX. **No hay buzón operativo demostrable.**
  Se retiró el email muerto de la landing, el footer y las páginas legales hasta
  activar un canal. Propuesta en
  [`SUPPORT_POLICY_DRAFT.md`](SUPPORT_POLICY_DRAFT.md).
- **Backups: restore verificado a mano, automatización pendiente (bloqueante
  parcial).** El 2026-11-30 se generó y verificó un dump real de producción y se
  restauró con éxito en el staging Neon independiente (`dovexo_staging_restore`):
  32 tablas, 56 FKs, Alembic `e5f6a7b8c9d0`, conteos coincidentes y `health/ready`
  200. El workflow diario sigue usando `NEON_DATABASE_URL`, pero no hay evidencia
  de que el secreto esté configurado ni de un artifact real, y
  `restore-staging.yml` no se ejecutó. **Producción no se restauró.** No prometer
  continuidad ni recuperación automatizada.
- **Onboarding probado solo en local (actualizado 2026-11-28).** Registro,
  onboarding de cuatro pasos, importación, presupuesto, orden, pago y portal se
  recorrieron completos sobre `saas_gestion_e2e`, pero **no se creó un tenant
  real de prueba en producción**. El único tenant conocido es `servicios-demo`.
- **Invitaciones y portal sin email real (G-02).** El proveedor de email es
  `console`; los enlaces de invitación, portal y presupuesto se copian a mano. No
  prometer entrega por correo. G-01 (aceptación de invitación), G-03, G-04, G-05
  y G-06 sí quedaron corregidos y verificados el 2026-11-28.
- **Gaps de producto del E2E local (actualizado 2026-11-28).** G-03, G-04, G-05 y
  G-06 quedaron **corregidos y verificados** en navegador o por API local; G-01
  ya lo estaba. Solo sigue abierto G-02 (email y links manuales, P1). Detalle en
  `GO_TO_MARKET/PILOT_E2E_LOCAL_2026-11-28.md`.
- **Eliminación de datos pendiente.** La exportación CSV está verificada en
  producción (2026-11-27); la eliminación de un tenant no está implementada.
- **Estado comercial.** 21 prospectos con `contact_permission=none`, 0
  entrevistas, 0 pilotos y 0 clientes pagos. `P-002` figura `Contacted` desde
  2026-11-23 sin resultado documentado: no es una entrevista realizada. La
  shortlist del Sales Agent tiene 11 empresas y ningún WhatsApp verificado. No
  presentar prospectos como clientes ni interés como validación.
- **Riesgo de promesas en la landing.** Cualquier texto sobre backups,
  seguridad, “sin tokens”, disponibilidad o soporte debe revisarse contra este
  documento antes de publicarse.

## Landing v7 y Originkit (2026-11-23)

- **Originkit bloqueado por límite diario.** El CLI hizo 3 fetches en un lote y
  cortó antes de escribir archivos; el endpoint directo devuelve 429. No hay
  componentes de Originkit en el repo. Ver `docs/ORIGINKIT_INTEGRATION.md`.
- **La API key de Originkit quedó expuesta en el chat.** Rotarla después de
  usarla. No está escrita en el repo.
- **La landing v7 no está desplegada.** Verificada localmente; falta Vercel y
  QA visual en producción.
- **Figma MCP Starter agotó el rate limit.** El archivo existente quedó en v6 con variables,
  text styles, componente Quote Panel y frames; falta la variante `Aprobado`.
  Ver `FIGMA_STORYBOARD.md`.
- **El WebGL depende de WebGL.** La sección pinned usa Three.js lazy con
  fallback CSS y reduced motion; si el navegador no soporta WebGL, no dibuja el
  terreno, pero el panel y el contenido siguen.
- **`glass-folder-cards` usa `<img>` y canvas.** Se monta con lazy loading para
  no afectar el LCP; los warnings de `<img>` son del componente local copiado.
- **Boska sigue en `public`/`src/app/fonts` sin uso en la landing.** No se borró
  para conservar el historial; si se confirma la v5, se puede quitar.

## Entorno y despliegue

- **GitHub CLI parcialmente autenticado.** `gh` está instalado y el push a
  `origin` funciona con la credencial de Windows, pero `gh auth login` no se
  completó porque el token existente no tiene el scope `read:org`. Para usar
  todas las funciones de `gh` hay que autorizar un token con ese scope.
- **Demo en planes gratuitos.** Frontend y API están en Vercel Hobby; la base
  está en Neon Free. Hay límites de uso, cold starts y una ventana de
  restauración acotada. No es producción con SLA.
- **Docker no operativo.** Docker Desktop está instalado, pero no hay WSL/Hyper-V
  activo. El desarrollo usa PostgreSQL portable, no contenedores.
- **Node 26 global en `Downloads`.** Se instaló Node 24 LTS con `fnm` para el
  proyecto. Si `fnm` no se activa en una shell nueva, usar
  `fnm exec --using=24 -- <comando>`.
- **Ollama limitado.** `gpt-oss:20b` ocupa 13 GB y el equipo tiene 16 GB de RAM
  y un i5 de dos núcleos. No usar en paralelo con builds pesados.

## Integraciones

- **WhatsApp sin probar end-to-end.** El código de configuración, webhook,
  firma HMAC y envío está implementado, pero no hay número de Meta ni
  credenciales reales. No afirmar que funciona hasta probarlo.
- **IA externa con Groq en producción.** El proveedor OpenAI-compatible está
  configurado con Groq (`openai/gpt-oss-120b`) y fallback determinista si se
  agota la cuota. Ollama local no se probó con el modelo grande por RAM.
- **Webhook de WhatsApp responde 503 sin `WHATSAPP_APP_SECRET` (2026-11-18).** Es
  intencional (fail-closed, ADR-019). En producción el secreto todavía no está
  configurado: el webhook no procesa eventos hasta cargarlo en Vercel.
- **Mercado Pago sin credenciales.** No hay cobros reales ni webhooks.
- **Sin correo transaccional.** Las notificaciones son solo in-app y el magic
  link del portal no se envía por email ni WhatsApp: en la demo se devuelve un
  `dev_token`.

## Producto

- **Enforcement de límites parcial.** Las órdenes por mes ya se validan al crear
  una orden o convertir una solicitud. Usuarios de oficina y técnicos se validan
  al emitir una invitación y, desde el 2026-11-28 (B-6), también al aceptarla.
  Falta extender la validación al resto de los endpoints de alta.
- **Suscripción sin cobro.** El registro crea una suscripción `trialing`; no se
  cobra ni se procesa pago.
- **Automatizaciones sin worker.** Las acciones se ejecutan en la transacción del
  evento. No hay outbox ni reintentos programados.
- **`send_whatsapp` queda `skipped`.** Hasta configurar WhatsApp, la acción no
  envía nada.
- **Fotos en PostgreSQL.** Los adjuntos se guardan como `BYTEA`; migrar a S3 en
  producción.
- **Rate limiting compartido en PostgreSQL.** Hay fallback en memoria; para
  varias instancias conviene Redis/Upstash o el límite del proveedor.
- **Panel global.** Requiere `is_platform_admin` o un email en
  `PLATFORM_ADMIN_EMAILS`. No hay interfaz para administrar platform admins.
- **Sin entrevistas a clientes.** La investigación competitiva está hecha, pero
  no hay validación con clientes reales.
- **Nombre comercial: resuelto parcialmente (2026-11-10).** DOVEXO está aprobado como producto (ADR-016), pero el dominio, la búsqueda de marca y el cambio de código siguen pendientes. Ver la sección "Identidad, dominio y distribución".

## App móvil y portal

- **APK de prueba firmado con debug.** El build local usa la keystore de debug;
  sirve para instalar en un dispositivo real, no para Google Play. Para publicar
  hay que configurar una keystore de release o usar EAS.
- **Sin probar en dispositivo físico.** Falta instalar el APK y recorrer login,
  trabajos, fotos, offline y portal en un Android real.
- **Push requiere `extra.eas.projectId`.** Sin `eas init` o un development build,
  el registro de notificaciones queda desactivado silenciosamente.
- **Magic link sin entrega real.** No hay email transaccional ni WhatsApp; el
  portal usa `dev_token` en el tenant demo con `PORTAL_DEV_MODE=true`.
- **`PORTAL_DEV_MODE=true` en producción.** Permite iniciar sesión como el
  cliente demo de `servicios-demo`. Desactivarlo para un entorno real.
- **Fotos offline en almacenamiento local.** Se copian a `documentDirectory`; si
  se reinstala la app o se limpian datos, se pierden antes de sincronizar.
- **iOS no probado.** Requiere macOS o EAS Build.
- **El portal no reemplaza la web.** No incluye facturación fiscal, configuración
  de empresa ni administración.

## Riesgos técnicos

- Compatibilidad de dependencias con Node 24/26 y Python 3.12.
- RLS de PostgreSQL y FK compuestas requieren diseño cuidadoso.
- Costos variables de IA y WhatsApp sin cuotas comerciales validadas.
- Migración de adjuntos a almacenamiento S3-compatible.
- Protección de datos personales y revisión legal Ley 25.326.

## Identidad, dominio y distribución (2026-11-10)

- **Dominio de DOVEXO no registrado ni verificado.** No hay dominio para el
  remitente de email, la landing ni los enlaces de invitación. Acción: búsqueda de
  marca, registro en NIC.ar y configuración DNS. Ver [`BRAND.md`](BRAND.md).
- **Resend sin cuenta ni dominio verificado.** El módulo de email existe con
  proveedor `console` y Resend opcional, pero no hay `RESEND_API_KEY` ni dominio
  verificado. Ninguna afirmación de "email entregado" es válida. Bloquea
  invitaciones reales y enlaces de acceso por email; el enlace se copia a mano.
- **Identidad de código actualizada.** `brand.ts` y `app.json` usan
  DOVEXO/ARVOKTA. El `applicationId` es `com.dovexo.mobile` y no se puede cambiar
  después de la primera subida a Play.
- **Keystore de release generada; AAB no subido a Play.** El workflow
  `android-release.yml` generó y verificó `dovexo-android-aab`. El APK
  `mobile-apk-5` sigue firmado con debug y no es publicable. Falta el backup
  seguro de la keystore y la cuenta de Play Console.
- **Sin cuenta de Google Play Console.** No hay ficha, política de privacidad ni
  data safety. Bloquea la prueba interna.
- **Sin prueba en Android físico.** Criterios 16 y 17 de `PROXIMOS_PASOS.txt`
  siguen abiertos. Ver [`PILOT_READINESS.md`](PILOT_READINESS.md).
- **Discrepancia documental resuelta.** `PROXIMOS_PASOS.txt` fue actualizado
  para registrar DOVEXO como nombre aprobado, con dominio y marca pendientes.
- **Restauración de backups: staging verificado, automatización pendiente
  (actualizado 2026-11-30).** Existen el workflow `backup.yml`, los scripts
  `backup.ps1`/`restore.ps1`, `docs/BACKUP_RESTORE.md` y el ensayo
  `scripts/backup-restore-rehearsal.ps1`, que pasó en local con datos ficticios.
  El dump real de producción del 2026-11-30 se restauró en staging con
  `pg_restore` 18.2 (32 tablas, 56 FKs, Alembic `e5f6a7b8c9d0`, `health/ready`
  200). Sigue sin haber restauración de producción y falta automatizar el ciclo
  por GitHub.
- **Documentación de referencia creada.** `docs/EMAIL_RESEND.md`,
  `docs/ANDROID_RELEASE.md`, `docs/BACKUP_RESTORE.md` y `docs/TEAM_API.md` ya
  existen. Mantenerlos actualizados cuando cambie el proceso.
- **Pytest completo puede colgarse en Windows.** La suite entera en un solo
  proceso se quedó esperando una conexión asyncpg después de
  `test_invitations.py`. `scripts/verify.ps1` ejecuta los mismos 127 tests en dos
  procesos (71 + 56) y así termina de forma estable. No se perdió cobertura.

## Pilot-ready: importador, onboarding y reset de demo (2026-11-11)

- **XLSX en Vercel: resuelto.** `openpyxl` y `defusedxml` están en
  `apps/api/requirements.txt` y se desplegaron. Un preview XLSX real respondió 200
  en producción (sin 422). Criterio 11 de [`PILOT_READINESS.md`](PILOT_READINESS.md)
  cerrado.
- **Reset de demo solo para platform admin.** `POST /api/v1/admin/demo/reset` exige
  `is_platform_admin` o un email listado en `PLATFORM_ADMIN_EMAILS`.
  `demo@saasgestion.com` no es platform admin, así que no puede ejecutarlo. El
  botón “Reiniciar demo” existe en `/admin`, pero solo lo ve un platform admin.
  Para resetear la demo hace falta un usuario platform admin o agregar el email
  a `PLATFORM_ADMIN_EMAILS`, decisión que tiene que tomar el responsable.
- **Verificación en producción: resuelta.** Migraciones `d4e5f6a7b8c9` y
  `e5f6a7b8c9d0`, los endpoints de importación, onboarding y reset, y la UI fueron
  verificadas contra Vercel + Neon (commit `3e3ff21`, todos los endpoints 200).
  Registrado en `docs/PROJECT_STATUS.md`.
- **Prueba E2E en navegador pendiente.** El flujo completo (preview, commit, errores,
  onboarding de cuatro pasos y checklist del dashboard) no se recorrió en navegador
  contra producción.
- **Pruebas en dispositivo siguen pendientes.** Ni el APK ni el AAB se probaron en un
  Android físico. Criterios 16 y 17 abiertos.
- **Datos personales en `import_jobs`.** `rows_json` y `errors_json` guardan nombre,
  email, teléfono y dirección. No hay retención automática ni endpoint de borrado. Solo
  el reset de demo los elimina.
- **Neutralización de fórmulas con efecto visible.** En `errors.csv`, un campo que empieza
  con `+` o `-` (por ejemplo, un teléfono internacional) aparece con `'` al principio.
  Es intencional (ADR-017). El dato guardado no cambia.
- **Límites de archivo fijos.** 2 MB y 500 filas por archivo. Un archivo más grande
  requiere dividirlo. No hay carga por lotes.
- **El importador no crea órdenes.** Solo clientes. Órdenes asociadas quedan pendientes
  (Hito 9 de [`ROADMAP.md`](ROADMAP.md)).
- **Reset de demo sin lock de escritura concurrente completo.** El lock sobre el tenant
  demo serializa los resets, pero otros endpoints que escriben en ese tenant sin tomar el
  lock pueden competir con él. Se acepta para el MVP (comentario en
  `apps/api/app/services/demo_service.py`).

## Auditoría externa (2026-11-14) y backups

- **Backups: no se ejecutan (crítico).** El workflow `Database backup` corrió 6 veces
  con conclusión "success" entre el 2026-11-10 y el 2026-11-15, pero **ninguna corrida
  produjo artifact** (verificado vía API de GitHub el 2026-11-15). Causa: falta el
  secreto `NEON_DATABASE_URL` y el workflow salía con warning. El workflow ahora falla
  si el secreto no está (2026-11-15). Acción del fundador: configurar el secreto en
  Settings > Secrets and variables > Actions y verificar un artifact real.
- **Landing con IDs de orden duplicados (auditoría 2026-11-14): no reproducible.**
  El HTML desplegado el 2026-11-15 no contiene `OT-0141`/`OT-0142`; usa
  `OT-2026-0001..0003` desde `apps/web/src/lib/marketing/demo-data.ts`. Si reaparece,
  revisar cache/CDN y el commit desplegado.
- **Enlace de descarga del APK (auditoría 2026-11-14): corregido.** El enlace roto era
  el mirror de tmpfiles.org que escribía `mirror-apk.yml` (host temporal que expira).
  Workflow eliminado, links actualizados a `mobile-apk-5` y SHA-256 documentado en
  `MOBILE_BUILD.md`. Las releases tienen el asset `app-release.apk` adjunto.
- **Credenciales de demo públicas (P0-D): decisión tomada el 2026-11-17.** Se
  mantiene la demo abierta durante la preventa con un aviso visible en el panel
  ("Demo de DOVEXO: datos de ejemplo, no cargar información real") implementado en
  `app-shell.tsx` para el tenant `servicios-demo`. Las credenciales de plataforma
  (`founder@`) no están en la documentación comercial de `docs/GO_TO_MARKET/`; solo
  la cuenta demo pública aparece en el guion de demo. Datos ficticios, reset por
  API y rate limiting siguen vigentes.
- **Turno demo relativo calculado en UTC.** `_tomorrow_at` en el seed usa la fecha
  UTC: si la demo se resetea después de las 21:00 de Argentina, el turno "de mañana"
  cae pasado mañana a las 10:00 ARG. Impacto cosmético en la demo; no afecta datos ni
  seguridad. Si molesta, calcularlo con `America/Argentina/Buenos_Aires`.

## Landing v2, hardening y deploy (2026-11-18)

Estado al cierre del día. Detalle en `CHANGELOG.md` y `PROJECT_STATUS.md`.

- **`/api/v1/ai/usage` devolvía 500: cerrado.** La causa era `AIUsageItem` sin
  `from_attributes`. Corregido (commit `85239e0`), deployado y verificado en
  producción con 200.
- **Badge "Built with Spline" (cerrado).** El héroe ya no usa Spline: se
  reemplazó por la escena isométrica propia (ADR-020). `spline-hero.tsx`, el
  paquete `@splinetool/react-spline` y `spline-hero-2x.webp` quedan en el repo
  sin uso, para una eventual vuelta con plan Hobby. Ya no hay badge en la landing.
- **Héroe propio sin medición (abierto).** No hay medición de peso, LCP ni
  Lighthouse del héroe Three.js/SVG. Tampoco se probó el comportamiento en
  dispositivos de gama baja.
- **`WHATSAPP_APP_SECRET` sin configurar en producción (abierto).** El webhook de
  WhatsApp responde 503 a propósito. Acción: cargar el secreto de la app de Meta en
  Vercel (API, Production). Ver ADR-019 y `DEPLOY_VERCEL.md`.
- **Secreto global del webhook (riesgo residual).** Un solo `WHATSAPP_APP_SECRET` para
  todos los tenants. Si se compromete, afecta a todos. No hay decisión registrada para
  pasar a un secreto por tenant verificado.
- **`revoke_refresh_token` sin lock (abierto).** Solo la rotación de refresh toma
  `SELECT ... FOR UPDATE`. El logout no. Pendiente de revisión.
- **Ventana de gracia de refresh (riesgo aceptado en código, sin test).** La ventana de
  10 s (`REFRESH_REUSE_GRACE_SECONDS`) no revoca la familia si el token ya fue
  rotado dentro de ese plazo. Faltan tests de reuso fuera de la ventana.
- **CORS con `API_CORS_ORIGINS=["*"]` (verificar).** El reporte de hardening menciona
  esa configuración. Con `*` no se habilitan endpoints con cookie, que requieren
  orígenes exactos. Confirmar el valor en el entorno Production de Vercel y usar la
  lista explícita del frontend.
- **Backups: sigue sin verificarse (abierto).** `NEON_DATABASE_URL` no está configurada
  en GitHub al 2026-11-18. No hay backup verificado con restauración. Ver la sección
  "Auditoría externa (2026-11-14) y backups".
- **Cliente móvil sin APK nuevo (abierto).** El single-flight de refresh de
  `apps/mobile/src/lib/api.ts` está en `main`, pero el APK publicado
  (`mobile-apk-5`) no lo incluye.
- **Corrección de nota vieja.** Las notas que decían que `openpyxl` y `defusedxml`
  no estaban en `requirements.txt` quedaron desactualizadas. Ambas están en
  `apps/api/requirements.txt` desde el 2026-11-11 (ver ADR-017 y `PROJECT_STATUS.md`).

## P0 seguridad (2026-11-22)

- **Credencial del fundador:** se eliminó la contraseña de `DEMO.md` y la
  referencia a que estaba publicada en `DEMO_ENVIRONMENT.md`. La contraseña
  sigue en el historial público de Git: hay que rotarla con
  `scripts/rotate_password.py` y confirmar que la cuenta no sea platform admin
  en la demo. El hallazgo no está cerrado hasta hacer esa rotación.
- **CI:** se agregó `pnpm exec playwright install --with-deps chromium` al job
  de frontend. Falta validar el próximo run en GitHub; localmente `pnpm test`
  pasa con Chromium instalado.
- **Backups:** el workflow ahora valida que el dump no esté vacío, que
  `pg_restore --list` lo pueda leer y publica un SHA-256. Sigue bloqueado por la
  falta de `NEON_DATABASE_URL` en GitHub.

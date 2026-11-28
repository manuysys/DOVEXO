# Prueba E2E local de onboarding y operación — 2026-11-28

**Fecha de ejecución:** 2026-11-28.
**Tipo:** evidencia de una prueba de punta a punta en entorno local, ejecutada
con Playwright contra la web y la API locales, con verificación puntual en la
base.
**Estado:** circuito completo recorrido en local; **G-01, G-03, G-04, G-05 y G-06
corregidos y verificados el 2026-11-28**. **No es producción y no habilita un
piloto real.**
**Datos:** todos ficticios. No se usaron datos de clientes reales.
**Resultado:** el flujo funciona en local. Queda **1 gap abierto: G-02 (P1)**,
la entrega real de enlaces y emails, que sigue bloqueando el onboarding
autónomo. Los otros cinco gaps están cerrados con evidencia de navegador o de API
local.

**Documentos relacionados:**

- [`PILOT_ONBOARDING.md`](PILOT_ONBOARDING.md) — proceso de alta de un piloto
  que esta prueba ejercita en local.
- [`ACTIVATION_CHECKLIST.md`](ACTIVATION_CHECKLIST.md) — checklist de alta;
  esta prueba cubre las secciones B a J con datos ficticios.
- [`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md) —
  P0 que siguen abiertos y que esta prueba **no** cierra.
- [`MANUAL_PAYMENT_PROCEDURE.md`](MANUAL_PAYMENT_PROCEDURE.md) — el pago
  registrado acá es operativo, no un cobro real.
- [`../PROJECT_STATUS.md`](../PROJECT_STATUS.md) — estado técnico del producto.
- [`../DEPLOYMENT.md`](../DEPLOYMENT.md) — stack local y puertos.
- [`../BACKUP_RESTORE.md`](../BACKUP_RESTORE.md) — backups; no se probaron acá.
- [`../PWA_TECHNICIANS.md`](../PWA_TECHNICIANS.md) — PWA del técnico.
- [`../QUOTES.md`](../QUOTES.md) — presupuestos y aprobación pública.
- [`../AGENDA_PAYMENTS.md`](../AGENDA_PAYMENTS.md) — turnos y pagos.
- [`../IMPORT_ONBOARDING_API.md`](../IMPORT_ONBOARDING_API.md) — importador y
  onboarding.
- [`../EMAIL_RESEND.md`](../EMAIL_RESEND.md) — email transaccional, no usado en
  esta prueba.

---

## 1. Alcance y entorno

La prueba se ejecutó **solo en local**, sobre una base descartable. No se tocó
Neon, no se desplegó nada y no se envió ningún mensaje ni correo a terceros.

| Componente | Valor usado | Nota |
|---|---|---|
| Web | `http://localhost:3000` | Next.js local |
| API | `http://localhost:8000` | FastAPI local |
| Base | PostgreSQL portable en `127.0.0.1:55432` | Base `saas_gestion_e2e`, descartable |
| Automatización | Sesión de Playwright | Navegación y respuestas de red |
| Producción / Neon | **No usado** | Sin acceso ni cambios |
| Email | **No enviado** | Enlaces copiados a mano |
| Datos | Ficticios | `example.com` y nombres de prueba |

**Reglas de la prueba:**

1. No se cargaron datos de personas ni empresas reales.
2. No se usaron credenciales ni tokens de producción.
3. Este documento no reproduce tokens, cookies ni contraseñas. Los identificadores
   que no se registraron quedan como `{token}` o `{slug}`.
4. La base local es descartable: los resultados no se conservan como evidencia
   permanente más allá de este registro.

---

## 2. Identificadores y datos ficticios

| Campo | Valor | Observación |
|---|---|---|
| Tenant | `E2E Servicios Técnicos` | Creado por el registro |
| Usuario dueño | `e2e.piloto.dovexo@example.com` | Dominio reservado para ejemplos |
| Técnico invitado | `tecnico.e2e.dovexo@example.com` | Rol `technician` |
| Usuario Consulta | `viewer.e2e.dovexo@example.com` | Rol `viewer` (Consulta); invitado después del cambio a Professional |
| Técnico asignado en la UI | `Técnico E2E` | Etiqueta visible en la orden |
| Cliente | `Cliente E2E Uno` | Ficticio |
| Servicio | `Reparación de aire acondicionado` | 90 min, `$45.000` |
| Horarios del servicio | Lunes a viernes 08:00–18:00; sábado 09:00–13:00 | Cargados en el onboarding |
| Orden de trabajo | `WO-2026-0001` | Numeración del tenant de prueba |
| Presupuesto | `QT-2026-0001` | 1 concepto, IVA 21%, total `$54.450` |
| Pago | `TRF-E2E-001` | Transferencia por `$54.450` |
| Turno | 30/11/2026 09:00–10:30 | 90 min, coincide con la duración del servicio |
| Importación | 3 clientes ficticios | Vista previa: 3 válidas, 0 errores, 0 duplicadas |
| Tenant ID / slug | No registrados | Se usan `{slug}` en este documento |
| Tokens de invitación, portal y presupuesto | No registrados | No se exponen |

Los correos usan `example.com` a propósito: no existen buzones reales asociados.

---

## 3. Pasos ejecutados

Leyenda de la columna **Status:** código HTTP observado. `—` = paso de interfaz
sin endpoint propio registrado.

### 3.1 Alta y onboarding

| # | Paso | Endpoint | Status | Resultado |
|---|---|---|---|---|
| 1 | Registro web | `POST /api/v1/auth/register` | 201 | Usuario `e2e.piloto.dovexo@example.com` y tenant `E2E Servicios Técnicos` creados. La sesión se inició y se abrió el dashboard |
| 2 | Onboarding 1/4: empresa | — (UI) | — | El campo de nombre apareció con `Mi Empresa`; se reescribió con el nombre de la empresa |
| 3 | Onboarding 2/4: servicio y horarios | — (UI) | — | Servicio `Reparación de aire acondicionado`, 90 min, `$45.000`; lunes a viernes 08:00–18:00 y sábado 09:00–13:00 |
| 4 | Onboarding 3/4: equipo | — (UI) | — | Invitación creada para `tecnico.e2e.dovexo@example.com` con rol técnico |
| 5 | Onboarding 4/4: importación, vista previa | `POST /api/v1/imports/customers/preview` | 200 | 3 filas válidas, 0 errores y 0 duplicadas |
| 6 | Onboarding 4/4: importación, confirmación | `POST /api/v1/imports/customers/commit` | 200 | 3 clientes ficticios creados |
| 7 | Finalización del onboarding | `POST /api/v1/onboarding/complete` | 200 | Onboarding marcado como completo |

**Observación:** el nombre `Mi Empresa` del paso 2 era un default del backend, no
un dato del tenant, y obligaba a reescribir el campo (gap G-05). **Corregido el
2026-11-28:** un tenant nuevo devuelve su propio nombre en
`GET /api/v1/onboarding` (ver §3.5).

### 3.2 Equipo y aceptación de la invitación

| # | Paso | Endpoint | Status | Resultado |
|---|---|---|---|---|
| 8 | Creación de la invitación | — (UI de equipo) | — | Invitación para `tecnico.e2e.dovexo@example.com`, rol técnico |
| 9 | Aceptación de la invitación | `POST /api/v1/public/invitations/{token}/accept` | 200 | En la corrida inicial, el backend aceptó: usuario y membership técnico quedaron **activos en la base**. La UI mostró “No pudimos aceptar la invitación” y **no inició sesión** |

**Diagnóstico de la corrida inicial:** la causa identificada fue un desajuste
de contrato. El backend devuelve la lista `tenants` (plural) en
`MobileAuthResponse`; la UI esperaba `tenant` en singular, no encontró el tenant
y cayó en el error sin adoptar la sesión. El alta quedó a medias: la membresía
existía, pero la persona no quedó logueada.

**Estado del arreglo (2026-11-28): corregido y verificado en navegador.** Una
segunda invitación, para `viewer.e2e.dovexo@example.com` con rol Consulta,
completó la aceptación y la sesión se adoptó. La cuenta técnica anterior ya
estaba activa en la base; el error de UI de esa primera aceptación quedó
corregido por el mismo fix.

#### 3.2.1 Verificación posterior del fix

| # | Paso | Endpoint | Status | Resultado |
|---|---|---|---|---|
| V1 | Cambio de plan local a Professional | `POST /api/v1/subscription/change` | 200 | Snapshot `$59.900`; sin cobro |
| V2 | Invitación a una cuenta Consulta | — (UI de equipo) | — | `viewer.e2e.dovexo@example.com`, rol Consulta (`viewer`) |
| V3 | Aceptación de la invitación | `POST /api/v1/public/invitations/{token}/accept` | 200 | La UI inició sesión como `viewer.e2e.dovexo@example.com` y entró a `/orders` con rol Consulta, sin el error anterior |
| V4 | Persistencia de la sesión | `page.reload()` | — | La sesión persistió y siguió en `/orders`; el navegador tenía la cookie `refresh_token` HttpOnly |

**Qué valida:** el fix de `tenants` en el componente de aceptación y el uso de
`credentials: "include"` en la sesión web. El test unitario nuevo y el build
fueron reportados por el agente frontend; este documento no transcribe conteos.

### 3.3 Operación: solicitud, orden y turno

| # | Paso | Endpoint | Status | Resultado |
|---|---|---|---|---|
| 10 | Alta del cliente | — (UI) | — | Cliente `Cliente E2E Uno` creado |
| 11 | Creación de la solicitud | — (UI) | — | Solicitud “El aire acondicionado no enfría” |
| 12 | Conversión a orden | — (UI) | — | Orden `WO-2026-0001` generada |
| 13 | Asignación de técnico | — (UI) | — | Asignada a `Técnico E2E` |
| 14 | Turno en la agenda | `POST /api/v1/appointments` | 201 | Turno 30/11/2026 09:00–10:30 |
| 15 | PWA del técnico: iniciar trabajo | — (PWA `/tech`) | — | Trabajo iniciado |
| 16 | PWA del técnico: material, nota y foto | — (PWA `/tech`) | — | Material `Capacitor 35uF`, nota escrita y foto PNG adjuntada |
| 17 | PWA del técnico: finalizar | — (PWA `/tech`) | — | Orden finalizada |

### 3.4 Presupuesto, pago y portal del cliente

| # | Paso | Endpoint | Status | Resultado |
|---|---|---|---|---|
| 18 | Creación del presupuesto | — (UI) | — | `QT-2026-0001`, 1 concepto, IVA 21%, total `$54.450` |
| 19 | Envío al cliente | `POST /api/v1/quotes/{id}/send` | 200 | Enlace público compartido **a mano**; no se envió email |
| 20 | Aprobación pública | `POST /api/v1/public/quotes/{token}/approve` | 200 | Presupuesto aprobado por el cliente |
| 21 | Registro del pago | `POST /api/v1/payments` | 201 | Transferencia `TRF-E2E-001` por `$54.450` |
| 22 | Generación y apertura del portal | — (UI) | — | Portal de cliente generado y abierto con `{slug}` |
| 23 | Uso del portal | — (UI) | — | Muestra trabajos, turnos, presupuestos y pagos |
| 24 | Nueva solicitud desde el portal | `POST /api/v1/portal/{slug}/requests` | 201 | Solicitud creada desde el portal |
| 25 | Verificación en el panel del dueño | — (UI) | — | El dueño ve la solicitud nueva creada por el cliente |

**Comprobaciones derivadas:**

- El total `$54.450` es consistente con `$45.000` + IVA 21% (`$9.450`).
- El turno de 09:00 a 10:30 dura 90 min, igual que el servicio cargado.
- El envío del presupuesto se registró por API (`POST /api/v1/quotes/{id}/send`
  200), no solo desde la UI.
- El pago registrado cubre el total del presupuesto; queda como registro
  operativo, no como cobro online.

### 3.5 Verificación de las correcciones G-03 a G-06 (2026-11-28)

Se corrigieron los cuatro gaps de producto después de la corrida original. La
evidencia es de la web y la API locales; no se repitió el circuito completo.

| Gap | Qué se corrigió | Evidencia | Alcance |
|---|---|---|---|
| G-03 | La UI ya no ofrece “Cambiar estado a Programada” en una orden sin `scheduled_at`; muestra “Para programar la orden, creá primero el turno en Agenda.” con enlace a `/agenda` | Navegador local: orden `WO-2026-0003` en `/orders/bdf2069c-1312-4bec-b26f-2902ce887e27`; el botón no aparece y el aviso con el enlace sí | Frontend |
| G-04 | Al finalizar una orden con `service_request_id`, la solicitud pasa a `closed` | API local: `POST /auth/login` 200 → request 201 → convert 201 → `scheduled`/`in_progress`/`finished` 200 → `GET /service-requests/{id}` devuelve `closed`. Cubierto por tests de backend | Backend |
| G-05 | El onboarding usa el nombre real del tenant en lugar de `Mi Empresa` | API local: el tenant nuevo `Onboarding Default 1795905945` devuelve ese nombre en `GET /onboarding` (200) | Backend |
| G-06 | En una orden asignada, la opción vacía del selector dice “Quitar asignación” en lugar de “Sin técnico asignado” | Navegador local sobre la orden asignada | Frontend |

**Nota sobre G-05:** `Onboarding Default 1795905945` es el nombre que generó el
propio alta automatizada del tenant de prueba; se usa como identificador, no como
nombre comercial.

---

## 4. Verificaciones en base, panel y pantalla

### 4.1 Suscripción y cupo (local)

| Acción | Endpoint | Status | Resultado |
|---|---|---|---|
| Cambio de plan a Professional | `POST /api/v1/subscription/change` | 200 | Snapshot `$59.900`; sin cobro |

El cambio se hizo antes de invitar a la cuenta Consulta. El snapshot quedó en
`$59.900`; **no se debitó ni facturó nada**. El cobro automático sigue pendiente
y esta prueba no lo ejercita.

### 4.2 Base y sesión

| Verificación | Resultado |
|---|---|
| Usuario técnico creado y activo | **Sí**, verificado en la base local |
| Membership técnico activo | **Sí**, verificado en la base local |
| Cuenta técnica | Usuario y membership activos en la base; el error de UI de su primera aceptación quedó corregido |
| Aceptación de la cuenta Consulta | **Sí**: sesión en `/orders`, sin el error anterior |
| Persistencia tras `page.reload()` | **Sí**: siguió en `/orders` |
| Cookie `refresh_token` | **Sí**: HttpOnly, presente en el navegador; no se registró su valor |
| Datos del portal (trabajos, turnos, presupuestos, pagos) | **Sí**, visibles y usados |
| Solicitud creada desde el portal | **Sí**, `201` |
| Solicitud visible para el dueño | **Sí** |
| Email de invitación, portal o presupuesto entregado | **No**: enlaces copiados a mano |

**Alcance de la evidencia:** este registro resume la sesión de Playwright, las
verificaciones puntuales en la base local y la verificación posterior del fix
con `page.reload()` y cookie HttpOnly. No incluye capturas ni tokens, y no
reemplaza la suite automatizada del producto.

---

## 5. Gaps detectados y prioridad

Criterio de prioridad usado acá:

- **P1:** bloquea una tarea del piloto o exige intervención manual del fundador
  en un flujo que debería ser autónomo.
- **P2:** genera estados o datos incorrectos, con impacto operativo o de
  confianza, pero no bloquea el circuito.
- **P3:** defecto visual o de etiqueta, sin impacto funcional.

| ID | Gap | Evidencia | Impacto | Prioridad | Estado |
|---|---|---|---|---|---|
| G-01 | La aceptación de invitación fallaba en la UI por contrato `tenant` vs. `tenants` | Corrida inicial: `POST .../accept` 200, usuario y membership activos, UI con error. Verificación posterior: aceptación de la cuenta Consulta 200, sesión en `/orders` y reload persistente | Bloqueaba el alta de técnicos y obligaba a intervención manual | **P1** (cerrado) | **Corregido y verificado en navegador el 2026-11-28** |
| G-02 | No hay entrega real de enlaces ni emails de invitación, portal y presupuesto | Todos los enlaces se compartieron a mano en local | El onboarding no es autónomo; depende del fundador | **P1** | Abierto |
| G-03 | La orden podía pasar a “Programada” sin turno | Corrida inicial: transición en la UI sin turno creado. Verificación posterior: en `WO-2026-0003` sin `scheduled_at` el botón no aparece y se muestra el aviso con enlace a `/agenda` (§3.5) | Agenda y estado de la orden inconsistentes | **P2** (cerrado) | **Corregido y verificado en navegador el 2026-11-28** |
| G-04 | La solicitud seguía “En curso” en el portal después de finalizar la orden | Estado visto en el portal con la orden finalizada. Verificación posterior: `GET /service-requests/{id}` devuelve `closed` al finalizar la orden si no quedan otras abiertas (§3.5) | El cliente veía un estado desactualizado | **P2** (cerrado) | **Corregido y verificado por API local el 2026-11-28** |
| G-05 | El onboarding mostraba `Mi Empresa` como nombre por defecto | Campo del paso 1/4. Verificación posterior: `GET /onboarding` devuelve el nombre real del tenant (§3.5) | Fricción y riesgo de dejar el nombre equivocado | **P2** (cerrado) | **Corregido y verificado por API local el 2026-11-28** |
| G-06 | La UI mostraba “Sin técnico asignado” junto al técnico asignado | Etiqueta visible en el selector/estado de la orden. Verificación posterior: la opción vacía dice “Quitar asignación” (§3.5) | Confusión sobre si la orden tiene técnico | **P3** (cerrado) | **Corregido y verificado en navegador el 2026-11-28** |

**Estado:** **1 gap abierto (G-02, P1)**. G-01, G-03, G-04, G-05 y G-06 quedan en
la tabla como registro del defecto y su cierre, con la evidencia de §3.2.1 y
§3.5.

**Nota sobre G-01:** el cierre se validó con una aceptación real en navegador,
`page.reload()` y cookie HttpOnly, no solo con un test unitario. La suite de ese
corte quedó en backend **243 passed**, frontend **335 passed** y build de **33
rutas**; los cuatro gaps de producto se corrigieron después y se verificaron por
API o navegador según §3.5.

**Actualización posterior (misma fecha):** al cerrar **B-6** (revalidación de
cupos al aceptar invitaciones, fuera del alcance de este recorrido) se sumaron 4
tests y la suite backend quedó en **247 passed**; frontend **335** y build de
**33 rutas** sin cambios. Este informe conserva los conteos del corte E2E.

**Nota sobre G-02:** en local no se envía email real. Para un piloto, la entrega
manual de enlaces puede ser un procedimiento aceptado al inicio, pero debe estar
escrito y no presentarse como automático. Ver
[`../EMAIL_RESEND.md`](../EMAIL_RESEND.md).

---

## 6. Qué NO se probó

- **Producción:** no se usó la web ni la API de Vercel.
- **Neon:** no se leyó ni se modificó la base de producción. Todo corrió en
  `saas_gestion_e2e`.
- **Email real:** no se entregó ningún correo. Los enlaces se copiaron a mano.
- **Cobro de la suscripción:** el cambio local a Professional no debitó ni
  facturó; no se probó pasarela, facturación ni cobro automático.
- **Backup y restore:** no se ejecutó ninguno; el estado sigue como lo describe
  [`../BACKUP_RESTORE.md`](../BACKUP_RESTORE.md).
- **Datos reales:** no se cargó información de clientes, técnicos ni empresas
  reales.
- **Tenant real en producción:** no se creó ni se recorrió un alta real.
- **APK/Android, push y WhatsApp:** fuera del alcance de esta prueba.
- **Aislamiento entre tenants:** se usó un solo tenant; no se probó un segundo
  tenant ni un intento de acceso cruzado.
- **Carga y rendimiento:** no se midió con volúmenes altos.
- **`scripts/verify.ps1` completo:** se reejecutó al cierre y terminó “Todo OK”;
  los conteos vigentes son backend **247 passed**, frontend **335 passed**,
  build de **33 rutas** y mobile install OK. Los 243 corresponden al corte
  anterior a los tests de B-6.
- **Correcciones G-03 a G-06 con el circuito completo:** se verificaron por API o
  navegador de forma puntual, no repitiendo registro, onboarding, importación,
  presupuesto y pago de punta a punta.

Estos límites son importantes: un circuito local correcto **no** demuestra que
el producto esté listo para recibir datos de terceros ni dinero.

---

## 7. Próximos pasos

| # | Acción | Prioridad | Criterio de cierre |
|---|---|---|---|
| 1 | Definir la entrega de enlaces y emails para el piloto (Resend o procedimiento manual escrito) | P1 | Enlace recibido por el canal acordado y aceptación completada sin ayuda del fundador |
| 2 | ~~Bloquear el paso a “Programada” sin turno~~ | P2 | **Corregido y verificado en navegador el 2026-11-28** (G-03) |
| 3 | ~~Propagar la finalización de la orden al estado de la solicitud~~ | P2 | **Corregido y verificado por API local el 2026-11-28** (G-04) |
| 4 | ~~Corregir el default `Mi Empresa` del onboarding~~ | P2 | **Corregido y verificado por API local el 2026-11-28** (G-05) |
| 5 | ~~Revisar la etiqueta “Sin técnico asignado” cuando hay técnico~~ | P3 | **Corregido y verificado en navegador el 2026-11-28** (G-06) |
| 6 | Mantener [`../KNOWN_ISSUES.md`](../KNOWN_ISSUES.md) al día | P2 | Gaps con ID, prioridad, estado y criterio de cierre |
| 7 | Repetir la prueba con un tenant descartable en un entorno equivalente a producción | P1 | Mismo circuito completo, con evidencia de logs y capturas |
| 8 | Recién después de cerrar los P0, repetir el alta en producción con un tenant de prueba | P0 | Checklist de [`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md) cerrado |

---

## 8. Conclusión

El circuito **registro → onboarding → importación → orden → turno → PWA del
técnico → presupuesto → aprobación → pago → portal → nueva solicitud** funciona
en local con datos ficticios. Eso valida la integración entre módulos, no la
operación comercial. El cambio a Professional fue local y sin cobro.

G-01, G-03, G-04, G-05 y G-06 se corrigieron y se verificaron el 2026-11-28: la
aceptación de la cuenta Consulta inició sesión en `/orders` y la mantuvo tras
recargar; la orden sin turno ya no se puede marcar “Programada”; la solicitud
queda `closed` al finalizar la orden si no quedan otras abiertas; el onboarding usa el nombre real del
tenant; y la orden asignada no muestra “Sin técnico asignado”. Queda **un P1
abierto**: la entrega real de enlaces y emails (G-02). La suite de ese corte
quedó en backend **243 passed**, frontend **335 passed** y build de **33 rutas**;
al cierre de B-6 la suite quedó en **247** y `scripts/verify.ps1` completo
terminó “Todo OK” (backend, frontend, build y mobile install).

**Esta prueba no cierra ningún P0.** Precios, legal, soporte, backups, alta real
en producción y eliminación de datos siguen como están en
[`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md) y
[`../PROJECT_STATUS.md`](../PROJECT_STATUS.md).

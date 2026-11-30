# Readiness comercial de DOVEXO — 2026-11-28

**Preparado para:** revisión del fundador.
**Alcance:** estado comercial y operativo de DOVEXO al 2026-11-28.
**Regla de este documento:** no declara resuelto ningún bloqueo. Un ítem solo
pasa a **VERIFICADO** cuando existe evidencia de producción o de un comando
ejecutado y registrado. Todo lo demás queda como **DOCUMENTADO**, **PENDIENTE**
o **BLOQUEADO**.

> **Actualización 2026-11-30:** la base de producción ya está migrada con
> `ad1d19f0512b` + `f3a7c1d9e5b2` (precios oficiales, cupos v2, sin
> `ai_monthly_tokens`, demo 59.900). **No se desplegó**: la landing de producción
> sigue con 19.900/39.900/64.900. Las referencias a “base pendiente” de este
> documento quedan como diagnóstico histórico; el estado vigente está en
> [`../PROJECT_STATUS.md`](../PROJECT_STATUS.md).

**Documentos relacionados:**

- [`PILOT_ONBOARDING.md`](PILOT_ONBOARDING.md) — proceso de alta de un piloto.
- [`PRICING_MIGRATION_PREFLIGHT.md`](PRICING_MIGRATION_PREFLIGHT.md) — preflight
  de la cadena de migraciones de precios y cupos.
- [`LEGAL_COUNSEL_BRIEF.md`](LEGAL_COUNSEL_BRIEF.md) — preguntas para el abogado.
- [`PILOT_AGREEMENT_DRAFT.md`](PILOT_AGREEMENT_DRAFT.md) — borrador de acuerdo.
- [`../SUPPORT_POLICY_DRAFT.md`](../SUPPORT_POLICY_DRAFT.md) — política de
  soporte propuesta.
- [`AUDIT_RESPONSE_2026-11-26.md`](AUDIT_RESPONSE_2026-11-26.md) — respuesta a
  la auditoría externa.
- [`../BACKUP_RESTORE.md`](../BACKUP_RESTORE.md) — backups y restauración.
- [`../PROJECT_STATUS.md`](../PROJECT_STATUS.md) — estado técnico.

---

## 1. Resumen ejecutivo

DOVEXO está **operativo en producción** como producto y como demo: la web y la
API responden, la landing y el panel funcionan, y la exportación CSV está
verificada. Lo que falta no es producto: es el **envoltorio comercial y legal**
necesario para recibir dinero y datos de un cliente real.

| Área | Estado | Qué falta para aceptar un cliente real |
|---|---|---|
| Producto en producción | **VERIFICADO** | Nada bloqueante para una demo. |
| Precios y cupos de la base | **BLOQUEADO** | Precios oficiales ya alineados en código y API; falta autorización y backup para aplicar `ad1d19f0512b` → `f3a7c1d9e5b2` (cupos v2 y sin tokens). |
| Legal (privacidad/términos) | **BLOQUEADO** | Revisión de abogado; hoy dicen “Borrador”. |
| Soporte | **BLOQUEADO** | Canal y buzón activos y monitoreados. |
| Backups y restauración | **BLOQUEADO** | `NEON_DATABASE_URL` + backup real + restore probado. |
| Onboarding de un tenant | **DOCUMENTADO** | Nunca se creó un tenant real de prueba en producción. |
| Cobro | **PENDIENTE** | Circuito manual definido; no hay cobro automático. |
| Pilotos | **PENDIENTE** | 0 entrevistas y 0 clientes; el programa existe en papel. |
| Eliminación de datos | **PENDIENTE** | Exportación CSV lista; borrado de tenant sin implementar. |

**Conclusión:** se puede seguir haciendo demos y entrevistas. **No** se debe
aceptar un cliente pago ni cargar datos reales de terceros hasta cerrar los P0
de la sección 5.

---

## 2. Leyenda de estados

| Estado | Significado | Evidencia exigida |
|---|---|---|
| **VERIFICADO** | Funciona y se comprobó contra producción o con un comando registrado. | URL, respuesta HTTP, salida de comando o captura. |
| **DOCUMENTADO** | Existe el proceso, el código o el documento, pero no se probó de punta a punta en producción. | Ruta del documento o del código, sin prueba final. |
| **PENDIENTE** | Se puede resolver con trabajo interno, sin depender de un tercero. | Plan y responsable asignado. |
| **BLOQUEADO** | Depende de una autorización, credencial, cuenta, tercero o decisión del fundador. | Bloqueo identificado y acción externa necesaria. |

---

## 3. Hechos verificados al 2026-11-28

### 3.1 Producción

- La web (`https://saas-gestion-web.vercel.app`) y la API
  (`https://saas-gestion-api.vercel.app`) responden **200**. Landing y panel
  operativos.
- La exportación CSV de clientes, órdenes, presupuestos y pagos está
  **verificada en producción** el 2026-11-27 (ADR-028). No se toca en este
  paquete.
- La base corre en Neon, plan Free, región `gru1`. El frontend y la API corren
  en Vercel. **No hay SLA** ni entorno de staging separado.

### 3.2 Precios y cupos: alineados en código, base pendiente

| Fuente | Valores | Estado |
|---|---|---|
| Landing (`apps/web/src/lib/brand.ts`) | 29.900 / 59.900 / 99.900 | Actualizada en el código local; **reverificar el HTML desplegado** |
| `/settings/billing` | 29.900 / 59.900 / 99.900 | Actualizado en el código local; confirmar el deployment |
| `GET /api/v1/plans` con login demo | 29.900 / 59.900 / 99.900 | **VERIFICADO** en producción (precios) |
| `GET /api/v1/subscription` (tenant demo) | Professional 59.900 | **VERIFICADO** en producción |
| Base de producción: `plans.price_ars` | 29.900 / 59.900 / 99.900 | **VERIFICADO** el 2026-11-30 |
| Base de producción: `plans.limits` | Cupos v2 1/1/100, 3/5/1.000 y 5/20/10.000; sin `ai_monthly_tokens` | **VERIFICADO** el 2026-11-30 |
| Migración `ad1d19f0512b` | Deja precios 19.900 / 39.900 / 64.900, cupos v2 y demo 39.900 | **APLICADA** el 2026-11-30 |
| Migración `f3a7c1d9e5b2` | Vuelve a 29.900 / 59.900 / 99.900, cupos v2 y demo 59.900 | **APLICADA** el 2026-11-30 |

La base de producción está alineada: precios oficiales, cupos v2, sin tokens y
demo 59.900. La **landing de producción** sigue con 19.900 / 39.900 / 64.900
porque no se desplegó; `/settings/billing` también espera deploy.

**Consecuencia comercial:** se puede cotizar con los precios oficiales
(29.900 / 59.900 / 99.900) y los cupos v2, pero **no** afirmar que la landing o
el panel de producción ya los muestran. Detalle y preflight en
[`PRICING_MIGRATION_PREFLIGHT.md`](PRICING_MIGRATION_PREFLIGHT.md).

### 3.3 Legal

- `/privacy` y `/terms` están online, pero el layout legal muestra el cartel
  **“Borrador a revisar por asesor legal”**
  (`apps/web/src/components/marketing/legal-page.tsx`).
- La política de privacidad dice que la región de alojamiento está “pendiente de
  confirmación definitiva” y que los plazos de copias de seguridad “se
  definirán antes del lanzamiento”.
- Los términos dejan la jurisdicción “pendiente de definición por asesor legal”.
- **No es asesoramiento legal.** Las preguntas para el abogado están en
  [`LEGAL_COUNSEL_BRIEF.md`](LEGAL_COUNSEL_BRIEF.md).

### 3.4 Soporte

- El único contacto público es `hola@arvokta.com`, declarado en
  `apps/web/src/lib/brand.ts` como **pendiente de activación cuando ARVOKTA
  tenga dominio y buzón**.
- **No hay evidencia de un buzón activo y monitoreado**, ni de un canal de
  soporte formal.
- La FAQ está embebida en la landing
  (`apps/web/src/components/marketing/faq.tsx`); **no existe una ruta `/faq`**.
- La propuesta de política está en [`../SUPPORT_POLICY_DRAFT.md`](../SUPPORT_POLICY_DRAFT.md).
  **No publicar canales que no estén activos.**

### 3.5 Backups

- El workflow `.github/workflows/backup.yml` corre a diario a las 05:00 UTC y
  usa el secreto `NEON_DATABASE_URL`.
- **No hay evidencia** de que el secreto esté configurado en GitHub ni de un
  backup exitoso con artifact.
- **No hay ninguna restauración probada.**
- `docs/BACKUP_RESTORE.md` describe el procedimiento, pero declara “Última
  restauración probada: ninguna”.
- Los artifacts viven en GitHub, sin cifrado y con retención de 14 días. Neon
  Free no reemplaza un backup propio.

### 3.6 Onboarding y registro

- El registro (`POST /api/v1/auth/register`), el onboarding de cuatro pasos
  (`/onboarding`) y el importador CSV/XLSX están **implementados en código** y
  cubiertos por tests.
- **No se creó un tenant real de prueba en producción.** El único tenant
  conocido es `servicios-demo`.
- No consta un alta administrativa separada: el mecanismo documentado es el
  registro público, que crea tenant, usuario dueño y suscripción en `trialing`.

### 3.7 Estado comercial

- **0 clientes pagos.**
- **21 prospectos** verificados en `PROSPECTS.csv` y **0 entrevistas**
  realizadas (`INTERVIEW_RESULTS.md`).
- La auditoría externa del 2026-11-26 dejó **legal, soporte y backups**
  pendientes. La exportación CSV se cerró después.

---

## 4. Contradicciones abiertas

| # | Contradicción | Riesgo | Resolución propuesta |
|---|---|---|---|
| C-01 | **Resuelta en la base el 2026-11-30:** precios oficiales, cupos v2 y sin `ai_monthly_tokens`; la landing sigue vieja | Cotizar precios viejos si no se despliega | Verificar `/api/v1/plans` autenticado y desplegar landing/API |
| C-02 | La landing y `/settings/billing` están actualizadas en local; falta confirmar el deployment | Cotizar con precios viejos si el deploy no salió | Verificar el HTML desplegado y desplegar si hace falta |
| C-03 | La landing promete “acceso de evaluación”; la suscripción nace `trialing` 14 días | El cliente puede interpretar una prueba con vencimiento | Abogado + copy: definir qué pasa al día 14 |
| C-04 | `/privacy` dice que la región está pendiente, pero la base está en `gru1` | Transferencia internacional sin tratamiento explícito | Confirmar región de Vercel/Neon y redactar con abogado |
| C-05 | `hola@arvokta.com` figura en la marca sin buzón verificado | Reclamos que nunca llegan | Activar buzón o quitar el correo hasta activarlo |
| C-06 | El workflow de backup puede estar en verde sin backup real (si el secreto falta, hoy falla; falta confirmar el run) | Falsa sensación de respaldo | Verificar run real y artifact |
| C-07 | “Acceso de evaluación” sin contrato ni política de soporte | Expectativa de servicio gratuito indefinido | Acuerdo de piloto firmado antes de cargar datos |

---

## 5. Checklist P0 — antes de aceptar clientes reales

Ningún cliente pago ni datos reales de terceros hasta que **todos** los P0 estén
cerrados con evidencia.

| ID | Criterio | Estado | Responsable | Dependencia | Evidencia de aceptación |
|---|---|---|---|---|---|
| P0-01 | Una sola fuente de precios y cupos entre landing, API, panel y base | **PARCIAL: base migrada; falta deploy** | Fundador + devops | Autorización (otorgada) y backup (verificado) | Base: 29.900/59.900/99.900, cupos v2, sin `ai_monthly_tokens`, demo 59.900 y Alembic `f3a7c1d9e5b2`; falta `/api/v1/plans` autenticado y deploy de landing/panel |
| P0-02 | Privacidad y términos revisados por abogado | **BLOQUEADO** | Fundador + abogado | Honorarios y disponibilidad del abogado | Documento final sin el cartel “Borrador”, con región, retención y derechos |
| P0-03 | Canal de soporte activo y monitoreado | **BLOQUEADO** | Fundador | Buzón/WhatsApp y responsable de guardia | Correo de prueba recibido y respondido; canal publicado solo después |
| P0-04 | Backup real + restauración probada en staging | **BLOQUEADO** | Fundador + devops | `NEON_DATABASE_URL` y destino de staging | Artifact con SHA-256 y registro de restore con conteos verificados |
| P0-05 | Eliminación de datos de un tenant | **PENDIENTE** | Backend | Definición legal de retención | Endpoint o procedimiento auditado, probado en staging |
| P0-06 | Alta de un tenant real de prueba en producción | **PENDIENTE** | Fundador | Autorización para crear datos | Tenant creado, onboarding completo y exportación descargada |
| P0-07 | Circuito de cobro manual definido | **PENDIENTE** | Fundador + contador | Decisión de facturación | Condiciones por escrito, medio de pago y comprobante definidos |
| P0-08 | Acuerdo de piloto revisado y firmado | **BLOQUEADO** | Fundador + abogado | Revisión legal | Acuerdo firmado por ambas partes antes de cargar datos |
| P0-09 | Expectativa de disponibilidad y soporte comunicada | **PENDIENTE** | Fundador | P0-03 y P0-08 | Texto entregado al cliente: sin SLA, horarios y límites |

**Regla:** un ítem BLOQUEADO no se convierte en VERIFICADO por tener el
documento escrito. Necesita la evidencia de la última columna.

---

## 6. Checklist P1 — después del primer piloto

| ID | Ítem | Motivo | Dependencia |
|---|---|---|---|
| P1-01 | Dominio propio y correo con dominio | Confianza y entregabilidad | Registro en NIC.ar + DNS |
| P1-02 | Email transaccional con Resend | Invitaciones y enlaces sin copiar a mano | Dominio verificado + `RESEND_API_KEY` |
| P1-03 | Recuperación de contraseña | Hoy no existe con email | Backend + email |
| P1-04 | Monitoreo de errores y uptime | Detectar caídas antes que el cliente | Proveedor o uptime robot |
| P1-05 | Mercado Pago o cobro recurrente | Cobro automático | Credenciales + webhook |
| P1-06 | Enforcement completo de límites | Evitar uso fuera de plan | Producto |
| P1-07 | 2FA para dueños y admins | Seguridad de cuentas | Producto |
| P1-08 | Adjuntos en S3/R2 | Las fotos hoy viven en PostgreSQL | Migración de almacenamiento |
| P1-09 | Pruebas E2E Playwright contra preview | Evitar regresiones | CI |
| P1-10 | Página `/faq` pública | La FAQ hoy solo vive en la landing | Frontend |
| P1-11 | Separación staging/producción | Probar migraciones y restore sin riesgo | Infraestructura |
| P1-12 | Plan de respuesta a incidentes | Obligación operativa ante un cliente pago | Documento + responsables |

---

## 7. Precios

- **Oficiales para comunicar:** Starter ARS 29.900 · Professional ARS 59.900 ·
  Business ARS 99.900 (fuente: `apps/web/src/lib/brand.ts` y migración
  `f3a7c1d9e5b2`; `PRICING_VALIDATION.md` §1).
- **Cupos publicados:** usuarios de oficina 1 / 3 / 5; técnicos 1 / 5 / 20;
  órdenes nuevas 100 / 1.000 / 10.000. Sin `ai_monthly_tokens` por plan.
- **La base de producción está migrada** desde el 2026-11-30: precios oficiales,
  cupos v2, sin `ai_monthly_tokens` y demo 59.900. La **landing de producción**
  sigue con 19.900 / 39.900 / 64.900 porque no se desplegó; falta verificar
  `/api/v1/plans` autenticado y desplegar.
- **No cambiar precios sin autorización del fundador.** Cualquier ajuste se
  registra en `PRICING_VALIDATION.md`.
- **No prometer cobro automático.** No hay Mercado Pago ni facturación de
  suscripciones implementada.
- **La base de producción está migrada; la landing no.** Si se cotiza, se usan
  los precios oficiales y los cupos v2, y se aclara que falta el deploy de la
  landing y la verificación autenticada de `/api/v1/plans`.

---

## 8. Soporte

- Hoy **no existe** un canal formal ni tiempos publicados.
- La propuesta es email y WhatsApp directo con el fundador, respuesta objetivo
  de **48 horas hábiles**, **sin SLA**, y severidades S1 a S4
  ([`../SUPPORT_POLICY_DRAFT.md`](../SUPPORT_POLICY_DRAFT.md)).
- El buzón `hola@arvokta.com` está **pendiente de activación y verificación**.
  No se publica hasta probarlo con un envío real.
- Si un piloto necesita soporte antes de activar el canal, se acuerda un medio
  directo por escrito en el acuerdo de piloto.

---

## 9. Legal

- `/privacy` y `/terms` son **borradores**. No afirmar cumplimiento ni
  revisión legal.
- Falta definir con abogado: responsable y encargado de tratamiento, registro
  de bases, consentimiento, transferencia internacional, retención, derechos
  del titular, eliminación, jurisdicción y firma de los acuerdos.
- El brief con las preguntas está en
  [`LEGAL_COUNSEL_BRIEF.md`](LEGAL_COUNSEL_BRIEF.md).
- **No inventar** razón social, CUIT, domicilio, región de almacenamiento ni
  plazos de retención. Si un dato no está confirmado, se escribe “pendiente”.

---

## 10. Backups

- El workflow existe, pero **no hay evidencia de un backup exitoso** ni de una
  restauración.
- **No prometer continuidad ni recuperación** hasta ejecutar y registrar una
  restauración en staging.
- Antes de aplicar la migración de precios se exige un backup verificado
  ([`PRICING_MIGRATION_PREFLIGHT.md`](PRICING_MIGRATION_PREFLIGHT.md)).
- El detalle de huecos y estrategia está en
  [`../BACKUP_RESTORE.md`](../BACKUP_RESTORE.md).

---

## 11. Onboarding

- El registro, el onboarding de cuatro pasos y el importador están
  implementados; el proceso comercial está en
  [`PILOT_ONBOARDING.md`](PILOT_ONBOARDING.md).
- **Nunca se ejecutó el alta de un tenant real de prueba en producción.**
- El importador acepta hasta 500 filas y 2 MB por archivo; una cartera más
  grande se divide.
- El email de invitación hoy no se entrega: se copia el enlace a mano.
- **No cargar datos reales sensibles** hasta cerrar legal, backups y
  eliminación.

---

## 12. Cobro manual

- **No hay cobro automático.** La suscripción se crea en `trialing`, sin débito
  ni Mercado Pago.
- Un cobro manual requiere, como mínimo:
  1. Condiciones por escrito (plan, precio, desde cuándo, qué incluye).
  2. Medio de pago definido por el fundador (transferencia u otro).
  3. Comprobante y registro fuera del producto o por el canal administrativo
     que se defina.
  4. Facturación: **fuera del MVP**; requiere contador y decisión de ARVOKTA.
- **No consta** un endpoint de cobro manual verificado en producción. No
  afirmarlo.
- **No activar un cobro** hasta cerrar P0-02 (legal), P0-03 (soporte) y P0-04
  (backups).

---

## 13. Pilotos

- Programa vigente: 30 días, 3 cupos, sin costo, voluntario, sin SLA
  (`PILOT_PROGRAM.md`).
- Estado real: **0 entrevistas, 0 pilotos, 0 clientes pagos**.
- Antes del primer piloto: acuerdo firmado, canal de soporte acordado y datos
  acotados o de prueba.
- Al cierre: exportación CSV, evaluación y decisión sobre plan. La eliminación
  de datos queda pendiente (P0-05).

---

## 14. Responsables y dependencias

| Rol | Quién | Responsabilidad en este paquete |
|---|---|---|
| Fundador | ARVOKTA | Autorizaciones, precios, relación con abogado/contador, canal de soporte |
| Abogado externo | A designar | Privacidad, términos, acuerdo de piloto, transferencia internacional |
| Contador externo | A designar | Facturación y circuito de cobro manual |
| Devops | Fundador o agente técnico | Backup/restore, migración, staging, monitoreo |
| Producto/backend | Agente técnico | Eliminación de tenant, verificación del deployment de precios, E2E |
| Comercial | Fundador | Entrevistas, demos, pilotos, seguimiento |

**Dependencias críticas:** autorización para migrar producción, acceso al
buzón, secreto `NEON_DATABASE_URL`, cuenta de abogado y decisión de
facturación. Ninguna se resuelve con código.

---

## 15. Criterios de aceptación y evidencia

| Criterio | Se acepta cuando… | Evidencia |
|---|---|---|
| Precios y cupos | Las tres superficies y la base coinciden | Salida de `/api/v1/plans` con 29.900/59.900/99.900, `max_users` 1/3/5 y sin tokens; captura de `/settings/billing` y HTML de landing |
| Legal | El abogado devuelve texto final | Documento firmado o aprobación escrita |
| Soporte | Un correo real se recibe y responde | Hilo con fecha y hora |
| Backups | Se restaura en staging | Log de `pg_restore`, `alembic current` y conteos |
| Onboarding | Un tenant recorre los 4 pasos | Capturas y exportación CSV del tenant |
| Cobro | El cliente acepta condiciones por escrito | Acuerdo + comprobante |
| Piloto | El cliente usa el sistema | Registro en `PROSPECTS.csv` y `PRODUCT_FEEDBACK.md` |

---

## 16. Lo que no se debe afirmar todavía

- Que DOVEXO “cumple” con la Ley 25.326 o con defensa del consumidor.
- Que los backups funcionan o que hay recuperación garantizada.
- Que existe soporte 24/7, SLA o tiempos contractuales.
- Que `hola@arvokta.com` está activo.
- Que la base de producción ya tiene los cupos v2 y está libre de
  `ai_monthly_tokens` por plan.
- Que la landing desplegada ya muestra 29.900 / 59.900 / 99.900 sin verificar
  el HTML de producción.
- Que hay clientes, pilotos o entrevistas.
- Que el cobro automático o Mercado Pago están operativos.
- Que la eliminación de datos está implementada.

---

## 17. Próximos pasos sugeridos

1. **Fundador:** decidir si autoriza la migración `ad1d19f0512b` →
   `f3a7c1d9e5b2` y con qué backup previo. Sin esa decisión, los cupos y tokens
   de la base siguen desalineados.
2. **Fundador:** designar abogado y contador; enviar
   [`LEGAL_COUNSEL_BRIEF.md`](LEGAL_COUNSEL_BRIEF.md).
3. **Fundador:** definir el canal de soporte y activar el buzón; recién
   después publicarlo.
4. **Devops:** verificar el run de backup y ejecutar la primera restauración en
   staging.
5. **Producto:** implementar la eliminación de tenant y confirmar que el
   deployment de la web usa los precios oficiales.
6. **Comercial:** agendar entrevistas; no prometer nada de la sección 16.
7. **Recién con P0 cerrados:** alta del primer tenant real y primer piloto.

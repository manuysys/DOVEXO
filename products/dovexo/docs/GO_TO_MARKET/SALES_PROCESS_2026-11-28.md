# Proceso comercial repetible de DOVEXO — 2026-11-28

**Estado:** proceso documentado. **No ejecutado todavía:** al 2026-11-28 hay
0 conversaciones, 0 entrevistas, 0 demos, 0 pilotos y 0 clientes pagos.
**Alcance:** prospección, calificación, contacto, seguimiento, demo y piloto de
DOVEXO. No define precios ni condiciones legales.
**Uso:** guía operativa del fundador y del agente que prepara borradores. El
Sales Agent es la herramienta interna; **no envía nada por sí solo**.
**Documentos relacionados:**

- [`PILOT_ONBOARDING.md`](PILOT_ONBOARDING.md) — alta y acompañamiento del piloto.
- [`ACTIVATION_CHECKLIST.md`](ACTIVATION_CHECKLIST.md) — checklist de activación.
- [`DEMO_MATERIAL.md`](DEMO_MATERIAL.md) — demo de 20–30 minutos.
- [`SALES_MESSAGES.md`](SALES_MESSAGES.md) — borradores de mensajes.
- [`PILOT_PROGRAM.md`](PILOT_PROGRAM.md) — condiciones del piloto.
- [`MANUAL_PAYMENT_PROCEDURE.md`](MANUAL_PAYMENT_PROCEDURE.md) — cobro manual.
- [`INCIDENT_PROCESS.md`](INCIDENT_PROCESS.md) — incidentes durante un piloto.
- [`METRICS.md`](METRICS.md) — definiciones y tabla semanal.
- [`../SUPPORT_POLICY_DRAFT.md`](../SUPPORT_POLICY_DRAFT.md) — soporte propuesto.
- [`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md) —
  bloqueos P0 antes de aceptar clientes pagos.

---

## 1. Principios

1. **Sin aprobación humana no hay contacto.** Ningún agente envía mensajes,
   correos ni llamadas. El fundador revisa, personaliza, aprueba y envía.
2. **Sin envíos masivos ni automáticos.** No hay campañas de blast, secuencias
   automáticas ni respuestas automáticas en frío. El chatbot del Sales Agent
   solo responde a mensajes entrantes y deriva a una persona.
3. **No inventar.** Ni empresas, ni contactos, ni respuestas, ni interés, ni
   ingresos. Un dato sin fuente y fecha queda vacío y marcado como pendiente.
4. **Un contacto publicado no es un contacto verificado.** Teléfono, email o
   WhatsApp publicados son candidatos; solo una confirmación humana los vuelve
   verificados.
5. **Honestidad de alcance.** No se promete WhatsApp operativo, email saliente,
   push, GPS, Mercado Pago, facturación fiscal, SLA ni backups con restauración
   probada. Ver [`DEMO_MATERIAL.md`](DEMO_MATERIAL.md) §8.
6. **Respeto del opt-out.** Un pedido de no contacto se registra y se cumple de
   inmediato. No se vuelve a escribir por otro canal.
7. **Datos personales fuera del repositorio.** La target list y el CRM viven en
   local; no se versionan teléfonos, emails ni conversaciones.

---

## 2. Funnel operativo

| # | Etapa | Objetivo | Criterio de entrada | Criterio de salida | Responsable | Evidencia |
|---|---|---|---|---|---|---|
| 0 | **Prospectar** | Tener candidatas del segmento | Campaña, CSV, alta manual o referencia | Empresa con fuente y fecha | Fundador / agente research | Fila con `source_url` y `retrieved_at` |
| 1 | **Investigar** | Entender rubro, tamaño, zona y contacto | Empresa descubierta | Ficha con hechos, contacto publicado y huecos explícitos | Agente research | Hechos con URL; contacto con procedencia |
| 2 | **Calificar** | Decidir si vale la pena contactar | Ficha investigada | `qualified` o descarte con motivo | Fundador | Score, confianza y motivo de descarte |
| 3 | **Aprobar contacto** | Revisar mensaje y canal | Empresa calificada | Mensaje aprobado y canal definido | Fundador | Registro de aprobación con fecha |
| 4 | **Contactar** | Iniciar conversación | Mensaje aprobado | Envío manual registrado | Fundador | `contacted` + `last_contact_date` |
| 5 | **Seguir** | Obtener respuesta o cerrar el intento | Contacto sin respuesta | Respuesta, `no_response` o `do_not_contact` | Fundador | Fecha y número de intento |
| 6 | **Conversar / entrevistar** | Entender el problema real | Respuesta humana | Entrevista realizada y registrada | Fundador | `INTERVIEW_RESULTS.md` |
| 7 | **Demostrar** | Mostrar el circuito con datos ficticios | Entrevista con problema identificado | Demo realizada y próxima acción | Fundador | Registro de demo + notas |
| 8 | **Pilotar** | Validar uso real durante 30 días | Demo + acuerdo firmado + P0 habilitados | Piloto activo con uso registrado | Fundador | `ACTIVATION_CHECKLIST.md` completo |
| 9 | **Cobrar** | Convertir en cliente pago | Piloto con encaje y condiciones aceptadas | Pago conciliado | Fundador + contador | [`MANUAL_PAYMENT_PROCEDURE.md`](MANUAL_PAYMENT_PROCEDURE.md) |

**Regla de avance:** no se salta una etapa. No hay demo sin conversación previa
salvo pedido explícito del prospecto; no hay piloto sin acuerdo firmado; no hay
cobro sin P0 legal, soporte y backup cerrados.

---

## 3. Estados del CRM

### 3.1 Estados implementados hoy en el Sales Agent

El CRM del Sales Agent usa estos estados de lead (restricción de base,
`leads.status`):

`new` · `researched` · `pending_review` · `approved` · `contacted` · `replied` ·
`interested` · `meeting_scheduled` · `proposal_sent` · `customer` ·
`not_interested` · `invalid` · `do_not_contact`

### 3.2 Correspondencia con el funnel

| Etapa del funnel | Estado en Sales Agent | Estado en `PROSPECTS.csv` | Nota |
|---|---|---|---|
| Prospectar | `new` | — | Alta de empresa y lead |
| Investigar | `researched` | — | La ficha conserva fuente y fecha |
| Calificar | `pending_review` | — | Score y confianza explicables |
| Aprobar contacto | `approved` | — | Aprobación humana registrada |
| Contactar | `contacted` | `Contacted` | Envío manual confirmado |
| Seguir | `contacted` | `Contacted` | Cada intento con fecha |
| Conversar / entrevistar | `replied` → `interested` → `meeting_scheduled` | `Responded` / `Interview_scheduled` / `Interviewed` | Entrevista agendada no es entrevista realizada |
| Demostrar | `meeting_scheduled` / `proposal_sent` | `Demo_completed` | **No hay estado `demo` en el CRM** |
| Pilotar (propuesto) | `proposal_sent` | `Pilot_proposed` | **No hay estado `pilot_proposed` en el CRM** |
| Pilotar (activo) | `proposal_sent` + nota | `Pilot_active` | **No hay estado `pilot_active` en el CRM** |
| Cobrar | `customer` | `Paying_customer` | Solo con pago conciliado |
| Descartar | `not_interested` / `invalid` | `Not_interested` / `Invalid` | Motivo obligatorio |
| Opt-out | `do_not_contact` | `Do_not_contact` | Bloqueo permanente |

**Nota sobre `PROSPECTS.csv`:** el CSV solo tiene hoy `Verified` y `Contacted`
(20 y 1 fila al 2026-11-28). Los estados posteriores son el vocabulario objetivo
de `METRICS.md`; no existen todavía como valores usados en el archivo.

### 3.3 Estados operativos que faltan

El CRM **no tiene** estados nativos para `demo_completed`, `pilot_proposed`,
`pilot_active` ni `payment_pending`. Hasta que se agreguen:

- se usa el estado más cercano (`meeting_scheduled` o `proposal_sent`) **más una
  nota fechada** con el hito real;
- el registro comercial de referencia sigue siendo `PROSPECTS.csv` y
  `METRICS.md`;
- **no afirmar** que el CRM modela el piloto o el cobro: hoy no lo hace.

Esta brecha es de producto interno, no de DOVEXO. No bloquea conversaciones,
pero sí obliga a registrar los hitos a mano.

---

## 4. Campos mínimos por registro

Sin estos campos, el registro no se considera completo y no entra a la cadencia
de contacto.

| Campo | Obligatorio | Ejemplo / regla |
|---|---|---|
| Identificador interno | Sí | `P-001` o ID del CRM |
| Empresa | Sí | Nombre comercial publicado |
| Rubro | Sí | HVAC, refrigeración, electricidad, etc. |
| Zona | Sí | Localidad / partido |
| Fuente | Sí | URL o archivo, con fecha de recolección |
| Contacto | Sí | Nombre y rol si están publicados |
| Canal | Sí | Teléfono, email o WhatsApp **publicado** |
| Estado del contacto | Sí | `published` / `verified_manual` / `unverified` |
| Permiso / base de contacto | Sí | `public_business` / `referral` / `none` |
| Score y confianza | Sí | Con las razones del score |
| Problema hipotético | Sí | Marcado como hipótesis, no como hecho |
| Próxima acción y fecha | Sí | Sin fecha no hay seguimiento |
| Responsable | Sí | Fundador |
| Aprobación de mensaje | Sí antes de contactar | Fecha y versión del texto |
| Intentos | Sí | Fecha, canal y resultado de cada uno |
| Opt-out | Sí | Fecha, canal y alcance |
| Notas | No | Sin datos sensibles ni credenciales |

**Prohibido en el registro:** contraseñas, tokens, datos de tarjetas, datos de
salud, datos de menores, conversaciones completas con datos personales
innecesarios.

**Regla de permiso:** el campo `contact_permission` de `PROSPECTS.csv` está en
`none` para los 21 prospectos: no hay consentimiento registrado. Antes de
contactar, el fundador define y registra el fundamento aplicable con el abogado.
Este documento **no presume** una base legal ni convierte un dato publicado en
permiso para escribir.

---

## 5. Calificación

### 5.1 Señales de encaje

- Empresa de servicios técnicos a domicilio (instalación, mantenimiento,
  reparación) con técnicos en la calle.
- Varias visitas u órdenes por semana y más de una persona en la operación.
- Pedidos que hoy entran por WhatsApp, teléfono o papel y se pierden.
- Presupuestos armados a mano, sin numeración ni seguimiento.
- Agenda coordinada por teléfono o planilla.
- Dueño o socio con poder de decisión y dispuesto a conversar.

### 5.2 Señales de no encaje

- Solo venta de mostrador o retail sin visitas técnicas.
- Una sola persona sin intención de cargar datos.
- Empresa grande con sistema propio, compras corporativas o licitación: puede
  ser prospecto, pero requiere revisión humana y un ciclo mucho más largo.
- Franquicia con software impuesto por la marca.
- Pedido de desarrollo a medida o integración no existente.
- Contacto que ya pidió no ser contactado.

### 5.3 Regla de honestidad

La calificación se basa en hechos publicados o en lo que la empresa dijo. Un
score alto no es interés. Un problema hipotético no es un problema confirmado.
No se escribe “está interesado” hasta que la persona lo manifieste.

---

## 6. Aprobación de contacto

Antes de enviar cualquier mensaje, el fundador verifica:

- [ ] La empresa está calificada y no está en `do_not_contact`.
- [ ] El canal está publicado y es de la empresa (no un número personal
      inferido).
- [ ] El mensaje está personalizado con un detalle real y verificable.
- [ ] El mensaje no promete funciones, plazos, precios ni SLA inexistentes.
- [ ] El mensaje identifica a ARVOKTA/DOVEXO y el motivo del contacto.
- [ ] Hay una forma simple de decir “no me interesa” o “no me escribas más”.
- [ ] El envío se hará manualmente, uno por uno.
- [ ] El registro tiene `next_action` y fecha.

**Aprobación registrada:** fecha, canal, versión del mensaje y aprobador. Sin
ese registro, el contacto no ocurrió para el proceso.

### 6.1 Canales

| Canal | Uso | Estado real al 2026-11-28 |
|---|---|---|
| WhatsApp desde el teléfono del fundador | Primer contacto y seguimiento manual | **Disponible como envío manual**; la API de Meta no está configurada |
| Email personal del fundador | Contacto y seguimiento | **Disponible como envío manual**; el email transaccional del producto no entrega |
| Teléfono | Llamada manual | Disponible, solo si el número es público |
| WhatsApp Cloud API | Envío desde el CRM | **No operativo**: sin credenciales ni plantilla aprobada; el proveedor de consola simula |
| Mensajes masivos / secuencias | — | **Prohibido** |

**No confundir** un envío manual registrado con “Marcar enviado manualmente” con
un envío del proveedor. El Sales Agent en modo consola registra `simulated`; eso
no es un contacto real.

---

## 7. Cadencia semanal

Capacidad realista para una persona: **10 a 15 contactos nuevos por semana** y
hasta 2 seguimientos por contacto. Más volumen sin seguimiento no sirve.

| Día | Bloque | Trabajo |
|---|---|---|
| Lunes | 60–90 min | Revisar pipeline, elegir lote de la semana, actualizar métricas |
| Martes | 90 min | Investigar y calificar 10–15 candidatas; preparar mensajes |
| Miércoles | 60–90 min | Enviar lote aprobado (manual), registrar cada envío |
| Jueves | 60 min | Seguimientos D+3, responder consultas, agendar entrevistas |
| Viernes | 60 min | Seguimientos D+7, demos de la semana, revisión y próxima acción |
| Viernes | 30 min | Actualizar `METRICS.md`, `PROSPECTS.csv` y feedback |

**Bloques protegidos:** las entrevistas y demos tienen prioridad sobre la
prospección nueva. Si la semana se cae, se sostienen los compromisos ya
agendados y se reduce el lote nuevo.

---

## 8. Seguimiento

| Intento | Momento | Contenido | Si no responde |
|---|---|---|---|
| 1 | Día 0 | Primer contacto personalizado | Esperar 3–4 días |
| 2 | D+3 / D+4 | Recordatorio corto, una sola idea | Esperar 4–6 días |
| 3 | D+7 / D+10 | Cierre cortés, puerta abierta | `no_response`; no volver a escribir |

- **Máximo 2 seguimientos** sin respuesta. Después se cierra el intento.
- Un “no” explícito cierra el contacto y, si lo pide, se marca
  `do_not_contact`.
- Un “más adelante” se registra con fecha de revisión, no se reintenta antes.
- Cada mensaje lleva una salida simple: “si no es el momento, decime y no te
  escribo más”.
- No se cambia de canal para insistir. Si pidió no ser contactado por WhatsApp,
  no se lo busca por email o teléfono.

---

## 9. Conversación, entrevista y demo

### 9.1 Conversación

Se cuenta como **conversación** cuando hay un intercambio humano real sobre la
operación de la empresa (al menos una pregunta y una respuesta sustantiva). Un
“no gracias” o un auto-respondedor no es conversación; es una respuesta.

### 9.2 Entrevista

- Duración: 20–30 minutos.
- Guion: [`INTERVIEW_TEMPLATE.md`](INTERVIEW_TEMPLATE.md).
- Primero se escucha; no se presenta DOVEXO como solución en la primera charla.
- Se registra en [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md) con respuestas
  literales y problemas confirmados.
- Se pide permiso antes de grabar o tomar notas.

### 9.3 Demo

- Solo después de una conversación donde el problema quedó identificado.
- Guion de 20–30 minutos: [`DEMO_MATERIAL.md`](DEMO_MATERIAL.md).
- Tenant `servicios-demo`, datos ficticios, aclarados al inicio.
- Cierre con próximo paso concreto: piloto, segunda reunión o descarte.

### 9.4 Piloto

- Requiere acuerdo firmado y P0 habilitados
  ([`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md)).
- Se ejecuta con [`ACTIVATION_CHECKLIST.md`](ACTIVATION_CHECKLIST.md) y
  [`PILOT_ONBOARDING.md`](PILOT_ONBOARDING.md).
- **No cargar datos reales sensibles** hasta cerrar legal, backups y eliminación.

---

## 10. Métricas del ciclo

**Meta del ciclo 2026-11-28 / 2026-12:** 20 conversaciones, 10 entrevistas,
5 demos, 3 pilotos y los primeros clientes pagos que los P0 permitan.

| Métrica | Definición operativa | Fuente | Meta |
|---|---|---|---|
| Contactos realizados | Envíos manuales registrados y confirmados | CRM / `PROSPECTS.csv` | 60–80 |
| Respuestas | Respuesta humana, aunque sea negativa | CRM | — |
| Conversaciones | Intercambio sustantivo sobre la operación | CRM + notas | **20** |
| Entrevistas agendadas | Fecha y hora confirmadas | CRM | ≥ 12 |
| Entrevistas realizadas | Conversación de descubrimiento completada | `INTERVIEW_RESULTS.md` | **10** |
| Demos realizadas | Demo guiada completada | Registro de demo | **5** |
| Pilotos ofrecidos | Propuesta formal de piloto | Registro del piloto | ≥ 4 |
| Pilotos activos | Acuerdo firmado y alta iniciada | `Pilot_active` | **3** |
| Clientes pagos | Pago conciliado, no promesa | Registro de cobro | Primeros, sujeto a P0 |
| Opt-outs | Pedidos de no contacto | Lista de supresión | 0 omisiones |

**Métricas de calidad, no de vanidad:**

- porcentaje de mensajes personalizados vs. genéricos;
- tiempo entre respuesta y próxima acción;
- entrevistas que terminan con problema confirmado;
- demos que terminan con próximo paso agendado;
- pilotos con uso real en la semana 2 (no solo alta);
- motivos de descarte y de no encaje.

**Regla:** un registro sin uso, sin respuesta o sin fecha no cuenta como avance.
No inflar el funnel para “llegar” a la meta.

---

## 11. No contacto y opt-out

Se marca `do_not_contact` cuando la persona:

- dice que no quiere ser contactada;
- pide baja de comunicaciones;
- amenaza con denunciar o reportar spam;
- es un competidor directo o pidió expresamente no ser prospectado.

**Procedimiento:**

1. Registrar fecha, canal, texto literal y alcance del pedido.
2. Marcar el contacto y la empresa en `do_not_contact`.
3. Agregar el canal a la lista de supresión (teléfono/email).
4. Confirmar por escrito una sola vez: “registrado, no volvemos a escribir”.
5. No borrar el historial: se conserva la evidencia mínima del opt-out.
6. Revisar que ningún flujo futuro vuelva a incluir el contacto.

**Plazo:** el opt-out se aplica el mismo día. La target list se regenera
excluyendo supresiones; un archivo viejo no autoriza a escribir.

---

## 12. Registro, privacidad y evidencia

- La target list local (`sales-agent/backend/data/`) **no se versiona** y no se
  comparte por canales públicos.
- En el repositorio solo viven plantillas y documentos sin datos personales.
- No pegar teléfonos, emails, chats ni capturas con datos de terceros en issues,
  commits o documentos.
- Las capturas de demo usan el tenant ficticio; si aparece un dato real, se
  tapa antes de compartir.
- La evidencia de contacto es: fecha, canal, mensaje aproximado, respuesta y
  próxima acción. No hace falta guardar la conversación completa.
- Retención: la mínima necesaria para el seguimiento y para demostrar opt-out.
  El plazo formal queda pendiente de definición legal.

---

## 13. Errores que rompen el proceso

1. Contar un envío simulado de consola como contacto real.
2. Cargar “interesado” sin que la persona lo haya dicho.
3. Prometer WhatsApp, email, push, GPS, Mercado Pago o SLA.
4. Insistir por otro canal después de un no.
5. Enviar el mismo mensaje genérico a una lista.
6. Agendar una demo sin haber entendido el problema.
7. Iniciar un piloto sin acuerdo firmado.
8. Cobrar antes de cerrar legal, soporte y backups.
9. Cargar datos reales sensibles en una demo.
10. Medir el éxito por cantidad de empresas descubiertas.

---

## 14. Relación con el Sales Agent

**Qué aporta hoy:**

- Empresas investigadas con fuente, fecha y hechos tipados.
- Scoring de compatibilidad y confianza explicable.
- Target list local priorizada y top 20, con contactos **publicados, no
  verificados**.
- CRM con pipeline, notas, próximo seguimiento, actividades e historial.
- Generación de mensajes como borrador y aprobación humana.
- Envío por proveedor de consola (simulado) o Meta Cloud API cuando existan
  credenciales.
- Lista de supresión y `do_not_contact`.

**Qué no aporta todavía:**

- Envío real de WhatsApp: `configured=false`, `mode=console`.
- Estados de demo, piloto y cobro.
- Verificación automática de contactos.
- Métricas automáticas de conversación, entrevista y uso del piloto.

**Regla de uso:** el Sales Agent prepara; el fundador decide y envía. La target
list no es una autorización para escribir. Ver
[`../../../../sales-agent/docs/IMPLEMENTATION_STATUS.md`](../../../../sales-agent/docs/IMPLEMENTATION_STATUS.md)
para el estado de la herramienta.

---

## 15. Anexo — Definiciones de conteo

| Término | Cuenta cuando… | No cuenta cuando… |
|---|---|---|
| Contacto | Se envió manualmente y quedó registrado | El proveedor simuló el envío |
| Respuesta | Una persona contestó, aunque sea “no” | Auto-respuesta o rebote |
| Conversación | Hubo intercambio sobre la operación | Solo se envió el mensaje |
| Entrevista agendada | Hay fecha y hora confirmadas | “Le interesa, después vemos” |
| Entrevista realizada | Se hizo y se registró | Se canceló o no asistió |
| Demo | Se mostró el circuito y hubo preguntas | Se mandó un enlace sin sesión |
| Piloto ofrecido | Se propuso formalmente con condiciones | Se mencionó “quizás” |
| Piloto activo | Acuerdo firmado y alta iniciada | Solo se creó el tenant |
| Cliente pago | Pago recibido y conciliado | Promesa o “lo vemos el mes que viene” |

---

## 16. Revisión

Este proceso se revisa al cerrar el ciclo o cuando cambie una de estas
condiciones:

- se active WhatsApp real o email transaccional;
- se cierre un P0 que habilite pilotos con datos reales;
- el CRM incorpore estados de demo, piloto y cobro;
- el fundador cambie la capacidad semanal o la meta del ciclo.

**Estado de ejecución:** plantilla lista; **sin conversaciones ni resultados
reales al 2026-11-28**.

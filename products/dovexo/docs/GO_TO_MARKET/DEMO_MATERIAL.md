# Material de demo comercial — DOVEXO (20–30 minutos)

**Fecha:** 2026-11-28
**Estado:** guion ampliado. El guion base de 10–15 minutos cuenta con evidencia
HTTP del 2026-11-14; esta versión de 20–30 minutos **no se ejecutó todavía con un
prospecto real**.
**Alcance:** demo en vivo con el tenant ficticio `servicios-demo`.
**Regla central:** se muestra solo lo que funciona y se aclara que **todos los
datos son de ejemplo**. No se muestran datos reales de terceros ni secretos.
**Documentos relacionados:**

- [`DEMO_SCRIPT.md`](DEMO_SCRIPT.md) — guion base y evidencia HTTP del
  2026-11-14.
- [`SALES_PROCESS_2026-11-28.md`](SALES_PROCESS_2026-11-28.md) — funnel.
- [`PILOT_PROGRAM.md`](PILOT_PROGRAM.md) — condiciones del piloto.
- [`PILOT_ONBOARDING.md`](PILOT_ONBOARDING.md) — alta posterior.
- [`ACTIVATION_CHECKLIST.md`](ACTIVATION_CHECKLIST.md) — checklist de alta.
- [`../SUPPORT_POLICY_DRAFT.md`](../SUPPORT_POLICY_DRAFT.md) — soporte.

---

## 1. Objetivo de la demo

Que el prospecto entienda, en su propio contexto, cómo se vería su operación
dentro de DOVEXO, y que el próximo paso quede agendado.

**No es objetivo:**

- cerrar una venta en la llamada;
- negociar precio;
- mostrar todas las pantallas;
- impresionar con funciones que no existen;
- reemplazar la entrevista de descubrimiento.

**Criterio de éxito:** el prospecto puede decir con sus palabras qué problema
resuelve el circuito y acepta un próximo paso concreto (piloto, segunda reunión
o prueba acotada).

---

## 2. Antes de la demo

### 2.1 Requisito previo

La demo se hace **después** de una conversación de descubrimiento donde el
problema quedó identificado. Si no hubo conversación, se acuerda primero una
charla de 15–20 minutos
([`INTERVIEW_TEMPLATE.md`](INTERVIEW_TEMPLATE.md)).

### 2.2 Checklist técnico

**T-24 horas**

- [ ] Confirmar día, hora, canal y duración con el prospecto.
- [ ] Confirmar quién asiste y qué rol tiene.
- [ ] Verificar que la demo esté reseteada (ver `DEMO_SCRIPT.md` §1).
- [ ] Verificar que el presupuesto de ejemplo esté en estado `sent`.
- [ ] Verificar que el turno de agenda sea futuro.
- [ ] Verificar que el pago parcial de ejemplo siga visible.
- [ ] Preparar el enlace del portal para abrirlo en el celular.
- [ ] Revisar que no haya datos reales en el tenant demo.

**T-2 horas**

- [ ] `GET /api/v1/health/live` y `/health/ready` responden 200.
- [ ] La landing y el panel cargan.
- [ ] El login de demo funciona (credenciales entregadas por canal privado; **no
      se pegan en este documento ni en el chat**).
- [ ] Las pestañas necesarias están abiertas y ordenadas.
- [ ] El celular tiene batería y datos.
- [ ] Las notificaciones del sistema están silenciadas.
- [ ] El escritorio no muestra correo, CRM ni archivos con datos personales.
- [ ] Hay una captura de respaldo de las pantallas clave, marcada como respaldo.

**T-10 minutos**

- [ ] Probar audio y pantalla compartida.
- [ ] Cerrar pestañas personales.
- [ ] Abrir la demo en el estado inicial.
- [ ] Tener a mano el guion y las preguntas.
- [ ] Confirmar que se puede volver atrás si algo falla.

### 2.3 Higiene de pantalla

- No mostrar el CRM, el correo, la target list ni planillas con datos de otras
  empresas.
- No mostrar la consola del navegador ni variables de entorno.
- No mostrar la cuenta de platform admin.
- Si aparece una notificación con un nombre real, se ignora y se sigue; no se
  abre.
- No grabar la sesión sin permiso explícito.

---

## 3. Tenant y datos ficticios

**Tenant:** `servicios-demo`.
**Aclaración obligatoria al inicio:** “Todo lo que vas a ver son datos de
ejemplo de una demo, no datos reales de ninguna empresa.”

| Registro | Dato de ejemplo |
|---|---|
| Cliente principal | Carlos Gomez, marcado como cliente demo |
| Otros clientes | Maria Lopez (revisión eléctrica), Taller Central (mantenimiento) |
| Solicitud | “Aire acondicionado no enfría”, prioridad alta |
| Orden | Reparación de aire acondicionado, turno de mañana |
| Presupuesto | Diagnóstico/reparación + carga de gas, con IVA y descuento |
| Pago | Un pago parcial de ejemplo |
| Portal | Acceso de Carlos Gomez con resumen, órdenes, turnos, presupuestos y pagos |

Los valores exactos y la evidencia están en [`DEMO_SCRIPT.md`](DEMO_SCRIPT.md)
§2. **Verificar antes de cada demo** que el seed siga siendo ese; si cambió, se
ajusta la narrativa y no se inventan números.

---

## 4. Agenda de 20–30 minutos

| Min | Bloque | Qué pasa | Objetivo |
|---|---|---|---|
| 0–2 | Marco | Saludo, agenda, aclaración de datos ficticios, permiso para tomar notas | Bajar expectativa y ganar confianza |
| 2–7 | Descubrimiento breve | 5–6 preguntas sobre su operación | Conectar la demo con su realidad |
| 7–9 | Puente | “Te muestro cómo se vería ese circuito” | Encuadrar sin vender de más |
| 9–21 | Recorrido | Cliente → solicitud → orden → presupuesto → agenda → técnico → portal → pago → dashboard | Mostrar el circuito completo |
| 21–25 | Preguntas | Dudas, límites, qué falta | Honestidad y calibración |
| 25–30 | Cierre | Próximo paso concreto y responsable | Agendar piloto o segunda reunión |

**Si hay poco tiempo (20 min):** recortar el recorrido a cliente, solicitud,
orden, presupuesto, agenda, portal y dashboard. Dejar el pago registrado para el
final o narrarlo.

**Si hay 30 min:** agregar importación de clientes y exportación CSV, que son
diferenciales concretos.

---

## 5. Guion del recorrido

### 5.1 Apertura (2 min)

> “Gracias por el tiempo. Te voy a mostrar DOVEXO con datos de ejemplo: un
> cliente, un pedido, un presupuesto, una visita y un pago. No son datos de
> ninguna empresa real. La idea es que veas el circuito completo y me digas si
> se parece a cómo trabajás hoy. Si algo no encaja, decímelo: me sirve más el
> feedback honesto que el aplauso.”

### 5.2 Descubrimiento breve (5 min)

Preguntar, no presentar:

1. “¿Cómo llegan hoy los pedidos? ¿WhatsApp, teléfono, mostrador?”
2. “¿Cuántos trabajos por semana manejan, más o menos?”
3. “¿Cómo arman y siguen un presupuesto?”
4. “¿Cómo coordinan la visita y al técnico?”
5. “¿Cómo registran lo cobrado y qué pasa con el saldo?”
6. “¿Qué es lo primero que se pierde cuando hay mucho trabajo?”

**Regla:** escuchar y anotar palabras textuales. No corregir su proceso.

### 5.3 Recorrido (12 min)

| # | Pantalla | Qué mostrar | Qué decir (idea, no libreto) |
|---|---|---|---|
| 1 | Clientes | Ficha de Carlos Gomez con teléfono y dirección | “El cliente deja de vivir en el chat.” |
| 2 | Solicitudes | Pedido “aire no enfría”, prioridad y origen | “Todo pedido entra al sistema, aunque llegue por WhatsApp.” |
| 3 | Orden | Conversión de solicitud en orden con estado | “La consulta se vuelve trabajo con historial.” |
| 4 | Presupuesto | Ítems, descuento, IVA y total | “Se arma en minutos y guarda los precios históricos.” |
| 5 | PDF | Presupuesto listo para enviar | “Sale con los datos de la empresa.” |
| 6 | Enlace público | Abrir en el celular del prospecto | “El cliente no crea cuenta ni instala nada.” |
| 7 | Agenda | Turno con día, hora y técnico | “La visita queda coordinada y visible.” |
| 8 | Técnico | PWA `/tech` o mención de la app | “El técnico ve sus trabajos del día.” |
| 9 | Portal | Resumen del cliente final | “El cliente consulta sin llamar.” |
| 10 | Pago | Pago parcial y saldo recalculado | “Registrás lo cobrado y el saldo se actualiza.” |
| 11 | Dashboard | Trabajos de hoy, atrasados, saldos | “El negocio completo en una pantalla.” |
| 12 | Cierre | Plan y uso (sin negociar precio) | “Después del piloto vemos qué plan encaja.” |

**Aprobación en vivo:** solo al final y solo si el prospecto lo pide. Si se
aprueba, resetear la demo antes de la próxima (ver `DEMO_SCRIPT.md` §3.1).

### 5.4 Importación y exportación (opcional, 3–4 min)

- Mostrar una vista previa de importación con un archivo ficticio.
- Explicar el límite de 500 filas y 2 MB.
- Mostrar la exportación CSV de clientes u órdenes.
- **No** importar datos reales del prospecto durante la demo.

---

## 6. Preguntas de descubrimiento y calibración

### 6.1 Antes del recorrido

- ¿Quién toma los pedidos y quién los asigna?
- ¿Qué pasa cuando el dueño no está?
- ¿Cuántos presupuestos por semana y cuántos se pierden?
- ¿Cómo sabe si un trabajo quedó cobrado?
- ¿Qué herramienta usa hoy y qué le falta?
- ¿Quién decide cambiar de herramienta?

### 6.2 Después del recorrido

- “¿Qué parte se parece más a tu operación?”
- “¿Qué parte no encaja o te parece de más?”
- “¿Qué te ahorraría más trabajo mañana mismo?”
- “¿Qué te frenaría para probarlo?”
- “Si lo probás 30 días, ¿quién tendría que usarlo además de vos?”
- “¿Qué necesitarías ver para decir que valió la pena?”

**No preguntar** “¿te gustó?”. Preguntar por operación, fricción y decisión.

---

## 7. Cierre para piloto

### 7.1 Puente

> “Lo que viste es el circuito completo con datos de ejemplo. Si te sirve, el
> siguiente paso es un piloto de 30 días sin costo: armamos tu empresa, cargamos
> una muestra acotada de clientes, capacitamos al equipo y nos vemos una vez por
> semana. No te prometo disponibilidad garantizada ni un SLA: es una etapa
> inicial y quiero que lo pruebes con acompañamiento.”

### 7.2 Condiciones que se explican

- 30 días, voluntario, sin costo durante el piloto.
- Sin SLA ni atención 24/7.
- Datos acotados o de prueba hasta cerrar legal, backups y eliminación.
- Reunión semanal de 15–20 minutos.
- Al cierre: evaluación honesta, exportación y decisión sobre continuidad.
- La continuidad tiene precio y condiciones por escrito; no se activa sola.

### 7.3 Preguntas para cerrar

1. “¿Querés avanzar con el piloto?”
2. “¿Quién sería el dueño del sistema y quién lo usaría todos los días?”
3. “¿Qué datos podés cargar sin riesgo en esta etapa?”
4. “¿Qué semana te queda cómoda para arrancar?”
5. “¿A quién más hay que sumar a la decisión?”

### 7.4 Próximo paso concreto

El cierre termina con **una** de estas acciones, con fecha y responsable:

- enviar resumen y propuesta de piloto;
- agendar la sesión de alta;
- agendar una segunda reunión con el decisor;
- registrar un “no” con motivo y fecha de revisión futura.

**No cerrar** con “te mando algo” sin fecha.

### 7.5 Precio

- No se negocia precio durante la demo.
- Se explica que el piloto es sin costo y que la continuidad se conversa al
  cierre con el plan vigente.
- Si preguntan por precio, se responde con los precios oficiales (Starter
  ARS 29.900 · Professional ARS 59.900 · Business ARS 99.900) y los cupos v2. La
  base de producción ya está migrada; la landing de producción todavía muestra
  los precios anteriores porque falta el deploy (P0-01). **No inventar
  descuentos.**

---

## 8. Qué no prometer

| Función | Estado real | Qué decir |
|---|---|---|
| WhatsApp operativo | Sin credenciales de Meta; envíos simulados | “Estamos integrándolo; hoy no está operativo.” |
| Email del producto | Proveedor `console`: no entrega | “Los enlaces te los paso a mano; el email automático está en camino.” |
| Push | Implementado, no probado en dispositivo | “No lo puedo mostrar andando todavía.” |
| App Android | Build firmado, no publicada en Play | “Existe; por ahora usamos la PWA.” |
| GPS / rutas | No existe | “No lo tenemos y no lo prometo.” |
| Mercado Pago / cobro online | No implementado | “Los pagos son registros manuales.” |
| Facturación fiscal | Fuera del MVP | “La facturación la manejás vos o tu contador.” |
| Backups con restore | Sin restauración probada | “No te pido datos sensibles hasta cerrar backups.” |
| SLA / disponibilidad | Planes Free, sin SLA | “Es una etapa inicial; no hay SLA.” |
| Eliminación de tenant | No implementada | “Al cierre exportamos; la baja se coordina por escrito.” |
| Datos reales en la demo | Todo es ficticio | “Esto es una demo, no datos de una empresa.” |

---

## 9. Si algo falla

| Falla | Acción | Qué no hacer |
|---|---|---|
| La API no responde | Verificar health; si sigue caída, usar capturas de respaldo y reprogramar | Inventar que “es por tu conexión” |
| El login falla | Reintentar una vez; si falla, pasar a capturas | Mostrar la consola o pedir credenciales en vivo |
| La demo está sucia | Resetear antes de empezar; si no se puede, narrar el flujo | Mostrar un presupuesto ya aprobado como si fuera nuevo |
| El enlace público no abre | Mostrar el PDF y explicar el portal | Prometer que “en producción anda” |
| Se corta internet | Pasar a hotspot; si no, reprogramar en 24 h | Seguir improvisando |
| El prospecto pide algo no disponible | Reconocer el límite y registrar el pedido | Prometer una fecha de implementación |

**Regla:** una falla explicada con honestidad no destruye la demo; una promesa
falsa sí.

---

## 10. Después de la demo (24 horas)

- [ ] Registrar la demo en el CRM / `PROSPECTS.csv` con fecha y resultado.
- [ ] Anotar 2–3 problemas en palabras del prospecto.
- [ ] Registrar límites que le importaron.
- [ ] Enviar resumen y próximo paso por el canal acordado.
- [ ] Si acepta piloto: iniciar acuerdo y
      [`ACTIVATION_CHECKLIST.md`](ACTIVATION_CHECKLIST.md).
- [ ] Si no acepta: registrar motivo y fecha de revisión.
- [ ] Actualizar `METRICS.md` y `PRODUCT_FEEDBACK.md`.
- [ ] Resetear la demo si se aprobó un presupuesto en vivo.

---

## 11. Checklist final de la demo

**Contenido**

- [ ] Aclaré que los datos son ficticios.
- [ ] Pregunté por su operación antes de mostrar.
- [ ] Mostré el circuito completo, no pantallas sueltas.
- [ ] Expliqué al menos un límite real.
- [ ] Cerré con próximo paso, fecha y responsable.

**Técnico**

- [ ] Health 200.
- [ ] Login y pestañas listos.
- [ ] Portal probado en el celular.
- [ ] Sin datos reales ni secretos en pantalla.
- [ ] Respaldo disponible.

**Registro**

- [ ] Demo registrada.
- [ ] Notas y problemas anotados.
- [ ] Seguimiento agendado.

---

## 12. Estado de este material

- Guion base de 10–15 minutos: **verificado con HTTP real el 2026-11-14**
  (`DEMO_SCRIPT.md`).
- Versión de 20–30 minutos: **documentada, no ejecutada** con un prospecto.
- No hay grabaciones, testimonios ni casos de éxito: no inventarlos.
- No hay clientes ni demos realizadas al 2026-11-28.

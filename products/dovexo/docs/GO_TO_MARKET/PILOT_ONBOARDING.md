# Onboarding de un piloto de DOVEXO — proceso de 12 pasos

**Fecha:** 2026-11-28
**Estado:** procedimiento documentado. **No ejecutado todavía con un cliente
real.** No crea datos reales por sí solo.
**Uso:** guía operativa para el fundador durante un piloto. Cada paso indica qué
está implementado en el producto y qué requiere acompañamiento humano.

**Reglas previas:**

1. No iniciar el paso 5 sin el acuerdo del paso 4 firmado.
2. No cargar datos reales sensibles hasta cerrar legal, backups y eliminación
   (ver [`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md),
   P0-02, P0-04 y P0-05).
3. No prometer WhatsApp, email saliente, push, Mercado Pago ni facturación
   fiscal. No están operativos.
4. No publicar canales de soporte que no estén activos.
5. Registrar cada piloto en `PROSPECTS.csv` (`status = Pilot_active`) y el
   feedback en `PRODUCT_FEEDBACK.md`.

---

## Resumen del proceso

| # | Paso | Duración estimada | Quién lidera | Estado del producto |
|---|---|---|---|---|
| 1 | Contacto y calificación | 10 min | Fundador | N/A |
| 2 | Descubrimiento | 30–45 min | Fundador | N/A |
| 3 | Demo guiada | 10–15 min | Fundador | **Implementado** |
| 4 | Acuerdo de piloto | 20 min + revisión legal | Fundador + abogado | Borrador |
| 5 | Alta del tenant | 10 min | Fundador | **Implementado en código**; no probado con tenant real |
| 6 | Configuración inicial | 30–40 min | Fundador + cliente | **Implementado** (onboarding 4 pasos) |
| 7 | Usuarios y roles | 15 min | Fundador + cliente | **Implementado**; email se copia a mano |
| 8 | Importación de clientes | 20–40 min | Fundador + cliente | **Implementado** (CSV/XLSX, 500 filas) |
| 9 | Capacitación | 45–60 min | Fundador | PWA verificada; APK sin Play |
| 10 | Primeras órdenes reales | 1–2 h | Cliente, con acompañamiento | **Implementado** |
| 11 | Seguimiento semanal | 15–20 min/semana | Fundador | Proceso manual |
| 12 | Evaluación y salida | 30 min | Fundador + cliente | Exportación lista; borrado pendiente |

---

## Paso 1 — Contacto y calificación

**Objetivo:** confirmar que la empresa entra en el perfil y que hay una persona
dispuesta a conversar.

**Qué hace el fundador:**

- Usar los mensajes de `SALES_MESSAGES.md`, personalizados.
- Verificar que sea una empresa de servicios técnicos con técnicos en la calle
  y volumen suficiente para notar el problema.
- Registrar origen, fuente y fecha en `PROSPECTS.csv`.

**Implementado:** nada del producto interviene en este paso.

**Acompañamiento humano:** total. No hay automatización de outreach.

**Criterio de salida:** la empresa acepta una conversación de descubrimiento.

---

## Paso 2 — Descubrimiento

**Objetivo:** entender el problema antes de mostrar el producto.

**Qué hace el fundador:**

- Seguir `INTERVIEW_TEMPLATE.md` (bloques A a G).
- Escuchar primero; no presentar DOVEXO como solución en esta etapa.
- Registrar respuestas literales en `INTERVIEW_RESULTS.md`.

**Implementado:** N/A.

**Acompañamiento humano:** total.

**Criterio de salida:** problema identificado, decisor identificado y próxima
acción agendada.

---

## Paso 3 — Demo guiada

**Objetivo:** mostrar solo lo que funciona, con datos de ejemplo.

**Qué hace el fundador:**

- Usar el tenant `servicios-demo` y el guion
  [`DEMO_SCRIPT.md`](DEMO_SCRIPT.md).
- Recorrer: clientes, solicitud, orden, presupuesto con enlace público, agenda,
  pago, panel y exportación CSV.
- Aclarar qué no se muestra: WhatsApp real, email saliente, push, Mercado Pago,
  facturación fiscal y GPS.

**Implementado y verificado en producción:** demo, panel, exportación CSV
(2026-11-27).

**Acompañamiento humano:** el fundador conduce la demo.

**Criterio de salida:** el prospecto entiende el alcance real y acepta evaluar
un piloto.

---

## Paso 4 — Acuerdo de piloto

**Objetivo:** dejar por escrito alcance, precio, datos, soporte y salida antes
de crear cualquier cuenta.

**Qué hace el fundador:**

- Completar [`PILOT_AGREEMENT_DRAFT.md`](PILOT_AGREEMENT_DRAFT.md) con el
  abogado.
- Acordar: 30 días, sin costo, sin SLA, datos acotados, reunión semanal.
- Definir el canal de soporte del piloto **por escrito** (el canal público
  todavía puede no estar activo).

**Implementado:** borrador de acuerdo en el repositorio.

**Acompañamiento humano:** revisión legal obligatoria.

**Criterio de salida:** acuerdo firmado por ambas partes.

**Bloqueo actual:** sin abogado, este paso queda **BLOQUEADO** (P0-08).

---

## Paso 5 — Alta del tenant

**Objetivo:** crear la empresa y el usuario dueño.

**Qué está implementado:**

- `POST /api/v1/auth/register` crea tenant, usuario dueño y suscripción en
  estado `trialing` de 14 días. No cobra.
- La página de registro está en el frontend.
- **No consta** un endpoint administrativo separado para que el fundador cree
  el tenant. El mecanismo documentado es el registro.

**Qué hace el fundador:**

1. Confirmar que el acuerdo está firmado.
2. Crear la cuenta con un correo que el cliente controle.
3. Verificar que el tenant quede aislado y que el dueño pueda entrar.
4. Anotar el identificador del tenant en el registro del piloto.

**Riesgo:** el registro es público. Si el correo se filtra o se crea una cuenta
equivocada, hay que definir el procedimiento de baja (hoy **no implementado**).

**Criterio de salida:** el dueño inicia sesión y ve el panel vacío.

**Estado:** **DOCUMENTADO / no probado con un tenant real en producción.**

---

## Paso 6 — Configuración inicial

**Objetivo:** dejar la empresa lista para operar.

**Qué está implementado:** asistente de cuatro pasos en `/onboarding` con
progreso guardado en `tenants.onboarding_state`.

| Paso | Contenido | Qué hace el fundador |
|---|---|---|
| 1 | Empresa: nombre, zona horaria, moneda | Confirmar `America/Argentina/Buenos_Aires` y ARS |
| 2 | Servicios y horarios | Cargar los servicios reales del cliente y su franja horaria |
| 3 | Equipo | Invitar o preparar las invitaciones (paso 7) |
| 4 | Primeros datos | Importar clientes o crear el primero (paso 8) |

**Acompañamiento humano:** el fundador guía; el cliente decide nombres,
servicios, precios y horarios. No inventar datos del cliente.

**Criterio de salida:** onboarding marcado como completo y dashboard con el
checklist resuelto.

---

## Paso 7 — Usuarios y roles

**Objetivo:** que el dueño, la oficina y los técnicos tengan acceso según su
rol.

**Qué está implementado:**

- Invitaciones con token y aceptación.
- Roles: `owner`, `admin`, `dispatcher`, `viewer`, `technician`.
- Límites de plan para usuarios de oficina y técnicos.
- La aceptación requiere que el email coincida con el invitado.

**Limitación real:** el email de invitación usa el proveedor `console`; **no se
entrega**. El fundador debe copiar el enlace seguro y enviarlo por un canal
acordado.

**Qué hace el fundador:**

1. Crear las invitaciones.
2. Copiar cada enlace y enviarlo por el medio acordado.
3. Confirmar que cada persona aceptó y aparece en el equipo.

**Criterio de salida:** dueño + oficina + al menos un técnico pueden entrar.

---

## Paso 8 — Importación de clientes

**Objetivo:** cargar la cartera sin duplicados y con errores visibles.

**Qué está implementado:**

- `POST /api/v1/imports/customers/preview` y `/commit`.
- CSV y XLSX, máximo **500 filas** y **2 MB** por archivo.
- Vista previa con errores y duplicados; `errors.csv` descargable.
- La importación es idempotente por job.
- Solo crea clientes. **No importa órdenes.**

**Qué hace el fundador:**

1. Pedir la cartera en CSV o XLSX con, al menos, la columna `name`.
2. Revisar la vista previa junto al cliente.
3. Resolver duplicados y errores antes de confirmar.
4. Si supera 500 filas, dividir el archivo.
5. Descargar `errors.csv` y corregir.

**Datos:** hasta que legal y backups estén cerrados, usar una muestra acotada o
datos de prueba. No pedir datos sensibles.

**Criterio de salida:** los clientes aparecen en el tenant y la suma coincide
con lo acordado.

---

## Paso 9 — Capacitación

**Objetivo:** que el equipo use el sistema sin depender del fundador.

**Qué está implementado:**

- Panel web para oficina.
- PWA `/tech` para técnicos, sin instalar app.
- App Android con build firmado, pero **no publicada en Play** y el APK de
  prueba usa firma de debug.
- Portal del cliente con enlace seguro.

**Qué hace el fundador:**

1. Sesión de 30–45 min con el dueño/coordinador: clientes, solicitudes, órdenes,
   presupuestos, agenda y pagos.
2. Sesión breve con técnicos: `/tech`, trabajo asignado, notas, materiales y
   fotos.
3. Entregar una lista de “qué no está disponible” (WhatsApp, email, push, cobro
   online).

**Criterio de salida:** cada rol completa una tarea de prueba sin ayuda.

---

## Paso 10 — Primeras órdenes

**Objetivo:** que el cliente opere su primera semana dentro de DOVEXO.

**Flujo implementado:**

1. Crear cliente.
2. Crear solicitud.
3. Convertir la solicitud en orden de trabajo.
4. Asignar técnico y turno en la agenda.
5. Crear presupuesto con ítems.
6. Compartir el enlace público y aprobar.
7. Registrar el pago y ver el saldo.
8. Ver la orden y el dashboard actualizados.

**Qué hace el fundador:**

- Acompañar la primera orden completa.
- No cargar datos por el cliente sin que el cliente valide.
- Registrar fricciones en `PRODUCT_FEEDBACK.md`.

**Criterio de salida:** al menos una orden real (o de prueba controlada)
completada de punta a punta.

---

## Paso 11 — Seguimiento semanal

**Objetivo:** detectar abandono y corregir rápido.

**Qué hace el fundador:**

- Reunión de 15–20 min por semana.
- Revisar: órdenes creadas, usuarios activos, errores reportados, dudas.
- Actualizar `PRODUCT_FEEDBACK.md` y `METRICS.md`.
- Confirmar que el cliente sabe cómo reportar un problema.

**Implementado:** no hay métricas automáticas de uso para el fundador. El
seguimiento es manual.

**Criterio de salida:** tres reuniones registradas y feedback clasificado.

---

## Paso 12 — Evaluación y salida

**Objetivo:** cerrar el piloto con una decisión y sin datos huérfanos.

**Qué hace el fundador:**

1. Reunión de evaluación: qué sirvió, qué faltó, disposición a pagar.
2. Si hay encaje: proponer plan con precio vigente y condiciones por escrito.
3. Si no hay encaje: cerrar la relación y acordar la baja.
4. Exportar los datos del cliente: clientes, órdenes, presupuestos y pagos
   (CSV verificado en producción).
5. Solicitar la eliminación de los datos del tenant.

**Limitación real:** la **eliminación de datos del tenant no está
implementada**. Hasta que exista, la baja requiere un procedimiento manual
autorizado y auditado, o queda pendiente.

**Criterio de salida:** evaluación registrada, exportación entregada y baja
documentada (o pendiente explícita).

---

## Registro del piloto (plantilla vacía)

Completar por piloto. No crear filas con datos inventados.

| Campo | Valor |
|---|---|
| Empresa | |
| Contacto y rol | |
| Fecha de inicio | |
| Fecha de fin prevista | |
| Tenant ID | |
| Plan de prueba | `trialing` |
| Canal de soporte acordado | |
| Datos cargados (sí/no, volumen) | |
| Reuniones realizadas | |
| Exportación entregada | |
| Baja y eliminación | |

---

## Qué falta para que este proceso sea repetible

- Probar el alta de un tenant real en producción (hoy **no ejecutado**).
- Activar un buzón de soporte y confirmar recepción.
- Definir el procedimiento de baja y eliminación de datos.
- Resolver el envío de invitaciones sin copiar enlaces a mano.
- Publicar la app en Play o aclarar que solo se usa la PWA.
- Cerrar legal y backups antes de datos reales.

Ver [`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md)
para el estado y los responsables.

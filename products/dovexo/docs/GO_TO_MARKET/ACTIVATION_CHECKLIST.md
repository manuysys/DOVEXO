# Checklist de activación de un piloto de DOVEXO

**Fecha:** 2026-11-28
**Estado:** **plantilla operativa. Nunca ejecutada con un tenant real.** Ningún
ítem de este documento se probó todavía con un cliente ni en producción con
datos de terceros.
**Alcance:** desde la decisión de iniciar un piloto hasta el primer mes de uso.
**Uso:** se completa una copia por piloto. No se crean filas con datos
inventados.
**Documentos relacionados:**

- [`PILOT_ONBOARDING.md`](PILOT_ONBOARDING.md) — proceso narrativo de 12 pasos.
- [`PILOT_PROGRAM.md`](PILOT_PROGRAM.md) — condiciones del programa.
- [`PILOT_AGREEMENT_DRAFT.md`](PILOT_AGREEMENT_DRAFT.md) — acuerdo (borrador).
- [`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md) —
  bloqueos P0.
- [`SALES_PROCESS_2026-11-28.md`](SALES_PROCESS_2026-11-28.md) — funnel previo.
- [`DEMO_MATERIAL.md`](DEMO_MATERIAL.md) — demo.
- [`INCIDENT_PROCESS.md`](INCIDENT_PROCESS.md) — incidentes.
- [`MANUAL_PAYMENT_PROCEDURE.md`](MANUAL_PAYMENT_PROCEDURE.md) — cobro manual.

---

## 1. Cómo leer este checklist

Cada ítem indica:

- **Producto:** qué existe hoy en DOVEXO. “Implementado” significa código y
  pruebas, **no** que se haya usado con un cliente real.
- **Humano:** qué hace el fundador o el cliente y que el producto no resuelve.
- **Evidencia:** qué se guarda para probar que se hizo.

**Regla:** un ítem sin evidencia queda **PENDIENTE**, aunque “ya se haya hecho”.

Estados posibles: `[ ]` pendiente · `[x]` hecho con evidencia · `[N/A]` no
aplica (con motivo) · `[BLOQ]` bloqueado por un P0.

---

## 2. Puertas antes de empezar

No se abre un piloto si alguna puerta está cerrada.

| Puerta | Condición | Estado al 2026-11-28 | Evidencia |
|---|---|---|---|
| G0 — Legal | Privacidad, términos y acuerdo de piloto revisados por abogado | **BLOQUEADA** | Documento final sin “Borrador” |
| G1 — Backups | Backup real y restauración probada en staging | **BLOQUEADA** | Log de restore y conteos |
| G2 — Soporte | Canal acordado por escrito y probado | **BLOQUEADA** (buzón sin verificar) | Correo o mensaje de prueba respondido |
| G3 — Precios y cupos | Precios oficiales y cupos v2 **aplicados en la base y desplegados** (2026-11-30); landing verificada | **PARCIAL** (falta verificación autenticada del panel) | `/api/v1/plans` con 29.900/59.900/99.900, `max_users` 1/3/5 y sin tokens; `/settings/billing` sin override |
| G4 — Acuerdo | Acuerdo firmado por ambas partes | **PENDIENTE** | PDF firmado o firma electrónica |
| G5 — Datos | Decisión explícita sobre datos reales vs. datos de prueba | **PENDIENTE** | Anexo C del acuerdo |

**Si G0–G5 no están cerradas:** se puede hacer demo y entrevista, **no** cargar
datos reales ni cobrar. Ver
[`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md) §5.

---

## 3. Checklist de alta

### A. Decisión y acuerdo

| # | Tarea | Producto | Humano | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| A1 | Confirmar encaje y problema real | — | Revisar entrevista y notas | Fundador | Entrevista registrada | [ ] |
| A2 | Definir alcance del piloto (módulos, cupos, datos) | Anexo A del acuerdo | Acordar con el cliente | Fundador + cliente | Acuerdo completo | [ ] |
| A3 | Firmar acuerdo de 30 días | — | Revisión legal y firma | Fundador + abogado | Acuerdo firmado | [ ] |
| A4 | Acordar canal y horario de soporte | — | Verificar que el canal funcione | Fundador | Anexo C + prueba | [ ] |
| A5 | Acordar qué datos se cargan | — | Decidir muestra acotada o datos de prueba | Fundador + cliente | Anexo B/C | [ ] |
| A6 | Acordar criterios de éxito del piloto | — | Elegir métricas de §5 | Fundador + cliente | Acta o correo | [ ] |
| A7 | Designar responsable del cliente y usuario dueño | — | Confirmar nombres y correos | Cliente | Anexo C | [ ] |

### B. Alta del tenant

| # | Tarea | Producto | Humano | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| B1 | Crear la cuenta con un correo que el cliente controle | `POST /api/v1/auth/register` | Elegir correo correcto; no usar uno del fundador | Fundador + cliente | Usuario creado | [ ] |
| B2 | Verificar aislamiento del tenant | Multi-tenant en backend | Confirmar que no ve datos de otro tenant | Fundador | Captura del panel vacío | [ ] |
| B3 | Confirmar suscripción en `trialing` | Suscripción de 14 días | Explicar que no hay cobro automático | Fundador | Captura de `/settings/billing` | [ ] |
| B4 | Registrar Tenant ID en la ficha del piloto | — | Anotar identificador interno | Fundador | Ficha del piloto | [ ] |
| B5 | Confirmar inicio de sesión del dueño | Login | Acompañar el primer ingreso | Fundador | Captura o registro | [ ] |

**Riesgo:** el registro es público y la baja de tenant **no está implementada**.
Si se crea una cuenta equivocada, no hay borrado automático. Escalar antes de
crear cuentas de prueba.

### C. Configuración inicial

| # | Tarea | Producto | Humano | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| C1 | Completar datos de empresa | Onboarding paso 1 | Confirmar nombre, ARS y zona horaria | Cliente | Onboarding 1/4 | [ ] |
| C2 | Cargar servicios y horarios reales | Onboarding paso 2 | El cliente define servicios y precios | Cliente | Onboarding 2/4 | [ ] |
| C3 | Revisar equipo | Onboarding paso 3 | Definir quién entra y con qué rol | Cliente | Onboarding 3/4 | [ ] |
| C4 | Preparar primeros datos | Onboarding paso 4 | Elegir importar o crear el primero | Cliente | Onboarding 4/4 | [ ] |
| C5 | Confirmar que el onboarding quedó completo | `tenants.onboarding_state` | Verificar dashboard sin checklist pendiente | Fundador | Captura del dashboard | [ ] |

### D. Usuarios, roles y técnicos

| # | Tarea | Producto | Humano | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| D1 | Crear invitaciones | Invitaciones con token y roles | Definir owner/admin/dispatcher/viewer/technician | Fundador + cliente | Lista de invitados | [ ] |
| D2 | Entregar enlaces de invitación | Email en proveedor `console`: **no entrega** | Copiar el enlace y enviarlo por un canal acordado | Fundador | Mensaje enviado | [ ] |
| D3 | Confirmar aceptación del dueño | Aceptación con email coincidente | Verificar que figure en el equipo | Fundador | Captura del equipo | [ ] |
| D4 | Confirmar aceptación de oficina | Ídem | Verificar rol y acceso | Fundador | Captura del equipo | [ ] |
| D5 | Confirmar acceso de al menos un técnico | PWA `/tech` | Probar en el teléfono del técnico | Fundador + técnico | Captura de `/tech` | [ ] |
| D6 | Verificar límites del plan | Límites de usuarios | Explicar qué pasa si se supera | Fundador | Nota en la ficha | [ ] |
| D7 | Confirmar que cada rol completa una tarea | Permisos por rol | Acompañar sin hacer la tarea por ellos | Fundador | Registro de la sesión | [ ] |

**Limitación real:** no hay envío automático de invitaciones. Si el enlace se
pierde, se reenvía a mano.

### E. Importación de clientes

| # | Tarea | Producto | Humano | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| E1 | Recibir la cartera en CSV o XLSX | — | Pedir solo las columnas necesarias | Cliente | Archivo recibido | [ ] |
| E2 | Verificar tamaño | Máximo 500 filas y 2 MB por archivo | Dividir si supera | Fundador | Archivo(s) | [ ] |
| E3 | Ejecutar vista previa | `/imports/customers/preview` | Revisar errores y duplicados con el cliente | Fundador + cliente | Captura de la vista previa | [ ] |
| E4 | Corregir errores | `errors.csv` descargable | El cliente valida los datos | Cliente | `errors.csv` corregido | [ ] |
| E5 | Confirmar importación | `/imports/customers/commit` | Confirmar el total con el cliente | Fundador | Conteo final | [ ] |
| E6 | Verificar que no haya duplicados | Idempotencia por job | Revisar una muestra | Fundador | Captura + conteo | [ ] |

**Alcance:** el importador **solo crea clientes**. No importa órdenes,
presupuestos ni pagos. No pedir datos sensibles.

### F. Primera solicitud y primera orden

| # | Tarea | Producto | Humano | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| F1 | Crear un cliente de prueba o real acotado | Clientes | El cliente decide el dato | Cliente | Ficha creada | [ ] |
| F2 | Crear una solicitud | Solicitudes | Elegir un pedido real o de prueba | Cliente | Solicitud creada | [ ] |
| F3 | Convertir la solicitud en orden | Orden de trabajo | Explicar estados y prioridad | Fundador | Orden creada | [ ] |
| F4 | Asignar técnico | Asignación | Elegir el técnico disponible | Cliente | Orden asignada | [ ] |
| F5 | Agendar la visita | Agenda | Confirmar día y hora | Cliente | Turno creado | [ ] |
| F6 | Completar el circuito | Estados + auditoría | Acompañar sin cargar por el cliente | Fundador + cliente | Orden cerrada | [ ] |

### G. Presupuesto y aprobación

| # | Tarea | Producto | Humano | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| G1 | Crear presupuesto con ítems | Presupuestos | El cliente define conceptos y precios | Cliente | Presupuesto creado | [ ] |
| G2 | Verificar PDF | PDF del presupuesto | Revisar datos de la empresa | Fundador | PDF descargado | [ ] |
| G3 | Compartir enlace público | Enlace con token | Enviarlo por el canal del cliente | Cliente | Enlace probado | [ ] |
| G4 | Aprobar o rechazar | Portal público | Hacerlo desde un dispositivo real | Cliente | Estado del presupuesto | [ ] |
| G5 | Verificar historial de precios | Copia histórica de ítems | Confirmar que el total no cambió | Fundador | Captura | [ ] |

### H. Agenda y operación

| # | Tarea | Producto | Humano | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| H1 | Revisar agenda semanal | Agenda | Confirmar turnos y técnicos | Cliente | Captura | [ ] |
| H2 | Probar cambio de estado de una orden | Transiciones válidas + auditoría | Explicar qué estado usa cada caso | Fundador | Historial de la orden | [ ] |
| H3 | Registrar notas, materiales y fotos | Órdenes / PWA | Cargar solo lo necesario; evitar datos sensibles | Técnico | Orden con adjuntos | [ ] |
| H4 | Verificar uso desde el teléfono | PWA `/tech` | Probar con señal real | Técnico | Captura | [ ] |

### I. Pagos registrados en el producto

| # | Tarea | Producto | Humano | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| I1 | Registrar un pago parcial | Pagos manuales | Confirmar que **no** es un cobro online | Cliente | Pago creado | [ ] |
| I2 | Verificar saldo recalculado | Saldo de la orden | Revisar el cálculo con el cliente | Fundador | Captura | [ ] |
| I3 | Confirmar que no hay débito automático | — | Explicar que el cobro real es aparte | Fundador | Nota en la ficha | [ ] |

**Importante:** el registro de pagos del producto es un registro operativo. El
cobro real, la factura y la conciliación siguen
[`MANUAL_PAYMENT_PROCEDURE.md`](MANUAL_PAYMENT_PROCEDURE.md) y no están
automatizados.

### J. Portal del cliente

| # | Tarea | Producto | Humano | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| J1 | Generar acceso al portal | Portal con enlace | Explicar qué ve el cliente final | Fundador | Acceso generado | [ ] |
| J2 | Verificar resumen, órdenes, turnos, presupuestos y pagos | Portal | Recorrerlo en el celular | Cliente | Captura | [ ] |
| J3 | Confirmar que no se muestran datos de otro tenant | Aislamiento | Revisar con una segunda empresa | Fundador | Captura | [ ] |

### K. Capacitación

| # | Tarea | Producto | Humano | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| K1 | Sesión con dueño/coordinador (30–45 min) | Panel web | Recorrer el circuito completo | Fundador | Registro de sesión | [ ] |
| K2 | Sesión con técnicos (15–30 min) | PWA `/tech` | Trabajo asignado, notas, materiales, fotos | Fundador | Registro de sesión | [ ] |
| K3 | Entregar lista de límites | — | WhatsApp, email, push, GPS, Mercado Pago, facturación, SLA | Fundador | Documento entregado | [ ] |
| K4 | Confirmar que cada rol completa una tarea solo | — | Observar sin intervenir | Fundador | Checklist firmado | [ ] |
| K5 | Dejar un canal de dudas | — | Acordar el canal del piloto | Fundador | Anexo C | [ ] |

### L. Cierre del primer mes

| # | Tarea | Producto | Humano | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| L1 | Reunión semanal 1 | — | Revisar uso y fricciones | Fundador + cliente | Nota fechada | [ ] |
| L2 | Reunión semanal 2 | — | Ídem | Fundador + cliente | Nota fechada | [ ] |
| L3 | Reunión semanal 3 | — | Ídem | Fundador + cliente | Nota fechada | [ ] |
| L4 | Reunión semanal 4 / evaluación | — | Evaluación honesta y disposición a pagar | Fundador + cliente | Acta | [ ] |
| L5 | Exportar datos | Exportación CSV verificada | Confirmar que el cliente recibió el archivo | Fundador | Archivo + acuse | [ ] |
| L6 | Decidir continuidad | — | Plan, precio vigente y condiciones por escrito | Fundador + cliente | Propuesta aceptada o cierre | [ ] |
| L7 | Baja y eliminación | **No implementada** | Acordar procedimiento manual auditado | Fundador | Registro de baja | [ ] |
| L8 | Registrar aprendizajes | — | Clasificar feedback | Fundador | `PRODUCT_FEEDBACK.md` | [ ] |

---

## 4. Criterios de éxito a 30 días

Se acuerdan con el cliente **al inicio**, no al final. Son objetivos de
evaluación, no garantías contractuales.

| Dimensión | Criterio propuesto | Cómo se mide |
|---|---|---|
| Adopción | Dueño + oficina + al menos 1 técnico usan el sistema cada semana | Uso semanal reportado / panel |
| Operación | Al menos 10 órdenes creadas y 5 presupuestos emitidos en el mes | Conteo del tenant |
| Circuito completo | Al menos un circuito solicitud → orden → presupuesto → visita → pago en los primeros 7 días | Orden cerrada |
| Portal | Al menos 1 presupuesto aprobado por el cliente final | Estado del presupuesto |
| Pagos | Pagos registrados y saldo correcto en una muestra | Revisión con el cliente |
| Valor percibido | El responsable diría que le ahorra trabajo o le da control | Entrevista de cierre |
| Disposición a pagar | Expresa un plan y un rango, o un motivo claro de no continuidad | Acta de evaluación |
| Soporte | Ningún S1 sin contener; S2/S3 con respuesta dentro del objetivo | Registro de incidentes |
| Datos | Exportación entregada y baja acordada | Acuse del cliente |

**Umbral de continuidad:** se propone continuar solo si hay uso real, un
problema que el cliente valore y disposición a pagar. Un piloto “sin uso pero
con buena onda” no es un éxito.

---

## 5. Evidencia y registro del piloto

### 5.1 Ficha del piloto

| Campo | Valor |
|---|---|
| Empresa | |
| Contacto y rol | |
| Fecha de acuerdo | |
| Fecha de alta | |
| Fecha de fin prevista | |
| Tenant ID | |
| Plan de prueba | `trialing` |
| Datos cargados (tipo y volumen) | |
| Canal de soporte | |
| Criterios de éxito acordados | |
| Reuniones realizadas | |
| Incidentes | |
| Exportación entregada | |
| Baja / eliminación | |
| Decisión final | |

### 5.2 Evidencia mínima por hito

| Hito | Evidencia aceptable |
|---|---|
| Acuerdo | Documento firmado o aprobación escrita |
| Alta | Captura del panel del tenant + ID |
| Onboarding | Captura de los 4 pasos completos |
| Equipo | Captura con roles y al menos un técnico |
| Importación | Vista previa + conteo final + `errors.csv` |
| Primera orden | Captura de la orden y su historial |
| Presupuesto | PDF + enlace público probado |
| Pago registrado | Captura del pago y saldo |
| Capacitación | Registro de sesión con fecha |
| Evaluación | Acta o correo con decisión |

**No guardar** capturas con datos personales de terceros en el repositorio. Si
se usan como evidencia, se guardan en un espacio privado y se tapan los datos.

---

## 6. Go / No-Go

### Go

- G0–G5 cerradas con evidencia.
- Acuerdo firmado y alcance entendido.
- Canal de soporte probado.
- Datos permitidos definidos.
- Responsable del cliente designado.
- Fecha de la primera sesión agendada.

### No-Go

- Falta revisión legal o acuerdo firmado.
- No hay backup con restauración probada.
- El canal de soporte no funciona.
- El cliente quiere cargar datos sensibles o prohibidos.
- Se pretende cobrar sin circuito manual definido.
- El cliente espera WhatsApp, email, push, GPS, Mercado Pago o SLA.
- No hay una persona del cliente que vaya a usar el sistema.

**Si es No-Go:** se comunica el motivo, se ofrece seguir con demo o esperar, y
se registra la decisión. No se improvisa un piloto “para no perder la venta”.

---

## 7. Huecos conocidos de esta checklist

1. **Nunca se ejecutó con un tenant real.** El alta, la importación y el circuito
   completo están implementados y cubiertos por pruebas, pero no probados de
   punta a punta en producción con un cliente.
2. **No hay eliminación de tenant.** La baja requiere procedimiento manual
   autorizado y auditado.
3. **No hay backup con restauración probada.** No prometer recuperación.
4. **Las invitaciones no se envían por email.** Se copian a mano.
5. **No hay app publicada en Play.** Solo PWA y APK de prueba.
6. **No hay métricas automáticas de uso para el fundador.** El seguimiento es
   manual.
7. **No hay SLA ni canal de soporte formal activo.**
8. **El registro es público.** No hay alta administrativa separada.

---

## 8. Registro de ejecución

Completar solo con datos reales. Mientras no haya un piloto, esta sección queda
vacía.

| Fecha | Ítem | Resultado | Evidencia | Responsable |
|---|---|---|---|---|
| — | — | — | — | — |

**Estado global:** `[ ]` sin ejecutar · `[ ]` en curso · `[ ]` completado ·
`[ ]` cancelado

**Al 2026-11-28:** sin ejecutar. No existe ningún piloto ni tenant real de
prueba en producción.

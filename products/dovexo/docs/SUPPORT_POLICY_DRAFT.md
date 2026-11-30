# Política de soporte de DOVEXO — borrador

**Fecha:** 2026-11-28
**Estado:** **borrador interno. No publicar.** El canal y el buzón están
**pendientes de activación y verificación**.
**Alcance:** soporte de DOVEXO para empresas clientes y pilotos.
**Contexto:** estado general en
[`GO_TO_MARKET/COMMERCIAL_READINESS_2026-11-28.md`](GO_TO_MARKET/COMMERCIAL_READINESS_2026-11-28.md).
**Regla:** este documento no crea un SLA ni un compromiso contractual. Es una
propuesta para que el fundador la apruebe, active el canal y recién después la
publique.

> **Advertencia operativa:** verificado el 2026-11-30, `arvokta.com` no resuelve
> (NXDOMAIN) y no publica MX; `hola@arvokta.com` no puede recibir correo. Se
> retiró de la landing, el footer y las páginas legales. No incluir este correo
> como canal operativo hasta registrar el dominio, crear el buzón y probar un
> envío real con respuesta.

---

## 1. Principios

1. **Honestidad:** se dice qué está disponible y qué no.
2. **Un solo canal visible por etapa:** no abrir cinco canales que nadie mira.
3. **Registro:** todo pedido queda asentado con fecha, empresa y estado.
4. **Sin promesas que no se puedan cumplir:** no hay SLA, no hay guardia 24/7.
5. **Datos mínimos:** no pedir credenciales, datos sensibles ni bases completas
   por el canal de soporte.

---

## 2. Canales propuestos

| Canal | Uso | Estado |
|---|---|---|
| Email `hola@arvokta.com` | Canal principal, asíncrono, con registro | **PENDIENTE DE ACTIVACIÓN Y VERIFICACIÓN** |
| WhatsApp directo con el fundador | Solo durante un piloto y solo si se acordó por escrito | **A definir por piloto** |
| Teléfono | No ofrecido | **No disponible** |
| Chat en la app | No implementado | **No disponible** |
| Mesa de ayuda / ticketing | No implementado | **No disponible** |

**Decisión pendiente:** si el buzón no se activa antes del primer piloto, el
acuerdo de piloto debe fijar un medio alternativo concreto y monitoreado. No se
publica un correo que no funcione.

---

## 3. Horario de atención

**Propuesta, a confirmar por el fundador:**

- Lunes a viernes, de 9:00 a 18:00 (hora de `America/Argentina/Buenos_Aires`).
- Fuera de ese horario no hay atención garantizada.
- Sábados, domingos y feriados: sin atención, salvo un acuerdo especial por
  escrito.

**No hay atención 24/7 ni guardia pasiva.** Si el fundador decide otro horario,
se actualiza este documento antes de publicarlo.

---

## 4. Tiempos objetivo (no son SLA)

Los tiempos son **objetivos internos de buena fe**, no obligaciones
contractuales. No generan derecho a indemnización ni penalidad.

| Severidad | Definición | Ejemplos | Objetivo de primera respuesta | Objetivo de resolución |
|---|---|---|---|---|
| **S1 — Crítico** | El cliente no puede operar y no hay alternativa | Login caído para toda la empresa; API 5xx generalizada; pérdida de acceso a datos | Mismo día hábil, esfuerzo prioritario | Sin compromiso; se informa avance |
| **S2 — Alto** | Una función central está degradada, pero hay workaround | No se pueden crear órdenes; presupuesto no se genera; agenda no carga | Hasta **48 horas hábiles** | Sin compromiso |
| **S3 — Medio** | Error acotado o consulta operativa | Un rol no ve un botón; duda de importación; error en un reporte | Hasta **48 horas hábiles** | Se resuelve o se deriva con explicación |
| **S4 — Bajo** | Mejora, sugerencia o cosmético | Texto, orden de columnas, idea de función | Hasta 5 días hábiles | Se registra; puede no implementarse |

**Regla general:** respuesta objetivo de **48 horas hábiles** para S2 y S3.
S1 se intenta atender el mismo día hábil. **Nada de esto es un SLA.**

---

## 5. Severidades: cómo se asigna

1. El fundador clasifica el pedido al recibirlo.
2. Si hay duda entre dos niveles, se asigna el más alto y se ajusta después.
3. Un pedido S1 repetido o que afecta a varios clientes se trata como incidente
   y se registra aparte.
4. El cliente puede pedir revisión de la severidad; la decisión final es del
   fundador.

---

## 6. Intake: cómo se reporta

**Formato propuesto para el correo:**

- Asunto: `[SOPORTE][S2] Empresa — resumen breve`.
- Cuerpo:
  1. Empresa y persona que reporta.
  2. Qué esperaba que pasara.
  3. Qué pasó realmente.
  4. Cuándo y con qué usuario/rol.
  5. Captura o mensaje de error (sin contraseñas).
  6. Urgencia e impacto operativo.
  7. Workaround intentado.

**No incluir:** contraseñas, tokens, bases de datos completas, datos de salud ni
datos personales innecesarios. Si se necesita un acceso, se coordina por un
medio seguro.

---

## 7. Flujo de atención

1. **Recepción:** se registra el pedido con un identificador interno.
2. **Acuse:** se confirma recepción y severidad asignada.
3. **Diagnóstico:** se reproduce o se pide la información faltante.
4. **Resolución o workaround:** se comunica qué se hizo y qué queda pendiente.
5. **Cierre:** se confirma con el cliente y se registra la causa.
6. **Aprendizaje:** si el problema se repite, se agrega a
   `docs/KNOWN_ISSUES.md` o al backlog.

---

## 8. Escalamiento

| Situación | A quién | Acción |
|---|---|---|
| Error de producto | Fundador / agente técnico | Reproducir, registrar, corregir |
| Infraestructura (Vercel, Neon) | Fundador | Revisar estado del proveedor y comunicar |
| Incidente de seguridad o acceso | Fundador | Contener, rotar credenciales, evaluar notificación |
| Tema legal o de datos personales | Abogado | Derivar sin prometer plazos |
| Cobro o facturación | Fundador + contador | Derivar; no improvisar |
| Pedido fuera de alcance | Fundador | Explicar y registrar como no incluido |

**No hay escalamiento a un equipo de guardia** porque no existe. El fundador es
el único punto de escalamiento.

---

## 9. Registro de pedidos

Mientras no exista una herramienta, se propone una planilla privada (fuera del
repositorio) con estos campos:

| Campo | Ejemplo |
|---|---|
| ID | `SUP-2026-0001` |
| Fecha y hora | |
| Empresa | |
| Reporta | |
| Canal | email / WhatsApp |
| Severidad | S1–S4 |
| Resumen | |
| Estado | abierto / en curso / esperando cliente / cerrado |
| Responsable | |
| Primera respuesta | |
| Resolución | |
| Causa | |
| Ítem relacionado | issue o backlog |

**No crear datos reales en el repositorio.** Si se necesita persistencia, se
define una herramienta y una política de retención antes.

---

## 10. Comunicación

- Se responde en el mismo hilo, sin cambiar de canal salvo acuerdo.
- Se informa el estado aunque no haya solución.
- No se prometen fechas de implementación de funciones nuevas.
- No se comparte información de otros clientes.
- Las comunicaciones con datos personales se guardan solo el tiempo necesario.

---

## 11. Fuera de alcance

- Desarrollo a medida.
- Carga masiva de datos por parte de ARVOKTA (la importación la hace el cliente
  con acompañamiento).
- Capacitación ilimitada.
- Integraciones no implementadas (WhatsApp, email saliente, Mercado Pago,
  facturación fiscal).
- Asesoramiento contable, fiscal o legal.
- Soporte en el domicilio del cliente.
- Recuperación de datos que no esté respaldada: **hoy no hay restauración
  probada**.

---

## 12. Limitaciones reales de esta etapa

- Una sola persona atiende el soporte.
- Infraestructura en planes Free (Vercel Hobby, Neon Free): cold starts y
  límites.
- Sin monitoreo de errores ni página de estado.
- Sin email transaccional: las notificaciones son in-app y los enlaces se copian
  a mano.
- Sin backup verificado: no se puede prometer recuperación.
- Sin herramienta de tickets.
- Sin atención en feriados ni fines de semana.

Estas limitaciones se explican al cliente antes del piloto, no después de un
incidente.

---

## 13. Checklist para activar el canal

- [ ] Crear el buzón `hola@arvokta.com` (o el que el fundador defina).
- [ ] Configurar SPF, DKIM y DMARC del dominio.
- [ ] Enviar un correo de prueba desde una cuenta externa y confirmar recepción.
- [ ] Responder ese correo y confirmar que llega.
- [ ] Definir quién monitorea y en qué horario.
- [ ] Configurar una alerta o recordatorio diario para revisar el buzón.
- [ ] Actualizar `apps/web/src/lib/brand.ts` y la landing solo cuando funcione.
- [ ] Revisar que `/privacy` y `/terms` mencionen el canal correcto.
- [ ] Registrar el primer pedido real y medir el tiempo de respuesta.
- [ ] Recién entonces publicar esta política (sin la marca de borrador).

---

## 14. Decisiones pendientes del fundador

1. Buzón definitivo y proveedor de correo.
2. Horario real de atención.
3. Si el WhatsApp del fundador se ofrece en pilotos y con qué número.
4. Si se adopta una herramienta de tickets o una planilla.
5. Quién atiende cuando el fundador no está.
6. Qué se comunica en caso de incidente y por qué canal.
7. Política de retención de conversaciones de soporte (requiere abogado).

Hasta que estas decisiones estén tomadas, este documento **no se publica** y no
se promete soporte formal en ninguna propuesta.

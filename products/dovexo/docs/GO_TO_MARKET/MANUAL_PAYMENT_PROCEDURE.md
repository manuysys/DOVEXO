# Procedimiento de cobro manual de pilotos — DOVEXO

**Fecha:** 2026-11-28
**Estado:** **borrador operativo. No ejecutado.** No hay cobros, clientes pagos
ni circuito probado. Requiere revisión del contador y del abogado antes de
usarse con un cliente real.
**Alcance:** cobro manual de un piloto o de la continuidad de un piloto, por
transferencia o factura. **No** implementa cobro automático, débito, tarjeta,
Mercado Pago ni facturación electrónica dentro del producto.
**Regla:** este documento **no inventa** datos bancarios, precios nuevos,
descuentos ni obligaciones fiscales. Los campos que dependen de ARVOKTA o del
contador quedan como `[A COMPLETAR]`.

**Documentos relacionados:**

- [`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md) —
  P0-01 (precios), P0-02 (legal), P0-03 (soporte), P0-04 (backups), P0-07
  (cobro manual).
- [`PILOT_AGREEMENT_DRAFT.md`](PILOT_AGREEMENT_DRAFT.md) — condiciones del
  piloto y contrato posterior.
- [`PILOT_PROGRAM.md`](PILOT_PROGRAM.md) — piloto sin costo y conversión.
- [`PRICING_VALIDATION.md`](PRICING_VALIDATION.md) — precios y validación.
- [`PRICING_MIGRATION_PREFLIGHT.md`](PRICING_MIGRATION_PREFLIGHT.md) —
  discrepancia landing/API.
- [`ACTIVATION_CHECKLIST.md`](ACTIVATION_CHECKLIST.md) — alta del piloto.
- [`../SUPPORT_POLICY_DRAFT.md`](../SUPPORT_POLICY_DRAFT.md) — soporte.

---

## 1. Principios

1. **Nada se cobra sin condiciones por escrito.** Plan, precio, período, qué
   incluye y qué no, aceptados por el cliente antes de transferir.
2. **Nada se cobra sin P0 cerrados.** Legal, soporte, backups y precios
   coherentes son condición previa. Ver §2.
3. **Un pago no se declara recibido hasta conciliarlo.** Una promesa, un
   comprobante dudoso o un “ya transferí” no es un pago.
4. **El producto no cobra.** DOVEXO registra pagos de órdenes; no procesa el
   cobro de la suscripción. El cobro del piloto/plan es manual y externo.
5. **No inventar datos.** CBU, alias, CUIT, razón social, condición fiscal y
   numeración de comprobantes los define ARVOKTA con su contador.
6. **Trazabilidad mínima.** Cada cobro tiene condición, comprobante, fecha,
   importe, referencia y conciliación.

---

## 2. Puertas previas al primer cobro

| Puerta | Condición | Estado al 2026-11-28 |
|---|---|---|
| Legal | Privacidad y términos revisados; contrato de servicio disponible | **BLOQUEADA** |
| Soporte | Canal activo y monitoreado | **BLOQUEADA** |
| Backups | Backup real y restauración probada | **BLOQUEADA** |
| Precios y cupos | Precios oficiales alineados; cupos v2 en la base | **BLOQUEADA** (migración pendiente) |
| Acuerdo | Condiciones de cobro aceptadas por escrito | **PENDIENTE** |
| Contable | Circuito de comprobante y facturación definido | **PENDIENTE** |

**Mientras estas puertas estén abiertas:** se puede hacer demo y piloto sin
costo, pero **no** cobrar. Ver
[`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md) §5.

---

## 3. Precios de referencia

### 3.1 Precios oficiales (API y base)

| Plan | Precio mensual de referencia |
|---|---|
| Starter | ARS **29.900** |
| Professional | ARS **59.900** |
| Business | ARS **99.900** |

Estos son los precios oficiales y coinciden con la landing, `/settings/billing` y
la respuesta de `/api/v1/plans` en producción. **La base conserva cupos viejos y
`ai_monthly_tokens`**: las migraciones `ad1d19f0512b` → `f3a7c1d9e5b2` no están
aplicadas en Neon. Es una divergencia de **cupos**, no de precios (C-01).

**Regla:** no emitir una propuesta ni un comprobante hasta que P0-01 esté
cerrado y la base tenga los cupos v2. Si se debe conversar un precio antes, se
aclara por escrito que la migración de cupos/tokens está pendiente.

### 3.2 Condición comercial de un piloto

Un piloto puede tener una **condición comercial explícita** aprobada por el
fundador (por ejemplo, continuidad con un plan y un precio acordado). Esa
condición:

- se escribe en la propuesta y en el acuerdo;
- identifica plan, precio, período y qué incluye;
- no se presenta como precio de lista si no lo es;
- **no se inventa**: no hay descuentos, becas ni promociones aprobadas al
  2026-11-28.

**Prohibido:** “te hago un 30%” sin aprobación escrita, precios “a convenir”
sin contrato, o cobrar un plan distinto al que el cliente cree que contrató.

---

## 4. Medios de pago

| Medio | Estado | Observación |
|---|---|---|
| Transferencia bancaria | **A definir por el fundador** | No hay CBU/alias registrado en este documento |
| Factura + transferencia | **A definir con el contador** | Requiere condición fiscal y comprobante |
| Efectivo | **No recomendado** | Dificulta trazabilidad y conciliación |
| Mercado Pago / link de pago | **No implementado** | No prometerlo |
| Débito automático / tarjeta | **No implementado** | No prometerlo |

### 4.1 Datos que debe definir ARVOKTA

Completar **fuera de este repositorio**, en el circuito administrativo privado:

| Dato | Valor |
|---|---|
| Razón social | `[A COMPLETAR]` |
| CUIT | `[A COMPLETAR]` |
| Condición fiscal | `[A COMPLETAR CON CONTADOR]` |
| Domicilio fiscal | `[A COMPLETAR]` |
| CBU / alias | `[A COMPLETAR]` |
| Titular de la cuenta | `[A COMPLETAR]` |
| Correo para comprobantes | `[A COMPLETAR]` |
| Responsable de conciliación | `[A COMPLETAR]` |

**No pegar estos datos en el repositorio** si incluyen información bancaria o
fiscal sensible. Se comparten con el cliente por el canal acordado.

---

## 5. Flujo de cobro

### Paso 1 — Condición comercial

- Se define el plan y el precio vigente.
- Se escribe qué incluye: usuarios, técnicos, órdenes, módulos, soporte.
- Se define desde cuándo se cobra y por qué período.
- Se aclara que no hay cobro automático ni renovación silenciosa.
- Se envía al cliente para aceptación escrita (correo o documento).

**Salida:** aceptación registrada. Sin aceptación no se emite comprobante.

### Paso 2 — Comprobante

- El contador define el comprobante correcto (factura, recibo u otro).
- Se emite **fuera del producto**.
- Se registra número, fecha, importe, condición fiscal y período.
- Se envía al cliente por el canal acordado.

**No afirmar** que DOVEXO emite factura electrónica: no lo hace.

### Paso 3 — Pago

- El cliente transfiere al medio definido en §4.
- Se le pide que envíe el comprobante de la transferencia.
- Se registra la fecha, el importe y la referencia.

### Paso 4 — Verificación

- Se confirma en el homebanking que el importe y la referencia coinciden.
- Se verifica el titular si corresponde.
- Si el importe no coincide, se registra la diferencia y se comunica antes de
  activar nada.

### Paso 5 — Conciliación

- Se marca el cobro como `reconciled`.
- Se asocia al cliente, plan y período.
- Se guarda el comprobante en el espacio privado.
- Se actualiza el estado del cliente.

### Paso 6 — Activación

- Se confirma por escrito al cliente que el pago se recibió.
- Se explica qué cambia en su cuenta (plan, límites, período).
- **La activación en el producto es manual** hasta que exista un circuito
  administrativo definido. No hay endpoint de cobro verificado.
- Si el cambio de plan no se puede hacer desde el producto, se registra como
  pendiente y se resuelve por el procedimiento que defina el fundador.

### Paso 7 — Cierre administrativo

- Se archiva comprobante, aceptación y conciliación.
- Se actualiza la planilla de cobros (fuera del repositorio).
- Se revisa el estado de la suscripción en el producto.
- Se agenda el próximo período o se registra la baja.

---

## 6. Datos a registrar

| Campo | Obligatorio | Nota |
|---|---|---|
| ID de cobro | Sí | `PAY-2026-0001` |
| Empresa / cliente | Sí | Razón social o nombre comercial |
| Contacto | Sí | Quién aceptó y quién pagó |
| Plan | Sí | Starter / Professional / Business |
| Precio y moneda | Sí | ARS; importe exacto |
| Período | Sí | Desde / hasta |
| Condición aceptada | Sí | Fecha y medio de aceptación |
| Comprobante | Sí | Tipo, número y fecha |
| Medio de pago | Sí | Transferencia u otro definido |
| Fecha de pago | Sí | La del movimiento, no la del aviso |
| Importe recibido | Sí | Debe coincidir con lo facturado |
| Referencia | Sí | Número de operación o comprobante |
| Estado | Sí | Ver §7 |
| Conciliado por | Sí | Responsable |
| Fecha de conciliación | Sí | |
| Observaciones | No | Sin datos sensibles innecesarios |

**No guardar** números completos de tarjeta, claves bancarias ni tokens. No se
necesitan para una transferencia.

---

## 7. Estados del cobro

| Estado | Significado | Acción |
|---|---|---|
| `draft` | Condición en preparación | No enviar todavía |
| `sent` | Propuesta enviada | Esperar aceptación |
| `accepted` | Cliente aceptó por escrito | Emitir comprobante |
| `invoiced` | Comprobante emitido | Esperar pago |
| `payment_reported` | Cliente avisó que pagó | Verificar, no activar |
| `proof_received` | Comprobante recibido | Verificar en el banco |
| `reconciled` | Pago verificado y asociado | Activar / confirmar |
| `paid` | Cobro cerrado y registrado | Archivar |
| `overdue` | Venció el plazo sin pago | Reclamar según §9 |
| `cancelled` | Se canceló antes de cobrar | Registrar motivo |
| `refunded` | Se devolvió el dinero | Registrar motivo y comprobante |

**Regla:** `payment_reported` **no** es `paid`. La activación espera
`reconciled`.

---

## 8. Conciliación

### 8.1 Cuándo

- **Diaria:** revisar movimientos y comprobantes recibidos.
- **Semanal:** cerrar la planilla y comparar con los estados del producto.
- **Mensual:** revisar con el contador antes de emitir el siguiente
  comprobante.

### 8.2 Cómo

1. Comparar importe, fecha y referencia.
2. Verificar el titular si el medio lo permite.
3. Asociar el pago a un solo cliente y período.
4. Si hay diferencia:
   - pago de menos: registrar saldo y comunicar;
   - pago de más: registrar a favor y consultar al contador antes de imputarlo;
   - pago duplicado: devolver o imputar al período siguiente con acuerdo
     escrito;
   - pago de otra empresa: no imputar sin confirmación.
5. Guardar evidencia en el espacio privado.

### 8.3 Errores que no se corrigen “a ojo”

- Transferencias sin referencia.
- Importes que no coinciden con el comprobante.
- Pagos de terceros distintos del cliente.
- Comprobantes editados o capturas sin datos verificables.

En todos esos casos: no activar, consultar y registrar.

---

## 9. Comunicación

### 9.1 Propuesta de continuidad (borrador)

> [NOMBRE], terminamos el piloto. Si querés continuar, la condición es el plan
> [PLAN] a ARS [PRECIO] por mes, desde el [FECHA], con [límites]. No hay débito
> automático: te paso los datos para transferir y el comprobante. Cualquier
> cambio de plan o baja se coordina por escrito.

**No completar** `[PRECIO]` con un valor distinto al vigente sin aprobación
escrita del fundador.

### 9.2 Acuse de pago

> Recibimos tu transferencia de ARS [IMPORTE] del [FECHA], referencia
> [REFERENCIA]. Queda registrada para el período [PERÍODO]. Te adjuntamos el
> comprobante.

Solo se envía después de conciliar.

### 9.3 Pago no identificado

> Vimos un movimiento de ARS [IMPORTE] del [FECHA] que no pudimos asociar.
> ¿Nos confirmás desde qué cuenta y a qué período corresponde? No activamos nada
> hasta verificarlo.

### 9.4 Pago vencido

> [NOMBRE], el período [PERÍODO] venció el [FECHA] y no registramos el pago.
> ¿Podés confirmarnos si lo hiciste o si preferís otro medio? Si no continuás,
> avisame y coordinamos la baja.

**Tono:** directo, sin amenazas ni lenguaje legal improvisado. Los reclamos de
deuda escalan al fundador y al contador.

---

## 10. Limitaciones reales

1. **No hay cobro automático.** Todo es manual.
2. **No hay Mercado Pago ni link de pago.**
3. **No hay facturación electrónica en el producto.** El comprobante se emite
   fuera.
4. **No hay endpoint de cobro verificado en producción.** No afirmarlo.
5. **No hay conciliación automática.** Se hace a mano.
6. **No hay portal de facturas para el cliente.**
7. **No hay período de gracia ni política de mora definida.** Requiere decisión
   del fundador y del contador.
8. **No hay devoluciones automatizadas.** Se resuelven manualmente.
9. **No hay historial de cobros dentro del producto** más allá de los pagos de
   órdenes.

Estas limitaciones se explican antes de cobrar, no después.

---

## 11. Revisión contable y legal

Antes del primer cobro, el contador y el abogado deben definir:

- [ ] Razón social, CUIT, condición fiscal y domicilio.
- [ ] Tipo de comprobante y mecanismo de emisión.
- [ ] Tratamiento de IVA y percepciones, si corresponde.
- [ ] Moneda, tipo de cambio y redondeo (hoy ARS).
- [ ] Condiciones de pago, vencimiento y mora.
- [ ] Política de devoluciones y cancelaciones.
- [ ] Contrato de servicio para la continuidad posterior al piloto.
- [ ] Retención de comprobantes y plazos legales.
- [ ] Tratamiento de datos del cliente en el circuito de cobro.
- [ ] Quién puede emitir, cobrar y conciliar.

**No asumir** régimen fiscal, alícuota, obligación de facturar ni jurisdicción.
No copiar condiciones de otro país ni de otro producto.

---

## 12. Checklist mínimo antes de cobrar

- [ ] P0 legal, soporte, backups y precios cerrados.
- [ ] Plan, precio y período aceptados por escrito.
- [ ] Comprobante definido con el contador.
- [ ] Medio de pago y titular definidos.
- [ ] Responsable de conciliación asignado.
- [ ] Planilla privada de cobros creada.
- [ ] Circuito de activación manual documentado.
- [ ] Texto de acuse y de reclamo aprobado.
- [ ] Cliente informado de que no hay débito automático.
- [ ] Evidencia archivada en un espacio privado.

**Estado al 2026-11-28:** ninguno de estos ítems está ejecutado con un cliente
real.

---

## 13. Qué no hacer

1. Cobrar antes de cerrar legal, soporte y backups.
2. Dar un CBU o alias que no esté confirmado por el fundador.
3. Inventar un descuento o un precio “especial”.
4. Declarar un pago recibido sin verlo en el banco.
5. Activar un plan sin comprobante ni conciliación.
6. Prometer factura electrónica, Mercado Pago o débito automático.
7. Guardar datos bancarios o de tarjetas en el repositorio.
8. Mezclar el cobro de la suscripción con los pagos de órdenes del cliente.
9. Emitir una factura sin revisión del contador.
10. Usar un comprobante de otro cliente como respaldo.

---

## 14. Registro de cobros (plantilla vacía)

Completar solo con datos reales. Mientras no haya cobros, queda vacía.

| ID | Empresa | Plan | Precio | Período | Aceptación | Comprobante | Pago | Estado | Conciliado |
|---|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — | — |

---

## 15. Revisión

Este procedimiento se revisa cuando:

- se cierre P0-01 o P0-07;
- el contador defina el circuito de comprobantes;
- se habilite un medio de pago;
- exista el primer cobro real.

**Al 2026-11-28:** borrador sin ejecución, sin datos bancarios y sin clientes
pagos.

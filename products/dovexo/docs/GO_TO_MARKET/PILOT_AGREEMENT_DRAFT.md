# Acuerdo de piloto de DOVEXO — borrador

> **BORRADOR PARA REVISIÓN DE ABOGADO. SIN VALIDEZ. NO FIRMAR.**
>
> Este documento no es un contrato, no crea obligaciones y no debe enviarse a un
> cliente para firma. Fue preparado para que un abogado lo revise, complete los
> datos faltantes y defina el mecanismo de firma. No inventar razón social,
> CUIT, domicilio ni jurisdicción: los campos vacíos deben completarse con
> información real y verificada.

**Versión:** 0.1 — 2026-11-28
**Partes:** ARVOKTA / DOVEXO y la empresa participante (a completar).
**Duración prevista:** 30 días.
**Costo previsto:** sin costo durante el piloto.

---

## 1. Partes

**Prestador:** [RAZÓN SOCIAL A COMPLETAR], CUIT [A COMPLETAR], con domicilio en
[A COMPLETAR], en adelante “ARVOKTA” o “el Prestador”.

**Participante:** [RAZÓN SOCIAL A COMPLETAR], CUIT [A COMPLETAR], con domicilio
en [A COMPLETAR], representada por [NOMBRE Y CARGO A COMPLETAR], en adelante
“el Cliente” o “la Empresa”.

**Contacto del Prestador:** [A COMPLETAR — no usar `hola@arvokta.com` hasta que
el buzón esté activo y verificado].

**Contacto del Cliente:** [A COMPLETAR].

---

## 2. Antecedentes

1. ARVOKTA desarrolla DOVEXO, una plataforma SaaS de gestión para empresas de
   servicios técnicos.
2. DOVEXO se encuentra en etapa temprana. Algunas funciones están implementadas
   y otras no; el Anexo A detalla el alcance real.
3. El Cliente acepta participar de un piloto voluntario para evaluar el
   producto en su operación.
4. Las partes reconocen que el piloto no es una compra, no genera exclusividad
   y no obliga a contratar el servicio al finalizar.

---

## 3. Objeto y alcance

ARVOKTA otorga al Cliente acceso de evaluación a DOVEXO durante **30 días
corridos** desde la fecha de alta, con el alcance del Anexo A.

**Incluye:**

- Alta de la empresa y del usuario dueño.
- Onboarding asistido de cuatro pasos.
- Invitaciones al equipo según los límites del plan de prueba.
- Importación inicial de clientes desde CSV o XLSX (hasta 500 filas y 2 MB por
  archivo).
- Capacitación inicial para el dueño/coordinador y los técnicos.
- Uso de los módulos marcados como disponibles en el Anexo A.
- Exportación CSV de clientes, órdenes, presupuestos y pagos.
- Acompañamiento del fundador y una reunión semanal de seguimiento.

**No incluye:**

- WhatsApp con credenciales reales, envío de emails transaccionales, push,
  Mercado Pago, cobro automático, facturación fiscal ni GPS.
- Desarrollo a medida, integraciones no listadas, carga masiva de datos por
  parte de ARVOKTA ni soporte en el domicilio del Cliente.
- Disponibilidad garantizada, SLA, atención 24/7 ni recuperación de datos
  garantizada.

---

## 4. Precio

1. El piloto es **sin costo**.
2. Los precios de referencia de los planes son, a la fecha de este borrador:
   Starter ARS **29.900**, Professional ARS **59.900** y Business ARS
   **99.900** por mes. Estos valores pueden cambiar y no generan derecho
   adquirido.
3. Los cupos de referencia son: Starter 1 usuario de oficina, 1 técnico y 100
   órdenes nuevas por mes; Professional 3, 5 y 1.000; Business 5, 20 y 10.000.
   El asistente de IA está incluido en los tres planes, **sin tokens por plan**;
   tiene un límite mensual global por empresa que puede pausarlo. La base de
   producción puede conservar cupos y tokens anteriores hasta que se apliquen
   las migraciones pendientes; ningún cupo de este borrador constituye una
   garantía si no está reflejado en el plan activo.
4. **No se realiza ningún cobro automático.** No hay débito, tarjeta ni
   Mercado Pago configurado.
5. Si al finalizar el piloto las partes deciden continuar, deberán firmar un
   contrato de servicio separado con plan, precio, forma de pago, facturación y
   plazo. La continuidad no se presume por el uso.
6. El Cliente no paga por el piloto ni por la evaluación. Cualquier costo de
   conectividad, dispositivos o servicios de terceros corre por su cuenta.

---

## 5. Datos y privacidad

1. El Cliente es responsable de los datos que carga. ARVOKTA los trata para
   prestar el servicio, con las instrucciones del Cliente.
2. **Datos permitidos durante el piloto:** datos de contacto y operativos
   necesarios para probar el sistema. Se recomienda usar una muestra acotada o
   datos de prueba hasta que estén cerrados la revisión legal y el backup con
   restauración.
3. **Datos prohibidos:** datos sensibles (salud, origen étnico, opiniones
   políticas, convicciones religiosas, afiliación sindical, vida sexual),
   datos de menores sin base legal, credenciales de terceros y datos de pago
   completos.
4. El Cliente declara que tiene derecho a cargar los datos y que informó a sus
   titulares cuando corresponda.
5. ARVOKTA aplica medidas técnicas y organizativas razonables, pero el piloto
   corre sobre planes Free de Vercel y Neon, sin SLA.
6. **Backups:** el Prestador no garantiza recuperación. Al 2026-11-28 no hay
   una restauración probada. Esta limitación se informa expresamente.
7. **Eliminación:** al finalizar, el Cliente puede solicitar la exportación y
   la eliminación de sus datos. La eliminación de un tenant **no está
   implementada** al 2026-11-28; hasta que exista, se acuerda un procedimiento
   manual por escrito.
8. El tratamiento de datos se completará con un anexo de encargo de tratamiento
   revisado por abogado. Sin ese anexo, el piloto no debe cargar datos reales.

---

## 6. Soporte

1. El canal de soporte del piloto se acuerda por escrito en el Anexo C.
2. **No hay SLA.** El objetivo de respuesta es de hasta **48 horas hábiles**
   para problemas de severidad media o alta, sujeto a disponibilidad del
   fundador.
3. No hay atención 24/7, teléfono, guardia pasiva ni página de estado.
4. Los pedidos se registran con fecha, empresa, severidad y estado.
5. El Cliente debe reportar por el canal acordado, sin incluir contraseñas,
   tokens ni datos sensibles innecesarios.

---

## 7. Disponibilidad

1. El servicio se presta “tal como está” durante el piloto.
2. La infraestructura usa planes Free y puede tener cold starts, límites de uso,
   mantenimiento y caídas.
3. ARVOKTA no garantiza disponibilidad, latencia, continuidad ni recuperación.
4. ARVOKTA puede suspender el acceso para mantenimiento o por seguridad,
   informando cuando sea posible.
5. El Cliente acepta que el producto cambia durante el piloto y que puede haber
   funciones incompletas.

---

## 8. Obligaciones del Cliente

1. Designar un responsable interno y un usuario dueño.
2. Usar el sistema conforme a la ley y a este acuerdo.
3. No compartir credenciales ni permitir accesos no autorizados.
4. No cargar datos prohibidos ni datos de terceros sin base legal.
5. Validar la información que carga y los resultados que obtiene.
6. Participar de las reuniones de seguimiento y dar feedback honesto.
7. Reportar incidentes de seguridad de inmediato.
8. No realizar pruebas de carga, escaneos ni intentos de intrusión sin
   autorización escrita.
9. Exportar sus datos antes del cierre si los necesita.

---

## 9. Obligaciones de ARVOKTA

1. Proveer acceso a los módulos del Anexo A.
2. Acompañar el alta, la configuración, la importación y la capacitación.
3. Atender los pedidos por el canal acordado, con los tiempos objetivo del
   punto 6.
4. Aplicar medidas razonables de seguridad y mantener la confidencialidad.
5. Informar cambios relevantes que afecten el uso.
6. Entregar la exportación CSV al cierre.
7. No usar datos del Cliente para marketing sin autorización expresa.
8. No afirmar que el servicio cumple normativa que no fue revisada por abogado.

---

## 10. Confidencialidad

1. Cada parte mantiene en reserva la información confidencial de la otra.
2. No se considera confidencial la información pública, la que la parte ya
   tenía o la que debe revelarse por ley.
3. La obligación sobrevive al acuerdo por [PLAZO A DEFINIR POR ABOGADO].
4. ARVOKTA puede mencionar que el Cliente participó de un piloto solo con
   autorización escrita.

---

## 11. Propiedad intelectual

1. El software, la marca, la documentación y los materiales de DOVEXO son de
   ARVOKTA o de sus licenciantes.
2. El Cliente conserva la titularidad de sus datos y de su información.
3. ARVOKTA recibe una licencia limitada para tratar los datos del Cliente con
   el único fin de prestar el servicio.
4. El feedback puede ser usado por ARVOKTA para mejorar el producto, sin
   identificar al Cliente ni revelar datos confidenciales.
5. No se cede ningún derecho de propiedad intelectual por este acuerdo.

---

## 12. Responsabilidad

1. El piloto es gratuito y experimental. ARVOKTA no responde por lucro cesante,
   pérdida de oportunidad ni daños indirectos, en la medida permitida por la
   ley.
2. ARVOKTA no responde por datos que el Cliente no haya exportado antes del
   cierre.
3. Nada en este acuerdo limita derechos irrenunciables del Cliente ni la
   responsabilidad por dolo o culpa grave.
4. [LÍMITE DE RESPONSABILIDAD A DEFINIR POR ABOGADO, si corresponde].

---

## 13. Plazo y terminación

1. El piloto dura 30 días desde el alta, salvo acuerdo escrito de extensión.
2. Cualquiera de las partes puede terminarlo antes con aviso escrito de
   [PLAZO A DEFINIR] días.
3. ARVOKTA puede suspender el acceso de inmediato ante un incidente de
   seguridad, uso ilegal o incumplimiento grave.
4. Al terminar, se aplica el procedimiento de salida del punto 14.

---

## 14. Salida

1. ARVOKTA entrega la exportación CSV de clientes, órdenes, presupuestos y
   pagos.
2. El Cliente confirma la recepción y solicita por escrito la eliminación de
   los datos.
3. ARVOKTA revoca los accesos y devuelve o destruye credenciales.
4. La eliminación del tenant se realiza según el procedimiento vigente. Al
   2026-11-28 ese procedimiento **no está implementado**; se acuerda por
   escrito en el Anexo C.
5. ARVOKTA conserva lo que exija una obligación legal o contable, informando el
   plazo.

---

## 15. Ley aplicable y jurisdicción

[COMPLETAR CON ABOGADO. No inventar jurisdicción. La landing actual dice que la
jurisdicción está pendiente de definición.]

---

## 16. Notificaciones

Las notificaciones se envían a los contactos del punto 1 por el canal acordado
en el Anexo C. [COMPLETAR mecanismo y domicilio electrónico con abogado.]

---

## 17. Firma

**No incluir firma en este borrador.** La versión final debe definir:

- Mecanismo de firma aceptado (electrónica o digital).
- Quién firma por cada parte y con qué acreditación.
- Cantidad de ejemplares y forma de entrega.
- Fecha de vigencia.

Hasta que el abogado lo revise y el fundador lo apruebe, este documento **no se
firma ni se envía como obligatorio**.

---

## Anexo A — Alcance funcional del piloto

| Función | Estado al 2026-11-28 |
|---|---|
| Clientes, solicitudes y órdenes | Disponible |
| Presupuestos con PDF y enlace público | Disponible |
| Agenda y asignación de técnicos | Disponible |
| Pagos y saldo | Disponible |
| Panel y dashboard | Disponible |
| PWA para técnicos (`/tech`) | Disponible |
| App Android | Build firmado; **no publicada en Play** |
| Portal del cliente | Disponible con enlace |
| Invitaciones de equipo | Disponible; el email se copia a mano |
| Importación CSV/XLSX | Disponible, 500 filas / 2 MB por archivo |
| Exportación CSV | Disponible y verificada |
| Onboarding de cuatro pasos | Disponible |
| Asistente de IA | Disponible con límite mensual global, sin tokens por plan; puede pausarse |
| Automatizaciones | Disponibles; notificaciones in-app |
| WhatsApp real | **No disponible** |
| Email transaccional | **No disponible** |
| Push | **No probado en dispositivo** |
| Mercado Pago / cobro automático | **No disponible** |
| Facturación fiscal | **No disponible** |
| GPS | **No disponible** |
| Eliminación de tenant | **No disponible** |

---

## Anexo B — Categorías de datos del piloto

| Categoría | ¿Se usa? | Observación |
|---|---|---|
| Datos de contacto de clientes | Sí | Mínimos necesarios |
| Direcciones | Sí | Para visitas técnicas |
| Órdenes y presupuestos | Sí | Operación |
| Pagos | Sí | Registro interno, no cobro online |
| Fotos de trabajos | Sí | Evaluar si se cargan datos sensibles |
| Datos de salud | **No** | Prohibido |
| Datos de menores | **No** | Prohibido sin base legal |
| Credenciales de terceros | **No** | Prohibido |
| Datos de tarjetas | **No** | Prohibido |

---

## Anexo C — Acuerdos operativos del piloto

| Tema | Acuerdo |
|---|---|
| Canal de soporte | [COMPLETAR Y VERIFICAR QUE FUNCIONE] |
| Horario de atención | [COMPLETAR] |
| Responsable del Cliente | [COMPLETAR] |
| Reunión semanal | [DÍA Y HORA] |
| Datos permitidos | [COMPLETAR] |
| Exportación al cierre | [SÍ/NO, formato] |
| Eliminación al cierre | [PROCEDIMIENTO A COMPLETAR] |
| Extensión | [A COMPLETAR] |

---

## Advertencia final

Este borrador fue escrito para ordenar la conversación, no para cerrar un
acuerdo. **No tiene validez legal, no fue revisado por abogado y no debe
firmarse.** Cualquier afirmación sobre cumplimiento normativo, backups,
disponibilidad o soporte debe ser revisada y aprobada antes de llegar a un
cliente. Estado de los bloqueos en
[`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md).

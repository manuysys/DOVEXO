# Brief para asesor legal — DOVEXO / ARVOKTA

**Fecha:** 2026-11-28
**Para:** abogado/a con práctica en protección de datos personales, contratos
comerciales y defensa del consumidor en Argentina.
**Estado:** documento de trabajo. **No es asesoramiento legal.** Las referencias
normativas fueron contrastadas con fuentes oficiales el 2026-11-28, pero su
aplicación al caso debe ser analizada por un profesional matriculado.

> **Uso:** este brief ordena los hechos y las preguntas. No reemplaza una
> consulta legal. No se debe publicar ni citar como opinión jurídica.

---

## 1. Qué es DOVEXO

DOVEXO es un SaaS B2B de gestión para empresas de servicios técnicos
(instalación, mantenimiento y reparación) en Argentina. Permite administrar
clientes, solicitudes, órdenes de trabajo, presupuestos, agenda, técnicos,
pagos, automatizaciones, un portal de clientes y un asistente de IA.

- **Mercado:** Argentina. **Moneda:** ARS. **Zona horaria:**
  `America/Argentina/Buenos_Aires`.
- **Modelo:** suscripción mensual por empresa (tenant), con tres planes.
- **Etapa:** preventa. **No hay clientes pagos** al 2026-11-28.
- **Infraestructura:** Vercel (frontend y API), Neon PostgreSQL (región `gru1`,
  plan Free) y GitHub Actions para backups. IA con Groq en producción.

---

## 2. Datos que el repositorio NO tiene confirmados

No inventar ni completar estos datos sin confirmación del fundador:

| Dato | Estado |
|---|---|
| Razón social | **No consta** en el repositorio |
| CUIT | **No consta** |
| Domicilio legal | **No consta** |
| Tipo societario | **No consta** |
| Dominio propio | **Pendiente** (`brand.ts` declara `domain: null`) |
| Región exacta de Vercel | **No documentada**; Neon figura en `gru1` |
| Plazos de retención | **No definidos** |
| Buzón de soporte activo | **No verificado** |
| Encargado/responsable de tratamiento | **A definir** |

“ARVOKTA” es el nombre usado en el repositorio; no se debe asumir que sea la
razón social ni que exista una sociedad constituida.

---

## 3. Mapa de tratamiento de datos

| Categoría | Ejemplos | Dónde vive | Para qué |
|---|---|---|---|
| Cuenta y usuarios | Nombre, email, hash de contraseña (Argon2id), rol | PostgreSQL (Neon) | Autenticación, permisos, auditoría |
| Clientes del cliente | Nombre, email, teléfono, dirección, ciudad, provincia, notas | PostgreSQL | Gestión operativa del tenant |
| Operación | Solicitudes, órdenes, presupuestos, turnos, pagos | PostgreSQL | Prestación del servicio |
| Fotos de técnicos | Imágenes de trabajos | PostgreSQL (`BYTEA`) | Evidencia del trabajo |
| Auditoría | Actor, acción, recurso, fecha | PostgreSQL | Trazabilidad y seguridad |
| Importaciones | `rows_json` con datos personales | PostgreSQL (`import_jobs`) | Carga inicial de cartera |
| IA | Consultas y contexto enviados al proveedor | Groq (OpenAI-compatible, EE. UU.) | Respuestas del asistente |
| Backups | Dump de la base | GitHub Actions artifacts | Respaldo (sin verificar) |
| Soporte | Correos o mensajes | **Canal no activo** | Atención |

**Datos sensibles:** el producto no está diseñado para datos de salud, origen
étnico, opiniones políticas, convicciones religiosas, afiliación sindical ni
vida sexual. Las notas libres y las fotos podrían contenerlos por error. Se
debe definir una prohibición expresa y un procedimiento de borrado.

**Datos de menores:** no hay verificación de edad ni consentimiento de tutores.
Se debe definir si el servicio admite datos de menores y cómo se tratan.

---

## 4. Roles: pregunta central

DOVEXO recibe datos que carga una empresa cliente sobre **sus** clientes. La
calificación habitual sería:

- **Empresa cliente:** responsable del archivo de sus clientes.
- **ARVOKTA/DOVEXO:** encargado del tratamiento, con instrucciones documentadas.

Pero ARVOKTA también decide sobre datos de cuenta, logs de seguridad,
proveedores de infraestructura y envío de datos a Groq. Eso puede convertirla
en responsable de una parte del tratamiento.

**Preguntas:**

1. ¿Cómo se debe calificar a ARVOKTA en cada conjunto de datos?
2. ¿Alcanza un contrato de encargo de tratamiento (art. 25 de la Ley 25.326) o
   hace falta un acuerdo de responsabilidad conjunta?
3. ¿Qué cláusulas debe exigir el contrato con cada empresa cliente para que
   ARVOKTA quede cubierta?
4. ¿Cómo se documentan los subencargados (Vercel, Neon, Groq, GitHub)?

---

## 5. Protección de datos personales

### 5.1 Normativa de referencia

- **Ley 25.326** de Protección de los Datos Personales (InfoLEG):
  <https://servicios.infoleg.gob.ar/infolegInternet/anexos/60000-64999/64790/texact.htm>
  - Art. 5: consentimiento libre, expreso e informado; excepciones, incluida la
    relación contractual.
  - Art. 6: información previa al titular (finalidad, destinatarios, identidad
    del responsable, derechos).
  - Art. 9: medidas técnicas y organizativas de seguridad.
  - Art. 11: cesión de datos.
  - Art. 12: transferencia internacional.
  - Art. 14: derecho de acceso; plazo de 10 días corridos.
  - Art. 16: rectificación, actualización o supresión; plazo de 5 días hábiles.
  - Art. 21 y 24: inscripción de archivos y bases de datos.
  - Art. 25: prestación de servicios de tratamiento por cuenta de terceros.
- **AAIP — Protección de datos personales:**
  <https://www.argentina.gob.ar/aaip/datospersonales>
- **AAIP — Obligaciones de los responsables:**
  <https://www.argentina.gob.ar/aaip/datospersonales/responsables/obligaciones>
  - Registro Nacional de Bases de Datos Personales.
  - Información al titular exhibida en el sitio (Resolución AAIP 14/2018,
    según la página de la AAIP).
  - Medidas de seguridad.
  - Transferencias internacionales: Disposición DNPDP 60/2016 y Resolución AAIP
    159/2018, según la misma fuente.

### 5.2 Preguntas

1. ¿DOVEXO debe inscribir una base de datos en el Registro Nacional de Bases de
   Datos? ¿Por cada tenant o por el SaaS?
2. ¿La base legal es el consentimiento del art. 5, la relación contractual del
   art. 5 inc. 2 d), o ambas según el conjunto de datos?
3. ¿Qué texto exacto debe llevar la política de privacidad para cumplir el
   art. 6 y la Resolución AAIP 14/2018?
4. ¿Cómo se atienden los derechos de acceso, rectificación y supresión cuando
   el dato pertenece al cliente de la empresa cliente?
5. ¿Qué plazo de retención corresponde para: clientes, órdenes, presupuestos,
   pagos, fotos, logs de auditoría e importaciones?
6. ¿Qué debe pasar con los datos al terminar el contrato? ¿Exportación,
   anonimización, borrado? ¿En qué plazo?
7. ¿Qué medidas de seguridad mínimas se esperan para un SaaS con fotos y datos
   de contacto?
8. ¿Existe deber de notificar incidentes? ¿A quién, en qué plazo y con qué
   formato? La Ley 25.326 no lo regula de forma expresa; indicar si hay
   proyecto, doctrina o obligación contractual aplicable.
9. ¿Qué tratamiento corresponde a los datos que se envían a Groq para la IA?
   ¿Hay transferencia internacional? ¿Se necesita consentimiento específico?
10. ¿Cómo se documenta la prohibición de cargar datos sensibles?

---

## 6. Transferencia internacional

Neon figura en `gru1` (Estados Unidos). Vercel y GitHub también operan fuera de
Argentina. Groq recibe consultas de IA.

**Preguntas:**

1. ¿La región `gru1` configura una transferencia internacional en los términos
   del art. 12 de la Ley 25.326?
2. ¿Estados Unidos tiene nivel de protección adecuado a los efectos de la ley
   argentina? ¿Qué instrumento corresponde: cláusulas contractuales de la
   Disposición DNPDP 60/2016, normas corporativas vinculantes de la Resolución
   AAIP 159/2018, o consentimiento del titular?
3. ¿Basta con informarlo en la política de privacidad o hace falta autorización
   de la AAIP?
4. ¿Cambia algo si se migra la base a una región de Brasil o a un proveedor
   local?
5. ¿Qué contrato se necesita con Vercel, Neon, Groq y GitHub?

---

## 7. Defensa del consumidor

### 7.1 Normativa de referencia

- **Ley 24.240** de Defensa del Consumidor (InfoLEG):
  <https://servicios.infoleg.gob.ar/infolegInternet/anexos/0-4999/638/texact.htm>
  - Art. 1: definición de consumidor (persona física o jurídica, destinatario
    final).
  - Art. 2: proveedor.
  - Art. 4: información cierta, clara y detallada.
  - Art. 7 y 8: oferta y efectos de la publicidad.
  - Art. 19: condiciones de prestación de servicios.
  - Art. 37: cláusulas abusivas; interpretación favorable al consumidor.
  - Art. 40: responsabilidad por daños.
  - Art. 47: sanciones.

### 7.2 Preguntas

1. Una PyME que usa DOVEXO para su actividad, ¿es “consumidora” en los términos
   del art. 1? ¿Cambia si el plan es para un técnico independiente?
2. ¿Se aplica el régimen de contratos de consumo del Código Civil y Comercial?
   ¿Qué cláusulas deben evitarse?
3. ¿La landing y la FAQ deben incluir información precontractual adicional
   (precio final, impuestos, duración, renovación, baja)?
4. ¿Cómo se informa el “acceso de evaluación” para que no se confunda con una
   prueba gratuita con vencimiento?
5. ¿Qué pasa si el cliente quiere dar de baja? ¿Hay derecho de revocación por
   contratación a distancia? ¿Cómo se instrumenta?
6. ¿Son válidas las limitaciones de responsabilidad y las cláusulas de “sin
   SLA” frente a un cliente PyME?
7. ¿Qué jurisdicción corresponde y cómo se redacta?
8. ¿Qué pasa con los precios en pesos y su actualización? ¿Se puede pactar
   indexación o revisión?

---

## 8. Contratos y entidad

**Preguntas:**

1. ¿Qué tipo de contrato conviene para el piloto: acuerdo de prueba, carta de
   intención o contrato de servicio con condiciones suspensivas?
2. ¿Qué mecanismo de firma se acepta: firma electrónica simple, firma digital,
   o firma manuscrita escaneada?
3. ¿Qué datos de la entidad deben figurar en la landing y en los términos?
4. ¿Hace falta un contrato separado de encargo de tratamiento (DPA) con cada
   cliente? ¿Se puede anexar al acuerdo de piloto?
5. ¿Cómo se documenta la propiedad intelectual del software y de los datos?
6. ¿Qué responsabilidad asume ARVOKTA por la disponibilidad, los backups y la
   pérdida de datos? ¿Cómo se limita sin caer en una cláusula abusiva?
7. ¿Qué seguros conviene evaluar (responsabilidad civil, ciberriesgo)?

---

## 9. Cobro y facturación

- No hay cobro automático, Mercado Pago ni facturación de suscripciones
  implementada.
- Un cobro manual requiere definir medio de pago, comprobante y facturación.
- La facturación fiscal está fuera del MVP y requiere contador.

**Preguntas:**

1. ¿Qué comprobante corresponde emitir por un servicio SaaS mensual en ARS?
2. ¿Qué datos fiscales deben figurar en la landing y en el contrato?
3. ¿Cómo se documenta un piloto gratuito sin que se interprete como servicio
   gratuito permanente?
4. ¿Qué obligaciones de consumidor aplican a la facturación y a la baja?

---

## 10. IA y comunicación

**Preguntas:**

1. ¿Qué se debe informar al usuario sobre el asistente de IA y el envío de
   datos a un tercero?
2. ¿Se puede afirmar que el asistente “no entrena” modelos? ¿Qué contrato lo
   respalda?
3. ¿Cómo se etiqueta una respuesta generada por IA para no inducir a error?
4. ¿Qué claims de la landing requieren sustento (tiempos, “sin tokens”,
   “incluido”, “seguro”, “backups”)?

---

## 11. Borradores a revisar

| Documento | Ruta | Qué revisar |
|---|---|---|
| Política de privacidad | `apps/web/src/app/privacy/page.tsx` | Región, retención, derechos, encargados, transferencia |
| Términos y condiciones | `apps/web/src/app/terms/page.tsx` | Evaluación, precios, baja, responsabilidad, jurisdicción |
| Aviso legal de la landing | `apps/web/src/components/marketing/legal-page.tsx` | Quitar “Borrador” solo después de la revisión |
| Acuerdo de piloto | `docs/GO_TO_MARKET/PILOT_AGREEMENT_DRAFT.md` | Alcance, datos, soporte, salida, firma |
| Política de soporte | `docs/SUPPORT_POLICY_DRAFT.md` | Canales, tiempos, limitaciones |
| Precios y planes | `docs/GO_TO_MARKET/PLANES_EXPLICADOS.md` | Información precontractual |
| FAQ de la landing | `apps/web/src/components/marketing/faq.tsx` | Claims y promesas |
| Readiness comercial | `docs/GO_TO_MARKET/COMMERCIAL_READINESS_2026-11-28.md` | Estado y bloqueos |

---

## 12. Entregables que se esperan del asesor

1. Política de privacidad y términos revisados, listos para publicar.
2. Contrato de servicio y acuerdo de piloto.
3. Cláusulas de encargo de tratamiento y subencargados.
4. Dictamen sobre inscripción en el Registro Nacional de Bases de Datos.
5. Dictamen sobre transferencia internacional y cláusulas aplicables.
6. Guía de retención y borrado por categoría de dato.
7. Procedimiento de respuesta a derechos y a incidentes.
8. Lista de claims de marketing que deben corregirse.

---

## 13. Fuentes consultadas (2026-11-28)

- InfoLEG — Ley 25.326:
  <https://servicios.infoleg.gob.ar/infolegInternet/anexos/60000-64999/64790/texact.htm>
- InfoLEG — Ley 24.240:
  <https://servicios.infoleg.gob.ar/infolegInternet/anexos/0-4999/638/texact.htm>
- AAIP — Protección de datos personales:
  <https://www.argentina.gob.ar/aaip/datospersonales>
- AAIP — Obligaciones de los responsables:
  <https://www.argentina.gob.ar/aaip/datospersonales/responsables/obligaciones>

**Nota:** las citas se limitan a lo verificado en esas fuentes. Cualquier otra
norma, resolución o proyecto de reforma debe ser confirmado por el asesor antes
de citarlo.

# GO TO MARKET — Etapa de preventa y primeras ventas de DOVEXO

**Última actualización:** 2026-11-30 (precios oficiales 29.900 / 59.900 /
99.900 y cupos v2 **aplicados en la base de producción**; landing/deploy
pendientes. El estado comercial sigue siendo 0 conversaciones, 0 entrevistas, 0
pilotos y 0 clientes pagos).
**Mandato fuente:** `PREVENTA_ENTREVISTA_LISTA.txt` (raíz del repo).
**Estado real del producto:** `docs/PROJECT_STATUS.md` y `docs/PILOT_READINESS.md`.

---

## 1. Objetivo de la etapa

Pasar de **SaaS desarrollado** a **empresa con clientes reales**.

Durante esta etapa el foco deja de ser agregar funcionalidades. El objetivo es
encontrar negocios que tengan el problema que DOVEXO resuelve y que estén
dispuestos a pagar por resolverlo, contrastando el producto ya construido con la
realidad de las PyMEs de servicios técnicos.

### Objetivos iniciales (del mandato)

| Objetivo | Meta |
|---|---|
| Negocios potenciales investigados | 20 o más |
| Conversaciones de descubrimiento | 8 a 12 |
| Empresas interesadas en probar el producto | 3 o más |
| Empresas que usen realmente el sistema | 2 o más |
| Información sobre disposición a pagar | Relevada y documentada |
| Pilotos satisfactorios convertidos en clientes pagos | Intentar, sin prometer resultados |

Estas cantidades son objetivos de trabajo, no resultados garantizados.

### Objetivo operativo del ciclo 2026-11-28 / 2026-12

Para este ciclo el foco se concreta en un funnel medible, documentado en
[`SALES_PROCESS_2026-11-28.md`](SALES_PROCESS_2026-11-28.md):

| Hito | Meta del ciclo |
|---|---|
| Conversaciones de descubrimiento | **20** |
| Entrevistas realizadas | **10** |
| Demos realizadas | **5** |
| Pilotos activos | **3** |
| Primeros clientes pagos | Los que permitan los P0 cerrados |

Esta meta operativa reemplaza, solo para este ciclo, el objetivo anterior de
8 a 12 conversaciones. No cambia los objetivos del mandato ni autoriza a
contactar sin aprobación. **Al 2026-11-28 el avance real sigue en cero.**

### Estado comercial real (investigación 2026-11-14, actualizado al 2026-11-28)

- **0 entrevistas realizadas.** No existe ningún cliente, conversación ni
  resultado comercial. Ver `docs/CUSTOMER_RESEARCH.md` (0 de 10 entrevistas).
- Prospectos verificados: **21 principales (P-001 a P-021) + lista de
  reserva**, investigación del **2026-11-14** con fuente y fecha en cada dato
  (`MARKET_RESEARCH.md`). Incluye los 4 conocidos (UBE Refrigeración, TOTALAIR,
  El Mejor Clima, Multitecnia) y una recomendación de orden de entrevistas.
  **Ninguno confirmó interés en DOVEXO.** Son contactos públicos, no clientes
  ni acuerdos. Al 2026-11-28 el CSV registra **1 prospecto en `Contacted`**
  (2026-11-23), sin entrevista ni respuesta registrada; el resto no fue
  contactado.
- `docs/GO_TO_MARKET/PROSPECTS.csv` está completo (2026-11-14): 21 prospectos
  (P-001 a P-021) con `source_url` y `verified_at`; al 2026-11-28 el CSV tiene
  20 en estado `Verified` y 1 en `Contacted`. Los 4 conocidos están enriquecidos
  con sus teléfonos publicados. `public_email` queda vacío cuando no está
  publicado (el por qué de cada caso está en `MARKET_RESEARCH.md`);
  `contact_permission=none` en todos.
- **Dataset del Sales Agent (2026-11-28):** 417 empresas relevadas y una target
  list local de 70 candidatas (20 en el top 20), con contactos **publicados, no
  verificados**. Es un insumo de prospección, no una lista de interesados ni una
  autorización para contactar. No cambia el estado comercial: sigue en 0
  conversaciones y 0 entrevistas. Ver
  [`SALES_PROCESS_2026-11-28.md`](SALES_PROCESS_2026-11-28.md) §14.

---

## 2. Reglas de oro

1. **No contactar sin autorización del fundador.** Ningún agente envía mensajes,
   emails ni llamadas a empresas. Los borradores se preparan; el fundador los
   revisa, personaliza y envía. Ver `SALES_MESSAGES.md`.
2. **No inventar nada.** No inventar clientes, conversaciones, respuestas,
   resultados, teléfonos ni correos. Si un dato no está verificado, se deja
   vacío y se marca como pendiente. Cada dato de prospecto lleva fuente y fecha.
3. **Honestidad de la demo.** La demo usa exclusivamente los datos de ejemplo
   del tenant `servicios-demo`, claramente identificados como demo. No se
   muestran como datos reales de una empresa. No se vende ninguna funcionalidad
   que no funcione hoy:
   - WhatsApp: configuración implementada, **sin credenciales de Meta**; los
     envíos de automatización quedan `skipped`. No está probado end-to-end.
   - Email: proveedor `console` en producción; **los emails no se entregan**
     hasta verificar dominio y configurar Resend.
   - Push: implementado con Expo, **no probado** en dispositivo (requiere
     EAS projectId y development build).
   - GPS: **no existe**. Está fuera del MVP.
   - Mercado Pago: **no implementado**. No hay cobros automáticos reales.
   - Facturación fiscal completa: fuera del MVP.
   - Ver la tabla completa en `DEMO_SCRIPT.md` (sección "SE PUEDE MOSTRAR /
     NO SE PUEDE MOSTRAR TODAVÍA").
4. **No confundir entrevista con venta.** La primera charla es de descubrimiento:
   primero se escucha, no se muestra DOVEXO. Ver `INTERVIEW_TEMPLATE.md`.
5. **No marcar a una empresa como interesada sin que lo haya manifestado.**
6. **No prometer disponibilidad, SLA ni soporte garantizado.** El piloto es una
   etapa inicial; ver `PILOT_PROGRAM.md`.
7. **No pedir datos reales hasta validar privacidad, seguridad y backups.** La
   restauración de backups todavía no está probada (`docs/PILOT_READINESS.md`,
   criterio 18).
8. **No cambiar precios sin autorización.** Precios oficiales: Starter ARS
   29.900 · Professional ARS 59.900 · Business ARS 99.900. Los cupos v2 son
   1/1/100, 3/5/1.000 y 5/20/10.000, sin tokens de IA por plan. Las migraciones
   `ad1d19f0512b` → `f3a7c1d9e5b2` no están aplicadas en Neon. Ver
   `PRICING_VALIDATION.md` y `PRICING_MIGRATION_PREFLIGHT.md`.
9. **Nunca describir como implementado algo que solo está planificado.**

---

## 3. Mapa de archivos

| Archivo | Contenido | Estado |
|---|---|---|
| `README.md` | Este documento: objetivo, reglas y mapa. | Completo |
| `CUSTOMER_PROFILE.md` | Perfil del cliente ideal inicial, señales de no-encaje e hipótesis a validar. | Completo |
| `MARKET_RESEARCH.md` | Investigación de prospectos del 2026-11-14: 21 prospectos principales (P-001 a P-021) + lista de reserva, cada dato con fuente y fecha; metodología, limitaciones, fichas e hipótesis de problemas (sin validar) y recomendación de orden de entrevistas. | Completo (investigación 2026-11-14; limitaciones documentadas en su §1.3) |
| `PROSPECTS.csv` | CRM de prospectos con 22 campos. Completo (2026-11-14): 21 prospectos `Verified` (P-001 a P-021) con fuente y fecha; teléfonos publicados incluidos en los que lo tienen. | Completo (21/21) |
| `INTERVIEW_TEMPLATE.md` | Ficha de registro + guion completo de entrevista (bloques A a G) + reglas. | Completo |
| `INTERVIEW_RESULTS.md` | Registro de entrevistas realizadas. | Estructura vacía (0 entrevistas) |
| `DEMO_SCRIPT.md` | Guion de demo de 10-15 min con datos de `servicios-demo` y tabla de qué se puede mostrar (evidencia HTTP del 2026-11-14). | Completo |
| `PILOT_PROGRAM.md` | Programa de pilotos: 30 días, 3 cupos, condiciones y conversión. | Completo |
| `SALES_MESSAGES.md` | Mensajes para cada etapa del proceso comercial, listos para personalizar. | Completo |
| `PRICING_VALIDATION.md` | Precios oficiales (29.900/59.900/99.900) con fuente, cupos v2, qué incluye cada plan y protocolo de validación en entrevistas. | Completo (precios oficiales, 2026-11-28); base migrada el 2026-11-30; landing/deploy pendiente |
| `PLANES_EXPLICADOS.md` | Explicación de los tres planes para clientes: precios oficiales, cupos, qué es un usuario de oficina y una orden nueva, IA sin tokens, qué no incluye, evaluación vs piloto, FAQ y mensajes cortos. | Completo (2026-11-28) |
| `COMPETITOR_BENCHMARK.md` | Resumen del benchmark competitivo existente y estructura para ampliarlo. | Completo (datos al 2026-11-08, reverificar) |
| `PRODUCT_FEEDBACK.md` | Clasificación y priorización de feedback de entrevistas y pilotos. | Estructura vacía |
| `METRICS.md` | Métricas comerciales con definiciones y tabla semanal. | Estructura vacía |
| `NEXT_ACTIONS.md` | Plan de acción de los próximos 14 días, dividido entre IA y fundador. | Investigación completada (2026-11-14); pendientes de research y autorización del fundador registrados |
| `COMMERCIAL_READINESS_2026-11-28.md` | Readiness comercial: estados VERIFICADO/DOCUMENTADO/PENDIENTE/BLOQUEADO, P0/P1, responsables y evidencia. | Completo como diagnóstico; **bloqueos abiertos** |
| `PILOT_ONBOARDING.md` | Proceso de 12 pasos para dar de alta un piloto con funciones reales. | Documentado; **no ejecutado con un cliente real** |
| `PRICING_MIGRATION_PREFLIGHT.md` | Preflight de la cadena `ad1d19f0512b` → `f3a7c1d9e5b2`: verificación, backup, staging, secuencia única, rollback completo y criterios de aceptación. | Plan listo; **no ejecutado**; migraciones **NO aplicadas en Neon** |
| `LEGAL_COUNSEL_BRIEF.md` | Preguntas y borradores para el abogado, con fuentes oficiales. | Documentado; **requiere abogado** |
| `PILOT_AGREEMENT_DRAFT.md` | Borrador de acuerdo de piloto. | Borrador; **sin validez ni firma** |
| `SALES_PROCESS_2026-11-28.md` | Proceso repetible prospectar → investigar → calificar → aprobar → contactar → seguir → demo → piloto → cobro; estados del CRM, campos, cadencia y métricas. | Documentado; **sin ejecución real** |
| `ACTIVATION_CHECKLIST.md` | Checklist pre-piloto y de primer mes: puertas, alta, configuración, equipo, importación, primera orden, presupuesto, agenda, pago, portal, capacitación y éxito a 30 días. | Plantilla; **nunca ejecutada con un tenant real** |
| `MANUAL_PAYMENT_PROCEDURE.md` | Cobro manual de pilotos: condiciones, comprobante, conciliación, estados, comunicación y revisión contable. | Borrador; **sin datos bancarios ni cobros** |
| `DEMO_MATERIAL.md` | Demo de 20–30 minutos: preparación, tenant ficticio, recorrido, preguntas, cierre a piloto, límites y plan de fallas. | Guion ampliado; **no ejecutado con un prospecto** |
| `INCIDENT_PROCESS.md` | Incidentes: canal pendiente, severidades S1–S4, registro, escalamiento, comunicación, cierre y postmortem. | Borrador; **canal sin activar y sin SLA** |

---

## 4. Cómo se usa esta carpeta

1. El agente `research` investiga prospectos y completa `PROSPECTS.csv` y
   `MARKET_RESEARCH.md`, siempre con fuente y fecha de verificación.
2. El fundador revisa los prospectos, aprueba contactos y envía los mensajes de
   `SALES_MESSAGES.md` personalizados. El funnel y la cadencia están en
   `SALES_PROCESS_2026-11-28.md`; el Sales Agent prepara, **no envía**.
3. Cada entrevista se registra con `INTERVIEW_TEMPLATE.md` y se carga en
   `INTERVIEW_RESULTS.md`.
4. La demo se ejecuta con `DEMO_MATERIAL.md` y el tenant ficticio
   `servicios-demo`; nunca con datos reales de otra empresa.
5. Un piloto se abre solo con acuerdo firmado y P0 habilitados, siguiendo
   `ACTIVATION_CHECKLIST.md` y `PILOT_ONBOARDING.md`.
6. El cobro, si corresponde, sigue `MANUAL_PAYMENT_PROCEDURE.md`. No hay cobro
   automático ni facturación dentro del producto.
7. Un incidente durante el piloto se registra y se trata con
   `INCIDENT_PROCESS.md`. No hay SLA ni canal activo al 2026-11-28.
8. El feedback se clasifica en `PRODUCT_FEEDBACK.md`; las métricas se actualizan
   semanalmente en `METRICS.md`.
9. Los documentos deben mantenerse completos, relacionados y actualizados.
   No dejar conversaciones sin próxima acción.

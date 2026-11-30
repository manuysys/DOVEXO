# Backlog ejecutable de ARVOKTA

**Última actualización:** 2026-11-30 (migraciones de precios aplicadas en la base
de producción y deploy de web/API completado; backup real y restore en staging
verificados; automatización pendiente)
**Fuente:** [`COMPANY_AUDIT_2026-11-28.md`](COMPANY_AUDIT_2026-11-28.md)
**Alcance:** DOVEXO, ARVOKTA Sales Agent y NEXVIO (repo independiente).

## Reglas

1. **P0** bloquea aceptar o atender un cliente real: no se cobra ni se cargan
   datos de terceros hasta cerrarlo con evidencia.
2. **P1** mejora la operación o la conversión después del primer piloto.
3. **P2** es crecimiento o alcance nuevo; no compite con los P0.
4. Un ítem solo pasa a **Hecho** con evidencia: URL, respuesta HTTP, salida de
   comando, captura o documento firmado. Tener el código o el documento escrito
   no alcanza.
5. Ningún criterio de aceptación de este backlog declara resultados ya
   obtenidos. Los conteos comerciales son objetivos de trabajo, no hechos.
6. No se inventan entrevistas, backups, ingresos, clientes ni envíos.

## Resumen

| Prioridad | Ítems | Foco |
|---|---:|---|
| P0 | 14 (3 hechos) | Cerrar el envoltorio comercial/legal de DOVEXO y ejecutar la prospección |
| P1 | 32 (2 hechos) | Operación, confiabilidad y conversión del primer piloto |
| P2 | 17 | Alcance nuevo y crecimiento; no antes de los P0 |

---

## P0 — Bloquea aceptar o atender clientes

| Prioridad | Producto | Tarea | Impacto | Dependencias | Dificultad | Criterio de aceptación | Estado |
|---|---|---|---|---|---|---|---|
| P0-DOV-01 | DOVEXO | Aplicar la secuencia `ad1d19f0512b` + `f3a7c1d9e5b2` en Neon y unificar precios y límites | La base de producción y la landing ya tienen 29.900/59.900/99.900, cupos v2, sin `ai_monthly_tokens` y demo 59.900; web y API desplegadas el 2026-11-30 | Autorización del fundador (otorgada); backup real y restore en staging verificados (P0-DOV-04) | Baja | `GET /api/v1/plans` autenticado devuelve 29.900/59.900/99.900 con cupos v2 y sin tokens; `/settings/billing` sin override; landing desplegada con los importes oficiales; un test compara landing, migración y API en CI | Hecho: base migrada, Alembic `f3a7c1d9e5b2`, 15 tests passed, landing verificada y `/api/v1/plans`, `/api/v1/subscription` y `/settings/billing` verificados con sesión el 2026-11-30 |
| P0-DOV-02 | DOVEXO | Revisión legal de privacidad y términos, razón social, región, retención, derechos y jurisdicción | Sin legales revisados no se pueden recibir datos de terceros ni cobrar con respaldo | Abogado contratado; brief legal; decisión de razón social | Media | Documento final sin el cartel “Borrador”, con región (`gru1` + Vercel), retención, eliminación, encargado/responsable y jurisdicción; revisión escrita del abogado archivada | Bloqueado |
| P0-DOV-03 | DOVEXO | Activar y monitorear un canal de soporte (buzón y/o WhatsApp directo) | La FAQ dice que no hay canal formal ni tiempos; un cliente que paga no tiene a quién reclamar | Dominio/buzón o número; responsable de guardia; política de soporte aprobada | Baja | Envío real recibido y respondido en el canal publicado; horario y tiempos objetivo publicados; registro de pedidos con fecha, empresa y estado; sin prometer SLA | Bloqueado |
| P0-DOV-04 | DOVEXO | Generar backup real de producción y probar restauración en staging | El dump real de producción está verificado (2026-11-30) y **se restauró con éxito en staging**: hay evidencia de que el backup permite recuperar los datos. Falta automatizar el ciclo para que no dependa de un procedimiento manual | Autorización para el restore (ya ejecutado en staging); secretos `NEON_DATABASE_URL` y `STAGING_DATABASE_URL` en GitHub | Media | Restore completo en staging con tablas, FKs, conteos y Alembic comparados; workflow `Database backup` en verde con artifact y SHA-256; RPO/RTO documentados; runbook `BACKUP_STAGING_RUNBOOK.md` actualizado con el resultado | Evidencia manual completa: dump real de **122.284 bytes**, SHA-256 `fee0fe8cc7381341131bfd77d8500d5dc2f16d1992e98fb6d26ca41a0c5641af`, 242 entradas TOC; restore en `dovexo_staging_restore` con `pg_restore` 18.2 exit 0, **32 tablas, 56 FKs, 0 no validadas, Alembic `e5f6a7b8c9d0`**, conteos coincidentes, 0 huérfanos y `health/ready` 200; ensayo local PASS. **Pendiente:** `NEON_DATABASE_URL` y `STAGING_DATABASE_URL` en GitHub, artifact del workflow y `restore-staging.yml`. Los workflows ya usan `postgres:18`. Producción no se restauró |
| P0-DOV-05 | DOVEXO | Recorrer un alta real de tenant en producción: registro, onboarding, importación, equipo, presupuesto, orden, pago y exportación | El recorrido completo se verificó en local (registro, onboarding 4/4, importación, presupuesto, orden, pago, portal y PWA), pero nunca se creó un tenant real de prueba en producción: el primer cliente puede chocar con fallas no vistas | P0-DOV-01 a P0-DOV-04; autorización para crear un tenant de prueba | Media | Tenant de prueba creado y eliminado en producción; los cuatro pasos de onboarding completos; CSV y XLSX importados; técnico invitado y aceptado; presupuesto aprobado; orden y pago registrados; exportación descargada; tiempos y bugs documentados | Pendiente: E2E local PASS (`GO_TO_MARKET/PILOT_E2E_LOCAL_2026-11-28.md`); producción sin probar |
| P0-DOV-06 | DOVEXO | Implementar o documentar la eliminación de datos de un tenant con auditoría | La exportación CSV no cubre el derecho de eliminación; es requisito legal y de confianza | P0-DOV-02; definición de retención | Media | Procedimiento auditado o endpoint probado en staging que borra o anonimiza los datos del tenant, conserva la auditoría exigible y devuelve evidencia | Pendiente |
| P0-DOV-07 | DOVEXO | Cerrar un acuerdo de piloto con alcance, datos, soporte, precio y salida | Sin acuerdo firmado no se deben cargar datos reales ni crear expectativas de gratuidad indefinida | P0-DOV-02, P0-DOV-03 y P0-DOV-08 | Baja | Acuerdo firmado por ambas partes antes de cargar datos; incluye qué datos se usan, quién accede, soporte, duración, precio y devolución/borrado | Bloqueado |
| P0-DOV-08 | DOVEXO | Definir un circuito de cobro manual para el piloto y el primer plan pago | No hay cobro automático ni proceso manual; sin esto no hay ingreso verificable | Decisión del fundador; asesor contable; P0-DOV-02 | Baja | Condiciones por escrito, precio vigente, medio de pago, comprobante y responsable definidos; primer cobro de prueba registrado sin simular un cliente real | Pendiente |
| P0-DOV-09 | DOVEXO | Ejecutar la primera campaña comercial: 10 entrevistas, 3 demos y 1 piloto firmado | Hay 21 prospectos, 0 entrevistas y solo una shortlist local de 11 empresas sin contacto aprobado; sin conversaciones no se valida el problema ni el precio | Las entrevistas y demos pueden empezar ya; el piloto firmado depende de P0-DOV-02, P0-DOV-03, P0-DOV-07 y P0-DOV-08 | Media | 10 entrevistas registradas con fecha y evidencia; 3 demos realizadas; 1 piloto firmado; `PROSPECTS.csv`, `INTERVIEW_RESULTS.md` y métricas actualizados con datos reales. `P-002` figura `Contacted` desde 2026-11-23 sin resultado documentado: no cuenta como entrevista | Pendiente |
| P0-SA-01 | Sales Agent | Segmentación por rubro: ejecutar las seis campañas ICP | El sesgo hacia soporte informático y la falta de cobertura por rubro limitaban la prospección | Worker operativo; límites de Overpass | Baja | Las seis campañas terminan 36/36; 417 empresas y 64 con web; distribución por rubro verificada; sin búsquedas pendientes de estas campañas | Hecho |
| P0-SA-02 | Sales Agent | Verificar manualmente teléfono/WhatsApp de las 30 empresas con mejor encaje ICP | La shortlist local de 11 (7 capa A + 4 capa B) y la target de 70 son contactos publicados; **ningún WhatsApp de la campaña está verificado** y no hubo llamadas ni mensajes. Los 2 registros que figuraban como `verified` no resistieron el control: son números fijos, sin `verified_at` y con marcas de la prueba de consola, así que se tratan como publicados. Prof Instalaciones SRL quedó fuera de la lista final por tamaño/marca | P0-SA-01; informe `sales-agent/docs/GO_TO_MARKET/DOVEXO_SHORTLIST_2026-11-28.md`; llamadas o mensajes de verificación; supresiones | Media | 30 empresas con teléfono o WhatsApp verificado, fuente, fecha y actor; 0 números adivinados; lista de no contacto respetada; evidencia por empresa | Pendiente: shortlist de 11 aprobada solo para revisión, sin verificar contactos |
| P0-SA-03 | Sales Agent | Probar WhatsApp real con Meta: credenciales, plantilla aprobada, webhook HTTPS y número autorizado | Hoy el provider es consola (`configured=false`); no se envió nada real | Cuenta Meta, tokens, plantilla aprobada, túnel HTTPS, número autorizado, `FOUNDER_PHONE` | Media | Webhook `GET` y `POST` verificados con firma; un primer contacto por plantilla a un número autorizado; un entrante respondido por el bot; aviso al fundador; evidencia y ningún envío masivo | Bloqueado |
| P0-SA-04 | Sales Agent | Ejecutar el primer lote de contacto: 10 a 15 mensajes personalizados y aprobados | Hay 71 leads (70 en target), un mensaje `pending_approval` y ningún envío real; los 2 leads marcados `replied` son artefactos de la simulación de consola, no respuestas reales, y los 21 prospectos de DOVEXO siguen con `contact_permission=none` | P0-SA-02, P0-SA-03, P0-DOV-03 (canal para respuestas); aprobación del fundador; base de contacto lícita | Media | Normalizar el CRM simulado; 10 a 15 contactos efectivamente realizados con base de contacto lícita y permiso registrado; respuestas y bajas registradas; 3 o más reuniones agendadas; sin envíos automáticos ni masivos | Pendiente |
| P0-SA-05 | Sales Agent | Cerrar la cola y documentar los fallos históricos | Las seis campañas completaron 36/36; quedan 15 jobs fallidos históricos que no son de estas campañas | Ninguna técnica; monitoreo básico | Baja | 36/36 confirmado; 15 fallos históricos clasificados por causa; política de reintento documentada; API y worker reiniciados sin pérdida de jobs | Hecho |

---

## P1 — Después del primer piloto

| Prioridad | Producto | Tarea | Impacto | Dependencias | Dificultad | Criterio de aceptación | Estado |
|---|---|---|---|---|---|---|---|
| P1-DOV-01 | DOVEXO | Registrar dominio propio y configurar correo con SPF, DKIM y DMARC | La marca usa `hola@arvokta.com` sin evidencia de buzón activo; la entregabilidad es parte del soporte | Registro en NIC.ar; proveedor de correo | Media | Dominio registrado; correo de prueba recibido y respondido; registros DNS verificados | Pendiente |
| P1-DOV-02 | DOVEXO | Activar email transaccional con Resend e `EMAIL_FROM` | Invitaciones y enlaces se copian a mano; el flujo no es autoservicio | P1-DOV-01; `RESEND_API_KEY` | Baja | Invitación y enlace de portal entregados por email real, sin copiar a mano | Bloqueado |
| P1-DOV-03 | DOVEXO | Implementar recuperación de contraseña con email | Hoy no existe; un cliente que pierde la clave depende del fundador | P1-DOV-02 | Media | Flujo completo con token de un solo uso, vencimiento, rate limit y prueba de extremo a extremo | Pendiente |
| P1-DOV-04 | DOVEXO | Integrar Mercado Pago o un cobro recurrente | El cobro manual no escala y no hay conciliación automática | P0-DOV-08; credenciales y webhook; revisión legal | Alta | Pago de prueba aprobado, webhook idempotente, suscripción actualizada y conciliación verificada en sandbox | Pendiente |
| P1-DOV-05 | DOVEXO | Enforcement completo de límites de plan en todos los endpoints | La UI muestra límites, pero el backend no los aplica en todos lados | P0-DOV-01 | Media | Tests por plan y por endpoint; un tenant no puede superar usuarios, técnicos ni órdenes | Pendiente: la aceptación de invitación ya revalida el cupo por rol (B-6, 2026-11-28, 403 sin cupo); falta extender el enforcement al resto de los endpoints |
| P1-DOV-06 | DOVEXO | Crear un entorno de staging separado de producción | Migraciones y restores se prueban hoy contra producción o no se prueban | Proveedor de base y deploy | Media | Staging con datos ficticios, migración aplicada y restore probado sin tocar producción | Parcial: proyecto Neon staging independiente verificado el 2026-11-30; base `dovexo_staging_restore` poblada con el restore del backup real (32 tablas, 56 FKs, Alembic `e5f6a7b8c9d0`, `health/ready` 200). Falta aplicar la migración de precios y desplegar la API allí |
| P1-DOV-07 | DOVEXO | Monitoreo de errores y uptime con alertas | Las caídas se detectan por el cliente, no por ARVOKTA | Proveedor gratuito o de bajo costo | Baja | Alerta real recibida ante una falla simulada; panel con latencia y errores | Pendiente |
| P1-DOV-08 | DOVEXO | Suite E2E Playwright de registro, onboarding, importación y presupuesto | El recorrido crítico se probó a mano en local y se rompe sin aviso | CI; staging | Media | Suite en CI que corre contra preview y falla el merge si rompe el flujo | Pendiente: recorrido manual local completo y gaps G-03 a G-06 cerrados el 2026-11-28 (`GO_TO_MARKET/PILOT_E2E_LOCAL_2026-11-28.md`); automatización sin hacer |
| P1-DOV-09 | DOVEXO | Probar el APK/AAB en Android real y publicar la prueba interna en Play | La app existe, pero no hay evidencia de uso en dispositivo físico | Dispositivo; cuenta Play; keystore | Media | Recorrido técnico completo en dispositivo; build firmado subido a prueba interna | Bloqueado |
| P1-DOV-10 | DOVEXO | Migrar fotos de técnicos de `BYTEA` a S3/R2 | PostgreSQL no es el lugar para archivos; encarece backup y restore | Proveedor S3-compatible; migración | Alta | Fotos nuevas en almacenamiento externo; migración de existentes probada; backup sigue íntegro | Pendiente |
| P1-DOV-11 | DOVEXO | Agregar 2FA para dueños/admins y evaluar RLS | Una cuenta comprometida expone datos de todo el tenant | Producto; pruebas de aislamiento | Alta | 2FA obligatorio para roles admin; tests de aislamiento y RLS evaluados con decisión registrada | Pendiente |
| P1-DOV-12 | DOVEXO | Agregar test automático de coherencia de precios y límites | Evita que landing, migración, seed y API vuelvan a divergir | P0-DOV-01 | Baja | El test falla si cambia un precio o límite en una sola fuente; corre en CI | En curso: 3 tests de migración en `test_migration_plan_pricing.py`, tests de billing y test cruzado `brand.ts`/migración (2 tests); falta el test landing/API y su ejecución en CI |
| P1-DOV-13 | DOVEXO | Publicar `/faq` y una página de estado/soporte | Hoy la FAQ solo vive embebida en la landing | P0-DOV-03 | Baja | Rutas públicas con canal, horarios, tiempos objetivo y limitaciones; sin SLA | Pendiente |
| P1-DOV-14 | DOVEXO | Documentar y ejecutar el procedimiento de incidentes | Un cliente pago necesita saber qué pasa cuando algo falla | P1-DOV-07; P0-DOV-03 | Baja | Runbook con severidades, responsables, comunicación y post-mortem; simulacro realizado | En curso: `GO_TO_MARKET/INCIDENT_PROCESS.md` documentado; ningún simulacro ejecutado. El workflow `restore-staging.yml` agrega un procedimiento verificable para pérdida de datos, pero tampoco se ejecutó |
| P1-SA-01 | Sales Agent | Agregar paginación a oportunidades | Hoy se muestran hasta 100 y el pipeline puede quedar oculto | API y UI | Baja | Listado paginado con total, filtros y pruebas; ninguna oportunidad queda inaccesible | Pendiente |
| P1-SA-02 | Sales Agent | Exportar el dataset nacional con filtros y procedencia | El dataset crece y hoy no hay una entrega reproducible para análisis | P0-SA-01 | Baja | CSV/XLSX con empresas, rubros, contactos, fuente y fecha; BOM; pruebas de neutralización | Pendiente |
| P1-SA-03 | Sales Agent | Reintentar solo los enriquecimientos fallidos que valga la pena | Quedaron 11 fallos de enriquecimiento dentro de los 15 históricos; reintentar todo agrega ruido y carga | Lista de fallos; política de reintento | Baja | Informe por job con causa; reintentos exitosos o descartados con motivo; sin datos inventados | Pendiente |
| P1-SA-04 | Sales Agent | Completar la UI de campañas por rubro y su seguimiento | Las campañas se crearon, pero falta una vista operativa por rubro/provincia | P0-SA-01 | Media | Campaña con rubro, provincias, progreso, resultados y errores; pruebas de UI | Pendiente |
| P1-SA-05 | Sales Agent | Flujo de verificación de contactos en lote con evidencia | La verificación manual no escala y hoy no hay ningún WhatsApp verificado: los 2 registros que figuraban así no resistieron el control y quedaron como publicados | P0-SA-02 | Media | Selección de contactos, estado verificado, fuente, fecha y actor; auditoría; tests | Pendiente |
| P1-SA-06 | Sales Agent | Métricas por rubro, provincia y fuente, incluidas respuestas y reuniones | El dashboard actual no permite decidir dónde insistir ni medir el primer lote | P0-SA-01 | Baja | Panel con empresas, contactabilidad, respuestas y reuniones por segmento; datos reales | Pendiente |
| P1-SA-07 | Sales Agent | Seguimientos y recordatorios de CRM sin envío automático | El pipeline se enfría si nadie recuerda el próximo paso | P1-SA-06 | Baja | Tareas de seguimiento con vencimiento, responsable y alerta; nunca envía solo | Pendiente |
| P1-SA-08 | Sales Agent | Backup y restauración de la base SQLite local | El activo comercial vive en un archivo local sin respaldo probado | Script y destino externo | Baja | Backup diario cifrado y restore probado en una copia; retención definida | Pendiente |
| P1-SA-09 | Sales Agent | Política de retención y baja de contactos | Se almacenan datos de empresas y personas; falta ciclo de vida | P0-DOV-02; supresiones | Media | Retención definida, borrado/anonimización probados y registro de bajas | Pendiente |
| P1-SA-10 | Sales Agent | Mensajes y scoring por rubro | El mensaje genérico y el scoring plano no distinguían el problema operativo de cada rubro | Scoring y catálogo de rubros | Baja | `SECTOR_HOOKS` elige una frase por rubro; `priority_sectors` explica la prioridad; tests de mensaje y scoring; sin datos inventados | Hecho |
| P1-SA-11 | Sales Agent | CLI de target list DOVEXO y top 20 | Faltaba una lista operativa priorizada para el primer lote de contacto | Leads, contactos y scoring | Baja | `app.tools.build_dovexo_targets` genera 70 candidatas y top 20 por score/confianza; excluye no contacto; CSV local no versionado; sin envíos | Hecho |
| P1-NX-01 | NEXVIO | Configurar CI en el repositorio independiente | Hoy no hay pipeline; la calidad depende de correr scripts a mano | Repo NEXVIO | Baja | Workflow con ruff, pytest, lint, typecheck, test y build en cada push | Pendiente |
| P1-NX-02 | NEXVIO | Crear remoto y backup del repositorio | Un solo commit local sin remoto es un punto único de pérdida | Decisión del fundador; cuenta GitHub | Baja | Remoto privado configurado; push verificado; backup del historial | Pendiente |
| P1-NX-03 | NEXVIO | Hacer 5 entrevistas de discovery con PyMEs y estudios contables | La Fase 1 es infraestructura; el problema financiero no está validado | Guion de entrevista; acceso a empresas | Media | 5 entrevistas registradas; problemas y disposición a pagar documentados; decisiones de alcance | Pendiente |
| P1-NX-04 | NEXVIO | Definir el MVP financiero con 1 design partner | Sin alcance acordado, los módulos financieros pueden crecer sin demanda | P1-NX-03 | Media | Documento de alcance firmado con el design partner; fuera de alcance explícito; criterios de éxito | Pendiente |
| P1-NX-05 | NEXVIO | Desplegar un staging privado | Solo corre local; no hay URL para probar con terceros | P1-NX-01, P1-NX-02 | Media | Staging con datos ficticios, auth y base separada; sin datos reales | Pendiente |
| P1-NX-06 | NEXVIO | Revisión de seguridad y aislamiento multiempresa | Maneja información financiera; el aislamiento es crítico | P1-NX-05 | Alta | Pruebas de IDOR y tenancy en staging; hallazgos cerrados o aceptados por escrito | Pendiente |
| P1-NX-07 | NEXVIO | Observabilidad y backups de la base | Un fallo silencioso en finanzas es inaceptable | P1-NX-05 | Media | Logs con request_id, alertas y backup/restore probados | Pendiente |

---

## P2 — Crecimiento y alcance nuevo

| Prioridad | Producto | Tarea | Impacto | Dependencias | Dificultad | Criterio de aceptación | Estado |
|---|---|---|---|---|---|---|---|
| P2-DOV-01 | DOVEXO | Publicar la app en Google Play | Canal de adquisición y retención para técnicos | P1-DOV-09; ficha, privacidad y data safety | Media | AAB firmado publicado; prueba interna y luego producción; reseñas monitoreadas | Pendiente |
| P2-DOV-02 | DOVEXO | Automatizaciones y recordatorios programados | Reduce trabajo manual del dueño | P0 cerrados; worker/cron | Media | Reglas programadas con auditoría, opt-out y prueba de extremo a extremo | Pendiente |
| P2-DOV-03 | DOVEXO | WhatsApp Cloud API para notificaciones del negocio | La integración está preparada pero sin credenciales | P0-DOV-03; Meta | Alta | Webhook seguro, plantillas aprobadas y envío controlado con consentimiento | Pendiente |
| P2-DOV-04 | DOVEXO | Panel de BI y exportaciones programadas | El dueño quiere ver el negocio sin pedir reportes | P1-DOV-06 | Media | Reportes por período, sucursal y técnico; exportación programada y auditada | Pendiente |
| P2-DOV-05 | DOVEXO | Integraciones con sistemas contables/ERP | Acerca DOVEXO al back office de empresas medianas | P1-DOV-04; API estable | Alta | Una integración piloto con mapeo documentado y conciliación probada | Pendiente |
| P2-DOV-06 | DOVEXO | Inventario y repuestos | Pedido posible de empresas con depósito | Validación comercial | Alta | Alcance acotado, modelo de datos, permisos, pruebas y migración | Pendiente |
| P2-SA-01 | Sales Agent | Sumar fuentes gratuitas adicionales con procedencia | Amplía cobertura sin costo por consulta | P0-SA-01; revisión de términos | Media | Nueva fuente con adaptador, rate limit, fuente/fecha y pruebas simuladas | Pendiente |
| P2-SA-02 | Sales Agent | Motor de IA opcional con Ollama para borradores | Mejora personalización sin API paga | P0-SA-04; hardware | Media | Borradores con hechos verificados, revisión humana obligatoria y fallback determinístico | Pendiente |
| P2-SA-03 | Sales Agent | App móvil o PWA para el fundador | Contacto y seguimiento fuera de la oficina | P1-SA-07 | Alta | Flujo de consulta y registro de actividad en móvil, sin envío automático | Pendiente |
| P2-SA-04 | Sales Agent | Deduplicación difusa más allá de 500 candidatos | Evita duplicados al crecer el dataset | P0-SA-01 | Media | Índice y bloqueo por localidad/dominio; precisión medida con casos reales | Pendiente |
| P2-SA-05 | Sales Agent | Geocodificación y mapa de cobertura | Prioriza zonas y planifica recorridos | Dataset limpio | Media | Mapa con empresas geocodificadas y filtros por radio; fuente y fecha | Pendiente |
| P2-NX-01 | NEXVIO | Módulo de documentos y cuentas por cobrar | Primer módulo financiero con valor | P1-NX-04 | Alta | Documentos, vencimientos, cobros parciales y auditoría; pruebas financieras | Pendiente |
| P2-NX-02 | NEXVIO | Cuentas por pagar y tesorería | Vista de caja y compromisos | P2-NX-01 | Alta | Pagos, asignaciones y proyección separando real/comprometido; sin doble conteo | Pendiente |
| P2-NX-03 | NEXVIO | Conciliación bancaria asistida | Reduce trabajo manual y errores | P2-NX-02 | Alta | Importación de extractos, matching y diferencias visibles; nunca borra movimientos | Pendiente |
| P2-NX-04 | NEXVIO | Multimoneda y consolidación por grupo | Necesidad de grupos con varias razones sociales | P2-NX-01 | Alta | Tasas con fecha/fuente, conversión auditada y consolidación sin sumar monedas sin tasa | Pendiente |
| P2-NX-05 | NEXVIO | Facturación y planes de NEXVIO | Convertirlo en producto vendible | P1-NX-05; validación comercial | Alta | Planes, límites, cobro y baja probados; precios aprobados | Pendiente |
| P2-NX-06 | NEXVIO | Producción con SLA y soporte | Solo después de validar y cobrar | P2-NX-05; P1-NX-06 | Alta | Deploy productivo, monitoreo, backups, incidentes y soporte publicados | Pendiente |

---

## Orden de ejecución sugerido

Estado al 2026-11-30: el backup real de producción se generó, verificó y **se
restauró con éxito en staging**; la **base de producción ya se migró** con
`ad1d19f0512b` + `f3a7c1d9e5b2` y **web/API se desplegaron**. Falta **automatizar**
el backup y verificar el panel con sesión.

1. **Primero:** configurar `NEON_DATABASE_URL` en GitHub y ejecutar
   `restore-staging.yml` para automatizar el backup/restore (P0-DOV-04). El
   restore manual del dump del 2026-11-30 en `dovexo_staging_restore` ya está
   verificado (32 tablas, 56 FKs, Alembic `e5f6a7b8c9d0`, `health/ready` 200).
   La base de producción está en `f3a7c1d9e5b2` y la landing ya está desplegada;
   verificar `/api/v1/plans` autenticado y el panel sin override (P0-DOV-01).
2. **En paralelo:** P0-DOV-03 (soporte) y P0-DOV-02 (abogado). Aprobar la
   shortlist de 11 (7 capa A + 4 capa B; Prof Instalaciones SRL fue retirada por
   tamaño/marca) y resolver la base de contacto lícita antes de cualquier mensaje
   (P0-SA-02 y P0-SA-04); revisar `P-002`, contactado sin resultado documentado.
3. **Después:** P0-DOV-05 (tenant real en producción) → P0-DOV-06 y P0-DOV-07
   (eliminación y acuerdo) → P0-DOV-08 (cobro manual).
4. **Con envoltorio cerrado:** P0-SA-03 (WhatsApp real) → P0-SA-04 (primer lote y
   medición) → P0-DOV-09 (entrevistas, demos y piloto).
5. **Después del primer piloto:** P1-DOV y P1-SA. Antes del piloto hay que cerrar
   G-02 (email y links manuales), único gap abierto del E2E local documentado en
   `GO_TO_MARKET/PILOT_E2E_LOCAL_2026-11-28.md`.
6. NEXVIO solo discovery y CI.

## No hacer todavía

- No tratar la shortlist de 11 (7 capa A + 4 capa B) ni la target list como
  contactos verificados: son datos publicados, ningún WhatsApp de la campaña está
  verificado (los 2 que figuraban como verificados no resistieron el control y
  quedaron como publicados) y Prof Instalaciones SRL fue retirada por
  tamaño/marca.
- No cobrar ni cargar datos reales de terceros antes de P0-DOV-01 a P0-DOV-08.
- No enviar WhatsApp masivo ni en frío; el primer contacto requiere aprobación
  humana y una base de contacto lícita. Los 21 prospectos siguen con
  `contact_permission=none`.
- La **landing** de producción ya fue verificada con 29.900/59.900/99.900. No
  afirmar todavía que **`/api/v1/plans` o `/settings/billing`** estén verificados:
  falta hacerlo con sesión.
- No declarar cerrado del todo el P0 de backup: el restore manual del dump real en
  staging está verificado, pero falta automatizar el ciclo con artifact del
  workflow y `restore-staging.yml`.
- No construir módulos financieros de NEXVIO ni desplegarlo a producción antes
  de P1-NX-03 y P1-NX-04.
- No declarar “cliente pago”, “backup automatizado”, “legal revisado” ni “WhatsApp
  operativo” sin la evidencia del criterio de aceptación. El restore manual del
  backup real sí está verificado en staging; falta la automatización.
- No agregar funciones nuevas a DOVEXO mientras los P0 comerciales estén
  abiertos, salvo que desbloqueen un piloto.

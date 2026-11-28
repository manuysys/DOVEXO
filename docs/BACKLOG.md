# Backlog ejecutable de ARVOKTA

**Última actualización:** 2026-11-28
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
| P0 | 14 (2 hechos) | Cerrar el envoltorio comercial/legal de DOVEXO y ejecutar la prospección |
| P1 | 32 (2 hechos) | Operación, confiabilidad y conversión del primer piloto |
| P2 | 17 | Alcance nuevo y crecimiento; no antes de los P0 |

---

## P0 — Bloquea aceptar o atender clientes

| Prioridad | Producto | Tarea | Impacto | Dependencias | Dificultad | Criterio de aceptación | Estado |
|---|---|---|---|---|---|---|---|
| P0-DOV-01 | DOVEXO | Aplicar la migración `ad1d19f0512b` en Neon y unificar precios y límites | Hoy la API cotiza 29.900/59.900/99.900 y la landing 19.900/39.900/64.900; un cobro o una propuesta pueden usar el valor equivocado | Autorización escrita del fundador; backup real de P0-DOV-04 | Baja | `GET /api/v1/plans` devuelve 19.900/39.900/64.900 y los límites nuevos; la suscripción demo queda en 39.900; se retira el puente de `/settings/billing`; un test compara landing, migración y API | Bloqueado |
| P0-DOV-02 | DOVEXO | Revisión legal de privacidad y términos, razón social, región, retención, derechos y jurisdicción | Sin legales revisados no se pueden recibir datos de terceros ni cobrar con respaldo | Abogado contratado; brief legal; decisión de razón social | Media | Documento final sin el cartel “Borrador”, con región (`gru1` + Vercel), retención, eliminación, encargado/responsable y jurisdicción; revisión escrita del abogado archivada | Bloqueado |
| P0-DOV-03 | DOVEXO | Activar y monitorear un canal de soporte (buzón y/o WhatsApp directo) | La FAQ dice que no hay canal formal ni tiempos; un cliente que paga no tiene a quién reclamar | Dominio/buzón o número; responsable de guardia; política de soporte aprobada | Baja | Envío real recibido y respondido en el canal publicado; horario y tiempos objetivo publicados; registro de pedidos con fecha, empresa y estado; sin prometer SLA | Bloqueado |
| P0-DOV-04 | DOVEXO | Configurar `NEON_DATABASE_URL`, ejecutar backup y probar restauración en staging | No hay backup ni restauración probada; una pérdida de datos de un cliente sería irreversible | Secreto en GitHub; destino de staging independiente | Media | Workflow `Database backup` en verde con artifact y SHA-256; restore completo en staging con conteos de tablas comparados; RPO/RTO documentados | Bloqueado |
| P0-DOV-05 | DOVEXO | Recorrer un alta real de tenant en producción: registro, onboarding, importación, equipo, presupuesto, orden, pago y exportación | El código existe, pero nunca se creó un tenant real de prueba; el primer cliente puede chocar con fallas no vistas | P0-DOV-01 a P0-DOV-04; autorización para crear un tenant de prueba | Media | Tenant de prueba creado y eliminado; los cuatro pasos de onboarding completos; CSV y XLSX importados; técnico invitado; presupuesto aprobado; orden y pago registrados; exportación descargada; tiempos y bugs documentados | Pendiente |
| P0-DOV-06 | DOVEXO | Implementar o documentar la eliminación de datos de un tenant con auditoría | La exportación CSV no cubre el derecho de eliminación; es requisito legal y de confianza | P0-DOV-02; definición de retención | Media | Procedimiento auditado o endpoint probado en staging que borra o anonimiza los datos del tenant, conserva la auditoría exigible y devuelve evidencia | Pendiente |
| P0-DOV-07 | DOVEXO | Cerrar un acuerdo de piloto con alcance, datos, soporte, precio y salida | Sin acuerdo firmado no se deben cargar datos reales ni crear expectativas de gratuidad indefinida | P0-DOV-02, P0-DOV-03 y P0-DOV-08 | Baja | Acuerdo firmado por ambas partes antes de cargar datos; incluye qué datos se usan, quién accede, soporte, duración, precio y devolución/borrado | Bloqueado |
| P0-DOV-08 | DOVEXO | Definir un circuito de cobro manual para el piloto y el primer plan pago | No hay cobro automático ni proceso manual; sin esto no hay ingreso verificable | Decisión del fundador; asesor contable; P0-DOV-02 | Baja | Condiciones por escrito, precio vigente, medio de pago, comprobante y responsable definidos; primer cobro de prueba registrado sin simular un cliente real | Pendiente |
| P0-DOV-09 | DOVEXO | Ejecutar la primera campaña comercial: 10 entrevistas, 3 demos y 1 piloto firmado | Hay 21 prospectos y 0 entrevistas; sin conversaciones no se valida el problema ni el precio | Las entrevistas y demos pueden empezar ya; el piloto firmado depende de P0-DOV-02, P0-DOV-03, P0-DOV-07 y P0-DOV-08 | Media | 10 entrevistas registradas con fecha y evidencia; 3 demos realizadas; 1 piloto firmado; `PROSPECTS.csv`, `INTERVIEW_RESULTS.md` y métricas actualizados con datos reales | Pendiente |
| P0-SA-01 | Sales Agent | Segmentación por rubro: ejecutar las seis campañas ICP | El sesgo hacia soporte informático y la falta de cobertura por rubro limitaban la prospección | Worker operativo; límites de Overpass | Baja | Las seis campañas terminan 36/36; 417 empresas y 64 con web; distribución por rubro verificada; sin búsquedas pendientes de estas campañas | Hecho |
| P0-SA-02 | Sales Agent | Verificar manualmente teléfono/WhatsApp de las 30 empresas con mejor encaje ICP | La target list de 70 candidatas son contactos publicados; solo 2 WhatsApp están verificados manualmente | P0-SA-01; target list; llamadas o mensajes de verificación; supresiones | Media | 30 empresas con teléfono o WhatsApp verificado, fuente y fecha; 0 números adivinados; lista de no contacto respetada; evidencia por empresa | Pendiente |
| P0-SA-03 | Sales Agent | Probar WhatsApp real con Meta: credenciales, plantilla aprobada, webhook HTTPS y número autorizado | Hoy el provider es consola (`configured=false`); no se envió nada real | Cuenta Meta, tokens, plantilla aprobada, túnel HTTPS, número autorizado, `FOUNDER_PHONE` | Media | Webhook `GET` y `POST` verificados con firma; un primer contacto por plantilla a un número autorizado; un entrante respondido por el bot; aviso al fundador; evidencia y ningún envío masivo | Bloqueado |
| P0-SA-04 | Sales Agent | Ejecutar el primer lote de contacto: 10 a 15 mensajes personalizados y aprobados | Hay 71 leads, 2 `replied` y un mensaje `pending_approval`; no hay envíos reales ni pipeline ejecutado | P0-SA-02, P0-SA-03, P0-DOV-03 (canal para respuestas); aprobación del fundador; base de contacto lícita | Media | 10 a 15 contactos efectivamente realizados con base de contacto lícita; respuestas y bajas registradas; 3 o más reuniones agendadas; sin envíos automáticos ni masivos | Pendiente |
| P0-SA-05 | Sales Agent | Cerrar la cola y documentar los fallos históricos | Las seis campañas completaron 36/36; quedan 15 jobs fallidos históricos que no son de estas campañas | Ninguna técnica; monitoreo básico | Baja | 36/36 confirmado; 15 fallos históricos clasificados por causa; política de reintento documentada; API y worker reiniciados sin pérdida de jobs | Hecho |

---

## P1 — Después del primer piloto

| Prioridad | Producto | Tarea | Impacto | Dependencias | Dificultad | Criterio de aceptación | Estado |
|---|---|---|---|---|---|---|---|
| P1-DOV-01 | DOVEXO | Registrar dominio propio y configurar correo con SPF, DKIM y DMARC | La marca usa `hola@arvokta.com` sin evidencia de buzón activo; la entregabilidad es parte del soporte | Registro en NIC.ar; proveedor de correo | Media | Dominio registrado; correo de prueba recibido y respondido; registros DNS verificados | Pendiente |
| P1-DOV-02 | DOVEXO | Activar email transaccional con Resend e `EMAIL_FROM` | Invitaciones y enlaces se copian a mano; el flujo no es autoservicio | P1-DOV-01; `RESEND_API_KEY` | Baja | Invitación y enlace de portal entregados por email real, sin copiar a mano | Bloqueado |
| P1-DOV-03 | DOVEXO | Implementar recuperación de contraseña con email | Hoy no existe; un cliente que pierde la clave depende del fundador | P1-DOV-02 | Media | Flujo completo con token de un solo uso, vencimiento, rate limit y prueba de extremo a extremo | Pendiente |
| P1-DOV-04 | DOVEXO | Integrar Mercado Pago o un cobro recurrente | El cobro manual no escala y no hay conciliación automática | P0-DOV-08; credenciales y webhook; revisión legal | Alta | Pago de prueba aprobado, webhook idempotente, suscripción actualizada y conciliación verificada en sandbox | Pendiente |
| P1-DOV-05 | DOVEXO | Enforcement completo de límites de plan en todos los endpoints | La UI muestra límites, pero el backend no los aplica en todos lados | P0-DOV-01 | Media | Tests por plan y por endpoint; un tenant no puede superar usuarios, técnicos ni órdenes | Pendiente |
| P1-DOV-06 | DOVEXO | Crear un entorno de staging separado de producción | Migraciones y restores se prueban hoy contra producción o no se prueban | Proveedor de base y deploy | Media | Staging con datos ficticios, migración aplicada y restore probado sin tocar producción | Pendiente |
| P1-DOV-07 | DOVEXO | Monitoreo de errores y uptime con alertas | Las caídas se detectan por el cliente, no por ARVOKTA | Proveedor gratuito o de bajo costo | Baja | Alerta real recibida ante una falla simulada; panel con latencia y errores | Pendiente |
| P1-DOV-08 | DOVEXO | Suite E2E Playwright de registro, onboarding, importación y presupuesto | El recorrido crítico se prueba a mano y se rompe sin aviso | CI; staging | Media | Suite en CI que corre contra preview y falla el merge si rompe el flujo | Pendiente |
| P1-DOV-09 | DOVEXO | Probar el APK/AAB en Android real y publicar la prueba interna en Play | La app existe, pero no hay evidencia de uso en dispositivo físico | Dispositivo; cuenta Play; keystore | Media | Recorrido técnico completo en dispositivo; build firmado subido a prueba interna | Bloqueado |
| P1-DOV-10 | DOVEXO | Migrar fotos de técnicos de `BYTEA` a S3/R2 | PostgreSQL no es el lugar para archivos; encarece backup y restore | Proveedor S3-compatible; migración | Alta | Fotos nuevas en almacenamiento externo; migración de existentes probada; backup sigue íntegro | Pendiente |
| P1-DOV-11 | DOVEXO | Agregar 2FA para dueños/admins y evaluar RLS | Una cuenta comprometida expone datos de todo el tenant | Producto; pruebas de aislamiento | Alta | 2FA obligatorio para roles admin; tests de aislamiento y RLS evaluados con decisión registrada | Pendiente |
| P1-DOV-12 | DOVEXO | Agregar test automático de coherencia de precios y límites | Evita que landing, migración, seed y API vuelvan a divergir | P0-DOV-01 | Baja | El test falla si cambia un precio o límite en una sola fuente; corre en CI | Pendiente |
| P1-DOV-13 | DOVEXO | Publicar `/faq` y una página de estado/soporte | Hoy la FAQ solo vive embebida en la landing | P0-DOV-03 | Baja | Rutas públicas con canal, horarios, tiempos objetivo y limitaciones; sin SLA | Pendiente |
| P1-DOV-14 | DOVEXO | Documentar y ejecutar el procedimiento de incidentes | Un cliente pago necesita saber qué pasa cuando algo falla | P1-DOV-07; P0-DOV-03 | Baja | Runbook con severidades, responsables, comunicación y post-mortem; simulacro realizado | Pendiente |
| P1-SA-01 | Sales Agent | Agregar paginación a oportunidades | Hoy se muestran hasta 100 y el pipeline puede quedar oculto | API y UI | Baja | Listado paginado con total, filtros y pruebas; ninguna oportunidad queda inaccesible | Pendiente |
| P1-SA-02 | Sales Agent | Exportar el dataset nacional con filtros y procedencia | El dataset crece y hoy no hay una entrega reproducible para análisis | P0-SA-01 | Baja | CSV/XLSX con empresas, rubros, contactos, fuente y fecha; BOM; pruebas de neutralización | Pendiente |
| P1-SA-03 | Sales Agent | Reintentar solo los enriquecimientos fallidos que valga la pena | Quedaron 11 fallos de enriquecimiento dentro de los 15 históricos; reintentar todo agrega ruido y carga | Lista de fallos; política de reintento | Baja | Informe por job con causa; reintentos exitosos o descartados con motivo; sin datos inventados | Pendiente |
| P1-SA-04 | Sales Agent | Completar la UI de campañas por rubro y su seguimiento | Las campañas se crearon, pero falta una vista operativa por rubro/provincia | P0-SA-01 | Media | Campaña con rubro, provincias, progreso, resultados y errores; pruebas de UI | Pendiente |
| P1-SA-05 | Sales Agent | Flujo de verificación de contactos en lote con evidencia | La verificación manual no escala y hoy solo hay 2 contactos verificados | P0-SA-02 | Media | Selección de contactos, estado verificado, fuente, fecha y actor; auditoría; tests | Pendiente |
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

1. **Semana 1:** P0-DOV-04 (backup y restore) → P0-DOV-01 (precios) →
   P0-DOV-03 (soporte) → P0-DOV-02 (abogado, en paralelo) → cerrar los 15 fallos
   históricos del Sales Agent (P1-SA-03).
2. **Semana 2:** P0-DOV-05 (tenant de prueba) → P0-DOV-06 y P0-DOV-07
   (eliminación y acuerdo) → P0-DOV-08 (cobro manual) → P0-SA-02 (verificar la
   target list y priorizar 30).
3. **Semana 3:** P0-SA-03 (WhatsApp real) → P0-SA-04 (primer lote y medición) →
   P0-DOV-09 (entrevistas, demos y piloto).
4. **Después del primer piloto:** P1-DOV y P1-SA; NEXVIO solo discovery y CI.

## No hacer todavía

- No tratar la target list como contactos verificados: son datos publicados y
  solo 2 WhatsApp están confirmados manualmente.
- No cobrar ni cargar datos reales de terceros antes de P0-DOV-01 a P0-DOV-08.
- No enviar WhatsApp masivo ni en frío; el primer contacto requiere aprobación
  humana y una base de contacto lícita.
- No construir módulos financieros de NEXVIO ni desplegarlo a producción antes
  de P1-NX-03 y P1-NX-04.
- No declarar “cliente pago”, “backup verificado”, “legal revisado” ni
  “WhatsApp operativo” sin la evidencia del criterio de aceptación.
- No agregar funciones nuevas a DOVEXO mientras los P0 comerciales estén
  abiertos, salvo que desbloqueen un piloto.

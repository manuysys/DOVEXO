# Proceso de incidentes de DOVEXO

**Fecha:** 2026-11-28
**Estado:** **borrador interno. No publicado. Canal pendiente de activación.**
**Alcance:** incidentes que afectan el uso de DOVEXO por parte de un piloto o
cliente, incluidos incidentes de seguridad y de datos.
**Regla:** este documento **no crea un SLA**, no promete disponibilidad ni
atención 24/7 y no reemplaza la política de soporte. Ver
[`../SUPPORT_POLICY_DRAFT.md`](../SUPPORT_POLICY_DRAFT.md).
**Documentos relacionados:**

- [`../SUPPORT_POLICY_DRAFT.md`](../SUPPORT_POLICY_DRAFT.md) — canales,
  horarios y tiempos objetivo.
- [`COMMERCIAL_READINESS_2026-11-28.md`](COMMERCIAL_READINESS_2026-11-28.md) —
  P0-03 (soporte) y P0-04 (backups).
- [`ACTIVATION_CHECKLIST.md`](ACTIVATION_CHECKLIST.md) — canal acordado por
  piloto.
- [`PILOT_AGREEMENT_DRAFT.md`](PILOT_AGREEMENT_DRAFT.md) — limitaciones y
  obligaciones.
- [`../BACKUP_RESTORE.md`](../BACKUP_RESTORE.md) — backups (sin restauración
  probada).

> **Advertencia operativa:** hoy no hay un canal de soporte activo y verificado.
> `hola@arvokta.com` figura en la marca pero **no hay evidencia de que reciba
> correo**. No publicar este proceso ni prometer sus tiempos hasta activar y
> probar el canal.

---

## 1. Definiciones

| Término | Significado |
|---|---|
| **Incidente** | Interrupción o degradación no planificada del servicio, pérdida o corrupción de datos, o evento de seguridad |
| **Pedido de soporte** | Consulta, duda de uso, error acotado con workaround o sugerencia |
| **Workaround** | Forma alternativa de seguir operando mientras se corrige la causa |
| **Contención** | Acción para evitar que el impacto crezca |
| **Postmortem** | Análisis posterior sin culpa, con causas y acciones |
| **SLA** | Compromiso contractual de nivel de servicio. **No existe** |

**Diferencia clave:** un incidente se registra y se comunica como incidente; un
pedido de soporte sigue el flujo normal. Si hay duda, se trata como incidente y
se degrada después.

---

## 2. Canal de recepción

| Canal | Uso | Estado al 2026-11-28 |
|---|---|---|
| Email `hola@arvokta.com` | Canal principal propuesto | **PENDIENTE DE ACTIVACIÓN Y VERIFICACIÓN** |
| WhatsApp directo del fundador | Solo si se acordó por escrito en el piloto | **A definir por piloto** |
| Teléfono | No ofrecido | **No disponible** |
| Chat en la app | No implementado | **No disponible** |
| Mesa de ayuda / ticketing | No implementado | **No disponible** |
| Página de estado | No existe | **No disponible** |

**Regla:** si el buzón no está activo antes de un piloto, el acuerdo de piloto
fija un medio alternativo concreto y monitoreado (Anexo C). No se publica un
canal que no funcione.

---

## 3. Severidades

La severidad la asigna quien recibe el reporte y la confirma el fundador. Si hay
duda entre dos niveles, se elige el más alto y se ajusta después.

| Severidad | Definición | Ejemplos | Primera respuesta (objetivo) | Actualización | Resolución |
|---|---|---|---|---|---|
| **S1 — Crítico** | El cliente no puede operar y no hay alternativa; o hay riesgo de datos/seguridad | Login caído para toda la empresa; API 5xx generalizada; pérdida o corrupción de datos; acceso no autorizado; exposición de datos | Mismo día hábil, esfuerzo prioritario | Al menos 2 veces en el día hábil | Sin compromiso; se informa avance |
| **S2 — Alto** | Una función central está bloqueada o degradada sin workaround razonable | No se pueden crear órdenes; no se genera el presupuesto; la agenda no carga; el portal no abre | Hasta **48 horas hábiles** | Diaria mientras siga abierto | Sin compromiso |
| **S3 — Medio** | Error acotado o función degradada con workaround | Un rol no ve un botón; error de importación en algunas filas; un reporte muestra mal un total sin afectar datos | Hasta **48 horas hábiles** | Al resolver o si cambia el estado | Se resuelve o se explica |
| **S4 — Bajo** | Cosmético, sugerencia o consulta | Texto, orden de columnas, idea de función, duda de uso | Hasta **5 días hábiles** | Al cerrar | Se registra; puede no implementarse |

**Nada de esto es un SLA.** Son objetivos internos de buena fe, sujetos a la
disponibilidad de una sola persona. No generan penalidades ni indemnización.

### 3.1 Criterios de escalamiento de severidad

Se sube a S1 si:

- afecta a todos los usuarios de un tenant;
- hay pérdida, corrupción o exposición de datos;
- hay acceso no autorizado o sospecha de intrusión;
- el cliente no puede facturar ni cobrar por el sistema;
- el incidente se repite y ya se había reportado como S2.

Se baja de severidad solo con evidencia y confirmación del cliente.

---

## 4. Flujo de atención

### 4.1 Recepción

1. Recibir el reporte por el canal acordado.
2. Acusar recibo con un identificador: `INC-2026-0001`.
3. Registrar fecha y hora (UTC y hora argentina).
4. Confirmar empresa, persona, rol y alcance.
5. Asignar severidad provisional.

**No pedir** contraseñas, tokens, bases completas ni datos sensibles. Si se
necesita un acceso, se coordina por un medio seguro y con autorización.

### 4.2 Registro

Todo incidente se registra en una planilla privada fuera del repositorio, con
los campos de §9. **No crear datos reales en el repo.**

### 4.3 Diagnóstico

1. Verificar salud de la API: `/api/v1/health/live` y `/health/ready`.
2. Confirmar si afecta a un tenant, a un rol o a todos.
3. Reproducir en el tenant demo, **nunca** en datos del cliente sin permiso.
4. Revisar logs y marcas de tiempo.
5. Revisar el estado de Vercel y Neon.
6. Registrar qué se descartó, no solo qué se encontró.

### 4.4 Contención

- Si hay riesgo de seguridad: revocar sesiones o credenciales comprometidas con
  autorización del fundador; no improvisar cambios masivos.
- Si una función genera datos incorrectos: comunicar y pedir que no se use hasta
  confirmar; no borrar evidencia.
- Si hay pérdida de datos: **no prometer recuperación**. No hay restauración
  probada.
- Si el incidente afecta a varios clientes: priorizar el aviso y evitar cambios
  simultáneos.

### 4.5 Resolución o workaround

- Aplicar la corrección mínima y verificable.
- Si no hay corrección inmediata, ofrecer un workaround claro.
- Confirmar con el cliente que puede operar.
- Registrar qué se cambió y cuándo.

### 4.6 Cierre

Se cierra cuando:

- el cliente confirma que puede operar, o
- se acordó un workaround aceptado, o
- el pedido se deriva con explicación y fecha de revisión.

**No cerrar** un incidente solo porque “ya no hay mensajes”.

### 4.7 Postmortem

Obligatorio para S1 y S2, dentro de los **5 días hábiles** posteriores al
cierre. Para S3/S4, solo si se repite o si el fundador lo pide.

---

## 5. Escalamiento

| Situación | A quién | Acción |
|---|---|---|
| Error de producto | Fundador / agente técnico | Reproducir, corregir, probar, registrar |
| Infraestructura (Vercel, Neon) | Fundador | Revisar estado del proveedor, comunicar sin especular |
| Seguridad o acceso | Fundador | Contener, preservar evidencia, rotar credenciales, evaluar aviso |
| Datos personales | Fundador + abogado | Derivar; no afirmar plazos ni cumplimiento |
| Cobro o facturación | Fundador + contador | Derivar; no improvisar |
| Cliente enojado o amenaza | Fundador | Escuchar, no discutir, registrar; evaluar pausa |
| Pedido fuera de alcance | Fundador | Explicar y registrar como no incluido |

**No hay guardia, no hay equipo de turno y no hay escalamiento 24/7.** El
fundador es el único punto de escalamiento. Si no está disponible, el canal
acordado informa el horario de atención.

---

## 6. Comunicación

### 6.1 Reglas

- Un solo hilo y un solo canal por incidente.
- Informar el estado aunque no haya solución.
- No prometer fechas de corrección que no se puedan cumplir.
- No especular con causas antes de confirmarlas.
- No compartir información de otros clientes.
- No afirmar cumplimiento normativo ni plazos legales.
- Usar hora argentina en la comunicación al cliente; UTC en el registro interno.

### 6.2 Frecuencia objetivo

| Severidad | Actualización |
|---|---|
| S1 | Al menos dos veces en el día hábil, aunque no haya novedad |
| S2 | Diaria mientras siga abierto |
| S3 | Al resolver o si cambia el estado |
| S4 | Al cerrar |

### 6.3 Mensajes base

**Acuse:**

> Recibimos tu reporte. Lo registramos como [INC-2026-0001] con severidad [S2].
> Estamos revisando. Te escribo cuando tenga una novedad o antes de [HORARIO].
> No tengo todavía una fecha de solución para darte.

**Actualización sin solución:**

> Seguimos trabajando en [INC-2026-0001]. Confirmamos que afecta a [alcance].
> Todavía no tenemos la causa ni una fecha de solución. El workaround disponible
> es [workaround]. Te vuelvo a escribir antes de [HORARIO].

**Cierre:**

> Cerramos [INC-2026-0001]. La causa fue [causa breve] y se resolvió con
> [acción]. Podés confirmarme que ya lo ves funcionando. Si vuelve a pasar,
> respondé en este mismo hilo.

---

## 7. Incidentes de seguridad y datos

1. **Contener primero:** revocar accesos comprometidos, aislar la cuenta
   afectada y evitar cambios que destruyan evidencia.
2. **Preservar evidencia:** no borrar logs, mensajes ni capturas.
3. **No improvisar notificaciones legales.** La obligación de informar a
   titulares o autoridades debe evaluarla el abogado. **No afirmar plazos.**
4. **No prometer recuperación de datos.** Al 2026-11-28 no hay restauración
   probada.
5. **No borrar datos del tenant.** La eliminación no está implementada; se
   acuerda un procedimiento manual auditado.
6. **Documentar cadena de acciones:** quién accedió, cuándo y con qué
   autorización.
7. **Evaluar pausa del piloto** si el riesgo sigue abierto.

**No afirmar** que DOVEXO cumple la Ley 25.326 ni ninguna normativa: la revisión
legal está pendiente.

---

## 8. Registro del incidente

Planilla privada fuera del repositorio. Campos mínimos:

| Campo | Ejemplo |
|---|---|
| ID | `INC-2026-0001` |
| Detectado | Fecha y hora UTC / ART |
| Reportado por | Empresa, persona, rol |
| Canal | Email / WhatsApp acordado |
| Severidad | S1–S4 |
| Alcance | Un usuario / un tenant / todos |
| Resumen | Una frase |
| Esperado vs. real | Qué debía pasar y qué pasó |
| Pasos para reproducir | Sin credenciales |
| Evidencia | Captura, mensaje de error, request ID |
| Workaround | Si existe |
| Estado | abierto / contenido / en curso / esperando cliente / resuelto / cerrado |
| Responsable | Fundador |
| Primera respuesta | Fecha y hora |
| Comunicaciones | Fechas y resumen |
| Causa | Confirmada o “no determinada” |
| Resolución | Qué se hizo |
| Acciones posteriores | Issue, backlog, cambio |
| Postmortem | Sí/No y fecha |

**Retención:** la mínima necesaria; el plazo formal queda pendiente de definición
legal.

---

## 9. Plantilla de incidencia

Copiar y completar. No incluir credenciales ni datos sensibles.

```text
INCIDENTE
ID: INC-2026-____
Detectado: ____-__-__ __:__ UTC (__:__ ART)
Reportado por: ______________________ (empresa / persona / rol)
Canal: ______________________________
Severidad: S__ (S1 crítico / S2 alto / S3 medio / S4 bajo)
Alcance: un usuario / un tenant / todos los tenants
Estado: abierto / contenido / en curso / esperando cliente / resuelto / cerrado

RESUMEN
______________________________________________________________________

QUÉ ESPERABA EL CLIENTE
______________________________________________________________________

QUÉ PASÓ REALMENTE
______________________________________________________________________

PASOS PARA REPRODUCIR
1. ____________________________________________________________
2. ____________________________________________________________
3. ____________________________________________________________

EVIDENCIA
- Captura / mensaje de error: __________________________________
- Request ID / hora aproximada: ________________________________
- Tenant / usuario afectado: ___________________________________

IMPACTO
- Operación afectada: __________________________________________
- Datos afectados: sí / no / a confirmar
- Workaround: _________________________________________________

CONTENCIÓN
- Acción: _____________________________________________________
- Autorizó: ___________________________________________________
- Fecha y hora: _______________________________________________

COMUNICACIONES
- Acuse: ______________________________________________________
- Actualizaciones: ______________________________________________

CAUSA
- Confirmada / no determinada: _________________________________
- Detalle: ____________________________________________________

RESOLUCIÓN
- Acción: _____________________________________________________
- Verificado por: _____________________________________________
- Fecha de cierre: ____________________________________________

POSTMORTEM
- Requerido: sí / no
- Fecha: ______________________________________________________
- Acciones: ___________________________________________________
```

---

## 10. Plantilla de postmortem

```text
POSTMORTEM — INC-2026-____

1. Resumen
   Qué pasó, en 3–5 líneas.

2. Impacto
   Empresas y usuarios afectados, duración, datos comprometidos,
   trabajo perdido, soporte consumido.

3. Línea de tiempo
   - __:__ UTC — detección
   - __:__ UTC — acuse
   - __:__ UTC — contención
   - __:__ UTC — workaround
   - __:__ UTC — resolución
   - __:__ UTC — cierre

4. Causa raíz
   Confirmada o hipótesis. No presentar una hipótesis como hecho.

5. Factores contribuyentes
   Proceso, monitoreo, pruebas, documentación, dependencia de una persona.

6. Detección y respuesta
   Qué funcionó, qué falló, cuánto tardó cada etapa.

7. Acciones
   | Acción | Responsable | Fecha | Estado |
   |---|---|---|---|
   | | | | |

8. Comunicación al cliente
   Qué se dijo, cuándo y por qué canal.

9. Revisión legal
   ¿Hubo datos personales? ¿Requiere abogado? Sí / no / a confirmar.

10. Lecciones
    Qué se cambia en el producto, el proceso o la documentación.
```

**Regla:** el postmortem es sin culpa. Busca causas y acciones, no responsables.

---

## 11. Limitaciones reales

1. **Una sola persona** atiende, diagnostica y corrige.
2. **Sin guardia ni atención 24/7.**
3. **Sin SLA ni compromiso contractual.**
4. **Sin monitoreo de errores ni alertas automáticas.** La detección depende de
   un reporte o de que el fundador lo note.
5. **Sin página de estado.**
6. **Sin herramienta de tickets.** El registro es una planilla privada.
7. **Infraestructura en planes Free** (Vercel Hobby, Neon Free): cold starts,
   límites y caídas del proveedor.
8. **Sin backup con restauración probada.** No se puede prometer recuperación.
9. **Sin eliminación de tenant.**
10. **Sin email transaccional:** las notificaciones son in-app y los enlaces se
    copian a mano.
11. **Sin canal de soporte activo al 2026-11-28.**

Estas limitaciones se explican al cliente **antes** del piloto, no después de un
incidente.

---

## 12. Checklist para activar este proceso

- [ ] Crear y verificar el buzón de soporte.
- [ ] Configurar SPF, DKIM y DMARC del dominio.
- [ ] Enviar y responder un correo de prueba desde una cuenta externa.
- [ ] Definir quién monitorea y en qué horario.
- [ ] Crear la planilla privada de incidentes.
- [ ] Definir el canal alternativo por piloto (Anexo C).
- [ ] Probar un incidente simulado de punta a punta.
- [ ] Medir el tiempo real de primera respuesta.
- [ ] Revisar el texto con el abogado antes de publicarlo.
- [ ] Recién entonces publicar el proceso, sin marca de borrador.

**Estado al 2026-11-28:** ninguno de estos ítems está ejecutado.

---

## 13. Decisiones pendientes del fundador

1. Buzón y proveedor de correo definitivos.
2. Horario real de atención.
3. Si se ofrece WhatsApp directo en pilotos y con qué número.
4. Si se adopta una herramienta de tickets o una planilla.
5. Quién atiende cuando el fundador no está.
6. Qué se comunica en un incidente de seguridad y por qué canal.
7. Política de retención de registros de incidentes (requiere abogado).
8. Criterio para pausar un piloto por un incidente abierto.

Hasta que estas decisiones estén tomadas, este documento **no se publica** y no
se promete soporte formal en ninguna propuesta.

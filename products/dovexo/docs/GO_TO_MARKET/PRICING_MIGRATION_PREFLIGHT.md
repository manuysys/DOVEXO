# Preflight de migración de precios `ad1d19f0512b`

**Fecha:** 2026-11-28
**Estado:** **PREFLIGHT. No ejecutar.** No hay autorización para migrar
producción.
**Objetivo:** dejar listo el procedimiento para alinear la base con la landing,
con verificación previa, backup, staging, rollback y criterios de aceptación.

> **No ejecutar `alembic upgrade` contra producción en esta sesión.** El
> presente documento es un plan. La ejecución requiere autorización escrita del
> fundador y las precondiciones de la sección 4.

---

## 1. Estado actual verificado

| Superficie | Starter | Professional | Business | Evidencia |
|---|---|---|---|---|
| Landing (`apps/web/src/lib/brand.ts`) | 19.900 | 39.900 | 64.900 | HTML de producción |
| `GET /api/v1/plans` (login demo) | 29.900 | 59.900 | 99.900 | Respuesta de producción |
| `GET /api/v1/subscription` (tenant demo) | — | 59.900 | — | Respuesta de producción |
| Migración `ad1d19f0512b` | 19.900 | 39.900 | 64.900 | Código, **no aplicada en Neon** |

La migración vive en
`apps/api/migrations/versions/ad1d19f0512b_update_plan_pricing_and_demo_snapshot.py`
y su revisión padre es `e5f6a7b8c9d0`.

**Nota:** `/settings/billing` muestra los valores nuevos mediante un “puente de
display” explícito en
`apps/web/src/app/(app)/settings/billing/page.tsx`. Ese puente debe retirarse
**después** de migrar y verificar, no antes.

---

## 2. Qué hace la migración

### Upgrade

1. Actualiza `plans.price_ars` y `plans.limits` para `starter`, `professional`
   y `business`:
   - Starter: 19.900; `max_users=1`, `max_technicians=1`,
     `max_orders_per_month=100`.
   - Professional: 39.900; `max_users=3`, `max_technicians=5`,
     `max_orders_per_month=1000`.
   - Business: 64.900; `max_users=5`, `max_technicians=20`,
     `max_orders_per_month=10000`.
2. Elimina `ai_monthly_tokens` de los límites de los tres planes. El límite de
   IA pasa a ser global y configurable en el backend.
3. Actualiza el `price_snapshot` de la suscripción del tenant `servicios-demo`
   al plan `professional` a **39.900**. Si no existe esa suscripción, el
   `UPDATE` no afecta filas (no-op).

**No toca** otras suscripciones, tenants, clientes ni datos operativos. **No
cambia el esquema**: solo datos.

### Downgrade

1. Restaura 29.900 / 59.900 / 99.900 y los límites viejos, incluido
   `ai_monthly_tokens` (50.000 / 200.000 / 1.000.000).
2. Restaura el snapshot demo a 59.900.

---

## 3. Por qué está bloqueado

| Bloqueo | Detalle |
|---|---|
| Autorización | No hay autorización del fundador para modificar producción. |
| Secreto local | Existe `DATABASE_URL_SYNC` en el `.env` local, pero **no se leyó ni se imprimió su valor** y no hay autorización para usarlo contra producción. |
| Backup | No hay backup verificado ni restauración probada. |
| Staging | No hay entorno de staging separado. |
| Ventana | No se definió horario ni comunicación. |
| Deuda asociada | El puente de display de `/settings/billing` sigue activo. |

**Regla:** sin backup verificado y sin autorización escrita, la migración es
**NO-GO**.

---

## 4. Precondiciones (todas obligatorias)

- [ ] Autorización escrita del fundador, con fecha y alcance.
- [ ] Confirmación de que `e5f6a7b8c9d0` es la revisión actual en Neon.
- [ ] Backup real con artifact, SHA-256 y verificación de que no está vacío.
- [ ] Restauración de ese backup en staging, con conteos coherentes.
- [ ] Verificación de que `ad1d19f0512b` es la única revisión pendiente hasta
      `head` (o decisión explícita de aplicar otras).
- [ ] Ventana definida y aviso a los usuarios de la demo.
- [ ] Plan de rollback probado en staging.
- [ ] Responsable de ejecutar y responsable de verificar (pueden ser la misma
      persona, pero deben quedar registrados).

---

## 5. Verificación previa (solo lectura)

Ejecutar desde `products/dovexo/apps/api`. **No imprimir cadenas de conexión ni
secretos.**

```powershell
# 1. Revisión actual y heads. No modifica nada.
uv run alembic current
uv run alembic heads
uv run alembic history -r e5f6a7b8c9d0:head

# 2. Confirmar a qué host/base apunta la configuración SIN mostrar la clave.
uv run python -c "from sqlalchemy.engine import make_url; from app.core.config import settings; u=make_url(settings.database_url_sync); print({'host': u.host, 'port': u.port, 'database': u.database, 'driver': u.drivername})"
```

```powershell
# 3. Estado de los planes, sin imprimir la cadena de conexión.
uv run python -c "from sqlalchemy import create_engine, text; from app.core.config import settings; e=create_engine(settings.database_url_sync); print(e.connect().execute(text('SELECT code, price_ars, limits FROM plans ORDER BY price_ars')).all())"
```

Si se usa `psql`, convertir antes la URL al formato `postgresql://` (sin el
sufijo `+psycopg`) y no pegarla en la consola.

Verificación de API (sin escribir credenciales en el documento):

```powershell
# Token: obtenerlo con la cuenta demo según docs/DEMO.md. No pegar la contraseña acá.
$headers = @{ Authorization = "Bearer $env:DOVEXO_DEMO_TOKEN" }
Invoke-RestMethod -Uri "https://saas-gestion-api.vercel.app/api/v1/plans" -Headers $headers |
  ConvertTo-Json -Depth 5
Invoke-RestMethod -Uri "https://saas-gestion-api.vercel.app/api/v1/subscription" -Headers $headers |
  ConvertTo-Json -Depth 5
```

**Resultado esperado antes de migrar:** planes 29900/59900/99900 y suscripción
demo 59900.

---

## 6. Backup previo (obligatorio)

1. Disparar el workflow de backup (`workflow_dispatch`) o ejecutar el
   procedimiento de `docs/BACKUP_RESTORE.md` contra Neon.
2. Confirmar que el artifact existe, no está vacío y tiene SHA-256.
3. Descargar el dump y verificar el hash.
4. **No continuar** si el workflow falla o si el artifact no aparece.
5. Restaurar ese dump en staging y verificar:
   - `alembic current` = `e5f6a7b8c9d0`;
   - conteos de `tenants`, `users`, `customers`, `work_orders`, `quotes`;
   - login de prueba y lectura del dashboard.

**Estado actual:** no hay backup verificado. Este paso es el primer bloqueo
real a resolver.

---

## 7. Staging

Hoy no existe un entorno de staging separado. Opciones, en orden de preferencia:

1. **Rama de Neon** (branch) creada desde la base de producción, con una URL
   distinta. Requiere acceso a la consola de Neon y autorización.
2. **Restauración local** del dump en el PostgreSQL portable, con
   `DATABASE_URL_SYNC` apuntando a la base local. No usar el `.env` de
   producción.
3. **Base nueva** en Neon para staging, si el plan lo permite.

En staging:

```powershell
uv run alembic upgrade ad1d19f0512b
```

Luego repetir las consultas de la sección 5 y comparar con los valores
esperados. Si algo falla, probar el downgrade antes de tocar producción.

---

## 8. Secuencia de ejecución (solo con autorización)

1. Avisar la ventana y el cambio.
2. Confirmar backup y restore en staging.
3. Confirmar revisión actual `e5f6a7b8c9d0`.
4. Ejecutar **explícitamente** la revisión, no `head`:

   ```powershell
   uv run alembic upgrade ad1d19f0512b
   ```

5. Verificar de inmediato:
   - `alembic current` = `ad1d19f0512b`;
   - `plans` con 19900/39900/64900;
   - `/api/v1/plans` con los tres valores nuevos;
   - `/api/v1/subscription` del demo con 39900;
   - landing sin cambios;
   - exportación CSV sigue respondiendo 200.
6. Si algo falla: evaluar rollback (sección 9) y comunicar.
7. Registrar evidencia (sección 12).

**Por qué `upgrade ad1d19f0512b` y no `head`:** evita aplicar otras revisiones
pendientes sin revisarlas. Si `alembic heads` muestra más de una ruta, detenerse
y analizar.

---

## 9. Rollback

**Opción A — downgrade de la migración:**

```powershell
uv run alembic downgrade e5f6a7b8c9d0
```

Restaura precios viejos, límites con `ai_monthly_tokens` y snapshot demo
59.900. Es la opción más rápida y no requiere restore completo.

**Opción B — restaurar el backup previo:** usar si el downgrade falla o si se
detecta cualquier otra modificación inesperada. Restaurar **solo** sobre
staging o sobre producción con autorización explícita; nunca ejecutar un reset
global.

**Después del rollback:** verificar `/api/v1/plans`, `/api/v1/subscription` y
que el puente de display siga funcionando.

---

## 10. Criterios de aceptación

| # | Criterio | Evidencia |
|---|---|---|
| 1 | Revisión aplicada | `alembic current` = `ad1d19f0512b` |
| 2 | Planes alineados | `SELECT` y `/api/v1/plans` con 19900/39900/64900 |
| 3 | Límites correctos | `max_users`, `max_technicians`, `max_orders_per_month` según sección 2 |
| 4 | Sin tokens de IA por plan | `limits` sin `ai_monthly_tokens` |
| 5 | Suscripción demo | `/api/v1/subscription` = Professional 39900 |
| 6 | Sin regresiones | Landing, login, dashboard y exportación CSV 200 |
| 7 | Deuda retirada | Puente de display eliminado en un cambio posterior |
| 8 | Documentación | `PRICING_VALIDATION.md`, `PROJECT_STATUS.md` y `CHANGELOG.md` actualizados |

---

## 11. Qué no hacer

- No ejecutar la migración sin autorización escrita.
- No leer, imprimir ni copiar el valor de `DATABASE_URL_SYNC`.
- No apuntar el `.env` local a producción “para probar”.
- No usar `alembic upgrade head` sin revisar qué revisiones aplica.
- No editar filas de `plans` a mano en Neon.
- No correr el downgrade en producción sin autorización.
- No prometer precios definitivos hasta verificar la API.
- No borrar el puente de display antes de migrar.

---

## 12. Registro de evidencia (plantilla)

| Campo | Valor |
|---|---|
| Fecha y hora | |
| Autorización (referencia) | |
| Revisión previa | `e5f6a7b8c9d0` |
| Backup usado (artifact/SHA-256) | |
| Restore en staging (resultado) | |
| Comando ejecutado | `alembic upgrade ad1d19f0512b` |
| Revisión posterior | |
| `/api/v1/plans` | |
| `/api/v1/subscription` | |
| Incidencias | |
| Rollback (sí/no) | |
| Verificado por | |

---

## 13. Decisión requerida

El fundador debe decidir:

1. Si autoriza la migración y en qué ventana.
2. Cómo se obtiene el backup previo y dónde se restaura.
3. Si se crea una rama de Neon para staging o se usa el PostgreSQL local.
4. Quién ejecuta y quién verifica.

Hasta entonces, la landing y la API siguen con precios distintos y **no se debe
cotizar contra el panel ni contra la API**.

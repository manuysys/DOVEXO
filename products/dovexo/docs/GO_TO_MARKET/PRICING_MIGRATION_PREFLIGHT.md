# Preflight de migración de precios y cupos `ad1d19f0512b` → `f3a7c1d9e5b2`

**Fecha:** 2026-11-28
**Estado:** **EJECUTADO el 2026-11-30** con autorización del fundador. Se
aplicaron `ad1d19f0512b` y luego `f3a7c1d9e5b2` en la base de producción; el
documento queda como registro del procedimiento y de los criterios usados.
**Objetivo:** dejar listo el procedimiento para alinear la base con los precios
oficiales y los cupos v2, con verificación previa, backup, staging, rollback y
criterios de aceptación.

> **Resultado:** la base quedó en `f3a7c1d9e5b2`, con 29.900/59.900/99.900,
> cupos v2, sin `ai_monthly_tokens` y demo 59.900. **No se desplegó** la landing
> ni la API. La autorización fue específica para estas dos migraciones; no se
> autorizó ningún otro cambio.

---

## 1. Estado actual

### 1.1 Precios y cupos

| Superficie | Starter | Professional | Business | Evidencia |
|---|---|---|---|---|
| Landing (`apps/web/src/lib/brand.ts`) | 29.900 | 59.900 | 99.900 | Código local actualizado; **reverificar el HTML desplegado** antes de cotizar |
| `/settings/billing` | 29.900 | 59.900 | 99.900 | Código local actualizado; confirmar el deployment |
| `GET /api/v1/plans` (login demo) | 29.900 | 59.900 | 99.900 | Respuesta de producción |
| `GET /api/v1/subscription` (tenant demo) | — | 59.900 | — | Respuesta de producción |
| Base de producción: `plans.price_ars` | 29.900 | 59.900 | 99.900 | **VERIFICADO** el 2026-11-30 |
| Base de producción: `plans.limits` | 1/1/100 | 3/5/1.000 | 5/20/10.000 | **VERIFICADO** el 2026-11-30; sin `ai_monthly_tokens` |
| Migración `ad1d19f0512b` | 19.900 | 39.900 | 64.900 | **APLICADA** el 2026-11-30 como paso intermedio |
| Migración `f3a7c1d9e5b2` | 29.900 | 59.900 | 99.900 | **APLICADA** el 2026-11-30; Alembic final `f3a7c1d9e5b2` |

Los cupos viejos que conserva la base son `max_users` 1 / 5 / 20,
`max_technicians` 1 / 5 / 20, `max_orders_per_month` 100 / 1.000 / 10.000 y
`ai_monthly_tokens` 50.000 / 200.000 / 1.000.000. Los cupos v2 oficiales son
`max_users` **1 / 3 / 5**, `max_technicians` 1 / 5 / 20,
`max_orders_per_month` 100 / 1.000 / 10.000 y **sin** `ai_monthly_tokens`.

### 1.2 Qué cambia al aplicar las dos migraciones juntas

Las migraciones están encadenadas:

```text
e5f6a7b8c9d0  →  ad1d19f0512b  →  f3a7c1d9e5b2
```

- `ad1d19f0512b` baja los precios a 19.900 / 39.900 / 64.900, instala los cupos
  v2, quita `ai_monthly_tokens` y deja el snapshot demo en 39.900.
- `f3a7c1d9e5b2` vuelve a fijar los precios oficiales 29.900 / 59.900 / 99.900,
  reescribe los mismos cupos v2 sin tokens y deja el snapshot demo en 59.900.

**Consecuencia:** aplicar solo `ad1d19f0512b` dejaría la base con precios
**19.900 / 39.900 / 64.900** y el snapshot demo en **39.900**. Para llegar a los
precios oficiales hay que aplicar la cadena completa hasta `f3a7c1d9e5b2`.

Aplicadas las dos, y si la base está como se reporta, el efecto neto sobre los
precios y el snapshot demo es **nulo** (29.900 / 59.900 / 99.900 y demo 59.900).
El cambio real es de **cupos y tokens**: `max_users` pasa de 1 / 5 / 20 a
**1 / 3 / 5** y desaparecen los `ai_monthly_tokens` por plan.

---

## 2. Qué hace cada migración

### 2.1 `ad1d19f0512b` — cupos v2 (precios viejos)

Archivo:
`apps/api/migrations/versions/ad1d19f0512b_update_plan_pricing_and_demo_snapshot.py`.
Revisión padre: `e5f6a7b8c9d0`.

**Upgrade:**

1. Actualiza `plans.price_ars` y `plans.limits`:
   - Starter: **19.900**; `max_users=1`, `max_technicians=1`,
     `max_orders_per_month=100`.
   - Professional: **39.900**; `max_users=3`, `max_technicians=5`,
     `max_orders_per_month=1000`.
   - Business: **64.900**; `max_users=5`, `max_technicians=20`,
     `max_orders_per_month=10000`.
2. Elimina `ai_monthly_tokens` de los límites de los tres planes.
3. Deja el `price_snapshot` de la suscripción del tenant `servicios-demo` (plan
   `professional`) en **39.900**. Si no existe, el `UPDATE` no afecta filas.

**Downgrade:** restaura 29.900 / 59.900 / 99.900, los límites viejos con
`ai_monthly_tokens` (50.000 / 200.000 / 1.000.000) y el snapshot demo en 59.900.

### 2.2 `f3a7c1d9e5b2` — precios oficiales

Archivo:
`apps/api/migrations/versions/f3a7c1d9e5b2_align_official_plan_pricing.py`.
Revisión padre: `ad1d19f0512b`.

**Upgrade:**

1. Fija `plans.price_ars` en **29.900 / 59.900 / 99.900**.
2. Reescribe `plans.limits` con los cupos v2 (1 / 3 / 5 usuarios de oficina;
   1 / 5 / 20 técnicos; 100 / 1.000 / 10.000 órdenes) y deja el JSON sin
   `ai_monthly_tokens`.
3. Deja el snapshot de la suscripción demo `professional` en **59.900**.

**Downgrade:** vuelve a los precios v2 (19.900 / 39.900 / 64.900) y al snapshot
demo 39.900. **No reintroduce `ai_monthly_tokens`.** Por eso un downgrade de una
sola revisión no devuelve la base al estado previo a la migración.

**No toca** otras suscripciones, tenants, clientes ni datos operativos. Ninguna
de las dos cambia el esquema: solo datos.

---

## 3. Por qué está bloqueado

| Bloqueo | Detalle |
|---|---|
| Autorización | No hay autorización del fundador para modificar producción. |
| Secreto local | Existe `DATABASE_URL_SYNC` en el `.env` local, pero **no se leyó ni se imprimió su valor** y no hay autorización para usarlo contra producción. |
| Backup | No hay backup verificado ni restauración probada. |
| Staging | No hay entorno de staging separado. |
| Ventana | No se definió horario ni comunicación. |
| Revisión previa | No consta verificada la revisión actual de Neon (`e5f6a7b8c9d0`). |
| Web desplegada | La landing y `/settings/billing` están actualizadas en local; falta confirmar el deployment. |

**Regla:** sin backup verificado y sin autorización escrita, la migración es
**NO-GO**.

---

## 4. Precondiciones (todas obligatorias)

- [ ] Autorización escrita del fundador, con fecha y alcance, que incluya
      explícitamente las **dos** revisiones (`ad1d19f0512b` y `f3a7c1d9e5b2`).
- [ ] Confirmación de que `e5f6a7b8c9d0` es la revisión actual en Neon.
- [ ] Confirmación de que `ad1d19f0512b` y `f3a7c1d9e5b2` son las únicas
      revisiones pendientes hasta `head`.
- [ ] Backup real con artifact, SHA-256 y verificación de que no está vacío.
- [ ] Restauración de ese backup en staging, con conteos coherentes.
- [ ] Prueba en staging de `upgrade f3a7c1d9e5b2` y de
      `downgrade e5f6a7b8c9d0`.
- [ ] Ventana definida y aviso a los usuarios de la demo.
- [ ] Responsable de ejecutar y responsable de verificar registrados.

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

```powershell
# 4. Snapshot de la suscripción demo.
uv run python -c "from sqlalchemy import create_engine, text; from app.core.config import settings; e=create_engine(settings.database_url_sync); print(e.connect().execute(text('SELECT t.slug, p.code, s.status, s.price_snapshot FROM subscriptions s JOIN tenants t ON t.id=s.tenant_id JOIN plans p ON p.id=s.plan_id WHERE t.slug = :slug'), {'slug': 'servicios-demo'}).all())"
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

**Resultado esperado antes de migrar:**

- `alembic current` = `e5f6a7b8c9d0`.
- `plans.price_ars` = 29900 / 59900 / 99900.
- `plans.limits` con cupos viejos (`max_users` 1 / 5 / 20) y
  `ai_monthly_tokens` 50000 / 200000 / 1000000.
- Suscripción demo `professional` con `price_snapshot` 59900.

Si la revisión actual ya es otra, **detenerse**: el plan de rollback y el estado
esperado cambian.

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

En staging, aplicar **la cadena completa en un solo comando**:

```powershell
uv run alembic upgrade f3a7c1d9e5b2
```

Luego repetir las consultas de la sección 5 y comparar con los valores
esperados de la sección 10. Después probar el rollback completo:

```powershell
uv run alembic downgrade e5f6a7b8c9d0
uv run alembic upgrade f3a7c1d9e5b2
```

Si el rollback no devuelve precios 29900 / 59900 / 99900 con los cupos viejos y
los tokens, **no tocar producción**.

---

## 8. Secuencia de ejecución (solo con autorización)

1. Avisar la ventana y el cambio.
2. Confirmar backup y restore en staging.
3. Confirmar revisión actual `e5f6a7b8c9d0`.
4. Ejecutar **la cadena completa en un solo comando**:

   ```powershell
   uv run alembic upgrade f3a7c1d9e5b2
   ```

5. Verificar de inmediato:
   - `alembic current` = `f3a7c1d9e5b2`;
   - `plans.price_ars` = 29900 / 59900 / 99900;
   - `plans.limits`: `max_users` 1 / 3 / 5, `max_technicians` 1 / 5 / 20,
     `max_orders_per_month` 100 / 1000 / 10000;
   - `plans.limits` **sin** `ai_monthly_tokens`;
   - suscripción demo = Professional 59900;
   - `/api/v1/plans` con 29.900 / 59.900 / 99.900 y los cupos v2;
   - `/api/v1/subscription` del demo con 59900;
   - landing y `/settings/billing` con 29.900 / 59.900 / 99.900;
   - exportación CSV sigue respondiendo 200.
6. Si algo falla: evaluar rollback (sección 9) y comunicar.
7. Registrar evidencia (sección 12).

**Por qué un solo `upgrade f3a7c1d9e5b2` y no `upgrade ad1d19f0512b`:** el
primero aplica las dos revisiones en orden y termina en los precios oficiales.
Aplicar solo `ad1d19f0512b` dejaría precios 19.900 / 39.900 / 64.900 y el
snapshot demo en 39.900: una regresión comercial.

**Por qué no `upgrade head`:** evita aplicar otras revisiones pendientes sin
revisarlas. Si `alembic heads` muestra más de una ruta, detenerse y analizar.

---

## 9. Rollback

**Opción A — deshacer la cadena completa (recomendada):**

```powershell
uv run alembic downgrade e5f6a7b8c9d0
```

Aplica el downgrade de `f3a7c1d9e5b2` y luego el de `ad1d19f0512b`. Restaura
precios 29.900 / 59.900 / 99.900, los límites viejos (`max_users` 1 / 5 / 20),
`ai_monthly_tokens` y el snapshot demo 59.900. Es el único rollback que devuelve
la base al estado previo a la migración.

**No usar como rollback `uv run alembic downgrade ad1d19f0512b`:** solo deshace
`f3a7c1d9e5b2` y deja precios **19.900 / 39.900 / 64.900**, snapshot demo
**39.900** y los límites v2 sin tokens. No es el estado anterior.

**Opción B — restaurar el backup previo:** usar si el downgrade falla o si se
detecta cualquier otra modificación inesperada. Restaurar **solo** sobre staging
o sobre producción con autorización explícita; nunca ejecutar un reset global.

**Después del rollback:** verificar `/api/v1/plans`, `/api/v1/subscription`,
`plans.limits` y que la web siga mostrando los precios oficiales.

---

## 10. Criterios de aceptación

| # | Criterio | Evidencia |
|---|---|---|
| 1 | Cadena aplicada | `alembic current` = `f3a7c1d9e5b2` |
| 2 | Precios oficiales | `SELECT` y `/api/v1/plans` con 29900 / 59900 / 99900 |
| 3 | Cupos v2 | `max_users` 1 / 3 / 5; `max_technicians` 1 / 5 / 20; `max_orders_per_month` 100 / 1000 / 10000 |
| 4 | Sin tokens de IA por plan | `limits` sin `ai_monthly_tokens` |
| 5 | Suscripción demo | `/api/v1/subscription` = Professional 59900 |
| 6 | Web alineada | Landing y `/settings/billing` con 29900 / 59900 / 99900 |
| 7 | Sin regresiones | Login, dashboard y exportación CSV 200 |
| 8 | Rollback probado | `downgrade e5f6a7b8c9d0` en staging devuelve 29900 / 59900 / 99900 con cupos viejos y tokens |
| 9 | Documentación | `PRICING_VALIDATION.md`, `PROJECT_STATUS.md` y `CHANGELOG.md` actualizados |

**Valores finales esperados:** 29.900 / 59.900 / 99.900; `max_users` 1 / 3 / 5;
`max_technicians` 1 / 5 / 20; `max_orders_per_month` 100 / 1.000 / 10.000; sin
`ai_monthly_tokens`; demo Professional 59.900.

---

## 11. Qué no hacer

- No ejecutar la migración sin autorización escrita.
- No aplicar solo `ad1d19f0512b`: deja precios 19.900 / 39.900 / 64.900.
- No leer, imprimir ni copiar el valor de `DATABASE_URL_SYNC`.
- No apuntar el `.env` local a producción “para probar”.
- No usar `alembic upgrade head` sin revisar qué revisiones aplica.
- No editar filas de `plans` a mano en Neon.
- No correr el downgrade en producción sin autorización.
- No usar `downgrade ad1d19f0512b` como si fuera un rollback completo.
- No prometer precios definitivos hasta verificar la API y la base.
- No declarar producción migrada hasta registrar la evidencia.

---

## 12. Registro de evidencia (plantilla)

| Campo | Valor |
|---|---|
| Fecha y hora | |
| Autorización (referencia) | |
| Revisión previa | `e5f6a7b8c9d0` |
| Backup usado (artifact/SHA-256) | |
| Restore en staging (resultado) | |
| Comando ejecutado | `alembic upgrade f3a7c1d9e5b2` |
| Revisión posterior | |
| `/api/v1/plans` | |
| `plans.limits` | |
| `/api/v1/subscription` | |
| Incidencias | |
| Rollback (sí/no) | |
| Verificado por | |

---

## 13. Decisión requerida

El fundador debe decidir:

1. Si autoriza la migración de las dos revisiones y en qué ventana.
2. Cómo se obtiene el backup previo y dónde se restaura.
3. Si se crea una rama de Neon para staging o se usa el PostgreSQL local.
4. Quién ejecuta y quién verifica.

Hasta entonces, los precios oficiales son 29.900 / 59.900 / 99.900 y la base
conserva cupos viejos y tokens. **No se debe cotizar contra los cupos de la base
ni afirmar que producción ya tiene los límites v2.**

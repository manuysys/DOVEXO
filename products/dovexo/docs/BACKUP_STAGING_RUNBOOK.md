# Runbook: backup y restore en staging

Procedimiento reproducible para configurar el backup de Neon, crear una base de
staging y demostrar una restauración **sin tocar producción**. Estado al
2026-11-28.

> Regla: ninguna operación de este runbook se ejecuta contra la base de
> producción. El restore se hace siempre en una base staging separada. Un dump
> real contiene datos personales: no se sube al repositorio, no se pega en el
> chat y se borra del disco al terminar.

## 1. Estado actual y alcance

| Ítem | Estado |
| --- | --- |
| Workflow de backup diario | Existe: `.github/workflows/backup.yml`, 05:00 UTC y manual |
| Workflow de restore en staging | Existe: `.github/workflows/restore-staging.yml`, **solo manual y nunca ejecutado** (sección 14) |
| Secreto `NEON_DATABASE_URL` | **No verificado**; sin él el workflow falla con código 1 |
| Restore local con datos ficticios | **Verificado el 2026-11-28** (ver sección 10) |
| Restore de un dump real de Neon | **No ejecutado**; requiere el secreto y una base staging |
| Cifrado del dump | No implementado |
| Almacenamiento externo | No implementado; hoy solo artifact de GitHub, 14 días |
| Alerta por antigüedad | No implementada |

El workflow actual:

1. Corre todos los días a las 05:00 UTC y con `workflow_dispatch`.
2. Usa `secrets.NEON_DATABASE_URL` como variable `DATABASE_URL`.
3. Falla con código 1 si el secreto está vacío.
4. Ejecuta `pg_dump` dentro de `postgres:18` con
   `--format=custom --no-owner --no-privileges`.
5. Verifica que el archivo no esté vacío y que `pg_restore --list` lo lea.
6. Publica `backup.dump` y `backup.dump.sha256` como artifact
   `neon-backup-<run_id>` con retención de **14 días**.

Lo que el workflow **no** hace: restaurar, comparar conteos, validar FKs,
verificar la revisión de Alembic, cifrar ni copiar a un almacenamiento externo.
Un `pg_restore --list` correcto demuestra que el dump es legible, no que esté
completo.

## 2. Configurar `NEON_DATABASE_URL` (solo el fundador)

Ruta exacta en GitHub:

1. Abrir `https://github.com/manuysys/DOVEXO`.
2. **Settings** → **Secrets and variables** → **Actions**.
3. Pestaña **Secrets** → **New repository secret**.
4. Nombre: `NEON_DATABASE_URL`.
5. Valor: cadena de conexión **directa** de Neon (sin `-pooler`), con
   `sslmode=require`. Debe ser una URL que `pg_dump` acepte, por ejemplo
   `postgresql://usuario:password@ep-xxxx.c-2.gru1.aws.neon.tech/neondb?sslmode=require`.
6. **Add secret**.

Notas:

- El workflow lee un secreto de **repositorio**. Si se carga como secreto de
  organización, hay que habilitar el acceso para este repositorio.
- Usar la conexión directa, no el pooler, para dump y migraciones.
- No pegar el valor en el chat, en un issue ni en un archivo versionado.
- Alternativa por CLI, sin mostrar el valor en el historial:

  ```powershell
  gh secret set NEON_DATABASE_URL --repo manuysys/DOVEXO
  gh secret list --repo manuysys/DOVEXO
  ```

  `gh secret set` pide el valor de forma interactiva; `gh secret list` solo
  muestra nombres.

Verificación: **Actions** → **Database backup** → **Run workflow** (rama
`main`). El run debe terminar en verde y dejar el artifact
`neon-backup-<run_id>`. Si falla con “NEON_DATABASE_URL no configurada”, el
secreto no llegó al job.

## 3. Crear la base staging

Elegir **una** de estas opciones. Nunca usar la base de producción.

### Opción A — Proyecto Neon separado (recomendada)

1. En `https://console.neon.tech`, crear un proyecto `dovexo-staging` en la
   misma región que producción (`gru1`), plan Free.
2. Copiar la conexión directa del proyecto staging.
3. Crear una base dedicada cuyo nombre contenga `staging` y usarla como destino
   (`neondb`, el nombre por defecto de Neon, no se acepta: el workflow
   `restore-staging.yml` exige `staging` en el nombre de la base):

   ```sql
   CREATE DATABASE dovexo_staging_restore;
   ```

4. Guardar la URL solo en la sesión de PowerShell o en un gestor de secretos.

Ventaja: un restore destructivo (`--clean`) no puede alcanzar producción.

### Opción B — Branch de Neon

1. En el proyecto de producción: **Branches** → **New branch**.
2. Nombre: `staging-restore-YYYYMMDD`; origen: `main`.
3. Copiar la conexión directa **de la branch**, no la de `main`.
4. Confirmar dos veces que el host corresponde a la branch.
5. Si se usa el workflow automatizado, crear dentro de la branch una base con
   `staging` en el nombre para el restore: `neondb` no pasa la guarda de nombre
   de base (sección 14).

Una branch es copia-aislada, pero se recomienda la opción A para no depender de
la topología de branches ni de la ventana del plan Free.

### Opción C — PostgreSQL portable local

La instancia local ya existe en `.local/pgsql` (puerto 55432). Crear una base
vacía:

```powershell
$env:PGPASSWORD = '<password-admin-local>'
& .local\pgsql\bin\createdb.exe -h 127.0.0.1 -p 55432 -U postgres -O saas dovexo_staging_restore
Remove-Item Env:\PGPASSWORD
```

No usar `saas_gestion_dev` ni `saas_gestion_test` como destino de un dump real.

## 4. Descargar y verificar el dump

Desde GitHub:

```powershell
gh run list --repo manuysys/DOVEXO --workflow "Database backup" --limit 5
gh run download <run_id> --repo manuysys/DOVEXO -n neon-backup-<run_id> -D .local\backups\descargas
```

Verificar el hash antes de restaurar:

```powershell
$dump = Resolve-Path .local\backups\descargas\backup.dump
$expected = (Get-Content .local\backups\descargas\backup.dump.sha256).Split(' ')[0]
$actual = (Get-FileHash $dump -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actual -ne $expected.ToLowerInvariant()) { throw 'SHA-256 no coincide' }
"$actual  $dump"
```

Nunca restaurar si el hash no coincide o si `pg_restore --list` falla.

## 5. Restaurar en staging

Con el dump descargado:

```powershell
# URL de staging, solo en esta sesión. No versionar.
$env:STAGING_DATABASE_URL = 'postgresql://usuario:password@host-staging/dovexo_staging_restore?sslmode=require'

# Base vacía: sin --clean.
& .local\pgsql\bin\pg_restore.exe `
  --no-owner --no-privileges --exit-on-error `
  --dbname="$env:STAGING_DATABASE_URL" `
  .local\backups\descargas\backup.dump

if ($LASTEXITCODE -ne 0) { throw "pg_restore fallo con $LASTEXITCODE" }
Remove-Item Env:\STAGING_DATABASE_URL
```

Si la base staging no está vacía y se decide recrearla, usar
`--clean --if-exists` **solo** contra staging. Un `--clean` contra producción
borra objetos reales.

El workflow `restore-staging.yml` (sección 14) agrega guardas que este
procedimiento manual no tiene: exige `PRODUCTION_DB_HOST` configurada, una base
con `staging` en el nombre y `expected_sha256` para restaurar.

Para una base local ya creada, el mismo comando funciona cambiando la URL por
`postgresql://saas:<password>@127.0.0.1:55432/dovexo_staging_restore`.

> El mismo restore y su verificación están automatizados en el workflow
> `restore-staging.yml` (sección 14). Ese workflow no reemplaza este
> procedimiento: todavía no lo ejecutó nadie.

## 6. Verificar integridad

`pg_restore --list` y SHA-256 ya se verificaron antes de restaurar. Después del
restore, comprobar:

```powershell
$psql = '.local\pgsql\bin\psql.exe'
$db = '<db-staging>'

# Revisión de Alembic
& $psql --dbname=$db -c 'SELECT version_num FROM alembic_version;'

# Cantidad de tablas (32 al 2026-11-28; crece con cada migración)
& $psql --dbname=$db -c "SELECT count(*) FROM information_schema.tables WHERE table_schema='public';"

# FKs no validadas: debe devolver 0 filas
& $psql --dbname=$db -c "SELECT conname FROM pg_constraint WHERE contype='f' AND connamespace='public'::regnamespace AND NOT convalidated;"
```

Conteos de negocio:

```sql
SELECT 'tenants' AS tabla, count(*) FROM tenants
UNION ALL SELECT 'users', count(*) FROM users
UNION ALL SELECT 'memberships', count(*) FROM memberships
UNION ALL SELECT 'customers', count(*) FROM customers
UNION ALL SELECT 'work_orders', count(*) FROM work_orders
UNION ALL SELECT 'quotes', count(*) FROM quotes
UNION ALL SELECT 'payments', count(*) FROM payments
UNION ALL SELECT 'appointments', count(*) FROM appointments;
```

Comprobaciones de relaciones (todas deben devolver 0):

```sql
SELECT count(*) FROM quote_items qi
LEFT JOIN quotes q ON q.id = qi.quote_id
WHERE q.id IS NULL;

SELECT count(*) FROM work_orders wo
LEFT JOIN customers c ON c.id = wo.customer_id
WHERE c.id IS NULL;

SELECT count(*) FROM memberships m
LEFT JOIN users u ON u.id = m.user_id
WHERE u.id IS NULL;
```

Comprobar también que los conteos sean coherentes con la fecha del dump. No
existe un número “correcto” universal: comparar contra la base de origen o
contra el último backup verificado.

## 7. Migraciones pendientes

El dump puede ser anterior al último deploy. Aplicar migraciones **solo** contra
staging, con una variable de sesión:

```powershell
$env:DATABASE_URL_SYNC = 'postgresql+psycopg://usuario:password@host-staging/dovexo_staging_restore?sslmode=require'
cd apps/api
uv run alembic current
uv run alembic upgrade head
uv run alembic current
Remove-Item Env:\DATABASE_URL_SYNC
```

Usar conexión directa (sin pooler) y el driver `psycopg`. No guardar
`DATABASE_URL_SYNC` en `.env` ni en el repositorio. Al cerrar la terminal, la
variable desaparece.

## 8. Smoke test de la API

Levantar la API apuntando a staging, nunca a producción:

```powershell
$env:DATABASE_URL = 'postgresql+asyncpg://usuario:password@host-staging/dovexo_staging_restore?ssl=require'
$env:DATABASE_URL_SYNC = 'postgresql+psycopg://usuario:password@host-staging/dovexo_staging_restore?sslmode=require'
$env:APP_ENV = 'staging'
cd apps/api
uv run uvicorn app.main:app --host 127.0.0.1 --port 8010
```

En otra terminal:

```powershell
Invoke-RestMethod http://127.0.0.1:8010/api/v1/health/live
Invoke-RestMethod http://127.0.0.1:8010/api/v1/health/ready
```

Ambos deben responder 200. `ready` hace `SELECT 1` contra la base restaurada.
Después: detener uvicorn y borrar las variables de la sesión.

## 9. Retención, ubicación y rotación

Hoy:

- Los artifacts viven en GitHub Actions, dentro de la misma cuenta que el
  código y los secretos.
- Nombre: `neon-backup-<run_id>`.
- Retención: **14 días**. No hay copia mensual ni histórica.
- Sin cifrado. El dump contiene datos personales.
- Acceso: quien pueda administrar el repositorio puede descargarlo.

Rotación objetivo (no implementada):

| Frecuencia | Copias | Destino |
| --- | --- | --- |
| Diaria | 7 | bucket externo S3-compatible |
| Semanal (domingo) | 4 | bucket externo |
| Mensual (día 1) | 3 | bucket externo, retención larga |

Mientras no exista el bucket, la única copia es el artifact de 14 días. Eso no
alcanza para datos de clientes. El fundador debe aprobar el proveedor y la
cuenta antes de configurarlo.

## 10. Evidencia del ensayo local (2026-11-28)

Ejecutado en Windows con PostgreSQL portable 17.11, sin Neon y sin datos
reales:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/backup-restore-rehearsal.ps1
```

Resultado:

- Bases: `dovexo_rehearsal_src` (fuente) y `dovexo_rehearsal_staging`
  (destino), ambas locales y descartables.
- Esquema: 15 migraciones Alembic hasta `f3a7c1d9e5b2`.
- Datos ficticios: 2 tenants, 3 usuarios, 4 clientes, 3 solicitudes, 3 órdenes,
  2 presupuestos, 3 ítems, 2 pagos y 1 turno.
- Dump: `dovexo_rehearsal_20261128_181117.dump`, 97.667 bytes.
- SHA-256: `ae93330a033d1a9958d2e0188959a248c45af3e57f79422bac315dde7e3fd837`.
- `pg_restore --list`: 240 entradas TOC.
- Comparación: 32/32 tablas con conteos idénticos.
- FKs: 56, ninguna no validada.
- `tenants=2`, `customers=4`, `work_orders=3`, `quotes=2`.
- Relaciones huérfanas: 0.
- Alembic en staging: `f3a7c1d9e5b2`.
- Smoke `GET /api/v1/health/ready`: **200** `{"status":"ready"}`.

Verificación independiente del dump con el script genérico:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/verify-restore.ps1 `
  -BackupFile .local\backups\rehearsal\20261128_181117\dovexo_rehearsal_20261128_181117.dump `
  -StagingDatabase dovexo_staging_verify -Reset `
  -ExpectedSha256 ae93330a033d1a9958d2e0188959a248c45af3e57f79422bac315dde7e3fd837 `
  -HealthCheck
```

Resultado: PASS, 32 tablas, 56 FKs, 0 no validadas, health 200.

Limitaciones del ensayo:

- No se usó un dump de Neon ni datos de clientes.
- `pg_amcheck` no está disponible porque la extensión `amcheck` no está
  instalada en el cluster local; no se hizo verificación a nivel de índices.
- Los reportes y dumps quedan en `.local/backups/` (ignorado por git). No se
  versionaron.

## 11. Rollback e incidentes

### Si falla el restore en staging

1. No tocar producción.
2. Conservar el dump y el log completo de `pg_restore`.
3. Reintentar en una base staging **nueva**; no reutilizar una parcialmente
   restaurada.
4. Si el dump no se puede leer o el hash no coincide, tratarlo como backup
   inválido y escalar. No borrar el artifact.
5. Registrar fecha, archivo, error y decisión.

### Si hay un incidente en producción

1. El fundador confirma la decisión; no se restaura producción sin aprobación
   explícita.
2. Congelar escrituras o poner la app en mantenimiento.
3. Preferir la restauración nativa de Neon (PITR o branch al timestamp anterior)
   antes que un dump lógico.
4. Validar `health/live`, `health/ready`, login y lecturas clave.
5. Si se usa un dump, restaurarlo en una base nueva, verificar y recién después
   cambiar `DATABASE_URL`. Nunca `pg_restore --clean` sobre producción.
6. Registrar hora del incidente, RPO/RTO real, causa y acciones.

### Si el restore revela drift de migraciones

- No desplegar.
- Corregir migraciones y volver a generar el dump.
- Repetir el ensayo local y luego el restore en staging.

## 12. Checklist del fundador

- [ ] Cargar `NEON_DATABASE_URL` como secreto de repositorio (sección 2).
- [ ] Ejecutar el workflow manualmente y confirmar artifact verde.
- [ ] Crear proyecto o branch de staging en Neon.
- [ ] Descargar el artifact y verificar SHA-256.
- [ ] Restaurar en staging (sección 5) y correr las verificaciones (sección 6).
- [ ] Probar `health/ready` contra staging (sección 8).
- [ ] Registrar fecha, dump, resultado y problemas en este documento.
- [ ] Cargar `STAGING_DATABASE_URL` como secreto (sección 14).
- [ ] Configurar `PRODUCTION_DB_HOST` como variable: es **obligatoria** para
      restaurar con el workflow (sección 14).
- [ ] Crear la base staging con `staging` en el nombre (sección 3).
- [ ] Probar `restore-staging.yml` con `validate_only=true` y, después, un
      restore real con `expected_sha256`.
- [ ] Aprobar cifrado y bucket externo antes de cargar datos de clientes.
- [ ] Confirmar que el restore de producción solo se hará con aprobación
      explícita.

## 13. Lo que no está verificado

- Que `NEON_DATABASE_URL` exista y sea válida.
- Que el workflow haya corrido alguna vez con éxito contra Neon.
- Que un dump real de Neon se restaure sin errores.
- Que el dump contenga todas las tablas y datos esperados.
- El cifrado, el bucket externo y la alerta por antigüedad.
- Que el workflow `restore-staging.yml` se haya ejecutado: solo se validaron la
  sintaxis YAML y las guardas en bash, nunca contra Neon ni contra staging.
- Que `STAGING_DATABASE_URL` exista y apunte a una base separada de producción.

Hasta cerrar estos puntos, los backups **no** están probados de punta a punta.

## 14. Restore automatizado en staging (workflow manual)

> **Estado: escrito y validado en sintaxis, nunca ejecutado.** Al 2026-11-28 no
> existe `STAGING_DATABASE_URL`, no hay base staging y no corrió ningún backup
> real. Esta sección describe el flujo previsto; no es evidencia de un restore.
>
> Las guardas se endurecieron el 2026-11-28 (hallazgos A-1, M-1 y B-5): el
> restore es fail-closed sin `PRODUCTION_DB_HOST` y el run de origen se valida
> contra la API de GitHub antes de descargar.

Archivo: `.github/workflows/restore-staging.yml`.
Disparo: **solo** `workflow_dispatch`, **solo** desde la rama `main`.

### Requisitos previos

1. Artifact `neon-backup-<run_id>` publicado por `backup.yml` y todavía dentro de
   la retención de **14 días**.
2. El `run_id` se valida contra la API de GitHub **antes** de descargar: el run
   debe existir, corresponder a `.github/workflows/backup.yml`, tener
   `conclusion = success` y no venir de un pull request. Se usa `GITHUB_TOKEN`
   con `permissions: actions: read`, que el workflow ya declara.
3. Secret `STAGING_DATABASE_URL` con la conexión **directa** de staging
   (sin `-pooler`) y `sslmode=require`; también se aceptan `verify-ca` y
   `verify-full`. El workflow no lee `NEON_DATABASE_URL`. El nombre de la base
   debe contener `staging`, sin distinguir mayúsculas.
4. Variable `PRODUCTION_DB_HOST` con el host de producción. **Es obligatoria para
   restaurar**: sin ella el job falla cerrado (hallazgo A-1). Solo
   `validate_only=true` puede correr sin esta variable, porque no abre ninguna
   conexión.
5. Entorno `staging` en GitHub con revisores obligatorios (recomendado):
   **Settings** → **Environments** → **New environment** → `staging` →
   **Required reviewers**. El job declara `environment: staging`: sin aprobación
   el job no arranca, y el secret puede cargarse en ese entorno en lugar del
   repositorio.

   Variables del entorno (o del repositorio):

   | Variable | Obligatoria | Efecto |
   | --- | --- | --- |
   | `PRODUCTION_DB_HOST` | **sí, para restaurar** | Si coincide con el host de staging, el job falla. Sin ella no hay restore. |
   | `STAGING_API_URL` | no | Si está definida, consulta `GET /api/v1/health/ready` y exige 200. |

   ```powershell
   gh secret set STAGING_DATABASE_URL --repo manuysys/DOVEXO
   gh variable set PRODUCTION_DB_HOST --repo manuysys/DOVEXO --body '<host-de-produccion>'
   gh secret list --repo manuysys/DOVEXO
   ```

   `gh secret set` pide el valor de forma interactiva. No pegar el valor en un
   archivo, un issue ni el chat.

### Inputs

| Input | Obligatorio | Default | Uso |
| --- | --- | --- | --- |
| `run_id` | sí | — | ID del run de `Database backup` que subió el artifact. Solo dígitos. |
| `artifact_name` | no | `neon-backup-<run_id>` | Override del nombre del artifact. |
| `expected_sha256` | sí, para restaurar | vacío | SHA-256 del dump (64 hex). Obligatorio si `validate_only=false`; opcional con `validate_only=true`. |
| `validate_only` | no | `false` | Baja el artifact, verifica hash y `pg_restore --list`, y no abre la base. No exige secret ni `PRODUCTION_DB_HOST`. |
| `clean` | no | `false` | Restaura con `--clean --if-exists --single-transaction`. Destructivo dentro de staging; exige `PRODUCTION_DB_HOST` validada. |
| `confirm` | sí | — | `RESTORE-STAGING`. Con `clean=true` debe ser `RESTORE-STAGING-CLEAN`. |

### Qué hace el job

1. **Guardas de ejecución:** rama `main`, `confirm` correcto, `run_id` numérico,
   nombre de artifact sin rutas, `expected_sha256` presente cuando
   `validate_only=false`, y `clean` incompatible con `validate_only`.
2. **Guardas de conexión (fail-closed):** sin `PRODUCTION_DB_HOST` no se
   restaura; `STAGING_DATABASE_URL` no vacía, esquema `postgresql://`, `sslmode`
   exigido, host sin `-pooler`, host distinto de `PRODUCTION_DB_HOST` y nombre de
   base con `staging`. Con `validate_only=true` se omiten porque no se abre
   ninguna conexión. La URL se enmascara y nunca se imprime.
3. **Valida el run de origen** contra la API de GitHub: existe, `path` es
   `.github/workflows/backup.yml`, `conclusion = success` y evento distinto de
   `pull_request` y `pull_request_target`. Avisa si la rama del run no es `main`.
4. **Descarga** el artifact del run indicado con `actions/download-artifact@v4`
   usando `github.token` y `permissions: actions: read`, sin `checkout`.
5. **Verifica el dump:** existe, no está vacío, el `backup.dump.sha256` publicado
   coincide con el `sha256sum` real, coincide además con `expected_sha256`, y
   `pg_restore --list` devuelve entradas TOC.
6. **Preflight del destino:** cuenta las tablas de `public`. Sin `clean`, exige
   0 tablas; con `clean`, avisa y continúa.
7. **Restaura** con `pg_restore --no-owner --no-privileges --exit-on-error`
   dentro de `postgres:18`, la misma major que usa `backup.yml`. Con `clean`
   agrega `--clean --if-exists --single-transaction`: los `DROP` y el restore son
   atómicos y, si algo falla, la transacción se revierte.
8. **Verifica:** `SELECT 1`; tablas obligatorias (`alembic_version`, `tenants`,
   `users`, `customers`, `work_orders`, `quotes`, `payments`); exactamente una
   fila en `alembic_version`; FKs totales > 0; 0 FKs no validadas; 0 huérfanos en
   `quote_items`, `work_orders` y `memberships`. Publica conteos por tabla y la
   revisión de Alembic.
9. **Resumen** en la pestaña del run y **borrado** del dump en el runner.

### Invocación

Interfaz: **Actions** → **Restore staging (from backup artifact)** →
**Run workflow** (rama `main`) con los inputs de la tabla.

Por CLI:

```powershell
# 1) Preflight sin tocar la base: no necesita secret ni PRODUCTION_DB_HOST
gh workflow run restore-staging.yml --repo manuysys/DOVEXO --ref main `
  -f run_id=<run_id_backup> -f validate_only=true -f confirm=RESTORE-STAGING

# 2) Restore real en staging: expected_sha256 es obligatorio
gh workflow run restore-staging.yml --repo manuysys/DOVEXO --ref main `
  -f run_id=<run_id_backup> -f expected_sha256=<sha256_del_dump> `
  -f confirm=RESTORE-STAGING

gh run list --repo manuysys/DOVEXO --workflow restore-staging.yml --limit 3
gh run view <run_id_del_restore> --log
```

Para una base staging descartable que ya tiene tablas:

```powershell
gh workflow run restore-staging.yml --repo manuysys/DOVEXO --ref main `
  -f run_id=<run_id_backup> -f expected_sha256=<sha256_del_dump> `
  -f clean=true -f confirm=RESTORE-STAGING-CLEAN
```

### Limitaciones

- **El workflow no se ejecutó nunca.** El restore manual de un dump real de Neon
  sí se verificó en staging el 2026-11-30; el workflow automatizado sigue
  pendiente.
- Exige que el artifact siga disponible (14 días).
- Usa `postgres:18` para `pg_restore`; si cambia la major del servidor hay que
  actualizar `backup.yml` y este workflow.
- No aplica migraciones: solo informa `alembic_version`. `alembic upgrade head`
  sigue siendo manual (sección 7).
- No compara conteos contra la base de origen: valida consistencia interna
  (tablas, FKs, huérfanos, Alembic), no fidelidad fila por fila.
- No cifra el dump. Mientras viva el artifact, sigue en GitHub.
- La guarda anti-producción es **fail-closed**: sin `PRODUCTION_DB_HOST` no hay
  restore, ni siquiera con `clean=true`; el host de staging no puede coincidir
  con el de producción y el nombre de base debe contener `staging`. Riesgo
  residual: si `PRODUCTION_DB_HOST` se carga con un valor equivocado, la
  comparación no detecta nada; la base con `staging` en el nombre y el preflight
  de “base vacía” son la segunda barrera.
- `expected_sha256` no es una firma: el operador lo copia del run de backup. Su
  valor es fijar explícitamente qué dump se espera y evitar restauraciones
  accidentales; el control fuerte sigue siendo el `.sha256` del artifact y la
  validación del run.
- El job necesita `jq` en el runner (viene en `ubuntu-latest`); si falta, falla
  antes de descargar el artifact.
- `validate_only=true` no exige secret ni `PRODUCTION_DB_HOST` porque no abre
  ninguna conexión; tampoco permite `clean=true`.

# Staging local de DOVEXO

Procedimiento reproducible para preparar la base `saas_gestion_e2e` que se usó
en el E2E local del 2026-11-28, sobre el PostgreSQL portable del proyecto, sin
secretos ni datos de producción.

> **No es staging de Neon.** Este entorno corre en la máquina de desarrollo con
> un cluster portable en `127.0.0.1:55432`. No tiene nada que ver con Neon, con
> Vercel ni con la base de producción. Un ensayo acá no reemplaza la
> restauración de un backup real en un staging independiente
> (`docs/BACKUP_STAGING_RUNBOOK.md`).

## 1. Alcance

`scripts/staging-local.ps1`:

1. Arranca el PostgreSQL portable si no está respondiendo.
2. Crea la base `saas_gestion_e2e` si no existe (idempotente).
3. Aplica `uv run alembic upgrade head` con `DATABASE_URL` y
   `DATABASE_URL_SYNC` apuntando **solo** a esa base.
4. Imprime el estado y los comandos exactos para levantar API y web.

Lo que **no** hace:

- No inicia la API ni la web, y no abre puertos HTTP.
- No lee ni modifica el `.env` del proyecto ni ningún `.env` de producción.
- No escribe credenciales en disco: las variables de entorno son del proceso.
- No borra ni reinicia datos: solo agrega migraciones pendientes.
- No ejecuta seeds, demo reset, importaciones ni pruebas.

## 2. Requisitos

| Requisito | Cómo se obtiene | Qué pasa si falta |
| --- | --- | --- |
| PostgreSQL 17 portable en `.local\pgsql` | `.\scripts\db-init.ps1` (única vez) | El script falla e indica ejecutarlo |
| Cluster en `.local\pgdata` con puerto 55432 | `.\scripts\db-init.ps1` | El script falla e indica ejecutarlo |
| Rol local `saas` | `.\scripts\db-init.ps1` | El script falla al consultar el cluster |
| `uv` en PATH | Instalación de uv | El script falla antes de migrar |
| `.local\pgpass.txt` | Lo crea `db-init.ps1` | Solo se necesita si hay que crear la base |
| `pnpm` y Node 24 | `verify.ps1` valida el toolchain | Solo hacen falta para levantar la web |

Los puertos usados son:

| Servicio | Puerto | Origen |
| --- | --- | --- |
| PostgreSQL portable | 55432 | `scripts/db-init.ps1` |
| API FastAPI | 8000 | Comando manual impreso por el script |
| Web Next.js | 3000 | `pnpm dev` |

## 3. Puesta en marcha

Desde `products/dovexo`:

```powershell
# 1. Solo la primera vez: descarga PostgreSQL, crea el cluster y las bases dev/test.
.\scripts\db-init.ps1

# 2. Prepara staging local (idempotente: se puede repetir sin efectos).
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\staging-local.ps1
```

El script imprime el estado y el bloque de comandos para levantar los servidores.
La API **debe** recibir las dos variables de base para no conectarse a
`saas_gestion_dev`:

```powershell
cd apps\api
$env:DATABASE_URL = 'postgresql+asyncpg://saas:<password-local>@127.0.0.1:55432/saas_gestion_e2e'
$env:DATABASE_URL_SYNC = 'postgresql+psycopg://saas:<password-local>@127.0.0.1:55432/saas_gestion_e2e'
uv run uvicorn app.main:app --reload --port 8000
```

```powershell
cd apps\web
pnpm dev
```

La web usa `http://localhost:8000` por defecto (`NEXT_PUBLIC_API_URL` solo es
necesaria si la API corre en otro host o puerto).

`<password-local>` es un **placeholder**: el script lo imprime así, sin la clave
en claro, y hay que reemplazarlo por la clave de desarrollo del cluster portable
antes de ejecutar el comando. Esa clave corresponde al usuario `saas` y la
imprime `scripts/db-init.ps1` al inicializar el cluster (también está definida en
ese script). Es una credencial local: no sirve contra Neon, Vercel ni ningún
entorno de producción.

Si no querés dejar la clave en el historial de PowerShell, pedila en la sesión
(compatible con Windows PowerShell 5.1):

```powershell
$secure = Read-Host 'Clave local de PostgreSQL' -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
$clave = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
$env:DATABASE_URL = "postgresql+asyncpg://saas:$clave@127.0.0.1:55432/saas_gestion_e2e"
$env:DATABASE_URL_SYNC = "postgresql+psycopg://saas:$clave@127.0.0.1:55432/saas_gestion_e2e"
Remove-Variable clave, secure, bstr
```

La clave local no tiene caracteres reservados de URL; si alguna vez la cambiás
por una que los tenga, codificala antes de armar la URL.

El script nunca imprime `$databaseUrl` ni `$databaseUrlSync` con la clave: en el
estado muestra `saas:***@…` y en los comandos muestra `<password-local>`. Al
terminar restaura `PGPASSWORD`, `DATABASE_URL` y `DATABASE_URL_SYNC` a su valor
previo (o los elimina si no existían), incluso si falla a mitad de camino.

### 3.1 Base alternativa para pruebas paralelas

El parámetro `-Database` acepta solo nombres que empiezan con `saas_gestion_e2e`
(por ejemplo `saas_gestion_e2e_scratch`), justamente para impedir que un error de
tipeo aplique migraciones en `saas_gestion_dev`, `saas_gestion_test` o cualquier
base que no sea de staging local:

```powershell
.\scripts\staging-local.ps1 -Database saas_gestion_e2e_scratch
```

Cualquier otro nombre se rechaza antes de tocar la base.

## 4. Variables de entorno

| Variable | Uso en staging local | Valor |
| --- | --- | --- |
| `DATABASE_URL` | API y Alembic (asyncpg) | `postgresql+asyncpg://saas:<password-local>@127.0.0.1:55432/saas_gestion_e2e` |
| `DATABASE_URL_SYNC` | Alembic y tareas sync (psycopg) | `postgresql+psycopg://saas:<password-local>@127.0.0.1:55432/saas_gestion_e2e` |
| `TEST_DATABASE_URL` | pytest | Apunta a `saas_gestion_test`; no lo toca este script |
| `NEXT_PUBLIC_API_URL` | Web | Opcional; por defecto `http://localhost:8000` |
| `APP_ENV` | API | `development` (el `.env` local); nunca `production` |
| `COOKIE_SECURE` | API | `false` en local |
| `EMAIL_PROVIDER` | API | `console`: no envía correo real |
| `STORAGE_LOCAL_PATH` | API | `.local/uploads`; las fotos quedan en disco local |
| `AI_PROVIDER` | API | `deterministic` por defecto; Ollama es opcional |

Reglas:

- El script **no** lee ningún `.env` de producción ni imprime credenciales de
  producción ni la clave local en claro. En el estado muestra las URL con la
  clave enmascarada (`saas:***@…`) y en los comandos copiables usa el placeholder
  `<password-local>`; nunca escribe la clave en disco.
- Al terminar, incluso si falla, restaura `PGPASSWORD`, `DATABASE_URL` y
  `DATABASE_URL_SYNC` a su valor previo y elimina las que no existían. No quedan
  credenciales en el entorno del proceso.
- `pydantic-settings` prioriza variables de entorno sobre el archivo `.env`. Por
  eso el `alembic` invocado por el script no puede terminar apuntando a
  `saas_gestion_dev` aunque el `.env` local diga otra cosa.
- No hace falta editar `.env`, `.env.local` ni `.env.example` para usar este
  entorno. Si necesitás persistir la configuración de staging, usá variables de
  la sesión de PowerShell, nunca un archivo versionado.
- Ninguna variable de este documento debe contener datos de Neon, Resend, Meta
  ni Mercado Pago.

## 5. Diferencia con producción

| Aspecto | Staging local | Producción |
| --- | --- | --- |
| Base | PostgreSQL 17 portable en `127.0.0.1:55432` | Neon PostgreSQL (`gru1`, plan Free) |
| Nombre de base | `saas_gestion_e2e` | Base de Neon |
| Datos | Ficticios, descartables | Datos reales de tenants |
| Backups | Ninguno | Dump real y restore manual en staging verificados; workflow de GitHub sin ejecutar |
| Migraciones | `alembic upgrade head` local | `ad1d19f0512b` + `f3a7c1d9e5b2` aplicadas en la base de producción el 2026-11-30; landing/deploy pendiente |
| Email | `EMAIL_PROVIDER=console` | Resend (sin dominio verificado) |
| WhatsApp | Sin credenciales de Meta | Sin credenciales de Meta |
| Archivos | `.local/uploads` | Pendiente S3/R2 (hoy `BYTEA`/local) |
| Precios | Landing, panel y base alineados en código local | Landing de producción todavía con 19.900 / 39.900 / 64.900 |
| TLS y dominio | No aplica | Vercel |

Consecuencia: los resultados de este entorno sirven para probar flujos y
regresiones, no para afirmar cómo está producción. El estado verificado de
producción vive en `docs/PROJECT_STATUS.md`.

## 6. Detener

```powershell
# Detiene la API y la web: Ctrl+C en cada terminal.
# Detiene el PostgreSQL portable (conserva los datos):
.\scripts\db-stop.ps1
```

`staging-local.ps1` nunca detiene PostgreSQL: solo lo arranca si hace falta.

## 7. Resetear la base

El reset **borra todos los datos** de `saas_gestion_e2e`. Es seguro porque es
una base local descartable, pero no se ejecuta sin confirmar que el nombre es el
correcto ni con datos que quieras conservar.

```powershell
# 0. Detener API y web (Ctrl+C) para liberar conexiones.
.\scripts\db-start.ps1

# 1. Cerrar conexiones abiertas sobre la base.
$env:PGPASSWORD = '<password-local>'
.\.local\pgsql\bin\psql.exe -h 127.0.0.1 -p 55432 -U saas -d postgres `
  -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='saas_gestion_e2e' AND pid <> pg_backend_pid();"

# 2. Borrar y recrear (usuario local saas, dueño de la base).
.\.local\pgsql\bin\dropdb.exe -h 127.0.0.1 -p 55432 -U saas saas_gestion_e2e
.\.local\pgsql\bin\createdb.exe -h 127.0.0.1 -p 55432 -U saas -O saas saas_gestion_e2e

# 3. Volver a aplicar el esquema.
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\staging-local.ps1
Remove-Item Env:\PGPASSWORD
```

Después del reset la base queda vacía: los usuarios, tenants y datos del E2E se
pierden. Para reconstruir el escenario hay que repetir el recorrido de
`docs/GO_TO_MARKET/PILOT_E2E_LOCAL_2026-11-28.md`.

## 8. Verificación del script

Verificado el 2026-11-28 sobre la base existente, sin borrar datos:

| Prueba | Resultado |
| --- | --- |
| Sintaxis PowerShell (`Parser::ParseFile`) | Sin errores tras la corrección B-1 |
| Corrida 1 sobre `saas_gestion_e2e` | Base existente, `alembic upgrade head` sin migraciones pendientes |
| Corrida 2 (idempotencia) | Mismo resultado: `f3a7c1d9e5b2`, 32 tablas en `public` |
| Creación de base nueva (`saas_gestion_e2e_scratchtest`) | Creada, `alembic upgrade head` aplicado, misma revisión y 32 tablas |
| Nombre fuera del patrón (`saas_gestion_dev`) | Rechazado con código 1 antes de tocar la base |
| Datos preexistentes | `tenants` siguió en 1 después de las corridas; la base temporal de prueba se eliminó al terminar |
| Clave local en la salida (B-1) | Sin coincidencias: el estado usa `saas:***@…` y los comandos usan `<password-local>` |
| Entorno al terminar | Con valores previos cargados, se restauraron `PGPASSWORD` y `DATABASE_URL`; `DATABASE_URL_SYNC`, que no existía, quedó eliminada |
| Salida redirigida (`2>&1`) | Exit 0; las utilidades nativas escriben progreso en stderr y el script no aborta por eso |

No se probó el arranque del cluster desde cero (requiere borrar `.local\pgdata`)
ni la creación de la base sin `.local\pgpass.txt`. Esos caminos fallan con
mensajes explícitos que indican ejecutar `db-init.ps1`.

## 9. Qué no cubre este entorno

- No reemplaza un staging de Neon ni valida un restore de producción.
- No valida precios ni cupos de producción.
- No prueba envío real de email ni de WhatsApp.
- No prueba la app móvil ni la PWA en un dispositivo físico.
- No tiene backup: si se borra `.local\pgdata`, se pierde todo.

# Backups y restauración

Estrategia de respaldo de PostgreSQL, verificación de restauración y monitoreo.
Estado auditado el **2026-11-30**. El procedimiento paso a paso para staging
está en [`BACKUP_STAGING_RUNBOOK.md`](BACKUP_STAGING_RUNBOOK.md).

## Estado real al 2026-11-30

| Ítem | Estado |
| --- | --- |
| Script local de dump | Existe: `scripts/backup.ps1`, solo PostgreSQL local |
| Workflow diario | Existe: `.github/workflows/backup.yml`, 05:00 UTC y manual |
| Secreto `NEON_DATABASE_URL` en GitHub | **No verificado**; sin él el workflow falla con código 1. La variable local existe en `products/dovexo/.env` (ignorado por Git) y se usó para el dump manual |
| Dump de producción generado | **Verificado** el 2026-11-30: dump lógico de producción de 122.284 bytes, SHA-256 y 242 entradas TOC (detalle en `BACKUP_NEON_2026-11-30.md`) |
| Restore local con datos ficticios | **Verificado** el 2026-11-28: PASS |
| Backup + restore local de la base E2E | **Verificado** el 2026-11-29: PASS (dump de 112.915 bytes y restauración en `dovexo_staging_e2e_20261129`) |
| Restore de un dump real de Neon en staging | **Verificado** el 2026-11-30 en `dovexo_staging_restore` (32 tablas, 56 FKs, Alembic `e5f6a7b8c9d0`, health 200) |
| Restore de producción | **No ejecutado ni autorizado** |
| Cifrado del dump | No implementado |
| Bucket externo y rotación 7/4/3 | No implementado |
| Alerta por antigüedad del backup | No implementada |

La conclusión corta: el **procedimiento** de restore está probado en local con
datos ficticios y con la base E2E real de la sesión. El **30/11/2026 se generó,
verificó y restauró en staging Neon** un dump real de producción. El staging es
un proyecto independiente; la producción no fue restaurada ni modificada. La
automatización del workflow de GitHub sigue pendiente.

**Evidencia local del 2026-11-29:** `scripts/backup.ps1` generó un dump custom
de `saas_gestion_e2e` de **112.915 bytes**, SHA-256
`2fd3fea69a34183acda0cba7767c821e30b7b98324414ad1315a92bcdc478edb`;
`scripts/verify-restore.ps1` lo restauró en
`dovexo_staging_e2e_20261129` y verificó **32 tablas, 56 FKs, 0 no validadas,
Alembic `f3a7c1d9e5b2`** y los conteos de tenants/usuarios/clientes/solicitudes/
órdenes/presupuestos/pagos/turnos. La API levantó contra la base restaurada en
el puerto 8002 y `GET /api/v1/health/ready` respondió **200
`{"status":"ready"}`**. Reporte:
`.local/backups/verify/20261129_193521/report.md`. Es una base local con datos de
prueba, **no Neon**.

## Lo que existe hoy

### 1. Scripts locales

- `scripts/backup.ps1`: `pg_dump` en formato custom contra el PostgreSQL
  **local** de desarrollo (`127.0.0.1:55432`). Salida en
  `.local/backups/saas_gestion_<timestamp>.dump`. Los valores por defecto son
  credenciales de desarrollo; no son de producción.
- `scripts/restore.ps1`: restaura un dump custom sobre la base local indicada.
  Por defecto usa `--clean --if-exists`, por lo que es destructivo sobre el destino; `-NoClean` sirve para una base vacía. No
  usarlo contra producción.
- `scripts/backup-restore-rehearsal.ps1`: ensayo completo y reproducible.
  Crea una base fuente con el esquema real de Alembic, carga datos ficticios,
  genera el dump, lo verifica, lo restaura en staging y compara tablas,
  conteos, FKs y revisión de Alembic. Solo acepta bases
  `dovexo_rehearsal_*`.
- `scripts/verify-restore.ps1`: verifica un dump existente (tamaño, SHA-256,
  `pg_restore --list`), lo restaura en una base `dovexo_staging_*` o
  `dovexo_rehearsal_*` y comprueba esquema, FKs, Alembic y, opcionalmente,
  `health/ready`.
- `.local/` está en `.gitignore`; los dumps no se versionan.

### 2. Workflow (`/.github/workflows/backup.yml`)

- Programado todos los días a las 05:00 UTC y manual con `workflow_dispatch`.
- Usa `secrets.NEON_DATABASE_URL`. Si falta, imprime el error y termina con
  **código 1** (cambiado el 2026-11-15); no simula un backup exitoso.
- `pg_dump --format=custom --no-owner --no-privileges` dentro de la imagen
  `postgres:18`, para que el cliente coincida con el servidor PostgreSQL 18. El
  cliente 17 falla contra un servidor más nuevo.
- Verifica que el dump no esté vacío y que `pg_restore --list` lo pueda leer.
- Publica `backup.dump` + `backup.dump.sha256` como artifact
  `neon-backup-<run_id>` con retención de **14 días**.

Lo que **no** hace: restaurar, comparar conteos, validar FKs, comprobar
`alembic_version`, cifrar ni copiar a un almacenamiento externo.

### 3. Neon

- Plan Free. Ofrece historial y restauración dentro de una ventana corta. **No**
  es un mecanismo de respaldo propio ni garantiza retención larga.
- La conexión para dump y migraciones debe ser la directa, sin `-pooler`.

## Huecos reales

| Hueco | Riesgo |
| --- | --- |
| El artifact vive en GitHub, la misma infraestructura que el código | pérdida de cuenta o de acceso = pérdida del backup |
| Retención de 14 días | no hay copia mensual ni histórica |
| Sin cifrado | el dump contiene datos personales de clientes |
| El run verde no distingue “respaldado” de “omitido” | falsa sensación de seguridad |
| El workflow solo verifica que el dump sea legible | un dump incompleto puede pasar |
| Solo se restauró a mano una vez | el dump sirve, pero el proceso no está automatizado ni deja artifact propio |
| Sin alerta por antigüedad del backup | un fallo silencioso pasa desapercibido |

Neon Free no debe ser la única protección de datos de clientes.

## Estrategia externa propuesta

Objetivo: RPO de 24 horas (a futuro, con PITR pago, minutos) y RTO de 2 horas
para volver a operar.

1. **Dump diario** con `pg_dump --format=custom` contra la conexión directa de
   Neon, igual que hoy.
2. **Cifrado antes de salir** del runner: `age` o `gpg` con clave pública. La
   clave privada queda offline, nunca en GitHub.
3. **Almacenamiento independiente**: bucket S3-compatible (Cloudflare R2,
   Backblaze B2 o S3) en una cuenta distinta de Neon, Vercel y GitHub. Nombre
   `dovexo-pg/<YYYY>/<MM>/<DD>/dovexo-<timestamp>.dump.age`.
4. **Integridad**: guardar el SHA-256 de cada archivo junto al dump y verificarlo
   en la restauración.
5. **Retención** con reglas de ciclo de vida del bucket:
   - 7 copias diarias,
   - 4 semanales (domingo),
   - 3 mensuales (día 1),
   - borrar lo anterior.
6. **Prueba de restauración** mensual en una base de staging, con registro de
   fecha y resultado en este documento.
7. **Alerta** si el backup más reciente tiene más de 36 horas.

Variables y secretos necesarios (sin valores):

| Nombre | Tipo | Uso |
| --- | --- | --- |
| `NEON_DATABASE_URL` | secreto de GitHub | cadena de conexión de Neon para `pg_dump` |
| `BACKUP_AGE_RECIPIENT` | variable de GitHub (clave pública) | cifrado del dump |
| `BACKUP_S3_ENDPOINT` | variable | endpoint del bucket |
| `BACKUP_S3_BUCKET` | variable | nombre del bucket |
| `BACKUP_S3_ACCESS_KEY_ID` | secreto | credencial de escritura del bucket |
| `BACKUP_S3_SECRET_ACCESS_KEY` | secreto | credencial de escritura del bucket |

Credenciales del bucket: permiso solo de escritura y listado del prefijo de
backups. Nada de borrado amplio ni acceso a otros prefijos.

La clave privada de descifrado (`age`) se guarda en el gestor de contraseñas del
fundador, junto con la keystore de Android y las credenciales de producción.

## Restauración en staging

El detalle operativo, con rutas exactas de GitHub, creación de la base staging,
verificación y rollback, está en
[`BACKUP_STAGING_RUNBOOK.md`](BACKUP_STAGING_RUNBOOK.md). Resumen:

1. Elegir el destino: proyecto Neon separado, branch de Neon o PostgreSQL local.
   Verificar que el nombre **no** sea la base de producción.
2. Descargar el dump y su SHA-256 desde el artifact. Comprobar el hash. Hoy el
   único dump real de producción está en
   `.local/backups/prod/20261130_112010/dovexo_prod.dump`, generado a mano el
   2026-11-30; el workflow todavía no produjo un artifact.
3. Restaurar en una base vacía con
   `pg_restore --no-owner --no-privileges --exit-on-error`.
4. Aplicar migraciones pendientes si el dump es anterior al último deploy:

   ```powershell
   $env:DATABASE_URL_SYNC = '<conexion-directa-de-staging>'
   cd apps/api
   uv run alembic upgrade head
   uv run alembic current
   Remove-Item Env:\DATABASE_URL_SYNC
   ```

5. Verificar:
   - `alembic_version` coincide con la revisión esperada;
   - cantidad de tablas y conteos de `tenants`, `users`, `customers`,
     `work_orders`, `quotes` son coherentes con la fecha del backup;
   - no hay FKs no validadas ni relaciones huérfanas;
   - `GET /api/v1/health/ready` responde 200 contra la base restaurada;
   - un login de prueba y una lectura del dashboard funcionan.
6. Registrar: fecha, quién, archivo, hash, resultado y problemas.
7. Borrar el dump descargado y las variables de sesión al terminar.

Nunca restaurar sobre producción durante una prueba. Nunca ejecutar un reset
global. Un `pg_restore --clean` contra producción borra objetos reales.

## Monitoreo

| Qué | Cómo | Alerta |
| --- | --- | --- |
| Backup ejecutado | estado del workflow de GitHub Actions | notificación por fallo |
| Backup omitido | el workflow falla si falta `NEON_DATABASE_URL` | revisar el run |
| Antigüedad | chequeo diario del artifact o del objeto más reciente | más de 36 h sin backup |
| Restauración | prueba mensual documentada | fallo de `pg_restore` |
| API | `GET /api/v1/health/live` y `/ready` | 2 fallos consecutivos |
| Frontend | URL pública de Vercel | 5xx o caída |
| Base de datos | conexiones y tamaño en Neon | cerca del límite del plan |
| Errores | logs estructurados de la API y request ID | tasa de 5xx |
| Jobs y automatizaciones | `automation_executions` con estado `failed` | cualquier fallo repetido |
| Emails | rebotes y quejas vía webhooks de Resend | tasa de rebote alta |

Hoy no hay proveedor de monitoreo de errores ni alertas configuradas. Es un
pendiente explícito, no algo que ya funcione.

## Última restauración probada

### 2026-11-28 — ensayo local con datos ficticios: PASS

- Comando:
  `powershell -ExecutionPolicy Bypass -File scripts/backup-restore-rehearsal.ps1`
- Entorno: PostgreSQL portable 17.11 en `127.0.0.1:55432`, sin Neon y sin datos
  de clientes.
- Fuente: `dovexo_rehearsal_src`; destino: `dovexo_rehearsal_staging`.
- Esquema: 15 migraciones hasta `f3a7c1d9e5b2`.
- Dump: 97.667 bytes, SHA-256
  `ae93330a033d1a9958d2e0188959a248c45af3e57f79422bac315dde7e3fd837`,
  240 entradas en `pg_restore --list`.
- Resultado: 32/32 tablas con conteos idénticos; 56 FKs, 0 no validadas; 0
  relaciones huérfanas; `health/ready` 200.
- Verificación independiente con `scripts/verify-restore.ps1`: PASS.
- También se probaron `scripts/backup.ps1` (dump + SHA-256 +
  `pg_restore --list`) y `scripts/restore.ps1 -NoClean` en
  `dovexo_rehearsal_scripttest`: 4 clientes y Alembic `f3a7c1d9e5b2`.
- Limitación: `pg_amcheck` no está disponible porque la extensión no está
  instalada en el cluster local.

### 2026-11-30 — restore del dump real de producción en staging: verificado

- Origen: dump real de producción del 2026-11-30 (`122.284 bytes`, SHA-256
  `fee0fe8cc7381341131bfd77d8500d5dc2f16d1992e98fb6d26ca41a0c5641af`, 242
  entradas TOC), guardado en `.local/backups/prod/20261130_112010/`.
- Destino: base nueva **`dovexo_staging_restore`** en el proyecto Neon staging
  independiente. `neondb` no se tocó.
- Comando: `pg_restore` 18.2 con `--no-owner --no-privileges --exit-on-error`,
  sin `--clean` porque la base estaba vacía. Exit 0.
- Resultado: **32 tablas, 56 FKs, 0 no validadas, Alembic `e5f6a7b8c9d0`**;
  conteos de 3 tenants / 3 usuarios / 3 clientes / 2 órdenes / 2 solicitudes /
  1 presupuesto / 2 ítems / 1 pago / 1 turno / 3 planes; 0 huérfanos;
  `whatsapp_configs` 0; `automation_rules` activas 0.
- API local contra la base restaurada en el puerto 8003: `health/ready` **200
  `{"status":"ready"}`**. `EMAIL_PROVIDER=console`, sin worker y sin envíos.
- Limitación: el restore se ejecutó a mano con el dump local; el workflow de
  GitHub no se ejecutó ni produjo artifact.

### Restore de producción

**No ejecutado ni autorizado.** El restore del 2026-11-30 se hizo sobre el
proyecto staging independiente, nunca sobre producción. Producción no se
restauró. Después de esa ventana se aplicaron las migraciones de precios
`ad1d19f0512b` + `f3a7c1d9e5b2` en la base de producción (ver
[`BACKUP_NEON_2026-11-30.md`](BACKUP_NEON_2026-11-30.md) §7).

## Pendientes

- [x] Workflow que falle (no que omita) si falta `NEON_DATABASE_URL`
  (2026-11-15).
- [x] Ensayo local de dump, verificación y restore con datos ficticios
  (2026-11-28).
- [x] Dump real de producción generado y verificado con SHA-256 y
  `pg_restore --list` (2026-11-30).
- [x] Restore de un dump real de Neon en staging, registrado con hash y fecha
  (2026-11-30, `dovexo_staging_restore`).
- [ ] Automatizar el backup y el restore: `NEON_DATABASE_URL` en GitHub, workflow
  `Database backup` con artifact y `restore-staging.yml` ejecutado.
- [ ] RPO/RTO documentados como compromiso operativo.
- [ ] Cifrado del dump antes de subirlo.
- [ ] Bucket externo con retención 7/4/3.
- [ ] Alerta por antigüedad del backup.
- [ ] Monitoreo de errores y alertas de disponibilidad.
- [ ] Evaluar plan pago de Neon con PITR para reducir el RPO.

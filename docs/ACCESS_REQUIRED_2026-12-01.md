# Accesos y decisiones pendientes — 2026-12-01

**Objetivo:** dejar explícito qué puede hacer el equipo técnico sin intervención
externa y qué necesita del fundador para cerrar los P0 de DOVEXO y el primer
contacto comercial.

**Regla de seguridad:** no pegar contraseñas, tokens, URLs de conexión ni claves
en este documento, en un chat o en un commit. Los secretos van en `.env` local
—ignorado por Git— o en GitHub Actions Secrets.

## 1. Estado técnico al 2026-12-01

- Precios oficiales, cupos v2 y panel verificados en producción.
- Web y API desplegadas; landing con 29.900 / 59.900 / 99.900.
- `hola@arvokta.com` retirado de landing, footer y páginas legales: el dominio no
  resuelve y no tiene MX.
- Backup real pre-migración y post-migración generado y verificado localmente.
- Restore manual del backup pre-migración verificado en staging.
- Backup/restore automáticos **no ejecutados**: faltan secretos de GitHub y una
  autenticación de GitHub en esta máquina.
- No hay contacto comercial, tenant real de prueba, legal revisado ni cobro.

## 2. GitHub Actions — backup y restore

### 2.1 Secretos necesarios

Cargar en **GitHub → Settings → Secrets and variables → Actions**:

| Secreto | Valor | Formato |
|---|---|---|
| `NEON_DATABASE_URL` | URL directa de producción | `postgresql://...` sin prefijo de driver y **sin `-pooler`** |
| `STAGING_DATABASE_URL` | URL directa del staging | `postgresql://...` sin prefijo de driver y **sin `-pooler`** |

No hace falta crear `NEON_API_KEY` para estos dos workflows.

### 2.2 Opción A — hacerlo desde GitHub

1. Cargar ambos secretos.
2. Ir a **Actions → Database backup → Run workflow**.
3. Esperar el artifact `neon-backup-<run_id>` y su `.sha256`.
4. Guardar el `run_id` y el SHA-256.
5. Ir a **Actions → Restore staging (from backup artifact) → Run workflow** con
   `run_id`, `expected_sha256`, `confirm=RESTORE-STAGING`.
6. Copiar la salida de tablas, FKs, `alembic_version` y conteos.

### 2.3 Opción B — habilitarme a ejecutarlo

En esta máquina no hay `gh` ni sesión de GitHub. Para que lo ejecute yo:

```powershell
winget install --id GitHub.cli
gh auth login
gh auth status
```

El `gh auth login` abre el flujo web; no hace falta pegar el token en el chat.
Una vez autenticado, avisame y ejecuto:

```powershell
gh secret set NEON_DATABASE_URL --repo manuysys/DOVEXO
gh secret set STAGING_DATABASE_URL --repo manuysys/DOVEXO
gh workflow run backup.yml --repo manuysys/DOVEXO --ref main
```

Los `gh secret set` son interactivos: el valor se pega en el prompt, no queda en
el historial del comando.

### 2.4 Si preferís darme un token

No lo publiques en el chat. Un token fine-grained con permisos mínimos sobre
`manuysys/DOVEXO` para **Actions: read/write** y **Secrets: read/write** alcanza.
Cargalo en una variable de entorno local segura y decime que está disponible sin
mostrar el valor.

## 3. Dominio y buzón de soporte

### Estado verificado

- `arvokta.com`: NXDOMAIN; no resuelve y no tiene MX.
- `saasgestion.com`: registrado, sin MX; el dominio está estacionado.
- `dovexo.com.ar`: el RDAP de NIC.ar devolvió 404; **verificar disponibilidad y
  precio en NIC.ar antes de comprar**. No es una confirmación de compra.
- El correo `hola@arvokta.com` fue retirado de la web.

### Qué necesito

1. Decidir el dominio público de soporte (por ejemplo, `dovexo.com.ar` u otro).
2. Registrarlo y crear el buzón (`soporte@...` o `hola@...`).
3. Configurar DNS (MX, SPF, DKIM y DMARC) y probar:
   - un envío real desde ese buzón,
   - una respuesta real al mismo buzón.
4. Pasarme la dirección exacta y confirmar que recibió y respondió el correo de
   prueba. **No la publico hasta esa prueba.**
5. Si además se usa Resend para emails transaccionales, verificar el dominio en
   Resend y configurar `EMAIL_FROM`.

## 4. Legal y datos

Necesito decisiones y documentación del fundador/abogado:

- Razón social, CUIT y domicilio.
- Jurisdicción aplicable.
- Región de alojamiento y transferencia internacional.
- Plazos de retención y procedimiento de eliminación.
- Base legal para tratar datos de clientes finales.
- Revisión de `/privacy` y `/terms`.
- Acuerdo de piloto: alcance, datos, soporte, precio, duración y salida.
- Circuito de cobro manual: medio de pago, comprobante y responsable.

Sin esto no se aceptan datos reales de terceros ni dinero.

## 5. Tenant real de prueba en producción

**No lo creé.** El producto todavía no tiene un endpoint de eliminación de tenant;
crear uno en producción dejaría datos sin una baja verificable.

Para hacerlo necesito:

1. Autorización explícita para crear un tenant ficticio en producción.
2. Nombre y email de prueba que no pertenezcan a un tercero.
3. Método de baja aprobado: endpoint de eliminación implementado o procedimiento
   SQL auditado y ejecutado por el responsable.
4. Ventana y confirmación de que no se cargarán datos reales.

La alternativa es completar el recorrido en staging, que ya tiene un restore
verificado.

## 6. Sales Agent y primer contacto

No se envió nada. Para el primer lote necesito:

- Aprobar la shortlist de **11** o indicar cuáles usar.
- Definir la base de contacto lícita; los 21 prospectos de `PROSPECTS.csv` siguen
  con `contact_permission=none`.
- Verificar teléfonos/WhatsApp de forma manual y registrar fuente, fecha y actor.
- Configurar Meta/WhatsApp:
  - app y número,
  - token permanente,
  - plantilla de primer contacto aprobada,
  - webhook HTTPS,
  - `WHATSAPP_APP_SECRET`, `WHATSAPP_VERIFY_TOKEN` y `FOUNDER_PHONE`.
- Aprobar el texto y el lote de 10 a 15 destinatarios antes de enviar.

## 7. Orden recomendado

1. GitHub: secretos + backup y restore automatizados.
2. Dominio y buzón: soporte real.
3. Legal: privacidad, términos, retención, eliminación y acuerdo de piloto.
4. Tenant de prueba en producción con baja verificable.
5. Aprobación de shortlist, base de contacto lícita y primer lote.

## 8. Qué puedo hacer cuando me lo des

- Configurar y ejecutar backup/restore, verificar artifact y conteos.
- Actualizar `brand.email`, FAQ, footer y legales cuando el buzón esté probado.
- Ejecutar el E2E de producción si hay autorización y método de baja.
- Verificar el primer lote del Sales Agent sin enviar hasta la aprobación.
- Documentar la evidencia y actualizar `PROJECT_STATUS.md`.

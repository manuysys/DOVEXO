# Auditoría de calidad de la target DOVEXO

Herramienta interna para revisar la calidad de la target de DOVEXO **sin
modificar datos**. Vive en `sales-agent/backend/app/tools/audit_dovexo_targets.py`
y está pensada para correrse antes de aprobar un lote de contactos, después de
cada campaña de descubrimiento y cuando se sospecha que la lista arrastra
duplicados o evidencia débil.

No es un producto, no se vende y no forma parte de la API.

## Qué hace

Genera un reporte Markdown y un CSV de flags con:

1. Resumen de empresas, oportunidades, target, contactos por tipo y estado, web,
   email y enriquecimiento.
2. Duplicados por nombre normalizado (exacto y difuso), dominio, teléfono y email.
3. Teléfonos inválidos o dudosos con `phonenumbers` (región AR) y tipo de línea.
4. Oportunidades en estado de contacto o respuesta y la evidencia que las
   respalda: envío real, simulación de consola o ausencia de evidencia.
5. WhatsApp marcados `verified` sin `verified_at`, sin fuente o con fuente
   automática.
6. Empresas de la target sin web, sin email, sin enriquecer, con solo fuente
   OpenStreetMap y con evidencia insuficiente.
7. Distribución por rubro y provincia, empresas multi-rubro, score y confianza.
8. Riesgos priorizados por severidad.

## Solo lectura

- No hace `INSERT`, `UPDATE`, `DELETE` ni `commit`.
- En SQLite aplica `PRAGMA query_only = ON` mientras corre y lo revierte al
  terminar: si el código intentara escribir, la operación falla.
- No envía mensajes, no genera borradores, no cambia estados de leads y no
  fusiona empresas.
- No toca `.env`, la base de producción ni los CSV versionados.

## Uso

```powershell
cd sales-agent/backend

# Reporte y CSV con la fecha del día en data/
uv run python -m app.tools.audit_dovexo_targets

# Con JSON y rutas explícitas
uv run python -m app.tools.audit_dovexo_targets `
  --output data/dovexo_quality_report_2026-11-28.md `
  --flags-output data/dovexo_quality_flags_2026-11-28.csv `
  --json data/dovexo_quality_2026-11-28.json

# Ajustar el umbral de nombres parecidos o el largo de las tablas
uv run python -m app.tools.audit_dovexo_targets --fuzzy-threshold 95 --max-rows 50
```

| Opción | Comportamiento |
| --- | --- |
| `--product-slug` | Producto a auditar. Por defecto `dovexo`. |
| `--output` | Ruta del Markdown. Por defecto `data/dovexo_quality_report_YYYY-MM-DD.md`. |
| `--flags-output` | Ruta del CSV de flags. Por defecto `data/dovexo_quality_flags_YYYY-MM-DD.csv`. |
| `--json [ruta]` | Escribe el JSON completo; sin valor usa `data/dovexo_quality_YYYY-MM-DD.json`. |
| `--fuzzy-threshold` | Umbral de `fuzz.ratio` para nombres parecidos (0–100, por defecto 90). |
| `--max-rows` | Máximo de filas por tabla del Markdown (por defecto 200). |

La base se toma de `DATABASE_URL` (por defecto `data/arvokta.db`). Las rutas
relativas se resuelven contra `sales-agent/backend`.

Salida esperada en consola: resumen de target, duplicados, teléfonos, WhatsApp,
respuestas simuladas, cantidad de flags y rutas escritas. Código de salida `0`
cuando termina, `2` si el producto no existe, si una opción es inválida o si hay
un error de base.

Los archivos se escriben en `data/`, que está ignorado por git. No hace falta
versionarlos y no deben subirse a un repositorio remoto: contienen contactos
comerciales.

## Criterio de target

Se replica el criterio de `build_dovexo_targets`, sin escribir nada:

1. Oportunidad del producto auditado.
2. Estado del lead distinto de `do_not_contact`, `not_interested` e `invalid`.
3. Empresa con `discovery_status` distinto de `rejected`.
4. Empresa con al menos un rubro de `target_sectors` del producto.
5. Al menos un contacto `phone`, `email` o `whatsapp` en estado `published` o
   `verified` y sin `do_not_contact`.
6. Sin supresión de empresa ni de contacto en `suppression_entries`.

Los leads que no cumplen el criterio se listan uno por uno con sus motivos y
quedan marcados como `lead_out_of_target`.

## Flags

Cada fila del CSV es una empresa con un problema. Columnas: `flag`, `etiqueta`,
`severidad`, `en_target`, `company_id`, `lead_id`, `empresa`, `provincia`,
`detalle`.

| Flag | Severidad | Qué indica |
| --- | --- | --- |
| `duplicate_name_exact` | alta | Mismo nombre normalizado (sin sufijos legales). |
| `duplicate_domain` | alta | Dos empresas con el mismo dominio. |
| `duplicate_phone` | alta | El mismo teléfono/WhatsApp en más de una empresa. |
| `duplicate_email` | alta | El mismo email en más de una empresa. |
| `lead_responded_simulated` | alta | Lead en estado de respuesta respaldado solo por simulación de consola. |
| `lead_contacted_sin_evidencia` | alta | Lead en estado avanzado sin mensajes ni actividades. |
| `whatsapp_verified_sin_verified_at` | alta | WhatsApp `verified` sin fecha ni responsable de verificación. |
| `whatsapp_verified_sin_fuente` | alta | WhatsApp `verified` sin fuente registrada. |
| `phone_invalid` | alta | `phonenumbers` no lo acepta como número argentino. |
| `whatsapp_verified_fuente_no_concluyente` | media | Fuente OpenStreetMap o sitio web: no prueba verificación humana. |
| `whatsapp_linea_fija` | media | El WhatsApp publicado corresponde a una línea fija. |
| `evidencia_insuficiente` | media | Sin web, sin email y sin enriquecer. |
| `sin_web` | media | Sin sitio web. |
| `sin_email` | media | Sin contacto de tipo email. |
| `sin_enriquecer` | media | `last_enriched_at` vacío. |
| `solo_fuente_osm` | media | Todas las fuentes son OpenStreetMap. |
| `duplicate_name_fuzzy` | baja | Nombre muy parecido en la misma provincia. |
| `multirubro` | baja | Más de un rubro asignado. |
| `lead_score_bajo` | baja | Compatibilidad menor a 50. |
| `lead_out_of_target` | info | No cumple el criterio de target. |

## Heurísticas y límites

- **Ningún flag borra, fusiona ni reclasifica datos.** Todo queda como "revisar".
- La clasificación de rubro **no se reevalúa**: el reporte no adivina si una
  empresa está fuera del ICP. Los leads con score bajo y las empresas sin
  evidencia se listan para que una persona lo decida.
- La similitud de nombres usa `fuzz.ratio` (Levenshtein normalizado) sobre el
  nombre normalizado y exige la misma provincia cuando ambas están cargadas. No
  exige la misma localidad, así que puede sugerir empresas distintas; el grupo
  muestra localidad y provincia para resolverlo a mano.
- Los teléfonos se validan con `phonenumbers` región AR. Un número fijo puede
  tener WhatsApp Business: la marca es para confirmar, no una verdad.
- La evidencia de simulación se busca en `outreach_messages.delivery_status` y
  `metadata.delivery.provider`, en actividades de WhatsApp o mensajes simulados
  y en `whatsapp_messages.raw_payload.simulated`.
- El reporte no reemplaza la verificación manual de contactos ni una base de
  contacto lícita. Tampoco cambia el estado de producto del Sales Agent.

## Pruebas

```powershell
cd sales-agent/backend
uv run pytest tests/test_audit_dovexo_targets.py
uv run ruff check .
uv run ruff format --check .
```

Los tests usan un SQLite temporal de `tests/conftest.py`, nunca
`data/arvokta.db`, y cubren resumen, target, duplicados exactos y difusos,
teléfonos, WhatsApp sin verificación, respuestas simuladas, flags sin evidencia,
bloqueo de escrituras y que la base quede igual después de la corrida.

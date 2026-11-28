# ARVOKTA Sales Agent

Sistema interno de prospección comercial, investigación de empresas, scoring y
CRM. Es multiproducto: DOVEXO es el primer producto configurado.

## Estado

Fases 0, 1, 2A, 2B, 3B, 4 y 5 completadas y verificadas localmente: login,
dashboard, productos, campañas, worker persistente, seed de DOVEXO,
descubrimiento provincial y nacional con OpenStreetMap/Overpass, empresas,
contactos, alta manual y deduplicación, importación CSV, campañas con una corrida
por provincia, exportación CSV, enriquecimiento web de sitios oficiales,
scoring, mensajes, CRM y WhatsApp en modo consola.

Las seis campañas ICP por rubro del 2026-11-28 completaron **36/36 search runs**.
El dataset quedó en **417 empresas** (**64 con sitio web**) y **25 enriquecidas**
(estas últimas del lote anterior). La distribución por rubro es appliance 84,
HVAC 78, gates 43, security 43, electrical 32 e industrial 6; soporte informático
sigue con 135 empresas, pero ya no domina el total.

La target list local tiene **70 candidatas DOVEXO contactables** y un top 20. Se
crearon **71 leads** (69 `new`, 2 `replied`); **68 los generó el CLI**
`app.tools.build_dovexo_targets`. Los scores quedaron en 6 con 70+, 56 entre 50 y
69 y 9 con menos de 50. Hay **149 teléfonos, 48 emails y 32 WhatsApp**; todos
son datos publicados. **Ningún WhatsApp está verificado**: los 2 que figuraban
como verificados no resistieron el control (números fijos, sin `verified_at`).
La shortlist local quedó en **11 empresas** (7 capa A + 4 capa B) después de
retirar Prof Instalaciones SRL por tamaño/marca.

Los archivos de la target list son locales y **no se versionan**. Son contactos
publicados, no verificados; el top 20 incluye empresas grandes que requieren
revisión humana. **No se envió nada.**

WhatsApp sigue en modo consola (`configured=false`, `mode=console`): no se envió
nada real ni se activaron credenciales de Meta. Se generó un mensaje para el
lead 4 (HVAC) y quedó `pending_approval`, sin enviar.

Tests vigentes: **196 backend** y **158 frontend**; build de 22 rutas. Quedan 15
jobs fallidos históricos, ajenos a las seis campañas, que no se completaron con
datos inventados.

Ver [`docs/IMPLEMENTATION_STATUS.md`](docs/IMPLEMENTATION_STATUS.md).

## Especificación

La especificación completa está en [`docs/SPEC.md`](docs/SPEC.md).

## Estructura

```text
sales-agent/
├── frontend/     Next.js (App Router, TypeScript, Tailwind)
├── backend/      FastAPI, SQLAlchemy, SQLite, Alembic, worker
├── scripts/      PowerShell para Windows
└── docs/         Especificación, arquitectura, fuentes, seguridad y estado
```

## Requisitos

- Windows 10/11 con PowerShell.
- Python 3.12 con `uv`.
- Node.js 24 con `pnpm`.
- No requiere Docker.
- No requiere servicios pagos.

## Inicio rápido

```powershell
cd sales-agent/backend
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 8001
uv run python -m app.workers.runner
```

```powershell
cd sales-agent/frontend
pnpm install
pnpm dev
```

La target list local se genera con:

```powershell
cd sales-agent/backend
uv run python -m app.tools.build_dovexo_targets --dry-run
```

Escribe un CSV local; no envía mensajes ni modifica contactos. Sin `--dry-run`
crea o actualiza leads.

## Reglas

Leer [`AGENTS.md`](AGENTS.md). No mezclar este producto con DOVEXO. No inventar
datos de empresas ni contactos. Las fuentes son gratuitas: OpenStreetMap/Overpass,
CSV, alta manual y sitios web públicos. Sin APIs pagas.

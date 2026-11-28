"""align official plan pricing with landing and clean plan limits

Revision ID: f3a7c1d9e5b2
Revises: ad1d19f0512b
Create Date: 2026-11-28 10:12:44.918372

Fija los precios oficiales de los planes en 29900 / 59900 / 99900 ARS, que son
los que publica la landing y los que la API debe devolver desde la base.

Mantiene los límites de la v2 (`ad1d19f0512b`): `max_users` 1/3/5,
`max_technicians` 1/5/20 y `max_orders_per_month` 100/1000/10000. La escritura
del objeto `limits` completo es deliberada: deja el JSON determinista y elimina
`ai_monthly_tokens` si todavía existiera en alguna fila (el límite de IA pasó a
ser global en configuración, no por plan).

Actualiza el snapshot de precio de la suscripción del tenant demo
`servicios-demo` al plan `professional` a 59900.00. Si esa suscripción no
existe, el UPDATE no afecta filas (no-op) y no se toca ninguna otra suscripción.

El `downgrade` restaura los precios de la v2 (19900 / 39900 / 64900) y el
snapshot demo de la v2 (39900.00). No restaura `ai_monthly_tokens`: ese campo no
existe en la v2 y reintroducirlo dejaría límites divergentes del esquema
vigente.
"""

import json
from collections.abc import Sequence
from decimal import Decimal

from alembic import op
import sqlalchemy as sa

revision: str = "f3a7c1d9e5b2"
down_revision: str | None = "ad1d19f0512b"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Precios oficiales decididos el 2026-11-28 y publicados en la landing.
OFFICIAL_PRICES: dict[str, Decimal] = {
    "starter": Decimal("29900.00"),
    "professional": Decimal("59900.00"),
    "business": Decimal("99900.00"),
}

# Precios que deja la migración v2 (`ad1d19f0512b`); destino del downgrade.
V2_PRICES: dict[str, Decimal] = {
    "starter": Decimal("19900.00"),
    "professional": Decimal("39900.00"),
    "business": Decimal("64900.00"),
}

# Límites de la v2. Se reescriben completos para que el JSON quede sin
# `ai_monthly_tokens` ni claves heredadas.
V2_LIMITS: dict[str, dict[str, int]] = {
    "starter": {
        "max_users": 1,
        "max_technicians": 1,
        "max_orders_per_month": 100,
    },
    "professional": {
        "max_users": 3,
        "max_technicians": 5,
        "max_orders_per_month": 1000,
    },
    "business": {
        "max_users": 5,
        "max_technicians": 20,
        "max_orders_per_month": 10000,
    },
}

PLAN_CODES: tuple[str, ...] = ("starter", "professional", "business")

_UPDATE_PLAN_SQL = sa.text(
    """
    UPDATE plans
    SET price_ars = :price_ars,
        limits = CAST(:limits AS jsonb),
        updated_at = now()
    WHERE code = :code
    """
)

# Solo demo: se actualiza el snapshot de la suscripción del tenant
# `servicios-demo` al plan `professional`. Si no existe esa suscripción, el
# UPDATE no afecta filas (no-op). No se tocan otras suscripciones.
_UPDATE_DEMO_SNAPSHOT_SQL = sa.text(
    """
    UPDATE subscriptions AS s
    SET price_snapshot = :snapshot,
        updated_at = now()
    FROM tenants AS t,
         plans AS p
    WHERE s.tenant_id = t.id
      AND s.plan_id = p.id
      AND t.slug = :slug
      AND p.code = :plan_code
    """
)

DEMO_SLUG = "servicios-demo"
DEMO_PLAN_CODE = "professional"
OFFICIAL_DEMO_SNAPSHOT = Decimal("59900.00")
V2_DEMO_SNAPSHOT = Decimal("39900.00")


def _apply_plans(prices: dict[str, Decimal]) -> None:
    """Escribe precio y límites v2 de cada plan; no-op si el plan no existe."""
    for code in PLAN_CODES:
        op.execute(
            _UPDATE_PLAN_SQL.bindparams(
                code=code,
                price_ars=prices[code],
                limits=json.dumps(V2_LIMITS[code]),
            )
        )


def _update_demo_snapshot(snapshot: Decimal) -> None:
    op.execute(
        _UPDATE_DEMO_SNAPSHOT_SQL.bindparams(
            slug=DEMO_SLUG,
            plan_code=DEMO_PLAN_CODE,
            snapshot=snapshot,
        )
    )


def upgrade() -> None:
    _apply_plans(OFFICIAL_PRICES)
    _update_demo_snapshot(OFFICIAL_DEMO_SNAPSHOT)


def downgrade() -> None:
    _apply_plans(V2_PRICES)
    _update_demo_snapshot(V2_DEMO_SNAPSHOT)

"""Cross-source guard for the public plan catalog.

The landing (`brand.ts`) and the Alembic migration are written in different
languages. This test keeps their prices and v2 limits from drifting silently.
It is intentionally a read-only source check: no database or network access.
"""

from __future__ import annotations

import re
from pathlib import Path

DOVEXO_ROOT = Path(__file__).resolve().parents[3]
BRAND_FILE = DOVEXO_ROOT / "apps" / "web" / "src" / "lib" / "brand.ts"
MIGRATION_FILE = (
    DOVEXO_ROOT
    / "apps"
    / "api"
    / "migrations"
    / "versions"
    / "f3a7c1d9e5b2_align_official_plan_pricing.py"
)

EXPECTED = {
    "starter": {"price": 29_900, "users": 1, "technicians": 1, "orders": 100},
    "professional": {"price": 59_900, "users": 3, "technicians": 5, "orders": 1_000},
    "business": {"price": 99_900, "users": 5, "technicians": 20, "orders": 10_000},
}

_BRAND_PLAN = re.compile(
    r'code: "(?P<code>starter|professional|business)"'
    r"[\s\S]*?priceArs: (?P<price>[\d_]+),"
    r"[\s\S]*?limits: \{ users: (?P<users>\d+), technicians: (?P<technicians>\d+), "
    r"ordersPerMonth: (?P<orders>[\d_]+) \}"
)


def _number(value: str) -> int:
    return int(value.replace("_", ""))


def test_brand_public_plan_catalog_matches_official_values() -> None:
    text = BRAND_FILE.read_text(encoding="utf-8")
    found = {
        match.group("code"): {
            "price": _number(match.group("price")),
            "users": int(match.group("users")),
            "technicians": int(match.group("technicians")),
            "orders": _number(match.group("orders")),
        }
        for match in _BRAND_PLAN.finditer(text)
    }
    assert found == EXPECTED


def test_official_migration_contains_the_same_prices_and_limits() -> None:
    text = MIGRATION_FILE.read_text(encoding="utf-8")
    for code, expected in EXPECTED.items():
        assert f'"{code}": Decimal("{expected["price"]}.00")' in text
        assert f'"max_users": {expected["users"]}' in text
        assert f'"max_technicians": {expected["technicians"]}' in text
        assert f'"max_orders_per_month": {expected["orders"]}' in text
    assert "ai_monthly_tokens" not in text.split("V2_LIMITS", 1)[-1].split("PLAN_CODES", 1)[0]

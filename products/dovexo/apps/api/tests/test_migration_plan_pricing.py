"""Tests de la migración de precios oficiales de planes (`f3a7c1d9e5b2`).

Trabajan contra una base PostgreSQL temporal creada y destruida por el test.
Nunca tocan `saas_gestion_dev`, `saas_gestion_test` ni datos de producción.

Si no hay PostgreSQL local disponible, o la credencial administrativa no puede
crear bases, el test se saltea en lugar de fallar: la migración se sigue
verificando con los comandos manuales del reporte.
"""

import os
import subprocess
import sys
import uuid
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path

import psycopg
import pytest
from psycopg import sql

API_DIR = Path(__file__).resolve().parents[1]

V2_REVISION = "ad1d19f0512b"
NEW_REVISION = "f3a7c1d9e5b2"

# Credenciales del PostgreSQL portable local (scripts/db-init.ps1). Se pueden
# reemplazar por variables de entorno para otro entorno de pruebas.
ADMIN_URL = os.getenv(
    "TEST_MIGRATION_ADMIN_URL",
    "postgresql://postgres:postgres_dev_password@127.0.0.1:55432/postgres",
)
APP_URL_TEMPLATE = os.getenv(
    "TEST_MIGRATION_DATABASE_URL_TEMPLATE",
    "postgresql://saas:saas_dev_password@127.0.0.1:55432/{name}",
)
# Dueño de la base temporal: el rol de la app, para que pueda crear el esquema.
DATABASE_OWNER = os.getenv("TEST_MIGRATION_DATABASE_OWNER", "saas")

V2_PRICES = {
    "starter": Decimal("19900.00"),
    "professional": Decimal("39900.00"),
    "business": Decimal("64900.00"),
}
OFFICIAL_PRICES = {
    "starter": Decimal("29900.00"),
    "professional": Decimal("59900.00"),
    "business": Decimal("99900.00"),
}
V2_LIMITS: dict[str, dict[str, int]] = {
    "starter": {"max_users": 1, "max_technicians": 1, "max_orders_per_month": 100},
    "professional": {"max_users": 3, "max_technicians": 5, "max_orders_per_month": 1000},
    "business": {"max_users": 5, "max_technicians": 20, "max_orders_per_month": 10000},
}

DEMO_SLUG = "servicios-demo"
OTHER_SLUG = "otro-cliente"
OTHER_SNAPSHOT = Decimal("12345.00")


def _with_driver(url: str, driver: str) -> str:
    return url.replace("postgresql://", f"postgresql+{driver}://", 1)


def _run_alembic(database_url: str, *args: str) -> str:
    env = os.environ.copy()
    env["DATABASE_URL"] = _with_driver(database_url, "asyncpg")
    env["DATABASE_URL_SYNC"] = _with_driver(database_url, "psycopg")
    env["APP_ENV"] = "test"
    result = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "alembic", *args],
        cwd=API_DIR,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    output = f"{result.stdout}\n{result.stderr}"
    assert result.returncode == 0, f"alembic {' '.join(args)} falló:\n{output}"
    return output


@pytest.fixture
def temp_database() -> Iterator[str]:
    """Crea una base descartable y la elimina al terminar."""
    name = f"dovexo_migration_{uuid.uuid4().hex[:10]}"
    create = sql.SQL("CREATE DATABASE {} OWNER {}").format(
        sql.Identifier(name), sql.Identifier(DATABASE_OWNER)
    )
    drop = sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(name))
    try:
        with psycopg.connect(ADMIN_URL, autocommit=True) as conn:
            conn.execute(create)
    except psycopg.Error as exc:  # pragma: no cover - depende del entorno
        pytest.skip(f"No se pudo crear la base temporal de pruebas: {exc}")
    try:
        yield APP_URL_TEMPLATE.format(name=name)
    finally:
        with psycopg.connect(ADMIN_URL, autocommit=True) as conn:
            conn.execute(drop)


def _seed_subscriptions(database_url: str) -> None:
    """Tenant demo con plan professional y un tenant ajeno con plan starter."""
    with psycopg.connect(database_url, autocommit=True) as conn:
        rows = conn.execute("SELECT code, id FROM plans").fetchall()
        plan_ids = {code: plan_id for code, plan_id in rows}
        for slug, plan_code, snapshot in (
            (DEMO_SLUG, "professional", V2_PRICES["professional"]),
            (OTHER_SLUG, "starter", OTHER_SNAPSHOT),
        ):
            tenant_id = uuid.uuid4()
            conn.execute(
                """
                INSERT INTO tenants (id, name, slug, status, timezone, currency)
                VALUES (%s, %s, %s, 'active', 'America/Argentina/Buenos_Aires', 'ARS')
                """,
                (tenant_id, slug, slug),
            )
            conn.execute(
                """
                INSERT INTO subscriptions
                    (id, tenant_id, plan_id, status, price_snapshot)
                VALUES (%s, %s, %s, 'trialing', %s)
                """,
                (uuid.uuid4(), tenant_id, plan_ids[plan_code], snapshot),
            )


def _plans(database_url: str) -> dict[str, tuple[Decimal, dict[str, int]]]:
    with psycopg.connect(database_url) as conn:
        rows = conn.execute("SELECT code, price_ars, limits FROM plans ORDER BY code").fetchall()
    return {code: (price, limits or {}) for code, price, limits in rows}


def _snapshots(database_url: str) -> dict[str, Decimal]:
    with psycopg.connect(database_url) as conn:
        rows = conn.execute(
            """
            SELECT t.slug, s.price_snapshot
            FROM subscriptions AS s
            JOIN tenants AS t ON t.id = s.tenant_id
            """
        ).fetchall()
    return {slug: snapshot for slug, snapshot in rows}


def _assert_plans(database_url: str, prices: dict[str, Decimal]) -> None:
    plans = _plans(database_url)
    assert {code: price for code, (price, _) in plans.items()} == prices
    for code, (_, limits) in plans.items():
        assert limits == V2_LIMITS[code], f"límites inesperados en {code}: {limits}"


def test_single_head_is_new_revision() -> None:
    output = _run_alembic(ADMIN_URL, "heads")
    assert output.count("(head)") == 1, output
    assert NEW_REVISION in output, output


def test_pricing_migration_roundtrip(temp_database: str) -> None:
    _run_alembic(temp_database, "upgrade", V2_REVISION)
    _seed_subscriptions(temp_database)
    assert _snapshots(temp_database) == {
        DEMO_SLUG: V2_PRICES["professional"],
        OTHER_SLUG: OTHER_SNAPSHOT,
    }

    # Simula una base donde quedó `ai_monthly_tokens` heredado del seed original.
    with psycopg.connect(temp_database, autocommit=True) as conn:
        conn.execute(
            "UPDATE plans SET limits = limits || '{\"ai_monthly_tokens\": 50000}'::jsonb "
            "WHERE code = 'starter'"
        )

    output = _run_alembic(temp_database, "upgrade", "head")
    assert NEW_REVISION in output
    _assert_plans(temp_database, OFFICIAL_PRICES)
    assert _snapshots(temp_database) == {
        DEMO_SLUG: OFFICIAL_PRICES["professional"],
        OTHER_SLUG: OTHER_SNAPSHOT,
    }

    check_output = _run_alembic(temp_database, "check")
    assert "No new upgrade operations detected" in check_output

    _run_alembic(temp_database, "downgrade", V2_REVISION)
    _assert_plans(temp_database, V2_PRICES)
    assert _snapshots(temp_database) == {
        DEMO_SLUG: V2_PRICES["professional"],
        OTHER_SLUG: OTHER_SNAPSHOT,
    }

    _run_alembic(temp_database, "upgrade", "head")
    _assert_plans(temp_database, OFFICIAL_PRICES)
    assert _snapshots(temp_database) == {
        DEMO_SLUG: OFFICIAL_PRICES["professional"],
        OTHER_SLUG: OTHER_SNAPSHOT,
    }


def test_migration_is_noop_without_demo_subscription(temp_database: str) -> None:
    """Sin suscripción demo, el upgrade solo cambia planes y no crea filas."""
    _run_alembic(temp_database, "upgrade", V2_REVISION)
    _run_alembic(temp_database, "upgrade", "head")
    _assert_plans(temp_database, OFFICIAL_PRICES)
    assert _snapshots(temp_database) == {}

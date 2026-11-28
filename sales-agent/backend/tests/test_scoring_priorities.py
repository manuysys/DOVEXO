"""Scoring del ICP de servicios técnicos: priorización y evidencia explicables."""

from __future__ import annotations

import re

from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.database.session import SessionLocal
from app.models import CompanySource

_INVENTED_DATA_PATTERN = re.compile(
    r"\b\d+\s*(técnicos?|empleados?|sucursales?|clientes?|cuadrillas?|sedes?)",
    re.IGNORECASE,
)

_FACTOR_KEYS = [
    "sector_affinity",
    "field_services_evidence",
    "repairs_maintenance",
    "budget_and_scheduling",
    "recurring_clients",
    "commercial_evidence_quality",
]


def _company(client: TestClient, payload: dict) -> dict:
    response = client.post("/api/v1/companies", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def _score(client: TestClient, company_id: int, product_id: int | None = None) -> dict:
    lead_payload = {"product_id": product_id} if product_id is not None else {}
    lead = client.post(f"/api/v1/companies/{company_id}/leads", json=lead_payload)
    assert lead.status_code == 201, lead.text
    response = client.post(f"/api/v1/leads/{lead.json()['id']}/score")
    assert response.status_code == 200, response.text
    return response.json()


def _factor(result: dict, key: str) -> dict:
    return next(factor for factor in result["breakdown"]["factors"] if factor["key"] == key)


def test_priority_sector_and_channels_are_explained(auth_client: TestClient) -> None:
    company = _company(
        auth_client,
        {
            "name": "Clima Prioritaria",
            "website": "https://clima-prioritaria.com.ar",
            "province": "AR-S",
            "locality": "Rosario",
            "address": "San Martín 100",
            "sector_slugs": ["hvac"],
        },
    )
    contact = auth_client.post(
        f"/api/v1/companies/{company['id']}/contacts",
        json={
            "contact_type": "phone",
            "value": "+54 341 555 1234",
            "verification_status": "published",
        },
    )
    assert contact.status_code == 201, contact.text

    result = _score(auth_client, company["id"])
    reasons = " ".join(result["reasons"])

    assert "Rubro prioritario para el producto: Refrigeración y climatización." in reasons
    assert "Priorización: Refrigeración y climatización está entre los rubros objetivo" in reasons
    assert "Verificación: hay sitio web, teléfono, fuente registrada" in reasons
    assert _INVENTED_DATA_PATTERN.search(reasons) is None

    affinity = _factor(result, "sector_affinity")
    assert affinity["points"] == affinity["max_points"] == 30
    evidence = _factor(result, "field_services_evidence")
    assert evidence["points"] > 0
    assert "teléfono publicado" in evidence["reason"]
    assert "web publicada" in evidence["reason"]
    assert "fuente registrada" in evidence["reason"]

    assert 0 <= result["score"] <= 100
    assert 0 <= result["confidence"] <= 100
    assert result["breakdown"]["total_max_points"] == 100
    assert [factor["key"] for factor in result["breakdown"]["factors"]] == _FACTOR_KEYS


def test_missing_evidence_is_explicit_and_lowers_the_score(auth_client: TestClient) -> None:
    full = _company(
        auth_client,
        {
            "name": "Clima Con Evidencia",
            "website": "https://clima-con-evidencia.com.ar",
            "province": "AR-S",
            "locality": "Rosario",
            "address": "San Martín 200",
            "sector_slugs": ["hvac"],
        },
    )
    full_score = _score(auth_client, full["id"])

    sparse = _company(
        auth_client,
        {"name": "Clima Sin Evidencia", "sector_slugs": ["hvac"]},
    )
    # El alta manual siempre registra una fuente; se simula una ficha descubierta
    # sin fuente, web ni contactos quitando esa fila en la base de test.
    with SessionLocal() as db:
        db.execute(delete(CompanySource).where(CompanySource.company_id == sparse["id"]))
        db.commit()

    sparse_score = _score(auth_client, sparse["id"])

    assert sparse_score["score"] < full_score["score"]
    assert sparse_score["confidence"] < full_score["confidence"]

    reasons = " ".join(sparse_score["reasons"])
    assert "No hay web, contacto ni fuente que respalden la actividad." in reasons
    assert "no hay web, teléfono ni fuente" in reasons
    assert "La evidencia comercial es escasa o no está registrada." in reasons
    assert _factor(sparse_score, "sector_affinity")["points"] == 30
    assert _factor(sparse_score, "field_services_evidence")["points"] == 0


def test_sector_outside_the_priority_list_is_marked(auth_client: TestClient) -> None:
    product = auth_client.post(
        "/api/v1/products",
        json={
            "name": "Producto con prioridad parcial",
            "target_sectors": ["hvac", "it_support"],
            "scoring_config": {"priority_sectors": ["hvac"]},
        },
    )
    assert product.status_code in {200, 201}, product.text
    product_id = product.json()["id"]

    company = _company(
        auth_client,
        {"name": "Redes No Prioritaria", "sector_slugs": ["it_support"]},
    )
    result = _score(auth_client, company["id"], product_id=product_id)
    reasons = " ".join(result["reasons"])

    affinity = _factor(result, "sector_affinity")
    assert affinity["points"] == affinity["max_points"]
    assert (
        "Rubro compatible, aunque fuera de la lista prioritaria: Soporte informático."
        in (affinity["reason"])
    )
    assert "Priorización: el rubro no está entre los prioritarios" in reasons


def test_alternative_sector_is_affinity_without_priority(auth_client: TestClient) -> None:
    product = auth_client.post(
        "/api/v1/products",
        json={"name": "Producto HVAC", "target_sectors": ["hvac"]},
    )
    assert product.status_code in {200, 201}, product.text
    product_id = product.json()["id"]

    company = _company(
        auth_client,
        {"name": "Clima Fuera de Perfil", "sector_slugs": ["appliance_repair"]},
    )
    result = _score(auth_client, company["id"], product_id=product_id)

    affinity = _factor(result, "sector_affinity")
    assert affinity["points"] == 0
    assert "sin coincidencia con el perfil del producto" in affinity["reason"]
    assert "menor prioridad" in " ".join(result["reasons"])


def test_multi_sector_match_is_reported(auth_client: TestClient) -> None:
    company = _company(
        auth_client,
        {
            "name": "Clima y Electricidad",
            "province": "AR-S",
            "locality": "Rosario",
            "sector_slugs": ["hvac", "electrical_installations"],
        },
    )
    result = _score(auth_client, company["id"])

    affinity = _factor(result, "sector_affinity")
    assert affinity["points"] == affinity["max_points"]
    assert "combina más de un rubro del perfil" in affinity["reason"]
    assert "Instalaciones eléctricas" in affinity["reason"]
    assert "Refrigeración y climatización" in affinity["reason"]

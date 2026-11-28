"""Mensajes comerciales por rubro: estructura, prioridad y datos no inventados."""

from __future__ import annotations

import re

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.database.session import SessionLocal
from app.models.company import CompanySector
from app.services.outreach import SECTOR_HOOK_PRIORITY, SECTOR_HOOKS

SECTOR_NAMES = {
    "hvac": "Refrigeración y climatización",
    "electrical_installations": "Instalaciones eléctricas",
    "electronic_security": "Seguridad electrónica",
    "gates_automation": "Automatización de portones y accesos",
    "industrial_maintenance": "Mantenimiento industrial y edilicio",
    "appliance_repair": "Reparación de electrodomésticos",
    "it_support": "Soporte informático",
}

# Afirmaciones que el generador no debe hacer: cantidades de personas, sedes ni
# cartera. Tampoco frases promocionales vacías.
_INVENTED_DATA_PATTERN = re.compile(
    r"\b\d+\s*(técnicos?|empleados?|sucursales?|clientes?|cuadrillas?|sedes?)",
    re.IGNORECASE,
)


def _company(
    client: TestClient,
    *,
    name: str,
    sector_slugs: list[str] | None = None,
    locality: str | None = "Rosario",
    province: str | None = "AR-S",
) -> dict:
    payload: dict[str, object] = {"name": name}
    if sector_slugs is not None:
        payload["sector_slugs"] = sector_slugs
    if locality:
        payload["locality"] = locality
    if province:
        payload["province"] = province
    response = client.post("/api/v1/companies", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def _generate(client: TestClient, company_id: int, message_type: str = "first_contact") -> dict:
    lead = client.post(f"/api/v1/companies/{company_id}/leads", json={})
    assert lead.status_code == 201, lead.text
    response = client.post(
        f"/api/v1/leads/{lead.json()['id']}/messages/generate",
        json={"channel": "whatsapp", "message_type": message_type},
    )
    assert response.status_code == 201, response.text
    return response.json()


@pytest.mark.parametrize("slug", list(SECTOR_HOOK_PRIORITY))
def test_message_includes_the_sector_hook_and_the_company(
    auth_client: TestClient, slug: str
) -> None:
    company = _company(auth_client, name=f"Empresa {slug}", sector_slugs=[slug])
    message = _generate(auth_client, company["id"])
    text = message["generated_text"]

    assert company["name"] in text
    assert SECTOR_NAMES[slug] in text
    assert SECTOR_HOOKS[slug] in text
    assert "DOVEXO" in text
    assert "BAJA" in text
    assert message["metadata"]["used_fields"].count("sector_hook") == 1
    assert _INVENTED_DATA_PATTERN.search(text) is None
    assert "revolucionamos" not in text.lower()


@pytest.mark.parametrize("slug", list(SECTOR_HOOK_PRIORITY))
def test_message_uses_only_one_sector_hook(auth_client: TestClient, slug: str) -> None:
    company = _company(auth_client, name=f"Una Frase {slug}", sector_slugs=[slug])
    text = _generate(auth_client, company["id"])["generated_text"]

    others = [hook for other, hook in SECTOR_HOOKS.items() if other != slug]
    for hook in others:
        assert hook not in text


def test_multiple_sectors_pick_the_priority_hook(auth_client: TestClient) -> None:
    company = _company(
        auth_client,
        name="Clima y Redes",
        sector_slugs=["it_support", "hvac"],
    )
    message = _generate(auth_client, company["id"])
    text = message["generated_text"]

    assert SECTOR_HOOKS["hvac"] in text
    assert SECTOR_HOOKS["it_support"] not in text
    # El rubro protagonista se menciona antes que el secundario.
    assert text.index(SECTOR_NAMES["hvac"]) < text.index(SECTOR_NAMES["it_support"])
    assert message["metadata"]["used_fields"].count("sector_hook") == 1


def test_company_without_sector_has_no_hook_and_does_not_assume(auth_client: TestClient) -> None:
    # El alta manual exige rubro; para simular una ficha sin rubro (importada o
    # incompleta) se quita la asociación directamente en la base de test.
    company = _company(auth_client, name="Servicios Sin Rubro", sector_slugs=["hvac"])
    with SessionLocal() as db:
        db.execute(delete(CompanySector).where(CompanySector.company_id == company["id"]))
        db.commit()

    message = _generate(auth_client, company["id"])
    text = message["generated_text"]

    assert "Servicios Sin Rubro" in text
    assert "sector_hook" not in message["metadata"]["used_fields"]
    assert "No tengo más datos públicos cargados" in text
    assert not any(hook in text for hook in SECTOR_HOOKS.values())
    assert "BAJA" in text
    assert _INVENTED_DATA_PATTERN.search(text) is None


def test_message_without_locality_still_uses_the_sector_hook(auth_client: TestClient) -> None:
    company = _company(
        auth_client,
        name="Clima Sin Zona",
        sector_slugs=["hvac"],
        locality=None,
        province=None,
    )
    text = _generate(auth_client, company["id"])["generated_text"]

    assert SECTOR_HOOKS["hvac"] in text
    assert "No tengo más datos públicos cargados" in text


@pytest.mark.parametrize("message_type", ["follow_up", "demo_invite"])
def test_other_message_types_keep_structure_and_hook(
    auth_client: TestClient, message_type: str
) -> None:
    company = _company(auth_client, name="Clima Seguimiento", sector_slugs=["hvac"])
    text = _generate(auth_client, company["id"], message_type=message_type)["generated_text"]

    assert "Clima Seguimiento" in text
    assert SECTOR_NAMES["hvac"] in text
    assert SECTOR_HOOKS["hvac"] in text
    assert "BAJA" in text
    if message_type == "demo_invite":
        assert "demo" in text.lower()


def test_first_contact_message_stays_short(auth_client: TestClient) -> None:
    company = _company(auth_client, name="Clima Corto", sector_slugs=["hvac"])
    text = _generate(auth_client, company["id"])["generated_text"]

    assert len(text) <= 800
    # Estructura: saludo, ficha, problema del rubro, propuesta, pregunta y baja.
    assert len(text.split("\n\n")) == 6

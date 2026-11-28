"""Auditoría de calidad de la target DOVEXO: resumen, flags y solo lectura."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select, text
from sqlalchemy.exc import OperationalError

from app.database.session import SessionLocal
from app.models import Company, CompanySource, Contact, Lead, OutreachMessage
from app.tools import audit_dovexo_targets as tool


def _create_company(
    client: TestClient,
    name: str,
    *,
    sectors: tuple[str, ...] = ("hvac",),
    website: str | None = None,
    province: str | None = "AR-S",
    locality: str | None = "Rosario",
) -> dict:
    payload: dict[str, object] = {"name": name, "sector_slugs": list(sectors)}
    if website:
        payload["website"] = website
    if province:
        payload["province"] = province
    if locality:
        payload["locality"] = locality
    response = client.post("/api/v1/companies", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def _add_contact(
    client: TestClient,
    company_id: int,
    contact_type: str,
    value: str,
    *,
    status: str = "published",
) -> dict:
    response = client.post(
        f"/api/v1/companies/{company_id}/contacts",
        json={"contact_type": contact_type, "value": value, "verification_status": status},
    )
    assert response.status_code == 201, response.text
    return response.json()


def _create_lead(client: TestClient, company_id: int) -> dict:
    response = client.post(f"/api/v1/companies/{company_id}/leads", json={})
    assert response.status_code in {200, 201}, response.text
    return response.json()


def _audit(**overrides: object) -> tool.AuditResult:
    options: dict[str, object] = {"product_slug": "dovexo"}
    options.update(overrides)
    with SessionLocal() as db:
        return tool.audit(db, **options)


def _flag_codes(result: tool.AuditResult, company_id: int) -> set[str]:
    return {flag.code for flag in result.flags if flag.company_id == company_id}


def test_summary_counts_target_and_out_of_target(auth_client: TestClient) -> None:
    contactable = _create_company(auth_client, "Clima Norte", website="https://clima-norte.com.ar")
    _add_contact(auth_client, contactable["id"], "phone", "+54 341 555 1234")
    _add_contact(auth_client, contactable["id"], "email", "Contacto@ClimaNorte.com.ar")
    _create_lead(auth_client, contactable["id"])

    no_contact = _create_company(auth_client, "Servis Rosell")
    _create_lead(auth_client, no_contact["id"])

    result = _audit()

    assert result.read_only_enforced is True
    assert result.summary.companies_total == 2
    assert result.summary.leads_total == 2
    assert result.summary.target_leads == 1
    assert result.summary.target_companies == 1
    assert result.summary.out_of_target_leads == 1
    assert result.summary.contacts_by_type == {"email": 1, "phone": 1}
    assert result.summary.target_with_website == 1
    assert result.summary.target_without_email == 0
    assert [lead.company_id for lead in result.out_of_target] == [no_contact["id"]]
    assert "sin contacto ICP" in result.out_of_target[0].reasons[0]
    assert "lead_out_of_target" in _flag_codes(result, no_contact["id"])
    assert result.summary.candidates_without_lead == 0


def test_coverage_flags_without_website_or_email(auth_client: TestClient) -> None:
    company = _create_company(auth_client, "Frio Sur", province="AR-B", locality="La Plata")
    _add_contact(auth_client, company["id"], "phone", "+54 221 555 6677")
    _create_lead(auth_client, company["id"])

    result = _audit()

    codes = _flag_codes(result, company["id"])
    assert {"sin_web", "sin_email", "sin_enriquecer", "evidencia_insuficiente"} <= codes
    # El alta manual registra una fuente propia: todavía no es "solo OSM".
    assert "solo_fuente_osm" not in codes
    assert result.summary.target_without_website == 1
    assert result.summary.target_without_email == 1
    assert result.summary.target_without_enrichment == 1
    assert result.summary.target_only_osm == 0
    assert result.summary.target_insufficient_evidence == 1
    assert result.coverage[0].flags

    with SessionLocal() as db:
        source = db.scalar(select(CompanySource).where(CompanySource.company_id == company["id"]))
        assert source is not None
        source.source_type = "openstreetmap"
        db.commit()

    after = _audit()
    assert "solo_fuente_osm" in _flag_codes(after, company["id"])
    assert after.summary.target_only_osm == 1


def test_exact_and_fuzzy_name_duplicates(auth_client: TestClient) -> None:
    first = _create_company(
        auth_client, "Refrigeración Pastoriza", province="AR-K", locality="Polcos"
    )
    second = _create_company(
        auth_client,
        "Refrigeracion Pastoriza",
        province="AR-K",
        locality="San Fernando del Valle de Catamarca",
    )
    for company in (first, second):
        _add_contact(auth_client, company["id"], "phone", "+54 383 555 1234")
        _create_lead(auth_client, company["id"])

    grasso = _create_company(
        auth_client, "Electrónica Grasso", sectors=("appliance_repair",), province="AR-X"
    )
    grassi = _create_company(
        auth_client, "Electronica Grassi", sectors=("appliance_repair",), province="AR-X"
    )
    other_province = _create_company(
        auth_client,
        "Electronica Grassia",
        sectors=("appliance_repair",),
        province="AR-B",
        locality="La Plata",
    )
    for company in (grasso, grassi, other_province):
        _add_contact(auth_client, company["id"], "phone", "+54 351 555 9876")
        _create_lead(auth_client, company["id"])

    result = _audit()

    exact = result.duplicates["name_exact"]
    assert len(exact) == 1
    assert {member.company_id for member in exact[0].members} == {first["id"], second["id"]}
    assert "duplicate_name_exact" in _flag_codes(result, first["id"])
    assert "duplicate_name_exact" in _flag_codes(result, second["id"])

    fuzzy = result.duplicates["name_fuzzy"]
    assert len(fuzzy) == 1
    assert {member.company_id for member in fuzzy[0].members} == {grasso["id"], grassi["id"]}
    assert "duplicate_name_fuzzy" in _flag_codes(result, grasso["id"])
    # La provincia distinta evita el falso positivo.
    assert "duplicate_name_fuzzy" not in _flag_codes(result, other_province["id"])


def test_shared_phone_and_email_between_companies(auth_client: TestClient) -> None:
    first = _create_company(auth_client, "Delta Service")
    second = _create_company(auth_client, "Epsilon Clima")
    for company in (first, second):
        _add_contact(auth_client, company["id"], "phone", "+54 341 555 0000")
        _add_contact(auth_client, company["id"], "email", "contacto@delta-service.com.ar")
        _create_lead(auth_client, company["id"])

    result = _audit()

    assert len(result.duplicates["phone"]) == 1
    assert {member.company_id for member in result.duplicates["phone"][0].members} == {
        first["id"],
        second["id"],
    }
    assert len(result.duplicates["email"]) == 1
    assert "duplicate_phone" in _flag_codes(result, first["id"])
    assert "duplicate_email" in _flag_codes(result, second["id"])


def test_invalid_phone_is_flagged_but_valid_mobile_is_not(auth_client: TestClient) -> None:
    broken = _create_company(auth_client, "Taller Invalido")
    _add_contact(auth_client, broken["id"], "phone", "47770409")
    _create_lead(auth_client, broken["id"])

    ok = _create_company(auth_client, "Taller Valido")
    _add_contact(auth_client, ok["id"], "phone", "+54 9 341 555 1234")
    _create_lead(auth_client, ok["id"])

    result = _audit()

    flagged = {phone.company_id for phone in result.invalid_phones}
    assert flagged == {broken["id"]}
    assert "phone_invalid" in _flag_codes(result, broken["id"])
    assert "phone_invalid" not in _flag_codes(result, ok["id"])


def test_check_phone_classifies_landline_and_mobile() -> None:
    mobile = tool.check_phone("+5493415551234")
    assert mobile.valid is True
    assert mobile.line_type == "móvil"

    landline = tool.check_phone("+543415551234")
    assert landline.valid is True
    assert landline.line_type == "fijo"

    assert tool.check_phone("+1145860606").valid is False
    assert tool.check_phone("").valid is False
    assert tool.check_phone("+542374629339").line_type == "fijo"


def test_whatsapp_verified_without_verified_at(auth_client: TestClient) -> None:
    company = _create_company(auth_client, "Marca Whatsapp")
    _add_contact(
        auth_client,
        company["id"],
        "whatsapp",
        "https://wa.me/543415551234",
        status="verified",
    )
    _create_lead(auth_client, company["id"])

    result = _audit()

    assert result.summary.whatsapp_verified_total == 1
    assert result.summary.whatsapp_verified_sin_verificacion == 1
    codes = _flag_codes(result, company["id"])
    assert "whatsapp_verified_sin_verified_at" in codes
    assert "whatsapp_verified_sin_fuente" in codes
    item = result.whatsapp_verified[0]
    assert item.verified_at == "—"
    assert item.line_type == "fijo"
    assert any("verified_at" in observation for observation in item.observations)
    assert any("fija" in observation for observation in item.observations)


def test_responded_lead_with_console_simulation(auth_client: TestClient) -> None:
    company = _create_company(auth_client, "Lead Simulado")
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 7777")
    lead = _create_lead(auth_client, company["id"])
    response = auth_client.patch(f"/api/v1/leads/{lead['id']}", json={"status": "replied"})
    assert response.status_code == 200, response.text

    with SessionLocal() as db:
        db.add(
            OutreachMessage(
                lead_id=lead["id"],
                channel="whatsapp",
                message_type="first_contact",
                generated_text="Hola",
                status="approved",
                delivery_status="simulated",
                metadata_json={"delivery": {"status": "simulated", "provider": "console"}},
            )
        )
        db.commit()

    result = _audit()

    assert result.summary.responded_leads == 1
    assert result.summary.responded_leads_simulated == 1
    assert "lead_responded_simulated" in _flag_codes(result, company["id"])
    responded = result.responded_leads[0]
    assert responded.status == "replied"
    assert any("provider=console" in item for item in responded.evidence)


def test_responded_lead_without_evidence(auth_client: TestClient) -> None:
    company = _create_company(auth_client, "Lead Sin Evidencia")
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 8888")
    lead = _create_lead(auth_client, company["id"])
    auth_client.patch(f"/api/v1/leads/{lead['id']}", json={"status": "contacted"})

    result = _audit()

    assert result.summary.responded_leads == 1
    assert result.summary.responded_leads_simulated == 0
    assert "lead_contacted_sin_evidencia" in _flag_codes(result, company["id"])


def test_query_only_blocks_writes(auth_client: TestClient) -> None:
    _create_company(auth_client, "Empresa Estable")

    with SessionLocal() as db:
        assert tool._enable_query_only(db) is True
        with pytest.raises(OperationalError):
            db.execute(text("UPDATE companies SET name = name"))
        db.rollback()
        tool._disable_query_only(db)
        assert db.scalar(select(func.count()).select_from(Company)) == 1


def test_audit_does_not_modify_database(auth_client: TestClient) -> None:
    company = _create_company(auth_client, "Sin Cambios")
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 1010")
    _create_lead(auth_client, company["id"])

    with SessionLocal() as db:
        before = (
            db.scalar(select(func.count()).select_from(Company)),
            db.scalar(select(func.count()).select_from(Contact)),
            db.scalar(select(func.count()).select_from(Lead)),
            tuple(db.scalars(select(Lead.status).order_by(Lead.id))),
        )

    _audit()

    with SessionLocal() as db:
        after = (
            db.scalar(select(func.count()).select_from(Company)),
            db.scalar(select(func.count()).select_from(Contact)),
            db.scalar(select(func.count()).select_from(Lead)),
            tuple(db.scalars(select(Lead.status).order_by(Lead.id))),
        )
    assert before == after


def test_writes_markdown_flags_csv_and_json(auth_client: TestClient, tmp_path: Path) -> None:
    company = _create_company(auth_client, "Refrigeración Pastoriza", province="AR-K")
    twin = _create_company(auth_client, "Refrigeracion Pastoriza", province="AR-K", locality="Otro")
    for item in (company, twin):
        _add_contact(auth_client, item["id"], "phone", "+54 383 555 4242")
        _create_lead(auth_client, item["id"])

    result = _audit()
    tool.write_reports(
        result,
        output_path=tmp_path / "report.md",
        flags_path=tmp_path / "flags.csv",
        json_path=tmp_path / "report.json",
    )

    markdown = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert "# Auditoría de calidad de la target DOVEXO" in markdown
    assert "## 1. Resumen" in markdown
    assert "Pastoriza" in markdown
    assert "## 12. Riesgos priorizados" in markdown
    assert "solo lectura" in markdown.lower()

    raw = (tmp_path / "flags.csv").read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
    assert rows[0] == list(tool.FLAGS_HEADERS)
    assert any(row[0] == "duplicate_name_exact" for row in rows[1:])
    assert set(result.output_paths) == {"markdown", "flags_csv", "json"}

    payload = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    assert payload["product_slug"] == "dovexo"
    assert len(payload["duplicates"]["name_exact"]) == 1
    assert payload["summary"]["target_leads"] == 2


def test_markdown_cell_escapes_html_from_untrusted_sources() -> None:
    rendered = tool._cell('<img src=x onerror="alert(1)">')
    assert "<img" not in rendered
    assert "&lt;img" in rendered
    assert "&quot;" not in rendered
    assert tool._cell("a | b\nc") == "a \\| b c"


def test_rejects_invalid_options(auth_client: TestClient) -> None:
    with SessionLocal() as db:
        with pytest.raises(ValueError, match="No existe el producto"):
            tool.audit(db, product_slug="inexistente")
        with pytest.raises(ValueError, match="fuzzy-threshold"):
            tool.audit(db, fuzzy_threshold=0)
        with pytest.raises(ValueError, match="max-rows"):
            tool.audit(db, max_rows=0)

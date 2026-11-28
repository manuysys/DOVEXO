"""Herramienta build_dovexo_targets: selección, scoring, idempotencia y CSV."""

from __future__ import annotations

import csv
import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.database.session import SessionLocal
from app.models import Activity, Contact, Lead, LeadEvaluation, OutreachMessage, WhatsAppMessage
from app.tools import build_dovexo_targets as tool


@pytest.fixture()
def output(tmp_path: Path) -> Path:
    return tmp_path / "dovexo_targets.csv"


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
    primary: bool = True,
) -> dict:
    response = client.post(
        f"/api/v1/companies/{company_id}/contacts",
        json={
            "contact_type": contact_type,
            "value": value,
            "is_primary": primary,
            "verification_status": status,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def _run(output: Path, **overrides: object) -> tool.TargetReport:
    options: dict[str, object] = {"limit": 10, "output_path": output, "sectors": ["hvac"]}
    options.update(overrides)
    with SessionLocal() as db:
        return tool.run(db, **options)


def _csv_rows(path: Path) -> list[list[str]]:
    return list(csv.reader(io.StringIO(path.read_bytes().decode("utf-8-sig"))))


def test_creates_scored_lead_and_actionable_csv(auth_client: TestClient, output: Path) -> None:
    company = _create_company(
        auth_client,
        "Clima Norte",
        website="https://clima-norte.com.ar",
    )
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 1234")
    _add_contact(auth_client, company["id"], "email", "Contacto@ClimaNorte.com.ar")
    _add_contact(
        auth_client,
        company["id"],
        "whatsapp",
        "https://wa.me/5493415559999",
        status="verified",
    )

    report = _run(output)

    assert report.errors == 0
    assert report.candidates == 1
    assert report.leads_created == 1
    assert len(report.rows) == 1
    row = report.rows[0]
    assert row.empresa == "Clima Norte"
    assert row.telefono == "+543415551234"
    assert row.email == "contacto@climanorte.com.ar"
    assert row.whatsapp == "+5493415559999"
    assert row.whatsapp_verificado is True
    assert row.web == "https://clima-norte.com.ar"
    assert row.score > 0
    assert row.confianza > 0
    assert "Rubro prioritario" in row.razones
    assert "manual:" in row.fuentes

    with SessionLocal() as db:
        lead = db.scalar(select(Lead).where(Lead.company_id == company["id"]))
        assert lead is not None
        assert lead.status == "new"
        assert lead.compatibility_score == row.score
        assert lead.information_confidence == row.confianza
        assert row.lead_id == lead.id
        evaluations = list(
            db.scalars(select(LeadEvaluation).where(LeadEvaluation.lead_id == lead.id))
        )
        assert len(evaluations) == 1
        assert any("Rubro prioritario" in reason for reason in evaluations[0].reasons)
        assert db.scalar(select(func.count()).select_from(OutreachMessage)) == 0
        assert db.scalar(select(func.count()).select_from(WhatsAppMessage)) == 0

    raw = output.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")
    rows = _csv_rows(output)
    assert rows[0] == list(tool.TARGET_HEADERS)
    assert len(rows) == 2
    assert rows[1][0] == str(row.lead_id)
    assert rows[1][2] == "Clima Norte"
    # El "+" inicial se neutraliza para que Excel no lo lea como fórmula; en la
    # fila en memoria el teléfono queda limpio.
    assert rows[1][6] == "'+543415551234"
    assert rows[1][8] == "'+5493415559999"
    assert rows[1][9] == "sí"


def test_second_run_reuses_the_lead_without_duplicates(
    auth_client: TestClient, output: Path
) -> None:
    company = _create_company(auth_client, "Clima Recurrente")
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 0001")

    first = _run(output)
    second = _run(output)

    assert first.leads_created == 1
    assert second.leads_created == 0
    assert second.leads_existing == 1
    assert second.leads_unchanged == 1
    assert second.candidates == 1

    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(Lead)) == 1
        assert db.scalar(select(func.count()).select_from(LeadEvaluation)) == 1
        # opportunity_created + lead_scored de la primera corrida; la segunda no agrega.
        assert db.scalar(select(func.count()).select_from(Activity)) == 2


def test_keeps_advanced_lead_status(auth_client: TestClient, output: Path) -> None:
    company = _create_company(auth_client, "Clima Contactada")
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 0002")

    created = auth_client.post(f"/api/v1/companies/{company['id']}/leads", json={})
    assert created.status_code == 201, created.text
    lead_id = created.json()["id"]
    patched = auth_client.patch(f"/api/v1/leads/{lead_id}", json={"status": "contacted"})
    assert patched.status_code == 200, patched.text

    report = _run(output)

    assert report.leads_created == 0
    assert report.leads_existing == 1
    assert report.leads_rescored == 1

    with SessionLocal() as db:
        lead = db.get(Lead, lead_id)
        assert lead is not None
        assert lead.status == "contacted"
        assert lead.compatibility_score == report.rows[0].score


def test_dry_run_does_not_write_but_exports_the_csv(auth_client: TestClient, output: Path) -> None:
    company = _create_company(auth_client, "Clima Recepción")
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 0003")

    report = _run(output, dry_run=True)

    assert report.dry_run is True
    assert report.candidates == 1
    assert report.leads_created == 0
    assert len(report.rows) == 1
    assert report.rows[0].lead_id is None

    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(Lead)) == 0
        assert db.scalar(select(func.count()).select_from(LeadEvaluation)) == 0
        assert db.scalar(select(func.count()).select_from(Activity)) == 0

    assert len(_csv_rows(output)) == 2


def test_target_without_published_contact_is_omitted(auth_client: TestClient, output: Path) -> None:
    company = _create_company(auth_client, "Clima Sin Publicar")
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 0004", status="unverified")

    report = _run(output)

    assert report.candidates == 0
    assert report.omitted_no_contact == 1
    assert report.leads_created == 0
    assert len(report.rows) == 0

    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(Lead)) == 0
    assert _csv_rows(output) == [list(tool.TARGET_HEADERS)]


def test_require_phone_skips_email_only_company(auth_client: TestClient, output: Path) -> None:
    company = _create_company(auth_client, "Clima Solo Email")
    _add_contact(auth_client, company["id"], "email", "hola@clima-email.com.ar")

    report = _run(output, require_phone=True)

    assert report.candidates == 0
    assert report.omitted_no_phone == 1
    assert report.leads_created == 0


def test_non_target_company_is_omitted(auth_client: TestClient, output: Path) -> None:
    company = _create_company(
        auth_client,
        "Redes No Target",
        sectors=("it_support",),
    )
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 0005")

    report = _run(output)

    assert report.candidates == 0
    assert report.omitted_not_target == 1
    assert report.leads_created == 0
    assert len(report.rows) == 0


def test_rejected_company_is_ignored(auth_client: TestClient, output: Path) -> None:
    company = _create_company(auth_client, "Clima Rechazada")
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 0006")
    rejected = auth_client.patch(
        f"/api/v1/companies/{company['id']}", json={"discovery_status": "rejected"}
    )
    assert rejected.status_code == 200, rejected.text

    report = _run(output)

    assert report.candidates == 0
    assert report.omitted_not_target == 0
    assert report.omitted_no_contact == 0
    assert report.leads_created == 0

    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(Lead)) == 0


def test_do_not_contact_contact_omits_the_company(auth_client: TestClient, output: Path) -> None:
    company = _create_company(auth_client, "Clima Bloqueada")
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 0007")
    with SessionLocal() as db:
        contact = db.scalar(select(Contact).where(Contact.company_id == company["id"]))
        assert contact is not None
        contact.do_not_contact = True
        db.commit()

    report = _run(output)

    assert report.candidates == 0
    assert report.omitted_blocked == 1
    assert report.leads_created == 0


def test_blocked_lead_status_omits_the_company(auth_client: TestClient, output: Path) -> None:
    company = _create_company(auth_client, "Clima No Interesada")
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 0010")
    created = auth_client.post(f"/api/v1/companies/{company['id']}/leads", json={})
    assert created.status_code == 201, created.text
    lead_id = created.json()["id"]
    patched = auth_client.patch(f"/api/v1/leads/{lead_id}", json={"status": "not_interested"})
    assert patched.status_code == 200, patched.text

    report = _run(output)

    assert report.candidates == 0
    assert report.omitted_blocked == 1
    assert report.leads_created == 0

    with SessionLocal() as db:
        lead = db.get(Lead, lead_id)
        assert lead is not None
        assert lead.status == "not_interested"
        assert lead.compatibility_score is None


def test_csv_neutralizes_excel_formulas(auth_client: TestClient, output: Path) -> None:
    company = _create_company(auth_client, "=SUM(1,1)")
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 0008")

    _run(output)

    rows = _csv_rows(output)
    assert rows[1][2] == "'=SUM(1,1)"


def test_cli_dry_run_reports_and_writes_csv(
    auth_client: TestClient, output: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    company = _create_company(auth_client, "Clima CLI")
    _add_contact(auth_client, company["id"], "phone", "+54 341 555 0009")

    exit_code = tool.main(
        ["--sectors", "hvac", "--dry-run", "--limit", "5", "--output", str(output)]
    )

    assert exit_code == 0
    captured = capsys.readouterr()
    assert "Empresas candidatas: 1" in captured.out
    assert "Leads creados: 0" in captured.out
    assert "No se enviaron mensajes." in captured.out
    assert output.exists()

    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(Lead)) == 0


def test_cli_rejects_unknown_sector(
    auth_client: TestClient, output: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = tool.main(["--sectors", "no_existe", "--dry-run", "--output", str(output)])

    assert exit_code == 2
    captured = capsys.readouterr()
    assert "fuera del perfil" in captured.err
    assert not output.exists()


def test_cli_rejects_limit_over_maximum() -> None:
    with pytest.raises(SystemExit) as error:
        tool.main(["--limit", str(tool.MAX_LIMIT + 1), "--dry-run"])

    assert error.value.code == 2

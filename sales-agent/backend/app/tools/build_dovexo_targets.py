"""Convierte empresas DOVEXO-fit en oportunidades puntuadas y exporta un CSV.

Herramienta interna y manual. No envía mensajes ni genera borradores: solo crea
o actualiza la oportunidad del producto, calcula el scoring determinístico y
exporta una lista accionable.

Criterio por defecto:

- empresas con ``discovery_status != "rejected"``;
- con al menos un rubro de los seleccionados (por defecto, los prioritarios del
  producto según ``scoring_config["priority_sectors"]``);
- contactables: al menos un teléfono, email o WhatsApp con estado
  ``published`` o ``verified``;
- sin contactos marcados ``do_not_contact``, sin supresión de empresa/contacto y
  sin una oportunidad DOVEXO en estado ``do_not_contact``, ``not_interested`` o
  ``invalid``.

Las oportunidades existentes nunca cambian de estado: solo se actualiza el
score cuando cambia. Con ``--dry-run`` no se escribe en la base, pero sí se
genera el CSV para poder revisarlo.

Uso:
    uv run python -m app.tools.build_dovexo_targets --dry-run
    uv run python -m app.tools.build_dovexo_targets --limit 50 --require-phone
"""

from __future__ import annotations

import argparse
import csv
import io
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import Select, distinct, func, select
from sqlalchemy.orm import Session

from app.core.config import BASE_DIR
from app.core.constants import PUBLISHED_CONTACT_STATUSES
from app.core.logging import configure_logging, get_logger
from app.database.session import SessionLocal
from app.models import Company, CompanySector, CompanySource, Contact, Lead, Product, Sector
from app.repositories.companies import load_company_relations, load_company_sources
from app.repositories.products import get_product_by_slug
from app.services.companies_export import neutralize_cell
from app.services.leads import evaluate_lead, get_or_create_lead
from app.services.scoring import ScoreResult
from app.services.scoring import score_lead as calculate_score
from app.services.suppressions import is_blocked
from app.utils import utcnow

logger = get_logger(__name__)

DEFAULT_PRODUCT_SLUG = "dovexo"
DEFAULT_LIMIT = 200
MAX_LIMIT = 500
# Tope de lectura para no cargar una base enorme en un solo proceso. Si se
# alcanza, el resumen lo informa y los totales de embudo siguen siendo válidos
# porque se calculan por SQL.
_CANDIDATE_CAP = 5000
_CONTACTABLE_TYPES = ("phone", "email", "whatsapp")
_BLOCKED_LEAD_STATUSES = frozenset({"do_not_contact", "not_interested", "invalid"})
TARGET_HEADERS = (
    "lead_id",
    "company_id",
    "empresa",
    "rubros",
    "provincia",
    "localidad",
    "telefono",
    "email",
    "whatsapp",
    "whatsapp_verificado",
    "web",
    "score",
    "confianza",
    "razones",
    "fuentes",
)


@dataclass(slots=True)
class TargetRecord:
    """Una fila del CSV accionable."""

    lead_id: int | None
    company_id: int
    empresa: str
    rubros: str
    provincia: str
    localidad: str
    telefono: str
    email: str
    whatsapp: str
    whatsapp_verificado: bool
    web: str
    score: int
    confianza: int
    razones: str
    fuentes: str

    def csv_row(self) -> list[str]:
        return [
            neutralize_cell(self.lead_id if self.lead_id is not None else ""),
            neutralize_cell(self.company_id),
            neutralize_cell(self.empresa),
            neutralize_cell(self.rubros),
            neutralize_cell(self.provincia),
            neutralize_cell(self.localidad),
            neutralize_cell(self.telefono),
            neutralize_cell(self.email),
            neutralize_cell(self.whatsapp),
            neutralize_cell("sí" if self.whatsapp_verificado else "no"),
            neutralize_cell(self.web),
            neutralize_cell(self.score),
            neutralize_cell(self.confianza),
            neutralize_cell(self.razones),
            neutralize_cell(self.fuentes),
        ]


@dataclass(slots=True)
class TargetReport:
    """Resumen de una corrida, para consola y pruebas."""

    candidates: int = 0
    leads_created: int = 0
    leads_existing: int = 0
    leads_rescored: int = 0
    leads_unchanged: int = 0
    omitted_no_contact: int = 0
    omitted_no_phone: int = 0
    omitted_blocked: int = 0
    omitted_not_target: int = 0
    errors: int = 0
    truncated: bool = False
    rows: list[TargetRecord] = field(default_factory=list)
    output_path: Path | None = None
    dry_run: bool = False


@dataclass(slots=True)
class _Candidate:
    company: Company
    sectors: list[Sector]
    sources: list[CompanySource]
    lead: Lead | None
    score: ScoreResult
    telefono: str
    email: str
    whatsapp: str
    whatsapp_verificado: bool


def resolve_target_sectors(product: Product, requested: Sequence[str] | None = None) -> list[str]:
    """Rubros a usar: los pedidos por CLI o los prioritarios del producto."""
    target = [
        slug for slug in (product.target_sectors or []) if isinstance(slug, str) and slug.strip()
    ]
    target_set = set(target)
    if not target_set:
        raise ValueError(f"El producto {product.name} no tiene rubros objetivo configurados.")

    if requested:
        selected = [slug.strip() for slug in requested if slug.strip()]
        if not selected:
            raise ValueError("No se indicó ningún rubro en --sectors.")
        unknown = sorted(set(selected) - target_set)
        if unknown:
            raise ValueError(
                f"Rubros fuera del perfil de {product.name}: {', '.join(unknown)}. "
                f"Objetivo: {', '.join(target)}."
            )
        return list(dict.fromkeys(selected))

    config = product.scoring_config if isinstance(product.scoring_config, dict) else {}
    raw_priority = config.get("priority_sectors")
    priority: list[str] = []
    if isinstance(raw_priority, list):
        priority = [slug.strip() for slug in raw_priority if isinstance(slug, str) and slug.strip()]
    selected = [slug for slug in priority if slug in target_set]
    return list(dict.fromkeys(selected)) or target


def _ensure_sectors_exist(db: Session, slugs: Sequence[str]) -> None:
    found = set(db.scalars(select(Sector.slug).where(Sector.slug.in_(list(slugs)))))
    missing = [slug for slug in slugs if slug not in found]
    if missing:
        raise ValueError(f"Rubros no encontrados en la base: {', '.join(missing)}.")


def _resolve_output_path(value: str | Path | None) -> Path:
    if value is None:
        relative = Path("data") / f"dovexo_targets_{utcnow().date().isoformat()}.csv"
    else:
        relative = Path(value)
    if relative.is_absolute():
        return relative
    return (BASE_DIR / relative).resolve()


def _first_published(contacts: Sequence[Contact], contact_type: str) -> Contact | None:
    for contact in contacts:
        if (
            contact.contact_type == contact_type
            and contact.verification_status in PUBLISHED_CONTACT_STATUSES
            and not contact.do_not_contact
        ):
            return contact
    return None


def _contactable_contacts(contacts: Sequence[Contact]) -> list[Contact]:
    return [
        contact
        for contact in contacts
        if contact.contact_type in _CONTACTABLE_TYPES
        and contact.verification_status in PUBLISHED_CONTACT_STATUSES
        and not contact.do_not_contact
    ]


def _company_is_blocked(db: Session, company_id: int, contacts: Sequence[Contact]) -> bool:
    """No contactar: flag en cualquier contacto, supresión de empresa o contacto."""
    if any(contact.do_not_contact for contact in contacts):
        return True
    if is_blocked(db, company_id=company_id):
        return True
    for contact in contacts:
        if contact.contact_type in {"phone", "whatsapp"} and is_blocked(
            db, phone=contact.normalized_value
        ):
            return True
        if contact.contact_type == "email" and is_blocked(db, email=contact.normalized_value):
            return True
    return False


def _company_totals(db: Session, sector_ids: Select[tuple[int]]) -> tuple[int, int]:
    non_rejected = int(
        db.scalar(
            select(func.count()).select_from(Company).where(Company.discovery_status != "rejected")
        )
        or 0
    )
    target = int(
        db.scalar(
            select(func.count(distinct(Company.id)))
            .select_from(Company)
            .join(CompanySector, CompanySector.company_id == Company.id)
            .where(Company.discovery_status != "rejected")
            .where(CompanySector.sector_id.in_(sector_ids))
        )
        or 0
    )
    return non_rejected, target


def _target_companies_query(sector_ids: Select[tuple[int]]) -> Select[tuple[Company]]:
    return (
        select(Company)
        .join(CompanySector, CompanySector.company_id == Company.id)
        .where(Company.discovery_status != "rejected")
        .where(CompanySector.sector_id.in_(sector_ids))
        .distinct()
        .order_by(Company.id)
        .limit(_CANDIDATE_CAP)
    )


def _leads_by_company(db: Session, product_id: int, company_ids: Sequence[int]) -> dict[int, Lead]:
    if not company_ids:
        return {}
    return {
        lead.company_id: lead
        for lead in db.scalars(
            select(Lead).where(
                Lead.product_id == product_id,
                Lead.company_id.in_(list(company_ids)),
            )
        )
    }


def _build_candidate(
    company: Company,
    *,
    contacts: Sequence[Contact],
    sectors: list[Sector],
    sources: list[CompanySource],
    lead: Lead | None,
    score: ScoreResult,
) -> _Candidate:
    phone = _first_published(contacts, "phone")
    email = _first_published(contacts, "email")
    whatsapp = _first_published(contacts, "whatsapp")
    return _Candidate(
        company=company,
        sectors=sectors,
        sources=sources,
        lead=lead,
        score=score,
        telefono=phone.normalized_value if phone is not None else "",
        email=email.normalized_value if email is not None else "",
        whatsapp=whatsapp.normalized_value if whatsapp is not None else "",
        whatsapp_verificado=whatsapp is not None and whatsapp.verification_status == "verified",
    )


def _record(candidate: _Candidate, lead_id: int | None) -> TargetRecord:
    return TargetRecord(
        lead_id=lead_id,
        company_id=candidate.company.id,
        empresa=candidate.company.name,
        rubros="; ".join(sector.name for sector in candidate.sectors),
        provincia=candidate.company.province or "",
        localidad=candidate.company.locality or "",
        telefono=candidate.telefono,
        email=candidate.email,
        whatsapp=candidate.whatsapp,
        whatsapp_verificado=candidate.whatsapp_verificado,
        web=candidate.company.website or "",
        score=candidate.score.score,
        confianza=candidate.score.confidence,
        razones=" | ".join(candidate.score.reasons),
        fuentes="; ".join(
            f"{source.source_type}: {source.source_url}" for source in candidate.sources
        ),
    )


def _persist_lead(
    db: Session,
    candidate: _Candidate,
    product: Product,
    report: TargetReport,
    *,
    dry_run: bool,
) -> int | None:
    """Crea o actualiza la oportunidad sin tocar el estado del lead."""
    if dry_run:
        if candidate.lead is not None:
            report.leads_existing += 1
            return candidate.lead.id
        return None

    lead = candidate.lead
    if lead is None:
        lead, created = get_or_create_lead(db, candidate.company, product)
        if created:
            report.leads_created += 1
        else:
            report.leads_existing += 1
        evaluate_lead(db, lead, product)
        return lead.id

    report.leads_existing += 1
    if (
        lead.compatibility_score != candidate.score.score
        or lead.information_confidence != candidate.score.confidence
    ):
        evaluate_lead(db, lead, product)
        report.leads_rescored += 1
    else:
        report.leads_unchanged += 1
    return lead.id


def run(
    db: Session,
    *,
    limit: int = DEFAULT_LIMIT,
    sectors: Sequence[str] | None = None,
    require_phone: bool = False,
    dry_run: bool = False,
    output_path: str | Path | None = None,
    product_slug: str = DEFAULT_PRODUCT_SLUG,
) -> TargetReport:
    """Ejecuta la selección, el scoring y la exportación; devuelve el resumen."""
    if limit < 1 or limit > MAX_LIMIT:
        raise ValueError(f"--limit debe estar entre 1 y {MAX_LIMIT}.")

    product = get_product_by_slug(db, product_slug)
    if product is None:
        raise ValueError(f"No existe el producto '{product_slug}'.")
    if not product.is_active:
        raise ValueError(f"El producto '{product_slug}' está desactivado.")

    selected_sectors = resolve_target_sectors(product, sectors)
    _ensure_sectors_exist(db, selected_sectors)

    report = TargetReport(
        dry_run=dry_run,
        output_path=_resolve_output_path(output_path),
    )
    sector_ids = select(Sector.id).where(Sector.slug.in_(selected_sectors))
    non_rejected_total, target_total = _company_totals(db, sector_ids)
    report.omitted_not_target = max(0, non_rejected_total - target_total)

    companies = list(db.scalars(_target_companies_query(sector_ids)))
    if len(companies) >= _CANDIDATE_CAP:
        report.truncated = True

    company_ids = [company.id for company in companies]
    contacts_map, sectors_map, _ = load_company_relations(db, company_ids)
    sources_map = load_company_sources(db, company_ids)
    leads = _leads_by_company(db, product.id, company_ids)

    candidates: list[_Candidate] = []
    for company in companies:
        contacts = contacts_map.get(company.id, [])
        if _company_is_blocked(db, company.id, contacts):
            report.omitted_blocked += 1
            continue

        lead = leads.get(company.id)
        if lead is not None and lead.status in _BLOCKED_LEAD_STATUSES:
            report.omitted_blocked += 1
            continue

        usable = _contactable_contacts(contacts)
        if not usable:
            report.omitted_no_contact += 1
            continue
        if require_phone and not any(
            contact.contact_type in {"phone", "whatsapp"} for contact in usable
        ):
            report.omitted_no_phone += 1
            continue

        try:
            score = calculate_score(
                db,
                Lead(company_id=company.id, product_id=product.id),
                product,
            )
        except Exception as error:
            report.errors += 1
            logger.warning("No se pudo puntuar la empresa %s: %s", company.id, type(error).__name__)
            continue

        candidate = _build_candidate(
            company,
            contacts=contacts,
            sectors=sectors_map.get(company.id, []),
            sources=sources_map.get(company.id, []),
            lead=lead,
            score=score,
        )
        candidates.append(candidate)
        report.candidates += 1

    candidates.sort(
        key=lambda candidate: (
            -candidate.score.score,
            -candidate.score.confidence,
            candidate.company.id,
        )
    )

    for candidate in candidates[:limit]:
        try:
            lead_id = _persist_lead(db, candidate, product, report, dry_run=dry_run)
        except Exception as error:
            db.rollback()
            report.errors += 1
            logger.warning(
                "No se pudo crear la oportunidad de la empresa %s: %s",
                candidate.company.id,
                type(error).__name__,
            )
            continue
        report.rows.append(_record(candidate, lead_id))

    if report.output_path is not None:
        write_targets_csv(report.rows, report.output_path)
    return report


def render_targets_csv(records: Sequence[TargetRecord]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow(TARGET_HEADERS)
    writer.writerows(record.csv_row() for record in records)
    return "\ufeff" + buffer.getvalue()


def write_targets_csv(records: Sequence[TargetRecord], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(render_targets_csv(records).encode("utf-8"))
    return path


def format_summary(report: TargetReport) -> str:
    lines = [
        f"Empresas candidatas: {report.candidates}",
        f"Leads creados: {report.leads_created}",
        f"Leads existentes: {report.leads_existing}",
        f"Leads con score actualizado: {report.leads_rescored}",
        f"Leads sin cambios: {report.leads_unchanged}",
        f"Oportunidades en el CSV: {len(report.rows)}",
        f"Omitidas por falta de contacto: {report.omitted_no_contact}",
        f"Omitidas por falta de teléfono: {report.omitted_no_phone}",
        f"Omitidas por no contactar: {report.omitted_blocked}",
        f"Omitidas por no ser target: {report.omitted_not_target}",
        f"Errores: {report.errors}",
    ]
    if report.truncated:
        lines.append(
            f"Aviso: se leyeron solo las primeras {_CANDIDATE_CAP} empresas target; "
            "el resumen puede estar incompleto."
        )
    if report.output_path is not None:
        lines.append(f"CSV: {report.output_path}")
    if report.dry_run:
        lines.append("Modo dry-run: no se escribió en la base.")
    lines.append("No se enviaron mensajes.")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m app.tools.build_dovexo_targets",
        description=(
            "Crea o actualiza oportunidades DOVEXO para empresas contactables, "
            "las puntúa y exporta un CSV. No envía mensajes."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Criterio por defecto: empresas no rechazadas, con al menos un rubro "
            "prioritario del producto y al menos un teléfono, email o WhatsApp "
            "publicado/verificado; sin contactos do_not_contact ni supresiones.\n"
            "El CSV se escribe con BOM UTF-8 y las celdas que empiezan con "
            "= + - @ se neutralizan para Excel.\n"
            "Rutas relativas de --output se resuelven contra sales-agent/backend."
        ),
    )
    parser.add_argument(
        "--product-slug",
        default=DEFAULT_PRODUCT_SLUG,
        help=f"Slug del producto (por defecto: {DEFAULT_PRODUCT_SLUG}).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=DEFAULT_LIMIT,
        help=(
            f"Máximo de oportunidades a crear/actualizar "
            f"(default {DEFAULT_LIMIT}, max {MAX_LIMIT})."
        ),
    )
    parser.add_argument(
        "--sectors",
        default=None,
        help=(
            "Rubros separados por coma. Por defecto, los prioritarios del producto. "
            "Deben pertenecer a target_sectors del producto."
        ),
    )
    parser.add_argument(
        "--require-phone",
        action="store_true",
        help="Omitir empresas sin teléfono ni WhatsApp publicado/verificado.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="No escribe en la base; igual genera el CSV para revisarlo.",
    )
    parser.add_argument(
        "--output",
        default=None,
        help=(
            "Ruta del CSV. Por defecto: data/dovexo_targets_YYYY-MM-DD.csv "
            "relativo a sales-agent/backend."
        ),
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.limit < 1 or args.limit > MAX_LIMIT:
        parser.error(f"--limit debe estar entre 1 y {MAX_LIMIT}.")

    configure_logging()
    sectors = (
        [part.strip() for part in args.sectors.split(",") if part.strip()] if args.sectors else None
    )

    try:
        with SessionLocal() as db:
            report = run(
                db,
                limit=args.limit,
                sectors=sectors,
                require_phone=args.require_phone,
                dry_run=args.dry_run,
                output_path=args.output,
                product_slug=args.product_slug,
            )
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    print(format_summary(report))
    return 1 if report.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

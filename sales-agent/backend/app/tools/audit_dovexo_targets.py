"""Auditoría de calidad de la target DOVEXO.

Herramienta interna y **de solo lectura**: no crea, modifica ni borra filas, no
envía mensajes y no toca el estado de las oportunidades. Sobre SQLite activa
``PRAGMA query_only`` mientras corre, así que cualquier escritura accidental
falla en vez de persistirse.

Qué revisa, con criterios explícitos y sin inventar clasificaciones:

1. Resumen de empresas, oportunidades, target, contactos por tipo, web, email y
   enriquecimiento.
2. Duplicados por nombre normalizado (exacto y difuso con RapidFuzz), dominio,
   teléfono normalizado y email.
3. Teléfonos dudosos usando ``phonenumbers`` (región AR) y el tipo de línea.
4. Oportunidades en estado de contacto o respuesta y la evidencia que las
   respalda (envío real vs. simulación de consola).
5. WhatsApp marcados ``verified`` sin ``verified_at`` o con fuente no
   concluyente.
6. Empresas de la target sin web, sin email, sin enriquecer, con solo fuente
   OpenStreetMap y con evidencia insuficiente.
7. Distribución por rubro y provincia, empresas multi-rubro, score y confianza.
8. Riesgos priorizados para revisión humana.

Todo lo detectado se marca como "revisar": el reporte no cambia datos por sí
mismo ni decide qué empresa es válida.

Uso:

    uv run python -m app.tools.audit_dovexo_targets
    uv run python -m app.tools.audit_dovexo_targets --json
    uv run python -m app.tools.audit_dovexo_targets --output data/reporte.md `
        --flags-output data/flags.csv --fuzzy-threshold 95
"""

from __future__ import annotations

import argparse
import csv
import html
import io
import json
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path

import phonenumbers
from rapidfuzz import fuzz
from sqlalchemy import func, select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import BASE_DIR
from app.core.constants import LEAD_CONTACTED_STATUSES, PUBLISHED_CONTACT_STATUSES
from app.core.logging import configure_logging, get_logger
from app.database.session import SessionLocal
from app.models import (
    Activity,
    Company,
    CompanySector,
    CompanySource,
    Contact,
    Lead,
    OutreachMessage,
    Product,
    Sector,
    SuppressionEntry,
    WhatsAppMessage,
    WhatsAppThread,
)
from app.repositories.products import get_product_by_slug
from app.services.companies_export import neutralize_cell
from app.services.contacts import normalize_domain
from app.services.deduplication import normalize_name
from app.utils import utcnow
from app.utils.text import fold_text

logger = get_logger(__name__)

DEFAULT_PRODUCT_SLUG = "dovexo"
DEFAULT_FUZZY_THRESHOLD = 90.0
DEFAULT_MAX_ROWS = 200
# Guarda de costo: comparar todos contra todos crece al cuadrado. Por encima de
# este tope la comparación difusa se limita a las empresas de la target y el
# reporte lo aclara.
FUZZY_NAME_SOURCE_LIMIT = 2000

CONTACTABLE_TYPES: tuple[str, ...] = ("phone", "email", "whatsapp")
PHONE_CONTACT_TYPES: tuple[str, ...] = ("phone", "whatsapp")
BLOCKED_LEAD_STATUSES = frozenset({"do_not_contact", "not_interested", "invalid"})
RESPONSE_AUDIT_STATUSES = frozenset(LEAD_CONTACTED_STATUSES)
SIMULATION_ACTIVITY_TYPES = frozenset(
    {"whatsapp_reply_simulated", "whatsapp_inbound", "message_simulated"}
)
SIMULATION_TEXT_MARKERS = ("simulad", "consola", "console")
AUTOMATED_SOURCE_TYPES = frozenset({"openstreetmap", "website", "overpass"})

SEVERITY_ORDER = {"alta": 0, "media": 1, "baja": 2, "info": 3}

FLAG_LABELS: dict[str, str] = {
    "duplicate_name_exact": "Nombre normalizado repetido",
    "duplicate_name_fuzzy": "Nombre muy parecido (RapidFuzz)",
    "duplicate_domain": "Dominio compartido",
    "duplicate_phone": "Teléfono compartido",
    "duplicate_email": "Email compartido",
    "phone_invalid": "Teléfono inválido o dudoso",
    "lead_responded_simulated": "Respuesta sin envío real (simulación de consola)",
    "lead_contacted_sin_evidencia": "Estado avanzado sin evidencia de envío",
    "lead_out_of_target": "Oportunidad fuera de la target",
    "lead_score_bajo": "Score de compatibilidad bajo",
    "whatsapp_verified_sin_verified_at": "WhatsApp verificado sin verified_at",
    "whatsapp_verified_sin_fuente": "WhatsApp verificado sin fuente registrada",
    "whatsapp_verified_fuente_no_concluyente": "WhatsApp verificado con fuente automática",
    "whatsapp_linea_fija": "WhatsApp sobre línea fija",
    "sin_web": "Empresa sin sitio web",
    "sin_email": "Empresa sin email",
    "sin_enriquecer": "Empresa sin enriquecer",
    "solo_fuente_osm": "Solo fuente OpenStreetMap",
    "evidencia_insuficiente": "Evidencia insuficiente (sin web, sin email, sin enriquecer)",
    "multirubro": "Empresa con más de un rubro",
}

FLAG_SEVERITY: dict[str, str] = {
    "duplicate_name_exact": "alta",
    "duplicate_domain": "alta",
    "duplicate_phone": "alta",
    "duplicate_email": "alta",
    "phone_invalid": "alta",
    "lead_responded_simulated": "alta",
    "lead_contacted_sin_evidencia": "alta",
    "whatsapp_verified_sin_verified_at": "alta",
    "whatsapp_verified_sin_fuente": "alta",
    "whatsapp_verified_fuente_no_concluyente": "media",
    "whatsapp_linea_fija": "media",
    "evidencia_insuficiente": "media",
    "sin_web": "media",
    "sin_email": "media",
    "sin_enriquecer": "media",
    "solo_fuente_osm": "media",
    "duplicate_name_fuzzy": "baja",
    "multirubro": "baja",
    "lead_score_bajo": "baja",
    "lead_out_of_target": "info",
}

FLAGS_HEADERS = (
    "flag",
    "etiqueta",
    "severidad",
    "en_target",
    "company_id",
    "lead_id",
    "empresa",
    "provincia",
    "detalle",
)

TARGET_CRITERIA: tuple[str, ...] = (
    "Oportunidad del producto auditado (por defecto DOVEXO).",
    "Estado del lead distinto de do_not_contact, not_interested e invalid.",
    "Empresa con discovery_status distinto de rejected.",
    "Empresa con al menos un rubro de target_sectors del producto.",
    "Al menos un contacto de tipo phone, email o whatsapp en estado published o "
    "verified y sin do_not_contact.",
    "Empresa y contactos sin supresión en suppression_entries y sin contactos "
    "marcados do_not_contact.",
)


@dataclass(slots=True, frozen=True)
class CompanyRef:
    """Identificación mínima de una empresa para el reporte."""

    company_id: int
    name: str
    province: str | None = None
    locality: str | None = None
    in_target: bool = False

    def label(self) -> str:
        place = ", ".join(part for part in (self.locality, self.province) if part)
        suffix = f" ({place})" if place else ""
        return f"#{self.company_id} {self.name}{suffix}"


@dataclass(slots=True)
class DuplicateGroup:
    key_type: str
    key_value: str
    members: list[CompanyRef] = field(default_factory=list)
    detail: str = ""

    @property
    def in_target(self) -> bool:
        return any(member.in_target for member in self.members)


@dataclass(slots=True)
class Flag:
    code: str
    company_id: int
    company_name: str
    province: str | None
    in_target: bool
    lead_id: int | None = None
    detail: str = ""

    @property
    def severity(self) -> str:
        return FLAG_SEVERITY.get(self.code, "info")

    @property
    def label(self) -> str:
        return FLAG_LABELS.get(self.code, self.code)


@dataclass(slots=True)
class InvalidPhone:
    contact_id: int
    company_id: int
    company_name: str
    contact_type: str
    value: str
    line_type: str
    reason: str
    in_target: bool


@dataclass(slots=True)
class RespondedLead:
    lead_id: int
    company_id: int
    company_name: str
    status: str
    conclusion: str
    evidence: list[str] = field(default_factory=list)


@dataclass(slots=True)
class WhatsappVerification:
    contact_id: int
    company_id: int
    company_name: str
    value: str
    verified_at: str
    source: str
    line_type: str
    observations: list[str] = field(default_factory=list)
    in_target: bool = False


@dataclass(slots=True)
class TargetCoverage:
    company_id: int
    name: str
    province: str | None
    has_website: bool
    has_email: bool
    enriched: bool
    only_osm: bool
    flags: list[str] = field(default_factory=list)


@dataclass(slots=True)
class OutOfTargetLead:
    lead_id: int
    company_id: int
    company_name: str
    status: str
    reasons: list[str] = field(default_factory=list)


@dataclass(slots=True)
class Summary:
    companies_total: int = 0
    companies_by_status: dict[str, int] = field(default_factory=dict)
    companies_with_website: int = 0
    enriched_companies: int = 0
    leads_total: int = 0
    leads_other_products: int = 0
    target_leads: int = 0
    out_of_target_leads: int = 0
    target_companies: int = 0
    contacts_total: int = 0
    contacts_in_target: int = 0
    contacts_by_type: dict[str, int] = field(default_factory=dict)
    contacts_in_target_by_type: dict[str, int] = field(default_factory=dict)
    contacts_by_status: dict[str, int] = field(default_factory=dict)
    source_types: dict[str, int] = field(default_factory=dict)
    target_with_website: int = 0
    target_without_website: int = 0
    target_without_email: int = 0
    target_enriched: int = 0
    target_without_enrichment: int = 0
    target_only_osm: int = 0
    target_insufficient_evidence: int = 0
    target_multi_sector: int = 0
    candidates_without_lead: int = 0
    whatsapp_verified_total: int = 0
    whatsapp_verified_sin_verificacion: int = 0
    responded_leads: int = 0
    responded_leads_simulated: int = 0


@dataclass(slots=True)
class ScoreStats:
    buckets: dict[str, int] = field(default_factory=dict)
    average: float | None = None
    minimum: int | None = None
    maximum: int | None = None
    confidence_buckets: dict[str, int] = field(default_factory=dict)
    confidence_average: float | None = None
    low_score_leads: list[tuple[int, int, str, int]] = field(default_factory=list)


@dataclass(slots=True)
class Distributions:
    target_sectors: dict[str, int] = field(default_factory=dict)
    base_sectors: dict[str, int] = field(default_factory=dict)
    target_provinces: dict[str, int] = field(default_factory=dict)
    base_provinces: dict[str, int] = field(default_factory=dict)
    multi_sector: list[tuple[CompanyRef, list[str]]] = field(default_factory=list)


@dataclass(slots=True)
class RiskItem:
    severity: str
    title: str
    count: int
    action: str


@dataclass(slots=True)
class TargetSelection:
    lead_ids: set[int] = field(default_factory=set)
    company_ids: set[int] = field(default_factory=set)
    out: list[OutOfTargetLead] = field(default_factory=list)


@dataclass(slots=True)
class Snapshot:
    product: Product
    companies: dict[int, Company]
    contacts_by_company: dict[int, list[Contact]]
    sectors_by_company: dict[int, list[Sector]]
    sources_by_company: dict[int, list[CompanySource]]
    leads: list[Lead]
    lead_by_company: dict[int, Lead]
    leads_other_products: int
    suppression_keys: frozenset[str]
    outreach_by_lead: dict[int, list[OutreachMessage]]
    activities_by_lead: dict[int, list[Activity]]
    whatsapp_by_lead: dict[int, list[WhatsAppMessage]]

    def contacts(self, company_id: int) -> list[Contact]:
        return self.contacts_by_company.get(company_id, [])


@dataclass(slots=True)
class AuditResult:
    generated_at: datetime
    database_label: str
    read_only_enforced: bool
    product_name: str
    product_slug: str
    fuzzy_threshold: float
    fuzzy_scope_note: str
    target_criteria: list[str]
    summary: Summary
    scores: ScoreStats
    distributions: Distributions
    duplicates: dict[str, list[DuplicateGroup]]
    invalid_phones: list[InvalidPhone]
    responded_leads: list[RespondedLead]
    whatsapp_verified: list[WhatsappVerification]
    coverage: list[TargetCoverage]
    out_of_target: list[OutOfTargetLead]
    flags: list[Flag]
    risks: list[RiskItem]
    output_paths: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, object]:
        data = asdict(self)
        data["generated_at"] = self.generated_at.astimezone(UTC).isoformat()
        return data


# --------------------------------------------------------------------------- #
# Solo lectura
# --------------------------------------------------------------------------- #


def _enable_query_only(db: Session) -> bool:
    """Bloquea escrituras en SQLite. Devuelve si se pudo aplicar."""
    if db.get_bind().dialect.name != "sqlite":
        return False
    db.execute(text("PRAGMA query_only = ON"))
    return True


def _disable_query_only(db: Session) -> None:
    """Restaura la conexión al terminar, para no dejar el pool en solo lectura."""
    if db.get_bind().dialect.name != "sqlite":
        return
    db.execute(text("PRAGMA query_only = OFF"))


def _database_label(url: str) -> str:
    """Etiqueta de la base sin credenciales."""
    if "://" not in url:
        return "desconocida"
    scheme, _, rest = url.partition("://")
    if "@" in rest:
        rest = "***@" + rest.rsplit("@", 1)[1]
    if scheme.startswith("sqlite"):
        return Path(rest.lstrip("/")).name or rest
    return f"{scheme}://{rest}"


# --------------------------------------------------------------------------- #
# Lectura
# --------------------------------------------------------------------------- #


def load_snapshot(db: Session, product: Product) -> Snapshot:
    """Carga en memoria empresas, contactos, fuentes, oportunidades y evidencia."""
    companies = {company.id: company for company in db.scalars(select(Company))}

    contacts_by_company: dict[int, list[Contact]] = defaultdict(list)
    for contact in db.scalars(select(Contact).order_by(Contact.company_id, Contact.id)):
        contacts_by_company[contact.company_id].append(contact)

    sectors_by_company: dict[int, list[Sector]] = defaultdict(list)
    for link, sector in db.execute(
        select(CompanySector, Sector).join(Sector, Sector.id == CompanySector.sector_id)
    ):
        sectors_by_company[link.company_id].append(sector)
    for company_sectors in sectors_by_company.values():
        company_sectors.sort(key=lambda sector: sector.name)

    sources_by_company: dict[int, list[CompanySource]] = defaultdict(list)
    for source in db.scalars(
        select(CompanySource).order_by(CompanySource.company_id, CompanySource.id)
    ):
        sources_by_company[source.company_id].append(source)

    leads = list(db.scalars(select(Lead).where(Lead.product_id == product.id).order_by(Lead.id)))
    lead_by_company = {lead.company_id: lead for lead in leads}
    leads_other_products = int(
        db.scalar(select(func.count()).select_from(Lead).where(Lead.product_id != product.id)) or 0
    )

    suppression_keys = frozenset(
        key for key in db.scalars(select(SuppressionEntry.normalized_contact)) if key
    )

    outreach_by_lead: dict[int, list[OutreachMessage]] = defaultdict(list)
    for message in db.scalars(select(OutreachMessage).order_by(OutreachMessage.id)):
        outreach_by_lead[message.lead_id].append(message)

    activities_by_lead: dict[int, list[Activity]] = defaultdict(list)
    for activity in db.scalars(
        select(Activity).where(Activity.lead_id.is_not(None)).order_by(Activity.id)
    ):
        if activity.lead_id is not None:
            activities_by_lead[activity.lead_id].append(activity)

    threads = {thread.id: thread for thread in db.scalars(select(WhatsAppThread))}
    whatsapp_by_lead: dict[int, list[WhatsAppMessage]] = defaultdict(list)
    for wa_message in db.scalars(select(WhatsAppMessage).order_by(WhatsAppMessage.id)):
        thread = threads.get(wa_message.thread_id)
        if thread is not None and thread.lead_id is not None:
            whatsapp_by_lead[thread.lead_id].append(wa_message)

    return Snapshot(
        product=product,
        companies=companies,
        contacts_by_company=contacts_by_company,
        sectors_by_company=sectors_by_company,
        sources_by_company=sources_by_company,
        leads=leads,
        lead_by_company=lead_by_company,
        leads_other_products=leads_other_products,
        suppression_keys=suppression_keys,
        outreach_by_lead=outreach_by_lead,
        activities_by_lead=activities_by_lead,
        whatsapp_by_lead=whatsapp_by_lead,
    )


def _is_contactable(contact: Contact) -> bool:
    return (
        contact.contact_type in CONTACTABLE_TYPES
        and contact.verification_status in PUBLISHED_CONTACT_STATUSES
        and not contact.do_not_contact
    )


def _is_blocked(snapshot: Snapshot, company_id: int, contacts: Sequence[Contact]) -> bool:
    if any(contact.do_not_contact for contact in contacts):
        return True
    if f"company:{company_id}" in snapshot.suppression_keys:
        return True
    for contact in contacts:
        if contact.contact_type in PHONE_CONTACT_TYPES and (
            contact.normalized_value in snapshot.suppression_keys
        ):
            return True
        if (
            contact.contact_type == "email"
            and contact.normalized_value in snapshot.suppression_keys
        ):
            return True
    return False


def _target_sector_slugs(product: Product) -> set[str]:
    return {
        slug.strip()
        for slug in (product.target_sectors or [])
        if isinstance(slug, str) and slug.strip()
    }


def _company_sector_slugs(snapshot: Snapshot, company_id: int) -> set[str]:
    return {sector.slug for sector in snapshot.sectors_by_company.get(company_id, [])}


def select_target(snapshot: Snapshot) -> TargetSelection:
    """Aplica el criterio de la herramienta de armado de target, en solo lectura."""
    target_sectors = _target_sector_slugs(snapshot.product)
    selection = TargetSelection()

    for lead in snapshot.leads:
        company = snapshot.companies.get(lead.company_id)
        if company is None:
            selection.out.append(
                OutOfTargetLead(
                    lead_id=lead.id,
                    company_id=lead.company_id,
                    company_name="(empresa ausente)",
                    status=lead.status,
                    reasons=["la empresa del lead no existe en la base"],
                )
            )
            continue

        reasons: list[str] = []
        if lead.status in BLOCKED_LEAD_STATUSES:
            reasons.append(f"estado del lead: {lead.status}")
        if company.discovery_status == "rejected":
            reasons.append("empresa marcada como rejected")
        if target_sectors and not target_sectors & _company_sector_slugs(snapshot, company.id):
            reasons.append("sin rubro objetivo del producto")

        contacts = snapshot.contacts(company.id)
        if not any(_is_contactable(contact) for contact in contacts):
            reasons.append("sin contacto ICP publicado o verificado")
        if _is_blocked(snapshot, company.id, contacts):
            reasons.append("empresa o contacto en lista de no contacto")

        if reasons:
            selection.out.append(
                OutOfTargetLead(
                    lead_id=lead.id,
                    company_id=company.id,
                    company_name=company.name,
                    status=lead.status,
                    reasons=reasons,
                )
            )
            continue

        selection.lead_ids.add(lead.id)
        selection.company_ids.add(company.id)

    return selection


# --------------------------------------------------------------------------- #
# Resumen
# --------------------------------------------------------------------------- #


def _count(values: Iterable[str]) -> dict[str, int]:
    counter = Counter(values)
    return {key: counter[key] for key in sorted(counter)}


def build_summary(snapshot: Snapshot, target: TargetSelection) -> Summary:
    target_companies = target.company_ids
    summary = Summary()

    summary.companies_total = len(snapshot.companies)
    summary.companies_by_status = _count(
        company.discovery_status for company in snapshot.companies.values()
    )
    summary.companies_with_website = sum(
        1 for company in snapshot.companies.values() if company.website
    )
    summary.enriched_companies = sum(
        1 for company in snapshot.companies.values() if company.last_enriched_at is not None
    )
    summary.leads_total = len(snapshot.leads)
    summary.leads_other_products = snapshot.leads_other_products
    summary.target_leads = len(target.lead_ids)
    summary.out_of_target_leads = len(target.out)
    summary.target_companies = len(target_companies)

    all_contacts = [
        contact for contacts in snapshot.contacts_by_company.values() for contact in contacts
    ]
    target_contacts = [
        contact for company_id in target_companies for contact in snapshot.contacts(company_id)
    ]
    summary.contacts_total = len(all_contacts)
    summary.contacts_in_target = len(target_contacts)
    summary.contacts_by_type = _count(contact.contact_type for contact in all_contacts)
    summary.contacts_in_target_by_type = _count(contact.contact_type for contact in target_contacts)
    summary.contacts_by_status = _count(contact.verification_status for contact in all_contacts)
    summary.source_types = _count(
        source.source_type for sources in snapshot.sources_by_company.values() for source in sources
    )

    for company_id in target_companies:
        company = snapshot.companies[company_id]
        contacts = snapshot.contacts(company_id)
        sources = snapshot.sources_by_company.get(company_id, [])
        has_website = bool(company.website)
        has_email = any(contact.contact_type == "email" for contact in contacts)
        enriched = company.last_enriched_at is not None
        only_osm = not any(source.source_type != "openstreetmap" for source in sources)

        if has_website:
            summary.target_with_website += 1
        else:
            summary.target_without_website += 1
        if not has_email:
            summary.target_without_email += 1
        if enriched:
            summary.target_enriched += 1
        else:
            summary.target_without_enrichment += 1
        if only_osm:
            summary.target_only_osm += 1
        if not has_website and not has_email and not enriched:
            summary.target_insufficient_evidence += 1
        if len(_company_sector_slugs(snapshot, company_id)) > 1:
            summary.target_multi_sector += 1

    target_sectors = _target_sector_slugs(snapshot.product)
    summary.candidates_without_lead = sum(
        1
        for company in snapshot.companies.values()
        if company.discovery_status != "rejected"
        and company.id not in snapshot.lead_by_company
        and (not target_sectors or target_sectors & _company_sector_slugs(snapshot, company.id))
        and any(_is_contactable(contact) for contact in snapshot.contacts(company.id))
        and not _is_blocked(snapshot, company.id, snapshot.contacts(company.id))
    )

    verified_whatsapp = [
        contact
        for contact in all_contacts
        if contact.contact_type == "whatsapp" and contact.verification_status == "verified"
    ]
    summary.whatsapp_verified_total = len(verified_whatsapp)
    summary.whatsapp_verified_sin_verificacion = sum(
        1 for contact in verified_whatsapp if contact.verified_at is None
    )

    responded = [lead for lead in snapshot.leads if lead.status in RESPONSE_AUDIT_STATUSES]
    summary.responded_leads = len(responded)
    summary.responded_leads_simulated = sum(
        1 for lead in responded if _lead_evidence(snapshot, lead)[0] == "simulated"
    )
    return summary


# --------------------------------------------------------------------------- #
# Duplicados
# --------------------------------------------------------------------------- #


def _refs(snapshot: Snapshot, target: TargetSelection) -> dict[int, CompanyRef]:
    return {
        company.id: CompanyRef(
            company_id=company.id,
            name=company.name,
            province=company.province,
            locality=company.locality,
            in_target=company.id in target.company_ids,
        )
        for company in snapshot.companies.values()
    }


def _group_members(refs: dict[int, CompanyRef], company_ids: Iterable[int]) -> list[CompanyRef]:
    return [refs[company_id] for company_id in sorted(company_ids) if company_id in refs]


def _same_province(left: Company, right: Company) -> bool:
    """Coincidencia de provincia cuando ambas la tienen cargada."""
    if not left.province or not right.province:
        return True
    return fold_text(left.province) == fold_text(right.province)


def _append_flag(
    flags: list[Flag],
    *,
    code: str,
    company_id: int,
    company_name: str,
    province: str | None,
    in_target: bool,
    detail: str,
    lead_id: int | None = None,
) -> None:
    flags.append(
        Flag(
            code=code,
            company_id=company_id,
            company_name=company_name,
            province=province,
            in_target=in_target,
            lead_id=lead_id,
            detail=detail,
        )
    )


def _duplicate_flags(
    groups: Sequence[DuplicateGroup],
    flags: list[Flag],
    *,
    code: str,
    detail_builder: Callable[[DuplicateGroup, CompanyRef], str],
) -> None:
    for group in groups:
        for member in group.members:
            _append_flag(
                flags,
                code=code,
                company_id=member.company_id,
                company_name=member.name,
                province=member.province,
                in_target=member.in_target,
                detail=detail_builder(group, member),
            )


def _group_others(group: DuplicateGroup, member: CompanyRef) -> str:
    others = [other.label() for other in group.members if other.company_id != member.company_id]
    return f"{group.key_value} también en: {'; '.join(others)}"


def find_duplicates(
    snapshot: Snapshot,
    target: TargetSelection,
    flags: list[Flag],
    *,
    fuzzy_threshold: float,
) -> tuple[dict[str, list[DuplicateGroup]], str]:
    """Agrupa coincidencias por nombre, dominio, teléfono y email.

    Solo se reportan los grupos con al menos una empresa de la target. Devuelve
    también una nota sobre el alcance de la comparación difusa.
    """
    refs = _refs(snapshot, target)
    groups: dict[str, list[DuplicateGroup]] = {
        "name_exact": [],
        "name_fuzzy": [],
        "domain": [],
        "phone": [],
        "email": [],
    }

    by_name: dict[str, set[int]] = defaultdict(set)
    for company in snapshot.companies.values():
        normalized = (company.normalized_name or normalize_name(company.name)).strip()
        if normalized:
            by_name[normalized].add(company.id)
    for name, company_ids in sorted(by_name.items()):
        if len(company_ids) > 1:
            groups["name_exact"].append(
                DuplicateGroup(
                    key_type="name_exact",
                    key_value=name,
                    members=_group_members(refs, company_ids),
                    detail="mismo nombre normalizado (sin sufijos legales)",
                )
            )

    fuzzy_source = list(snapshot.companies.values())
    fuzzy_note = "todas las empresas"
    if len(fuzzy_source) > FUZZY_NAME_SOURCE_LIMIT:
        fuzzy_source = [company for company in fuzzy_source if company.id in target.company_ids]
        fuzzy_note = f"solo empresas de la target (más de {FUZZY_NAME_SOURCE_LIMIT} empresas)"
    logger.debug("Comparación difusa sobre %s empresas", fuzzy_note)

    names = [
        (company, (company.normalized_name or normalize_name(company.name)).strip())
        for company in fuzzy_source
    ]
    names = [(company, name) for company, name in names if name]
    parents: dict[int, int] = {company.id: company.id for company, _ in names}

    def _root(company_id: int) -> int:
        while parents[company_id] != company_id:
            parents[company_id] = parents[parents[company_id]]
            company_id = parents[company_id]
        return company_id

    for (left, left_name), (right, right_name) in combinations(names, 2):
        if left_name == right_name:
            continue
        if not _same_province(left, right):
            continue
        score = float(fuzz.ratio(left_name, right_name))
        if score < fuzzy_threshold:
            continue
        left_root, right_root = _root(left.id), _root(right.id)
        if left_root != right_root:
            parents[right_root] = left_root

    components: dict[int, set[int]] = defaultdict(set)
    for company, _ in names:
        components[_root(company.id)].add(company.id)
    for component_ids in components.values():
        if len(component_ids) < 2:
            continue
        group_refs = _group_members(refs, component_ids)
        groups["name_fuzzy"].append(
            DuplicateGroup(
                key_type="name_fuzzy",
                key_value=" / ".join(member.name for member in group_refs),
                members=group_refs,
                detail=(
                    f"ratio ≥ {fuzzy_threshold:g} sobre nombre normalizado, en la misma "
                    "provincia cuando está cargada"
                ),
            )
        )

    by_domain: dict[str, set[int]] = defaultdict(set)
    for company in snapshot.companies.values():
        domain = company.normalized_domain or normalize_domain(company.website)
        if domain:
            by_domain[domain].add(company.id)
    for domain, company_ids in sorted(by_domain.items()):
        if len(company_ids) > 1:
            groups["domain"].append(
                DuplicateGroup(
                    key_type="domain",
                    key_value=domain,
                    members=_group_members(refs, company_ids),
                    detail="mismo dominio normalizado",
                )
            )

    by_value: dict[str, dict[str, set[int]]] = {
        "phone": defaultdict(set),
        "email": defaultdict(set),
    }
    contacts_by_value: dict[str, dict[str, int]] = {
        "phone": defaultdict(int),
        "email": defaultdict(int),
    }
    for company_id, contacts in snapshot.contacts_by_company.items():
        for contact in contacts:
            if not contact.normalized_value:
                continue
            if contact.contact_type in PHONE_CONTACT_TYPES:
                by_value["phone"][contact.normalized_value].add(company_id)
                contacts_by_value["phone"][contact.normalized_value] += 1
            elif contact.contact_type == "email":
                by_value["email"][contact.normalized_value].add(company_id)
                contacts_by_value["email"][contact.normalized_value] += 1

    for kind in ("phone", "email"):
        for value, company_ids in sorted(by_value[kind].items()):
            if len(company_ids) < 2:
                continue
            repeated = contacts_by_value[kind][value]
            detail = f"{repeated} contactos comparten el valor"
            groups[kind].append(
                DuplicateGroup(
                    key_type=kind,
                    key_value=value,
                    members=_group_members(refs, company_ids),
                    detail=detail,
                )
            )

    for key, code in (
        ("name_exact", "duplicate_name_exact"),
        ("name_fuzzy", "duplicate_name_fuzzy"),
        ("domain", "duplicate_domain"),
        ("phone", "duplicate_phone"),
        ("email", "duplicate_email"),
    ):
        _duplicate_flags(
            [group for group in groups[key] if group.in_target],
            flags,
            code=code,
            detail_builder=_group_others,
        )

    return (
        {key: [group for group in value if group.in_target] for key, value in groups.items()},
        fuzzy_note,
    )


# --------------------------------------------------------------------------- #
# Teléfonos
# --------------------------------------------------------------------------- #


@dataclass(slots=True, frozen=True)
class _PhoneCheck:
    valid: bool
    line_type: str
    reason: str


def _line_type_name(number_type: int) -> str:
    names = {
        phonenumbers.PhoneNumberType.MOBILE: "móvil",
        phonenumbers.PhoneNumberType.FIXED_LINE: "fijo",
        phonenumbers.PhoneNumberType.FIXED_LINE_OR_MOBILE: "fijo o móvil",
        phonenumbers.PhoneNumberType.TOLL_FREE: "0800",
        phonenumbers.PhoneNumberType.VOIP: "VoIP",
        phonenumbers.PhoneNumberType.PREMIUM_RATE: "tarifa especial",
        phonenumbers.PhoneNumberType.SHARED_COST: "costo compartido",
        phonenumbers.PhoneNumberType.PERSONAL_NUMBER: "personal",
        phonenumbers.PhoneNumberType.PAGER: "buscapersonas",
        phonenumbers.PhoneNumberType.UAN: "UAN",
        phonenumbers.PhoneNumberType.VOICEMAIL: "voicemail",
        phonenumbers.PhoneNumberType.UNKNOWN: "desconocido",
    }
    return names.get(number_type, "desconocido")


def check_phone(value: str) -> _PhoneCheck:
    """Valida un número con ``phonenumbers`` para la región AR."""
    cleaned = value.strip()
    if not cleaned:
        return _PhoneCheck(False, "desconocido", "valor vacío")
    try:
        parsed = phonenumbers.parse(cleaned, "AR")
    except phonenumbers.NumberParseException as error:
        return _PhoneCheck(False, "desconocido", f"no se pudo interpretar ({error})")

    if not phonenumbers.is_possible_number(parsed):
        return _PhoneCheck(False, "desconocido", "longitud o prefijo imposibles para AR")
    if not phonenumbers.is_valid_number(parsed):
        line = _line_type_name(phonenumbers.number_type(parsed))
        return _PhoneCheck(False, line, f"no es un número válido para AR ({line})")

    line_type = _line_type_name(phonenumbers.number_type(parsed))
    if not cleaned.startswith("+"):
        return _PhoneCheck(False, line_type, "normalizado sin prefijo internacional")
    return _PhoneCheck(True, line_type, "")


def find_invalid_phones(snapshot: Snapshot, target: TargetSelection) -> list[InvalidPhone]:
    problems: list[InvalidPhone] = []
    for company_id, contacts in sorted(snapshot.contacts_by_company.items()):
        company = snapshot.companies.get(company_id)
        if company is None:
            continue
        for contact in contacts:
            if contact.contact_type not in PHONE_CONTACT_TYPES:
                continue
            check = check_phone(contact.normalized_value or contact.original_value)
            if check.valid:
                continue
            problems.append(
                InvalidPhone(
                    contact_id=contact.id,
                    company_id=company_id,
                    company_name=company.name,
                    contact_type=contact.contact_type,
                    value=contact.original_value,
                    line_type=check.line_type,
                    reason=check.reason,
                    in_target=company_id in target.company_ids,
                )
            )
    problems.sort(key=lambda item: (not item.in_target, item.company_id, item.contact_id))
    return problems


# --------------------------------------------------------------------------- #
# Leads con estado avanzado
# --------------------------------------------------------------------------- #


def _brief_evidence(evidence: Sequence[str], limit: int = 3) -> str:
    """Resumen legible de la evidencia, sin cortar textos a la mitad."""
    shown = " | ".join(evidence[:limit])
    if len(evidence) > limit:
        shown += f" | (+{len(evidence) - limit} más)"
    return shown or "—"


def _lead_evidence(snapshot: Snapshot, lead: Lead) -> tuple[str, list[str]]:
    """Clasifica la evidencia del lead: ``real``, ``simulated`` o ``missing``."""
    real: list[str] = []
    simulated: list[str] = []

    for message in snapshot.outreach_by_lead.get(lead.id, []):
        metadata = message.metadata_json if isinstance(message.metadata_json, dict) else {}
        delivery = metadata.get("delivery") if isinstance(metadata.get("delivery"), dict) else {}
        provider = str(delivery.get("provider") or "") if delivery else ""
        simulated_message = message.delivery_status == "simulated" or provider == "console"
        if simulated_message:
            simulated.append(
                f"outreach_messages #{message.id}: delivery_status="
                f"{message.delivery_status or '—'}, provider={provider or '—'}, sent_at=—"
            )
        elif message.sent_at is not None or message.provider_message_id:
            real.append(
                f"outreach_messages #{message.id}: enviado (sent_at={_fmt_dt(message.sent_at)}, "
                f"provider_message_id={message.provider_message_id or '—'})"
            )

    for activity in snapshot.activities_by_lead.get(lead.id, []):
        description = activity.description or ""
        marker = activity.activity_type in SIMULATION_ACTIVITY_TYPES or any(
            text_marker in description.lower() for text_marker in SIMULATION_TEXT_MARKERS
        )
        if marker:
            simulated.append(
                f"activities #{activity.id} ({activity.activity_type}): {description[:120]}"
            )

    for wa_message in snapshot.whatsapp_by_lead.get(lead.id, []):
        payload = wa_message.raw_payload if isinstance(wa_message.raw_payload, dict) else {}
        if payload.get("simulated") is True or wa_message.status == "simulated":
            simulated.append(
                f"whatsapp_messages #{wa_message.id}: estado={wa_message.status}, "
                f"simulado={payload.get('simulated')}"
            )

    if real:
        return "real", real + simulated
    if simulated:
        return "simulated", simulated
    return "missing", []


def audit_responded_leads(snapshot: Snapshot, flags: list[Flag]) -> list[RespondedLead]:
    responded: list[RespondedLead] = []
    for lead in snapshot.leads:
        if lead.status not in RESPONSE_AUDIT_STATUSES:
            continue
        company = snapshot.companies.get(lead.company_id)
        label = company.name if company is not None else "(empresa ausente)"
        conclusion, evidence = _lead_evidence(snapshot, lead)
        if conclusion == "real":
            note = "envío real registrado: verificar la respuesta con la fuente original"
        elif conclusion == "simulated":
            note = (
                "solo evidencia simulada (consola): el estado no está respaldado por una "
                "respuesta real. Revisar y normalizar el estado."
            )
            flags.append(
                Flag(
                    code="lead_responded_simulated",
                    company_id=lead.company_id,
                    company_name=label,
                    province=company.province if company is not None else None,
                    in_target=True,
                    lead_id=lead.id,
                    detail=f"estado {lead.status}; evidencia: {_brief_evidence(evidence)}",
                )
            )
        else:
            note = "sin evidencia de envío ni respuesta registrada. Revisar el estado."
            flags.append(
                Flag(
                    code="lead_contacted_sin_evidencia",
                    company_id=lead.company_id,
                    company_name=label,
                    province=company.province if company is not None else None,
                    in_target=True,
                    lead_id=lead.id,
                    detail=f"estado {lead.status}; no hay mensajes ni actividades asociadas",
                )
            )
        responded.append(
            RespondedLead(
                lead_id=lead.id,
                company_id=lead.company_id,
                company_name=label,
                status=lead.status,
                conclusion=note,
                evidence=evidence,
            )
        )
    return responded


# --------------------------------------------------------------------------- #
# WhatsApp verificado
# --------------------------------------------------------------------------- #


def _source_label(source: CompanySource | None) -> str:
    if source is None:
        return "sin fuente"
    return f"{source.source_type}: {source.source_url}"


def audit_whatsapp_verified(
    snapshot: Snapshot,
    target: TargetSelection,
    flags: list[Flag],
) -> list[WhatsappVerification]:
    sources: dict[int, CompanySource] = {
        source.id: source
        for company_sources in snapshot.sources_by_company.values()
        for source in company_sources
    }
    results: list[WhatsappVerification] = []

    for company_id, contacts in sorted(snapshot.contacts_by_company.items()):
        company = snapshot.companies.get(company_id)
        if company is None:
            continue
        for contact in contacts:
            if contact.contact_type != "whatsapp":
                continue
            if contact.verification_status != "verified":
                continue

            source = sources.get(contact.source_id) if contact.source_id else None
            check = check_phone(contact.normalized_value or contact.original_value)
            observations: list[str] = []
            in_target = company_id in target.company_ids

            if contact.verified_at is None:
                observations.append("marcado verified sin verified_at")
                _append_flag(
                    flags,
                    code="whatsapp_verified_sin_verified_at",
                    company_id=company_id,
                    company_name=company.name,
                    province=company.province,
                    in_target=in_target,
                    detail=f"{contact.original_value}: verified sin verified_at ni responsable",
                )
            if source is None:
                observations.append("sin fuente registrada")
                _append_flag(
                    flags,
                    code="whatsapp_verified_sin_fuente",
                    company_id=company_id,
                    company_name=company.name,
                    province=company.province,
                    in_target=in_target,
                    detail=f"{contact.original_value}: contacto verified sin source_id",
                )
            elif source.source_type in AUTOMATED_SOURCE_TYPES:
                observations.append(f"fuente automática ({source.source_type})")
                _append_flag(
                    flags,
                    code="whatsapp_verified_fuente_no_concluyente",
                    company_id=company_id,
                    company_name=company.name,
                    province=company.province,
                    in_target=in_target,
                    detail=(
                        f"{contact.original_value}: fuente {_source_label(source)} no prueba "
                        "verificación humana"
                    ),
                )
            if check.valid and check.line_type == "fijo":
                observations.append("la línea es fija")
                _append_flag(
                    flags,
                    code="whatsapp_linea_fija",
                    company_id=company_id,
                    company_name=company.name,
                    province=company.province,
                    in_target=in_target,
                    detail=(
                        f"{contact.original_value}: línea fija; WhatsApp requiere "
                        "confirmación manual"
                    ),
                )

            results.append(
                WhatsappVerification(
                    contact_id=contact.id,
                    company_id=company_id,
                    company_name=company.name,
                    value=contact.original_value,
                    verified_at=_fmt_dt(contact.verified_at),
                    source=_source_label(source),
                    line_type=check.line_type,
                    observations=observations,
                    in_target=in_target,
                )
            )
    return results


# --------------------------------------------------------------------------- #
# Huecos de evidencia
# --------------------------------------------------------------------------- #


def build_coverage(
    snapshot: Snapshot,
    target: TargetSelection,
    flags: list[Flag],
) -> list[TargetCoverage]:
    coverage: list[TargetCoverage] = []
    for company_id in sorted(target.company_ids):
        company = snapshot.companies[company_id]
        contacts = snapshot.contacts(company_id)
        sources = snapshot.sources_by_company.get(company_id, [])
        has_website = bool(company.website)
        has_email = any(contact.contact_type == "email" for contact in contacts)
        enriched = company.last_enriched_at is not None
        only_osm = not any(source.source_type != "openstreetmap" for source in sources)
        lead = snapshot.lead_by_company.get(company_id)

        checks: list[tuple[str, str]] = []
        if not has_website:
            checks.append(("sin_web", "no hay sitio web publicado"))
        if not has_email:
            checks.append(("sin_email", "ningún contacto de tipo email"))
        if not enriched:
            checks.append(("sin_enriquecer", "last_enriched_at vacío: sin investigación web"))
        if only_osm:
            checks.append(("solo_fuente_osm", "todas las fuentes son OpenStreetMap"))
        if not has_website and not has_email and not enriched:
            checks.append(
                (
                    "evidencia_insuficiente",
                    "sin web, sin email y sin enriquecer: la ficha no alcanza para "
                    "calificar el ICP",
                )
            )

        company_flags: list[str] = []
        for code, detail in checks:
            _append_flag(
                flags,
                code=code,
                company_id=company_id,
                company_name=company.name,
                province=company.province,
                in_target=True,
                lead_id=lead.id if lead is not None else None,
                detail=detail,
            )
            company_flags.append(code)

        if company_flags:
            coverage.append(
                TargetCoverage(
                    company_id=company_id,
                    name=company.name,
                    province=company.province,
                    has_website=has_website,
                    has_email=has_email,
                    enriched=enriched,
                    only_osm=only_osm,
                    flags=company_flags,
                )
            )
    coverage.sort(key=lambda row: (-len(row.flags), row.company_id))
    return coverage


# --------------------------------------------------------------------------- #
# Distribuciones y score
# --------------------------------------------------------------------------- #


def build_distributions(snapshot: Snapshot, target: TargetSelection) -> Distributions:
    distributions = Distributions()

    target_sectors: Counter[str] = Counter()
    base_sectors: Counter[str] = Counter()
    for company in snapshot.companies.values():
        for sector in snapshot.sectors_by_company.get(company.id, []):
            base_sectors[sector.name] += 1
    for company_id in target.company_ids:
        for sector in snapshot.sectors_by_company.get(company_id, []):
            target_sectors[sector.name] += 1

    distributions.target_sectors = dict(target_sectors.most_common())
    distributions.base_sectors = dict(base_sectors.most_common())

    base_provinces = Counter(
        company.province or "(sin provincia)" for company in snapshot.companies.values()
    )
    target_provinces = Counter(
        snapshot.companies[company_id].province or "(sin provincia)"
        for company_id in target.company_ids
    )
    distributions.base_provinces = dict(base_provinces.most_common())
    distributions.target_provinces = dict(target_provinces.most_common())

    refs = _refs(snapshot, target)
    for company_id in sorted(target.company_ids):
        sector_names = [sector.name for sector in snapshot.sectors_by_company.get(company_id, [])]
        if len(sector_names) > 1:
            distributions.multi_sector.append((refs[company_id], sector_names))
    return distributions


def _bucket(value: int | None, *, low: int, high: int) -> str:
    if value is None:
        return "sin dato"
    if value >= high:
        return f"{high}+"
    if value < low:
        return f"<{low}"
    return f"{low}-{high - 1}"


def build_score_stats(snapshot: Snapshot, target: TargetSelection) -> ScoreStats:
    stats = ScoreStats()
    scores: list[int] = []
    confidences: list[int] = []
    score_buckets: Counter[str] = Counter()
    confidence_buckets: Counter[str] = Counter()

    for lead in snapshot.leads:
        if lead.id not in target.lead_ids:
            continue
        company = snapshot.companies.get(lead.company_id)
        label = company.name if company is not None else "(empresa ausente)"
        if lead.compatibility_score is None:
            score_buckets["sin dato"] += 1
        else:
            scores.append(lead.compatibility_score)
            score_buckets[_bucket(lead.compatibility_score, low=50, high=70)] += 1
            if lead.compatibility_score < 50:
                stats.low_score_leads.append(
                    (lead.id, lead.company_id, label, lead.compatibility_score)
                )
                stats.low_score_leads.sort(key=lambda row: (row[3], row[0]))
        if lead.information_confidence is None:
            confidence_buckets["sin dato"] += 1
        else:
            confidences.append(lead.information_confidence)
            confidence_buckets[_bucket(lead.information_confidence, low=70, high=100)] += 1

    stats.buckets = dict(score_buckets.most_common())
    stats.confidence_buckets = dict(confidence_buckets.most_common())
    if scores:
        stats.average = round(sum(scores) / len(scores), 1)
        stats.minimum = min(scores)
        stats.maximum = max(scores)
    if confidences:
        stats.confidence_average = round(sum(confidences) / len(confidences), 1)
    return stats


# --------------------------------------------------------------------------- #
# Riesgos
# --------------------------------------------------------------------------- #


def build_risks(
    result: AuditResult,
    coverage: Sequence[TargetCoverage],
) -> list[RiskItem]:
    groups = result.duplicates
    risks: list[RiskItem] = []

    def add(severity: str, title: str, count: int, action: str) -> None:
        if count > 0:
            risks.append(RiskItem(severity=severity, title=title, count=count, action=action))

    add(
        "alta",
        "Duplicados por nombre normalizado",
        len(groups.get("name_exact", [])),
        "Revisar y fusionar a mano; `build_dovexo_targets` no los colapsa.",
    )
    add(
        "alta",
        "Duplicados por dominio, teléfono o email",
        len(groups.get("domain", [])) + len(groups.get("phone", [])) + len(groups.get("email", [])),
        "Confirmar si es la misma empresa y corregir contactos.",
    )
    add(
        "alta",
        "Respuestas sin envío real (simulación de consola)",
        result.summary.responded_leads_simulated,
        "Normalizar el estado del lead; no presentar la respuesta como real.",
    )
    add(
        "alta",
        "WhatsApp verificado sin verified_at",
        result.summary.whatsapp_verified_sin_verificacion,
        "Verificar el número a mano y registrar fecha y responsable, o bajarlo a published.",
    )
    add(
        "alta",
        "Teléfonos inválidos o dudosos",
        sum(1 for phone in result.invalid_phones if phone.in_target),
        "Corregir el contacto con el valor publicado; no llamar sin confirmar.",
    )
    add(
        "media",
        "Empresas sin sitio web",
        result.summary.target_without_website,
        "Priorizar enriquecimiento o pedir el dato en el primer contacto.",
    )
    add(
        "media",
        "Empresas sin email",
        result.summary.target_without_email,
        "Usar teléfono/WhatsApp o buscar el email al enriquecer.",
    )
    add(
        "media",
        "Empresas sin enriquecer",
        result.summary.target_without_enrichment,
        "Encolar lotes de enriquecimiento antes de calificar el ICP.",
    )
    add(
        "media",
        "Empresas con evidencia insuficiente",
        sum(1 for row in coverage if "evidencia_insuficiente" in row.flags),
        "No contactar como ICP validado: falta web, email y enriquecimiento.",
    )
    add(
        "baja",
        "Nombres muy parecidos",
        len(groups.get("name_fuzzy", [])),
        "Confirmar si son empresas distintas (localidad y provincia).",
    )
    add(
        "baja",
        "Oportunidades con score < 50",
        len(result.scores.low_score_leads),
        "Revisar la clasificación de rubro antes de aprobar el contacto.",
    )
    risks.sort(key=lambda item: (SEVERITY_ORDER.get(item.severity, 9), -item.count))
    return risks


def add_out_of_target_flags(
    snapshot: Snapshot,
    target: TargetSelection,
    flags: list[Flag],
) -> None:
    for lead in target.out:
        flags.append(
            Flag(
                code="lead_out_of_target",
                company_id=lead.company_id,
                company_name=lead.company_name,
                province=snapshot.companies[lead.company_id].province
                if lead.company_id in snapshot.companies
                else None,
                in_target=False,
                lead_id=lead.lead_id,
                detail=f"estado {lead.status}: {'; '.join(lead.reasons)}",
            )
        )


def add_low_score_flags(
    snapshot: Snapshot,
    stats: ScoreStats,
    flags: list[Flag],
) -> None:
    for lead_id, company_id, label, score in stats.low_score_leads:
        company = snapshot.companies.get(company_id)
        flags.append(
            Flag(
                code="lead_score_bajo",
                company_id=company_id,
                company_name=label,
                province=company.province if company is not None else None,
                in_target=True,
                lead_id=lead_id,
                detail=f"compatibilidad {score}/100: revisar rubro y encaje con el ICP",
            )
        )


# --------------------------------------------------------------------------- #
# Orquestación
# --------------------------------------------------------------------------- #


def audit(
    db: Session,
    *,
    product_slug: str = DEFAULT_PRODUCT_SLUG,
    fuzzy_threshold: float = DEFAULT_FUZZY_THRESHOLD,
    max_rows: int = DEFAULT_MAX_ROWS,
) -> AuditResult:
    """Ejecuta la auditoría sin escribir en la base."""
    if not 0 < fuzzy_threshold <= 100:
        raise ValueError("--fuzzy-threshold debe estar entre 0 y 100.")
    if max_rows < 1:
        raise ValueError("--max-rows debe ser 1 o más.")

    product = get_product_by_slug(db, product_slug)
    if product is None:
        raise ValueError(f"No existe el producto '{product_slug}'.")

    enforced = False
    try:
        enforced = _enable_query_only(db)
        snapshot = load_snapshot(db, product)
        target = select_target(snapshot)

        flags: list[Flag] = []
        summary = build_summary(snapshot, target)
        duplicates, fuzzy_note = find_duplicates(
            snapshot, target, flags, fuzzy_threshold=fuzzy_threshold
        )
        invalid_phones = find_invalid_phones(snapshot, target)
        for phone in invalid_phones:
            company = snapshot.companies.get(phone.company_id)
            _append_flag(
                flags,
                code="phone_invalid",
                company_id=phone.company_id,
                company_name=phone.company_name,
                province=company.province if company is not None else None,
                in_target=phone.in_target,
                detail=f"{phone.contact_type} {phone.value}: {phone.reason}",
            )
        responded = audit_responded_leads(snapshot, flags)
        whatsapp = audit_whatsapp_verified(snapshot, target, flags)
        coverage = build_coverage(snapshot, target, flags)
        distributions = build_distributions(snapshot, target)
        scores = build_score_stats(snapshot, target)
        add_out_of_target_flags(snapshot, target, flags)
        add_low_score_flags(snapshot, scores, flags)

        result = AuditResult(
            generated_at=utcnow(),
            database_label=_database_label(str(db.get_bind().url)),
            read_only_enforced=enforced,
            product_name=product.name,
            product_slug=product.slug,
            fuzzy_threshold=fuzzy_threshold,
            fuzzy_scope_note=fuzzy_note,
            target_criteria=list(TARGET_CRITERIA),
            summary=summary,
            scores=scores,
            distributions=distributions,
            duplicates=duplicates,
            invalid_phones=invalid_phones,
            responded_leads=responded,
            whatsapp_verified=whatsapp,
            coverage=coverage,
            out_of_target=target.out,
            flags=sorted(
                flags,
                key=lambda flag: (
                    SEVERITY_ORDER.get(flag.severity, 9),
                    flag.code,
                    flag.company_id,
                    flag.lead_id or 0,
                ),
            ),
            risks=[],
        )
        result.risks = build_risks(result, coverage)
        return result
    finally:
        if enforced:
            try:
                _disable_query_only(db)
            except SQLAlchemyError:  # pragma: no cover - cierre defensivo
                logger.warning("No se pudo restaurar PRAGMA query_only en la conexión")
                db.rollback()


# --------------------------------------------------------------------------- #
# Render
# --------------------------------------------------------------------------- #


def _fmt_dt(value: datetime | None) -> str:
    if value is None:
        return "—"
    moment = value if value.tzinfo is not None else value.replace(tzinfo=UTC)
    return moment.astimezone(UTC).strftime("%Y-%m-%d %H:%M UTC")


def _cell(value: object) -> str:
    if value is None or value == "":
        return "—"
    if value is True:
        return "sí"
    if value is False:
        return "no"
    # Los valores vienen de OSM/sitios scrapeados: neutralizar HTML además de
    # los pipes de la tabla para que un visor Markdown no ejecute markup.
    text = str(value).replace("|", "\\|").replace("\n", " ")
    return html.escape(text, quote=False)


def _table(headers: Sequence[str], rows: Sequence[Sequence[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join("---" for _ in headers) + "|",
    ]
    for row in rows:
        lines.append("| " + " | ".join(_cell(value) for value in row) + " |")
    return "\n".join(lines)


def _limited(rows: Sequence[Sequence[object]], max_rows: int) -> tuple[list[Sequence[object]], str]:
    if len(rows) <= max_rows:
        return list(rows), ""
    note = (
        f"\n\n_Mostrando {max_rows} de {len(rows)} filas. "
        "El CSV de flags tiene el detalle completo._"
    )
    return list(rows[:max_rows]), note


def _summary_rows(summary: Summary) -> list[tuple[str, object]]:
    rows: list[tuple[str, object]] = [
        ("Empresas en la base", summary.companies_total),
        ("Oportunidades del producto", summary.leads_total),
        ("Oportunidades de otros productos", summary.leads_other_products),
        ("Leads en la target", summary.target_leads),
        ("Leads fuera de la target", summary.out_of_target_leads),
        ("Empresas en la target", summary.target_companies),
        ("Contactos totales", summary.contacts_total),
        ("Contactos en empresas de la target", summary.contacts_in_target),
        ("Empresas con sitio web", summary.companies_with_website),
        ("Empresas enriquecidas", summary.enriched_companies),
        ("Target con sitio web", summary.target_with_website),
        ("Target sin sitio web", summary.target_without_website),
        ("Target sin email", summary.target_without_email),
        ("Target enriquecida", summary.target_enriched),
        ("Target sin enriquecer", summary.target_without_enrichment),
        ("Target con solo fuente OSM", summary.target_only_osm),
        ("Target con evidencia insuficiente", summary.target_insufficient_evidence),
        ("Target multi-rubro", summary.target_multi_sector),
        ("Candidatas contactables sin oportunidad", summary.candidates_without_lead),
        ("WhatsApp marcados verified", summary.whatsapp_verified_total),
        ("WhatsApp verified sin verified_at", summary.whatsapp_verified_sin_verificacion),
        ("Leads en estado de contacto o respuesta", summary.responded_leads),
        ("De esos, con evidencia solo simulada", summary.responded_leads_simulated),
    ]
    if summary.companies_by_status:
        rows.append(
            (
                "Empresas por discovery_status",
                ", ".join(f"{key}: {value}" for key, value in summary.companies_by_status.items()),
            )
        )
    if summary.contacts_by_type:
        rows.append(
            (
                "Contactos por tipo",
                ", ".join(f"{key}: {value}" for key, value in summary.contacts_by_type.items()),
            )
        )
    if summary.contacts_by_status:
        rows.append(
            (
                "Contactos por verificación",
                ", ".join(f"{key}: {value}" for key, value in summary.contacts_by_status.items()),
            )
        )
    if summary.source_types:
        rows.append(
            (
                "Fuentes registradas",
                ", ".join(f"{key}: {value}" for key, value in summary.source_types.items()),
            )
        )
    return rows


def render_markdown(result: AuditResult, *, max_rows: int = DEFAULT_MAX_ROWS) -> str:
    summary = result.summary
    read_only_text = "sí" if result.read_only_enforced else "no"
    lines = [
        f"# Auditoría de calidad de la target {result.product_name}",
        "",
        f"- **Generado:** {_fmt_dt(result.generated_at)}",
        f"- **Base:** `{result.database_label}`",
        f"- **Solo lectura:** {read_only_text} (PRAGMA query_only=ON)"
        " — la herramienta no escribe, no envía mensajes y no cambia estados.",
        f"- **Producto:** {result.product_name} (`{result.product_slug}`)",
        f"- **Umbral difuso de nombres:** fuzz.ratio ≥ {result.fuzzy_threshold:g}",
        f"- **Comparación difusa:** {result.fuzzy_scope_note}",
        "",
        "## 1. Resumen",
        "",
        _table(("Métrica", "Valor"), [(label, value) for label, value in _summary_rows(summary)]),
        "",
        "## 2. Cómo se define la target",
        "",
        *[f"{index}. {criterion}" for index, criterion in enumerate(result.target_criteria, 1)],
        "",
        "## 3. Contactos y cobertura",
        "",
        "### 3.1 Contactos por tipo",
        "",
        _table(
            ("Tipo", "Total", "En target"),
            [
                (
                    contact_type,
                    summary.contacts_by_type.get(contact_type, 0),
                    summary.contacts_in_target_by_type.get(contact_type, 0),
                )
                for contact_type in sorted(
                    set(summary.contacts_by_type) | set(summary.contacts_in_target_by_type)
                )
            ],
        ),
        "",
        "### 3.2 Cobertura de la target",
        "",
        _table(
            ("Indicador", "Empresas"),
            [
                ("Con sitio web", summary.target_with_website),
                ("Sin sitio web", summary.target_without_website),
                ("Sin email", summary.target_without_email),
                ("Enriquecidas", summary.target_enriched),
                ("Sin enriquecer", summary.target_without_enrichment),
                ("Solo fuente OpenStreetMap", summary.target_only_osm),
                (
                    "Evidencia insuficiente (sin web, email ni enriquecimiento)",
                    summary.target_insufficient_evidence,
                ),
            ],
        ),
        "",
    ]

    duplicate_sections = (
        ("name_exact", "4.1 Nombre normalizado repetido"),
        ("name_fuzzy", "4.2 Nombre muy parecido (RapidFuzz)"),
        ("domain", "4.3 Dominio compartido"),
        ("phone", "4.4 Teléfono compartido"),
        ("email", "4.5 Email compartido"),
    )
    lines.extend(["## 4. Duplicados", ""])
    lines.extend(
        [
            "Solo se listan los grupos con al menos una empresa de la target.",
            "Una coincidencia no implica duplicado: se marca para revisión humana.",
            "",
        ]
    )
    for key, title in duplicate_sections:
        groups = result.duplicates.get(key, [])
        lines.extend([f"### {title}", ""])
        if not groups:
            lines.extend(["Sin coincidencias.", ""])
            continue
        rows = [
            (
                group.key_value,
                ", ".join(f"#{member.company_id}" for member in group.members),
                ", ".join(member.name for member in group.members),
                group.detail,
            )
            for group in groups
        ]
        rendered, note = _limited(rows, max_rows)
        lines.extend([_table(("Clave", "IDs", "Empresas", "Detalle"), rendered), note, ""])

    lines.extend(["## 5. Teléfonos inválidos o dudosos", ""])
    if not result.invalid_phones:
        lines.extend(["Sin teléfonos inválidos detectados con `phonenumbers` (región AR).", ""])
    else:
        rows = [
            (
                f"#{phone.contact_id}",
                f"#{phone.company_id} {phone.company_name}",
                phone.contact_type,
                phone.value,
                phone.line_type,
                phone.reason,
                phone.in_target,
            )
            for phone in result.invalid_phones
        ]
        rendered, note = _limited(rows, max_rows)
        lines.extend(
            [
                _table(
                    ("Contacto", "Empresa", "Tipo", "Valor", "Línea", "Motivo", "En target"),
                    rendered,
                ),
                note,
                "",
            ]
        )

    lines.extend(["## 6. Oportunidades en estado de contacto o respuesta", ""])
    if not result.responded_leads:
        lines.extend(["Ninguna oportunidad en estado de contacto, respuesta o posterior.", ""])
    else:
        rows = [
            (
                f"#{lead.lead_id}",
                f"#{lead.company_id} {lead.company_name}",
                lead.status,
                lead.conclusion,
                _brief_evidence(lead.evidence),
            )
            for lead in result.responded_leads
        ]
        lines.extend(
            [
                _table(("Lead", "Empresa", "Estado", "Conclusión", "Evidencia"), rows),
                "",
            ]
        )

    lines.extend(["## 7. WhatsApp marcado como verificado", ""])
    if not result.whatsapp_verified:
        lines.extend(["No hay contactos de WhatsApp en estado `verified`.", ""])
    else:
        rows = [
            (
                f"#{item.contact_id}",
                f"#{item.company_id} {item.company_name}",
                item.value,
                item.verified_at,
                item.source,
                item.line_type,
                "; ".join(item.observations) or "sin observaciones",
            )
            for item in result.whatsapp_verified
        ]
        lines.extend(
            [
                _table(
                    (
                        "Contacto",
                        "Empresa",
                        "Valor",
                        "verified_at",
                        "Fuente",
                        "Línea",
                        "Observación",
                    ),
                    rows,
                ),
                "",
            ]
        )

    lines.extend(["## 8. Empresas de la target con huecos de evidencia", ""])
    if not result.coverage:
        lines.extend(["Todas las empresas de la target tienen web, email y enriquecimiento.", ""])
    else:
        lines.extend(
            [
                "Cada fila acumula al menos un flag: sin web, sin email, sin enriquecer, "
                "solo fuente OSM o evidencia insuficiente.",
                "",
            ]
        )
        rows = [
            (
                f"#{row.company_id}",
                row.name,
                row.province,
                row.has_website,
                row.has_email,
                row.enriched,
                row.only_osm,
                ", ".join(row.flags),
            )
            for row in result.coverage
        ]
        rendered, note = _limited(rows, max_rows)
        lines.extend(
            [
                _table(
                    (
                        "ID",
                        "Empresa",
                        "Provincia",
                        "Web",
                        "Email",
                        "Enriquecida",
                        "Solo OSM",
                        "Flags",
                    ),
                    rendered,
                ),
                note,
                "",
            ]
        )

    lines.extend(["## 9. Oportunidades fuera de la target", ""])
    if not result.out_of_target:
        lines.extend(["Todas las oportunidades del producto cumplen el criterio.", ""])
    else:
        rows = [
            (
                f"#{lead.lead_id}",
                f"#{lead.company_id} {lead.company_name}",
                lead.status,
                "; ".join(lead.reasons),
            )
            for lead in result.out_of_target
        ]
        lines.extend([_table(("Lead", "Empresa", "Estado", "Motivos"), rows), ""])

    lines.extend(["## 10. Distribución", "", "### 10.1 Por rubro", ""])
    sector_rows = [
        (name, count, result.distributions.base_sectors.get(name, 0))
        for name, count in result.distributions.target_sectors.items()
    ]
    extra_sectors = [
        (name, 0, count)
        for name, count in result.distributions.base_sectors.items()
        if name not in result.distributions.target_sectors
    ]
    lines.extend(
        [
            _table(("Rubro", "En target", "Base completa"), sector_rows + extra_sectors),
            "",
            "### 10.2 Por provincia",
            "",
            _table(
                ("Provincia", "En target", "Base completa"),
                [
                    (
                        province,
                        count,
                        result.distributions.base_provinces.get(province, 0),
                    )
                    for province, count in result.distributions.target_provinces.items()
                ],
            ),
            "",
            "### 10.3 Empresas multi-rubro en la target",
            "",
        ]
    )
    if not result.distributions.multi_sector:
        lines.extend(["Ninguna empresa de la target tiene más de un rubro.", ""])
    else:
        rows = [
            (f"#{ref.company_id}", ref.name, ref.province, ", ".join(sector_names))
            for ref, sector_names in result.distributions.multi_sector
        ]
        lines.extend([_table(("ID", "Empresa", "Provincia", "Rubros"), rows), ""])

    scores = result.scores
    confidence_detail = ", ".join(
        f"{bucket}: {count}" for bucket, count in scores.confidence_buckets.items()
    )
    confidence_average = scores.confidence_average if scores.confidence_average is not None else "—"
    lines.extend(
        [
            "## 11. Score y confianza de la target",
            "",
            _table(
                ("Rango de compatibilidad", "Leads"),
                [(bucket, count) for bucket, count in scores.buckets.items()],
            ),
            "",
            f"- Compatibilidad: promedio {scores.average if scores.average is not None else '—'}, "
            f"mínimo {scores.minimum if scores.minimum is not None else '—'}, "
            f"máximo {scores.maximum if scores.maximum is not None else '—'}.",
            f"- Confianza: promedio {confidence_average} ({confidence_detail or 'sin datos'}).",
            "",
        ]
    )
    if scores.low_score_leads:
        rows = [
            (f"#{lead_id}", f"#{company_id} {name}", score)
            for lead_id, company_id, name, score in scores.low_score_leads
        ]
        lines.extend(
            [
                "Leads con compatibilidad menor a 50 (revisar rubro y encaje con el ICP):",
                "",
                _table(("Lead", "Empresa", "Score"), rows),
                "",
            ]
        )

    lines.extend(["## 12. Riesgos priorizados", ""])
    if not result.risks:
        lines.extend(["Sin riesgos detectados con los criterios actuales.", ""])
    else:
        rows = [(risk.severity, risk.title, risk.count, risk.action) for risk in result.risks]
        lines.extend([_table(("Severidad", "Riesgo", "Casos", "Acción"), rows), ""])

    lines.extend(
        [
            "## 13. Criterios y limitaciones",
            "",
            "- La herramienta es de solo lectura: abre una sesión, aplica `PRAGMA query_only` "
            "en SQLite y no hace `commit`. No envía mensajes ni cambia estados.",
            "- Los flags son heurísticas explícitas. Ninguna marca convierte una empresa en "
            "inválida ni en duplicada: todas requieren revisión humana.",
            "- La clasificación de rubro no se reevalúa. Los leads con score bajo y las "
            "empresas sin evidencia se listan para revisar el encaje con el ICP.",
            "- La similitud de nombres usa `fuzz.ratio` (Levenshtein normalizado) sobre el "
            "nombre normalizado y exige la misma provincia cuando ambas están cargadas; a "
            "diferencia de la deduplicación del alta, no exige la misma localidad, así que "
            "puede sugerir empresas distintas con nombres parecidos.",
            "- Los teléfonos se validan con `phonenumbers` (región AR). Un número fijo puede "
            "ser WhatsApp Business, así que la marca es para confirmar a mano.",
            "- El reporte y el CSV se generan en `data/`, que está ignorado por git.",
            "",
        ]
    )
    return "\n".join(lines)


def render_flags_csv(result: AuditResult) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow(FLAGS_HEADERS)
    for flag in result.flags:
        writer.writerow(
            [
                neutralize_cell(flag.code),
                neutralize_cell(flag.label),
                neutralize_cell(flag.severity),
                neutralize_cell("sí" if flag.in_target else "no"),
                neutralize_cell(flag.company_id),
                neutralize_cell(flag.lead_id if flag.lead_id is not None else ""),
                neutralize_cell(flag.company_name),
                neutralize_cell(flag.province or ""),
                neutralize_cell(flag.detail),
            ]
        )
    return "\ufeff" + buffer.getvalue()


def render_json(result: AuditResult) -> str:
    return json.dumps(result.to_dict(), ensure_ascii=False, indent=2, default=str)


# --------------------------------------------------------------------------- #
# Salida
# --------------------------------------------------------------------------- #


def _resolve_output_path(value: str | Path | None, default_name: str) -> Path:
    relative = Path(value) if value is not None else Path("data") / default_name
    if relative.is_absolute():
        return relative
    return (BASE_DIR / relative).resolve()


def write_reports(
    result: AuditResult,
    *,
    output_path: str | Path | None = None,
    flags_path: str | Path | None = None,
    json_path: str | Path | None = None,
    max_rows: int = DEFAULT_MAX_ROWS,
) -> AuditResult:
    """Escribe el Markdown y, si se piden, el CSV de flags y el JSON."""
    stamp = result.generated_at.astimezone(UTC).date().isoformat()
    markdown_target = _resolve_output_path(output_path, f"dovexo_quality_report_{stamp}.md")
    markdown_target.parent.mkdir(parents=True, exist_ok=True)
    markdown_target.write_bytes(render_markdown(result, max_rows=max_rows).encode("utf-8"))
    result.output_paths["markdown"] = str(markdown_target)

    csv_target = _resolve_output_path(flags_path, f"dovexo_quality_flags_{stamp}.csv")
    csv_target.parent.mkdir(parents=True, exist_ok=True)
    csv_target.write_bytes(render_flags_csv(result).encode("utf-8"))
    result.output_paths["flags_csv"] = str(csv_target)

    if json_path is not None:
        json_target = _resolve_output_path(json_path, f"dovexo_quality_{stamp}.json")
        json_target.parent.mkdir(parents=True, exist_ok=True)
        json_target.write_bytes(render_json(result).encode("utf-8"))
        result.output_paths["json"] = str(json_target)
    return result


def format_summary(result: AuditResult) -> str:
    summary = result.summary
    lines = [
        f"Auditoría de la target {result.product_name} — {_fmt_dt(result.generated_at)}",
        f"Base: {result.database_label} "
        f"(solo lectura: {'sí' if result.read_only_enforced else 'no'})",
        f"Empresas: {summary.companies_total} | Oportunidades: {summary.leads_total} | "
        f"Target: {summary.target_leads} leads / {summary.target_companies} empresas | "
        f"Fuera de target: {summary.out_of_target_leads}",
        f"Target sin web: {summary.target_without_website} | sin email: "
        f"{summary.target_without_email} | sin enriquecer: {summary.target_without_enrichment} | "
        f"evidencia insuficiente: {summary.target_insufficient_evidence}",
        f"Duplicados de nombre: {len(result.duplicates.get('name_exact', []))} exactos, "
        f"{len(result.duplicates.get('name_fuzzy', []))} difusos | "
        f"dominio: {len(result.duplicates.get('domain', []))} | "
        f"teléfono: {len(result.duplicates.get('phone', []))} | "
        f"email: {len(result.duplicates.get('email', []))}",
        f"Teléfonos dudosos: {len(result.invalid_phones)} | "
        f"WhatsApp verified sin verified_at: {summary.whatsapp_verified_sin_verificacion} | "
        f"Leads respondidos con evidencia simulada: {summary.responded_leads_simulated}",
        f"Flags generados: {len(result.flags)}",
    ]
    for key, path in result.output_paths.items():
        lines.append(f"{key}: {path}")
    lines.append("No se escribió en la base, no se enviaron mensajes y no se cambió ningún estado.")
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m app.tools.audit_dovexo_targets",
        description=(
            "Audita la calidad de la target DOVEXO y genera un reporte Markdown y un CSV "
            "de flags. Solo lectura: no escribe en la base ni envía mensajes."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Rutas relativas se resuelven contra sales-agent/backend. Por defecto escribe\n"
            "data/dovexo_quality_report_YYYY-MM-DD.md y data/dovexo_quality_flags_YYYY-MM-DD.csv,\n"
            "ambos ignorados por git.\n"
            "La base se toma de DATABASE_URL (data/arvokta.db si no está definida)."
        ),
    )
    parser.add_argument(
        "--product-slug",
        default=DEFAULT_PRODUCT_SLUG,
        help=f"Slug del producto a auditar (por defecto: {DEFAULT_PRODUCT_SLUG}).",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Ruta del reporte Markdown. Por defecto data/dovexo_quality_report_YYYY-MM-DD.md.",
    )
    parser.add_argument(
        "--flags-output",
        default=None,
        help="Ruta del CSV de flags. Por defecto data/dovexo_quality_flags_YYYY-MM-DD.csv.",
    )
    parser.add_argument(
        "--json",
        dest="json_path",
        nargs="?",
        const="",
        default=None,
        help=(
            "Escribe además el JSON. Sin valor usa data/dovexo_quality_YYYY-MM-DD.json; "
            "con valor, esa ruta."
        ),
    )
    parser.add_argument(
        "--fuzzy-threshold",
        type=float,
        default=DEFAULT_FUZZY_THRESHOLD,
        help=f"Umbral fuzz.ratio para nombres parecidos (default {DEFAULT_FUZZY_THRESHOLD:g}).",
    )
    parser.add_argument(
        "--max-rows",
        type=int,
        default=DEFAULT_MAX_ROWS,
        help=f"Máximo de filas por tabla del Markdown (default {DEFAULT_MAX_ROWS}).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    configure_logging()
    try:
        with SessionLocal() as db:
            result = audit(
                db,
                product_slug=args.product_slug,
                fuzzy_threshold=args.fuzzy_threshold,
                max_rows=args.max_rows,
            )
        json_path = args.json_path
        if json_path == "":
            stamp = result.generated_at.astimezone(UTC).date().isoformat()
            json_path = f"data/dovexo_quality_{stamp}.json"
        write_reports(
            result,
            output_path=args.output,
            flags_path=args.flags_output,
            json_path=json_path,
            max_rows=args.max_rows,
        )
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    except SQLAlchemyError as error:
        print(f"Error de base de datos: {type(error).__name__}", file=sys.stderr)
        return 2

    print(format_summary(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

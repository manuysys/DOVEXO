import hashlib
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import UUID

import pytest
from httpx import AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password
from app.models import EmailDelivery, Invitation, Membership, Plan, User


@pytest.fixture
async def plans_fixture(db_session: AsyncSession) -> list[Plan]:
    plans = [
        Plan(
            code="starter",
            name="Starter",
            price_ars=Decimal("10000.00"),
            billing_period="monthly",
            limits={"max_users": 2, "max_technicians": 1, "orders_per_month": 100},
            active=True,
        ),
    ]
    for plan in plans:
        db_session.add(plan)
    await db_session.commit()
    return plans


async def _register(client: AsyncClient, email: str, company: str) -> tuple[str, str]:
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "super-secret-123",
            "full_name": "Test User",
            "company_name": company,
        },
    )
    assert response.status_code == 201, response.text
    body = response.json()
    return body["access_token"], body["tenants"][0]["id"]


def _headers(token: str, tenant_id: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}", "X-Tenant-ID": tenant_id}


async def test_owner_can_invite_technician(
    client: AsyncClient,
    plans_fixture: list[Plan],
) -> None:
    token, tenant_id = await _register(client, "owner-invite@example.com", "Empresa Invite")

    response = await client.post(
        "/api/v1/team/invitations",
        json={"email": "tecnico@example.com", "role": "technician", "full_name": "Tecnico"},
        headers=_headers(token, tenant_id),
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["email"] == "tecnico@example.com"
    assert body["role"] == "technician"
    assert body["status"] == "pending"
    assert body["email_status"] == "console"
    assert "/invitations/" in body["invitation_url"]


async def test_team_list_includes_invitation(
    client: AsyncClient,
    plans_fixture: list[Plan],
) -> None:
    token, tenant_id = await _register(client, "owner-list@example.com", "Empresa List")

    await client.post(
        "/api/v1/team/invitations",
        json={"email": "tecnico@example.com", "role": "technician"},
        headers=_headers(token, tenant_id),
    )

    response = await client.get("/api/v1/team", headers=_headers(token, tenant_id))
    assert response.status_code == 200, response.text
    body = response.json()
    assert len(body["members"]) == 1
    assert len(body["invitations"]) == 1
    assert body["invitations"][0]["email"] == "tecnico@example.com"


async def test_technician_cannot_invite(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    _owner_token, tenant_id = await _register(client, "owner-tech@example.com", "Empresa Tech")

    tech_user = User(
        email="tech-only@example.com",
        password_hash=hash_password("super-secret-123"),
        full_name="Tech Only",
    )
    db_session.add(tech_user)
    await db_session.flush()
    db_session.add(Membership(tenant_id=tenant_id, user_id=tech_user.id, role="technician"))
    await db_session.commit()

    tech_token, _ = create_access_token(str(tech_user.id))

    response = await client.post(
        "/api/v1/team/invitations",
        json={"email": "otro@example.com", "role": "viewer"},
        headers=_headers(tech_token, tenant_id),
    )
    assert response.status_code == 403, response.text


async def test_cannot_invite_owner(
    client: AsyncClient,
    plans_fixture: list[Plan],
) -> None:
    token, tenant_id = await _register(client, "owner-owner@example.com", "Empresa Owner")

    response = await client.post(
        "/api/v1/team/invitations",
        json={"email": "otro@example.com", "role": "owner"},
        headers=_headers(token, tenant_id),
    )
    assert response.status_code == 422


async def test_cannot_invite_existing_member(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    token, tenant_id = await _register(client, "owner-existing@example.com", "Empresa Existing")

    existing = User(
        email="existente@example.com",
        password_hash=hash_password("super-secret-123"),
        full_name="Existente",
    )
    db_session.add(existing)
    await db_session.flush()
    db_session.add(Membership(tenant_id=tenant_id, user_id=existing.id, role="viewer"))
    await db_session.commit()

    response = await client.post(
        "/api/v1/team/invitations",
        json={"email": "existente@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert response.status_code == 409


async def test_cannot_duplicate_pending_invitation(
    client: AsyncClient,
    plans_fixture: list[Plan],
) -> None:
    token, tenant_id = await _register(client, "owner-dup@example.com", "Empresa Dup")

    first = await client.post(
        "/api/v1/team/invitations",
        json={"email": "dup@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert first.status_code == 201

    second = await client.post(
        "/api/v1/team/invitations",
        json={"email": "dup@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert second.status_code == 409


async def test_resend_changes_token(
    client: AsyncClient,
    plans_fixture: list[Plan],
) -> None:
    token, tenant_id = await _register(client, "owner-resend@example.com", "Empresa Resend")

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "resend@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert created.status_code == 201
    invitation_id = created.json()["id"]
    first_url = created.json()["invitation_url"]

    resent = await client.post(
        f"/api/v1/team/invitations/{invitation_id}/resend",
        headers=_headers(token, tenant_id),
    )
    assert resent.status_code == 200, resent.text
    second_url = resent.json()["invitation_url"]
    assert second_url != first_url


async def test_resend_sends_a_new_email_each_time(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    token, tenant_id = await _register(
        client, "owner-resend-twice@example.com", "Empresa Resend Dos"
    )

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "resend-twice@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert created.status_code == 201
    invitation_id = created.json()["id"]

    first = await client.post(
        f"/api/v1/team/invitations/{invitation_id}/resend",
        headers=_headers(token, tenant_id),
    )
    second = await client.post(
        f"/api/v1/team/invitations/{invitation_id}/resend",
        headers=_headers(token, tenant_id),
    )
    assert first.status_code == 200, first.text
    assert second.status_code == 200, second.text

    result = await db_session.execute(
        select(EmailDelivery).where(EmailDelivery.to_email == "resend-twice@example.com")
    )
    assert len(list(result.scalars().all())) == 3


async def test_revoke_prevents_accept(
    client: AsyncClient,
    plans_fixture: list[Plan],
) -> None:
    token, tenant_id = await _register(client, "owner-revoke@example.com", "Empresa Revoke")

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "revoked@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert created.status_code == 201
    invitation_id = created.json()["id"]
    raw_token = created.json()["invitation_url"].split("/")[-1]

    revoked = await client.delete(
        f"/api/v1/team/invitations/{invitation_id}",
        headers=_headers(token, tenant_id),
    )
    assert revoked.status_code == 204

    public = await client.get(f"/api/v1/public/invitations/{raw_token}")
    assert public.status_code == 200
    assert public.json()["status"] == "revoked"

    accept = await client.post(
        f"/api/v1/public/invitations/{raw_token}/accept",
        json={"full_name": "Revocado", "password": "super-secret-123"},
    )
    assert accept.status_code == 410


async def test_accept_invitation_creates_user_and_membership(
    client: AsyncClient,
    plans_fixture: list[Plan],
) -> None:
    token, tenant_id = await _register(client, "owner-accept@example.com", "Empresa Accept")

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "nuevo@example.com", "role": "technician"},
        headers=_headers(token, tenant_id),
    )
    assert created.status_code == 201
    raw_token = created.json()["invitation_url"].split("/")[-1]

    public = await client.get(f"/api/v1/public/invitations/{raw_token}")
    assert public.status_code == 200
    assert public.json()["email_masked"].startswith("n")
    assert public.json()["status"] == "pending"

    accept = await client.post(
        f"/api/v1/public/invitations/{raw_token}/accept",
        json={"full_name": "Nuevo Tecnico", "password": "super-secret-123"},
    )
    assert accept.status_code == 200, accept.text
    body = accept.json()
    assert body["access_token"]
    # M-2: el refresh token nunca viaja en el cuerpo público; solo en la cookie.
    assert set(body) == {"access_token", "token_type", "expires_in", "tenants", "user"}
    assert body["expires_in"] > 0
    assert body["tenants"][0]["role"] == "technician"
    assert body["user"]["email"] == "nuevo@example.com"
    assert "refresh_token=" in accept.headers.get("set-cookie", "")
    assert "httponly" in accept.headers.get("set-cookie", "").lower()

    second = await client.post(
        f"/api/v1/public/invitations/{raw_token}/accept",
        json={"full_name": "Nuevo Tecnico", "password": "super-secret-123"},
    )
    assert second.status_code == 409


async def test_accept_with_authenticated_matching_email(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    owner_token, tenant_id = await _register(client, "owner-auth@example.com", "Empresa Auth")

    existing_user = User(
        email="existente-acepta@example.com",
        password_hash=hash_password("super-secret-123"),
        full_name="Existente Acepta",
    )
    db_session.add(existing_user)
    await db_session.commit()

    existing_token, _ = create_access_token(str(existing_user.id))

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "existente-acepta@example.com", "role": "viewer"},
        headers=_headers(owner_token, tenant_id),
    )
    assert created.status_code == 201
    raw_token = created.json()["invitation_url"].split("/")[-1]

    accept = await client.post(
        f"/api/v1/public/invitations/{raw_token}/accept",
        json={},
        headers={"Authorization": f"Bearer {existing_token}"},
    )
    assert accept.status_code == 200, accept.text
    assert accept.json()["user"]["email"] == "existente-acepta@example.com"
    assert "refresh_token" not in accept.json()
    assert "refresh_token=" in accept.headers.get("set-cookie", "")


async def test_accept_with_wrong_email_fails(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    owner_token, tenant_id = await _register(client, "owner-wrong@example.com", "Empresa Wrong")

    other_user = User(
        email="otro-wrong@example.com",
        password_hash=hash_password("super-secret-123"),
        full_name="Otro",
    )
    db_session.add(other_user)
    await db_session.commit()

    other_token, _ = create_access_token(str(other_user.id))

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "invitado-wrong@example.com", "role": "viewer"},
        headers=_headers(owner_token, tenant_id),
    )
    raw_token = created.json()["invitation_url"].split("/")[-1]

    accept = await client.post(
        f"/api/v1/public/invitations/{raw_token}/accept",
        json={},
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert accept.status_code == 403


async def test_expired_invitation_is_rejected(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    owner_token, tenant_id = await _register(client, "owner-expired@example.com", "Empresa Expired")

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "expired@example.com", "role": "viewer"},
        headers=_headers(owner_token, tenant_id),
    )
    raw_token = created.json()["invitation_url"].split("/")[-1]

    result = await db_session.execute(
        select(Invitation).where(
            Invitation.token_hash == hashlib.sha256(raw_token.encode()).hexdigest()
        )
    )
    invitation = result.scalar_one()
    invitation.expires_at = datetime.now(UTC) - timedelta(hours=1)
    await db_session.commit()

    public = await client.get(f"/api/v1/public/invitations/{raw_token}")
    assert public.json()["status"] == "expired"

    accept = await client.post(
        f"/api/v1/public/invitations/{raw_token}/accept",
        json={"full_name": "Expired", "password": "super-secret-123"},
    )
    assert accept.status_code == 410


async def test_expired_invitation_allows_reinvite(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    owner_token, tenant_id = await _register(
        client, "owner-reinvite@example.com", "Empresa Reinvite"
    )

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "reinvite@example.com", "role": "viewer"},
        headers=_headers(owner_token, tenant_id),
    )
    assert created.status_code == 201

    result = await db_session.execute(
        select(Invitation).where(Invitation.email_normalized == "reinvite@example.com")
    )
    invitation = result.scalar_one()
    invitation.expires_at = datetime.now(UTC) - timedelta(hours=1)
    await db_session.commit()

    again = await client.post(
        "/api/v1/team/invitations",
        json={"email": "reinvite@example.com", "role": "viewer"},
        headers=_headers(owner_token, tenant_id),
    )
    assert again.status_code == 201, again.text


async def test_accept_invitation_rejects_untrusted_origin(
    client: AsyncClient,
    plans_fixture: list[Plan],
) -> None:
    owner_token, tenant_id = await _register(client, "owner-origin@example.com", "Empresa Origin")

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "origin@example.com", "role": "viewer"},
        headers=_headers(owner_token, tenant_id),
    )
    raw_token = created.json()["invitation_url"].split("/")[-1]

    accept = await client.post(
        f"/api/v1/public/invitations/{raw_token}/accept",
        json={"full_name": "Origin", "password": "super-secret-123"},
        headers={"Origin": "https://evil.example"},
    )
    assert accept.status_code == 403


async def test_user_limit_blocks_invitation(
    client: AsyncClient,
    plans_fixture: list[Plan],
) -> None:
    token, tenant_id = await _register(client, "owner-limit@example.com", "Empresa Limit")

    first = await client.post(
        "/api/v1/team/invitations",
        json={"email": "limit1@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert first.status_code == 201

    # Con 1 owner activo + 1 invitación pendiente se alcanza max_users=2.
    second = await client.post(
        "/api/v1/team/invitations",
        json={"email": "limit2@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert second.status_code == 403
    detail = second.json()["detail"]
    assert "2 usuarios" in detail


async def test_technician_limit_blocks_invitation(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    starter = plans_fixture[0]
    starter.limits = {"max_users": 10, "max_technicians": 1, "orders_per_month": 100}
    await db_session.commit()

    token, tenant_id = await _register(client, "owner-tech-limit@example.com", "Empresa Tech Limit")

    first = await client.post(
        "/api/v1/team/invitations",
        json={"email": "tech-limit1@example.com", "role": "technician"},
        headers=_headers(token, tenant_id),
    )
    assert first.status_code == 201

    second = await client.post(
        "/api/v1/team/invitations",
        json={"email": "tech-limit2@example.com", "role": "technician"},
        headers=_headers(token, tenant_id),
    )
    assert second.status_code == 403
    detail = second.json()["detail"]
    assert "1 t" in detail and "cnicos" in detail


async def test_invitation_tenant_isolation(
    client: AsyncClient,
    plans_fixture: list[Plan],
) -> None:
    token_a, tenant_a = await _register(client, "owner-iso-a@example.com", "Empresa A")
    token_b, tenant_b = await _register(client, "owner-iso-b@example.com", "Empresa B")

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "iso@example.com", "role": "viewer"},
        headers=_headers(token_a, tenant_a),
    )
    invitation_id = created.json()["id"]

    resend_b = await client.post(
        f"/api/v1/team/invitations/{invitation_id}/resend",
        headers=_headers(token_b, tenant_b),
    )
    assert resend_b.status_code == 404

    revoke_b = await client.delete(
        f"/api/v1/team/invitations/{invitation_id}",
        headers=_headers(token_b, tenant_b),
    )
    assert revoke_b.status_code == 404


async def test_technician_does_not_consume_office_user_seat(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    """Con `max_users=1` el técnico no ocupa el único cupo de oficina.

    El dueño ya consume el cupo de oficina, así que invitar un técnico debe
    funcionar (cupo de técnicos = 1) y el segundo técnico debe fallar. Una
    invitación de oficina (viewer) sí debe fallar: solo cuenta el dueño.
    """
    starter = plans_fixture[0]
    starter.limits = {"max_users": 1, "max_technicians": 1, "max_orders_per_month": 100}
    await db_session.commit()

    token, tenant_id = await _register(client, "owner-seat@example.com", "Empresa Seat")

    technician = await client.post(
        "/api/v1/team/invitations",
        json={"email": "seat-tech@example.com", "role": "technician"},
        headers=_headers(token, tenant_id),
    )
    assert technician.status_code == 201, technician.text

    second_technician = await client.post(
        "/api/v1/team/invitations",
        json={"email": "seat-tech2@example.com", "role": "technician"},
        headers=_headers(token, tenant_id),
    )
    assert second_technician.status_code == 403, second_technician.text
    assert "técnicos" in second_technician.json()["detail"]

    viewer = await client.post(
        "/api/v1/team/invitations",
        json={"email": "seat-viewer@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert viewer.status_code == 403, viewer.text
    viewer_detail = viewer.json()["detail"]
    assert "1 usuario de oficina" in viewer_detail


async def test_office_seat_is_free_after_inviting_a_technician(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    """Con `max_users=2` el técnico pendiente no bloquea una invitación de oficina.

    Si el técnico consumiera cupo de oficina, el viewer sería rechazado. Al
    invitarlo con éxito queda demostrado que los cupos son independientes.
    """
    starter = plans_fixture[0]
    starter.limits = {"max_users": 2, "max_technicians": 2, "max_orders_per_month": 100}
    await db_session.commit()

    token, tenant_id = await _register(client, "owner-office-seat@example.com", "Empresa Office")

    technician = await client.post(
        "/api/v1/team/invitations",
        json={"email": "office-seat-tech@example.com", "role": "technician"},
        headers=_headers(token, tenant_id),
    )
    assert technician.status_code == 201, technician.text

    viewer = await client.post(
        "/api/v1/team/invitations",
        json={"email": "office-seat-viewer@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert viewer.status_code == 201, viewer.text

    # Dueño + viewer pendiente alcanzan max_users=2; el técnico sigue sin contar.
    another_viewer = await client.post(
        "/api/v1/team/invitations",
        json={"email": "office-seat-viewer2@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert another_viewer.status_code == 403, another_viewer.text
    assert "2 usuarios de oficina" in another_viewer.json()["detail"]


async def test_pending_technician_invitation_is_not_counted_as_office_user(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    """Una invitación pendiente de técnico no cuenta como usuario de oficina.

    Con `max_users=1` el único cupo de oficina lo ocupa el dueño, por lo que la
    invitación de técnico pasa y cualquier invitación de oficina falla.
    """
    starter = plans_fixture[0]
    starter.limits = {"max_users": 1, "max_technicians": 2, "max_orders_per_month": 100}
    await db_session.commit()

    token, tenant_id = await _register(client, "owner-pending-tech@example.com", "Empresa Pend")

    technician = await client.post(
        "/api/v1/team/invitations",
        json={"email": "pending-tech@example.com", "role": "technician"},
        headers=_headers(token, tenant_id),
    )
    assert technician.status_code == 201, technician.text

    viewer = await client.post(
        "/api/v1/team/invitations",
        json={"email": "pending-viewer@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert viewer.status_code == 403, viewer.text
    assert "1 usuario de oficina" in viewer.json()["detail"]


# --- B-6: revalidación de cupos al aceptar una invitación -------------------


async def _reload_invitation(db_session: AsyncSession, email: str) -> Invitation:
    """Lee la invitación desde una transacción nueva, sin caché de identidad."""
    await db_session.rollback()
    db_session.expire_all()
    result = await db_session.execute(
        select(Invitation).where(Invitation.email_normalized == email)
    )
    return result.scalar_one()


async def _active_membership_count(db_session: AsyncSession, tenant_id: str) -> int:
    total = await db_session.scalar(
        select(func.count())
        .select_from(Membership)
        .where(
            Membership.tenant_id == UUID(tenant_id),
            Membership.status == "active",
        )
    )
    return int(total or 0)


async def _user_exists(db_session: AsyncSession, email: str) -> bool:
    result = await db_session.scalar(
        select(func.count()).select_from(User).where(User.email == email)
    )
    return bool(result)


async def test_accept_invitation_uses_the_last_available_seat(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    """Regresión B-6: aceptar la invitación que ocupa el último cupo funciona.

    Con `max_users=2`, el dueño ocupa un lugar y la invitación pendiente el otro.
    La invitación aceptada se excluye del conteo de pendientes porque se
    convierte en membresía; sin esa exclusión la aceptación se bloquearía a sí
    misma.
    """
    starter = plans_fixture[0]
    starter.limits = {"max_users": 2, "max_technicians": 1, "max_orders_per_month": 100}
    await db_session.commit()

    token, tenant_id = await _register(
        client, "owner-accept-seat@example.com", "Empresa Accept Seat"
    )

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "last-seat@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert created.status_code == 201, created.text
    raw_token = created.json()["invitation_url"].split("/")[-1]

    accept = await client.post(
        f"/api/v1/public/invitations/{raw_token}/accept",
        json={"full_name": "Last Seat", "password": "super-secret-123"},
    )
    assert accept.status_code == 200, accept.text
    assert accept.json()["tenants"][0]["role"] == "viewer"

    invitation = await _reload_invitation(db_session, "last-seat@example.com")
    assert invitation.accepted_at is not None
    assert await _active_membership_count(db_session, tenant_id) == 2


async def test_accept_invitation_fails_when_plan_no_longer_has_the_seat(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    """B-6: si el plan bajó, la aceptación devuelve 403 y no deja estado parcial."""
    starter = plans_fixture[0]
    starter.limits = {"max_users": 2, "max_technicians": 1, "max_orders_per_month": 100}
    await db_session.commit()

    token, tenant_id = await _register(client, "owner-downgrade@example.com", "Empresa Downgrade")

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "downgraded@example.com", "role": "viewer"},
        headers=_headers(token, tenant_id),
    )
    assert created.status_code == 201, created.text
    raw_token = created.json()["invitation_url"].split("/")[-1]

    # La empresa baja de plan: solo queda el cupo que ocupa el dueño.
    starter.limits = {"max_users": 1, "max_technicians": 1, "max_orders_per_month": 100}
    await db_session.commit()

    accept = await client.post(
        f"/api/v1/public/invitations/{raw_token}/accept",
        json={"full_name": "Downgraded", "password": "super-secret-123"},
    )
    assert accept.status_code == 403, accept.text
    detail = accept.json()["detail"]
    assert "cupo" in detail
    assert "1 usuario de oficina" in detail

    # La invitación sigue pendiente: no se marcó aceptada ni revocada.
    invitation = await _reload_invitation(db_session, "downgraded@example.com")
    assert invitation.accepted_at is None
    assert invitation.revoked_at is None
    public = await client.get(f"/api/v1/public/invitations/{raw_token}")
    assert public.status_code == 200
    assert public.json()["status"] == "pending"

    # No se creó membresía ni cuenta para el invitado.
    assert await _active_membership_count(db_session, tenant_id) == 1
    assert await _user_exists(db_session, "downgraded@example.com") is False


async def test_accept_technician_invitation_ignores_office_seat(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    """El cupo de técnicos se revalida por separado del de oficina.

    Con `max_users=1` y `max_technicians=1`, el dueño ocupa todo el cupo de
    oficina y la invitación de técnico se acepta igual porque consume el cupo de
    técnicos.
    """
    starter = plans_fixture[0]
    starter.limits = {"max_users": 1, "max_technicians": 1, "max_orders_per_month": 100}
    await db_session.commit()

    token, tenant_id = await _register(client, "owner-tech-seat@example.com", "Empresa Tech Seat")

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "tech-seat@example.com", "role": "technician"},
        headers=_headers(token, tenant_id),
    )
    assert created.status_code == 201, created.text
    raw_token = created.json()["invitation_url"].split("/")[-1]

    accept = await client.post(
        f"/api/v1/public/invitations/{raw_token}/accept",
        json={"full_name": "Tech Seat", "password": "super-secret-123"},
    )
    assert accept.status_code == 200, accept.text
    assert accept.json()["tenants"][0]["role"] == "technician"

    invitation = await _reload_invitation(db_session, "tech-seat@example.com")
    assert invitation.accepted_at is not None


async def test_accept_technician_invitation_fails_when_technician_seat_is_taken(
    client: AsyncClient,
    db_session: AsyncSession,
    plans_fixture: list[Plan],
) -> None:
    """Si el cupo de técnicos ya está ocupado, la aceptación falla con 403."""
    starter = plans_fixture[0]
    starter.limits = {"max_users": 1, "max_technicians": 1, "max_orders_per_month": 100}
    await db_session.commit()

    token, tenant_id = await _register(client, "owner-tech-full@example.com", "Empresa Tech Full")

    created = await client.post(
        "/api/v1/team/invitations",
        json={"email": "tech-full@example.com", "role": "technician"},
        headers=_headers(token, tenant_id),
    )
    assert created.status_code == 201, created.text
    raw_token = created.json()["invitation_url"].split("/")[-1]

    # Otro técnico activo ocupa el único cupo antes de que se acepte la invitación.
    other_tech = User(
        email="tech-ocupado@example.com",
        password_hash=hash_password("super-secret-123"),
        full_name="Tech Ocupado",
    )
    db_session.add(other_tech)
    await db_session.flush()
    db_session.add(Membership(tenant_id=tenant_id, user_id=other_tech.id, role="technician"))
    await db_session.commit()

    accept = await client.post(
        f"/api/v1/public/invitations/{raw_token}/accept",
        json={"full_name": "Tech Full", "password": "super-secret-123"},
    )
    assert accept.status_code == 403, accept.text
    detail = accept.json()["detail"]
    assert "cupo" in detail
    assert "técnicos" in detail

    invitation = await _reload_invitation(db_session, "tech-full@example.com")
    assert invitation.accepted_at is None
    assert invitation.revoked_at is None
    assert await _active_membership_count(db_session, tenant_id) == 2
    assert await _user_exists(db_session, "tech-full@example.com") is False

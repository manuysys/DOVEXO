-- Datos ficticios para el ensayo local de backup/restore.
-- No contiene datos personales reales ni credenciales de produccion.
-- Se carga solo en bases cuyo nombre empieza con dovexo_rehearsal_.

INSERT INTO tenants (id, name, slug, status, timezone, currency, portal_settings, onboarding_state)
VALUES
  ('11111111-1111-4111-8111-111111111111', 'Rehearsal Servicios Norte', 'rehearsal-norte', 'active', 'America/Argentina/Buenos_Aires', 'ARS', '{}'::jsonb, '{"completed": true}'::jsonb),
  ('22222222-2222-4222-8222-222222222222', 'Rehearsal Servicios Sur', 'rehearsal-sur', 'active', 'America/Argentina/Buenos_Aires', 'ARS', '{}'::jsonb, '{"completed": false}'::jsonb)
ON CONFLICT (id) DO NOTHING;

INSERT INTO users (id, email, password_hash, full_name, status, email_verified_at, is_platform_admin)
VALUES
  ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa0001', 'owner.norte@rehearsal.invalid', 'fixture-not-a-real-hash', 'Owner Norte Fixture', 'active', now(), false),
  ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa0002', 'tecnico.norte@rehearsal.invalid', 'fixture-not-a-real-hash', 'Tecnico Norte Fixture', 'active', now(), false),
  ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa0003', 'owner.sur@rehearsal.invalid', 'fixture-not-a-real-hash', 'Owner Sur Fixture', 'active', now(), false)
ON CONFLICT (id) DO NOTHING;

INSERT INTO memberships (id, tenant_id, user_id, role, status)
VALUES
  ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbb0001', '11111111-1111-4111-8111-111111111111', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa0001', 'owner', 'active'),
  ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbb0002', '11111111-1111-4111-8111-111111111111', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa0002', 'technician', 'active'),
  ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbb0003', '22222222-2222-4222-8222-222222222222', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa0003', 'owner', 'active')
ON CONFLICT (id) DO NOTHING;

INSERT INTO customers (id, tenant_id, name, phone, email, notes, status, address, city, province, postal_code, deleted_at)
VALUES
  ('dddddddd-dddd-4ddd-8ddd-dddddddd0001', '11111111-1111-4111-8111-111111111111', 'Ana Fixture', '+54 11 5555-0001', 'ana.fixture@example.invalid', 'Cliente sintetico', 'active', 'Calle Falsa 101', 'CABA', 'CABA', '1001', NULL),
  ('dddddddd-dddd-4ddd-8ddd-dddddddd0002', '11111111-1111-4111-8111-111111111111', 'Bruno Muestra', '+54 11 5555-0002', 'bruno.muestra@example.invalid', 'Cliente sintetico', 'active', 'Calle Falsa 202', 'CABA', 'CABA', '1002', NULL),
  ('dddddddd-dddd-4ddd-8ddd-dddddddd0003', '22222222-2222-4222-8222-222222222222', 'Carla Synthetic', '+54 11 5555-0003', 'carla.synthetic@example.invalid', 'Cliente sintetico de otro tenant', 'active', 'Calle Falsa 303', 'La Plata', 'Buenos Aires', '1900', NULL),
  ('dddddddd-dddd-4ddd-8ddd-dddddddd0004', '11111111-1111-4111-8111-111111111111', 'Diego Baja Logica', NULL, NULL, 'Cliente sintetico dado de baja', 'inactive', NULL, NULL, NULL, NULL, now() - interval '2 days')
ON CONFLICT (id) DO NOTHING;

INSERT INTO service_requests (id, tenant_id, customer_id, title, description, priority, source, status)
VALUES
  ('eeeeeeee-eeee-4eee-8eee-eeeeeeee0001', '11111111-1111-4111-8111-111111111111', 'dddddddd-dddd-4ddd-8ddd-dddddddd0001', 'Perdida de agua en cocina', 'Solicitud sintetica para ensayo', 'high', 'manual', 'open'),
  ('eeeeeeee-eeee-4eee-8eee-eeeeeeee0002', '11111111-1111-4111-8111-111111111111', 'dddddddd-dddd-4ddd-8ddd-dddddddd0002', 'Revision de caldera', 'Solicitud sintetica para ensayo', 'normal', 'manual', 'converted'),
  ('eeeeeeee-eeee-4eee-8eee-eeeeeeee0003', '22222222-2222-4222-8222-222222222222', 'dddddddd-dddd-4ddd-8ddd-dddddddd0003', 'Instalacion de aire', 'Solicitud sintetica para ensayo', 'low', 'manual', 'closed')
ON CONFLICT (id) DO NOTHING;

INSERT INTO work_orders (id, tenant_id, customer_id, service_request_id, code, title, description, priority, commercial_status, operational_status, payment_status, assigned_user_id, scheduled_at, started_at, finished_at)
VALUES
  ('ffffffff-ffff-4fff-8fff-ffffffff0001', '11111111-1111-4111-8111-111111111111', 'dddddddd-dddd-4ddd-8ddd-dddddddd0001', 'eeeeeeee-eeee-4eee-8eee-eeeeeeee0001', 'OT-REH-0001', 'Reparacion de perdida', 'Orden sintetica', 'high', 'approved', 'in_progress', 'pending', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa0002', now() + interval '1 day', now(), NULL),
  ('ffffffff-ffff-4fff-8fff-ffffffff0002', '11111111-1111-4111-8111-111111111111', 'dddddddd-dddd-4ddd-8ddd-dddddddd0002', 'eeeeeeee-eeee-4eee-8eee-eeeeeeee0002', 'OT-REH-0002', 'Service de caldera', 'Orden sintetica', 'normal', 'approved', 'completed', 'paid', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa0002', now() - interval '3 days', now() - interval '3 days', now() - interval '2 days'),
  ('ffffffff-ffff-4fff-8fff-ffffffff0003', '22222222-2222-4222-8222-222222222222', 'dddddddd-dddd-4ddd-8ddd-dddddddd0003', 'eeeeeeee-eeee-4eee-8eee-eeeeeeee0003', 'OT-REH-0003', 'Instalacion split', 'Orden sintetica', 'low', 'draft', 'pending', 'pending', NULL, NULL, NULL, NULL)
ON CONFLICT (id) DO NOTHING;

INSERT INTO quotes (id, tenant_id, customer_id, work_order_id, number, status, currency, subtotal, discount_total, tax_total, total, notes, valid_until, public_token)
VALUES
  ('99999999-9999-4999-8999-999999990001', '11111111-1111-4111-8111-111111111111', 'dddddddd-dddd-4ddd-8ddd-dddddddd0001', 'ffffffff-ffff-4fff-8fff-ffffffff0001', 'PR-REH-0001', 'approved', 'ARS', 100000.00, 5000.00, 19950.00, 114950.00, 'Presupuesto sintetico', now() + interval '15 days', 'rehearsal-public-token-0001'),
  ('99999999-9999-4999-8999-999999990002', '22222222-2222-4222-8222-222222222222', 'dddddddd-dddd-4ddd-8ddd-dddddddd0003', 'ffffffff-ffff-4fff-8fff-ffffffff0003', 'PR-REH-0002', 'draft', 'ARS', 250000.00, 0.00, 52500.00, 302500.00, 'Presupuesto sintetico de otro tenant', now() + interval '15 days', 'rehearsal-public-token-0002')
ON CONFLICT (id) DO NOTHING;

INSERT INTO quote_items (id, tenant_id, quote_id, description, quantity, unit_price, discount_rate, tax_rate, line_total, sort_order)
VALUES
  ('88888888-8888-4888-8888-888888880001', '11111111-1111-4111-8111-111111111111', '99999999-9999-4999-8999-999999990001', 'Mano de obra', 2, 25000.00, 0, 21, 50000.00, 1),
  ('88888888-8888-4888-8888-888888880002', '11111111-1111-4111-8111-111111111111', '99999999-9999-4999-8999-999999990001', 'Materiales', 1, 50000.00, 10, 21, 45000.00, 2),
  ('88888888-8888-4888-8888-888888880003', '22222222-2222-4222-8222-222222222222', '99999999-9999-4999-8999-999999990002', 'Equipo split', 1, 250000.00, 0, 21, 250000.00, 1)
ON CONFLICT (id) DO NOTHING;

INSERT INTO payments (id, tenant_id, work_order_id, quote_id, amount, currency, method, status, paid_at, reference)
VALUES
  ('77777777-7777-4777-8777-777777770001', '11111111-1111-4111-8111-111111111111', 'ffffffff-ffff-4fff-8fff-ffffffff0002', '99999999-9999-4999-8999-999999990001', 114950.00, 'ARS', 'transfer', 'confirmed', now() - interval '2 days', 'REH-REF-0001'),
  ('77777777-7777-4777-8777-777777770002', '11111111-1111-4111-8111-111111111111', 'ffffffff-ffff-4fff-8fff-ffffffff0001', NULL, 20000.00, 'ARS', 'cash', 'pending', now(), NULL)
ON CONFLICT (id) DO NOTHING;

INSERT INTO appointments (id, tenant_id, work_order_id, technician_id, starts_at, ends_at, status, notes)
VALUES
  ('66666666-6666-4666-8666-666666660001', '11111111-1111-4111-8111-111111111111', 'ffffffff-ffff-4fff-8fff-ffffffff0001', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa0002', now() + interval '1 day', now() + interval '1 day 2 hours', 'scheduled', 'Turno sintetico')
ON CONFLICT (id) DO NOTHING;

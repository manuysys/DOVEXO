# DOVEXO — Segunda depuración y shortlist de campaña inicial (2026-11-28)

**Autor:** analista de prospección (subagente de solo lectura)
**Alcance:** revisar las 70 candidatas contactables del Sales Agent, verificar
evidencia pública, descartar falsos positivos y dejar una lista de 10–15 empresas
para la primera campaña comercial de DOVEXO.
**Modo:** lectura de SQLite en copia y de sitios públicos (GET). **No** se
modificó la base, el código ni la documentación de producto. **No** se envió
ningún mensaje, formulario ni llamada. Sin commit ni push.

**Artefactos generados**

| Archivo | Contenido |
|---|---|
| `sales-agent/docs/GO_TO_MARKET/DOVEXO_SHORTLIST_2026-11-28.md` | este informe |
| `sales-agent/backend/data/dovexo_shortlist_2026-11-28.csv` | lista final de 11 empresas (UTF-8 con BOM, CRLF) |

**Cambio registrado (revisión del tech lead, 2026-11-28):** en la primera versión
de este informe **Prof Instalaciones SRL** figuraba en la capa A con la etiqueta
`ICP probable` y una advertencia de tamaño. Por revisión del tech lead se
**reclasificó como `demasiado grande/marca`** y se retiró de la lista final: la
propia evidencia (40 años, ISO 9001, 350 proyectos, clientes Ford/Abbott/Hospital
Alemán, departamentos de oficina técnica, RRHH y administración) describe una
estructura corporativa que no encaja en el piloto inicial de DOVEXO. La lista
final queda en **11 empresas: 7 en capa A y 4 en capa B** (antes 12: 8 + 4). No se
agregó ninguna empresa de reemplazo. El detalle está en §7 y en el Anexo B.

Scripts de trabajo (temporales, fuera del repo): `C:\Windows\Temp\opencode\arvokta_analysis\`
(`q.py`, `a1_leads.py`, `a2_leads2.py`, `a3_state.py`, `a4_details.py`,
`a5_dump.py`, `a6_compact.py`, `a7_facts.py`, `a8_jobs.py`, `a9_dupes.py`,
`a10_phones.py`, `a11_osm.py`, `gen.py`, `clasif.py`). Las consultas SQL
relevantes están transcriptas en el Anexo A para que el análisis sea repetible
sin depender de esos archivos.

---

## 1. Método

1. **Copia de la base.** Se copiaron `arvokta.db`, `-wal` y `-shm` a un
   directorio temporal y se abrió en modo `ro` (`file:...?mode=ro`). La base
   original no se tocó; el WAL estaba activo al momento del corte, por eso se
   copió junto con el `.db`.
2. **Reconstrucción del embudo.** Se leyó el esquema (21 tablas), se reprodujo
   el criterio del generador (`app/tools/build_dovexo_targets.py`: empresas no
   rechazadas + rubro prioritario + al menos un contacto `phone|email|whatsapp`
   en estado `published|verified`, sin `do_not_contact` ni supresiones) y se
   verificó cada exclusión por SQL.
3. **Depuración de identidad.** Normalización de nombres (sin sufijos
   societarios, sin acentos), comparación difusa (`difflib`, ratio ≥ 0,86) sólo
   entre empresas de la misma provincia o con el mismo dominio, y cruce de
   teléfonos, emails y dominios entre las 417 empresas.
4. **Validación de fuente.** Para cada candidata se contrastó el rubro asignado
   contra el tag de OSM (`craft`, `shop`) y contra el contenido del sitio web
   guardado en `company_facts`/`company_sources`.
5. **Verificación en vivo.** Se abrieron 18 de los 31 sitios de las candidatas
   (12 respondieron, 6 fallaron). Para los nodos de OSM se consultó la API
   pública (`api.openstreetmap.org/api/0.6/node/{id}.json`) y se registró fecha
   y versión del nodo.
6. **Clasificación.** Cada una de las 70 recibió una etiqueta
   (`ICP probable`, `demasiado grande/marca`, `demasiado pequeña/no encaja`,
   `sin evidencia suficiente`, más `fuera de rubro` y `duplicado` como motivos
   específicos) y un motivo verificable. La tabla completa está en el Anexo B.

**Regla aplicada al tamaño:** `company_size_estimate` es `NULL` en las 417
empresas. No se estimó dotación por intuición: donde no hay evidencia se
escribió **"tamaño no verificado"**. Las únicas inferencias de tamaño se apoyan
en texto del propio sitio (departamentos, cantidad de clientes, cobertura,
oficinas).

---

## 2. Hallazgo 1 — Por qué hay 70 candidatas y 71 leads

**Los 71 leads son 71 empresas distintas con oportunidad DOVEXO (una por
empresa, `uq_leads_company_product`). Las 70 filas del CSV son el subconjunto
que cumple el criterio de contacto.**

Evidencia:

```sql
SELECT COUNT(*) total, COUNT(DISTINCT company_id) cias FROM leads;
-- 71 | 71  (product_id = 1 en los 71)

-- El lead que no está en el CSV:
SELECT l.id, c.name, l.compatibility_score, l.status,
       (SELECT COUNT(*) FROM contacts x
         WHERE x.company_id = c.id AND x.do_not_contact = 0
           AND x.contact_type IN ('phone','whatsapp','email')) AS contactables
FROM leads l JOIN companies c ON c.id = l.company_id
WHERE l.id NOT IN (<los 70 lead_id del CSV>);
-- id 2 | Servis Rosell | 43 | new | contactables = 0
```

- **El lead extra es el 2, "Servis Rosell"** (Darregueira, Buenos Aires,
  instalaciones eléctricas, score 43). Tiene **cero contactos** cargados: sus
  únicas fuentes son dos registros de OSM del mismo nodo
  (`node/4108811221`). El generador lo omitió por `omitted_no_contact`, así que
  existe como oportunidad pero **no es contactable** con los datos actuales.
- **No hay umbral de score.** El CSV incluye filas con score 45 (`Panozzo`,
  `Refrigeraciones Moroni`, `Bobinados de Motores`, `Winser`, `Electrónica
  Grasso`, `CS Electrónica`, `Electromecánica Angelino`). El único filtro es
  rubro + contacto publicado. El score sólo ordena.
- **"68 nuevos + 2 existentes" se confirma por `created_at`:** los leads **1
  (Prof Instalaciones)** y **3 (CV Refrigeración)** se crearon el 2026-11-27
  durante la prueba del bot (`outreach_messages` + `whatsapp_threads`), y los
  **68 restantes** (leads 4 a 71) se crearon en bloque el 2026-11-28
  20:24:14-15 por `build_dovexo_targets`. 2 + 68 = 70 filas del CSV. El lead 2
  quedó fuera por falta de contacto, de ahí 71 leads totales.

**Por qué 70 no equivale a 70 oportunidades calificadas**

1. **El filtro no es de ICP, es de "tiene un teléfono o un email publicado".**
   Ninguna condición evalúa si la empresa presta servicio de campo, si tiene
   equipo o si su tamaño encaja.
2. **La evidencia es desigual.** Sólo **24 de 70** tienen `last_enriched_at`
   (sitio leído); **39 de 70 no tienen web** y su ficha se apoya en un único
   nodo de OSM. **48 de 70 no tienen email**.
3. **El rubro se hereda del tag de OSM o de coincidencia de palabras del sitio**,
   no de una verificación de servicios. El resultado incluye fabricantes,
   distribuidores, cadenas de retail y talleres de herrería (§4).
4. **El contacto "publicado" no implica vigencia.** 19 jobs de enriquecimiento
   fallaron (404, DNS inexistente, 403) y 9 contactos telefónicos tienen formato
   inválido (§5).
5. **El score es heurístico y satura.** 23 de los 71 leads comparten score 50 y
   13 score 58: dentro de esos empates el orden es por `confidence` y por
   `company_id`, no por calidad comercial.

---

## 3. Hallazgo 2 — Duplicados

**Dentro de las 70 sí hay un duplicado real, no detectado al corte.**

| Evidencia | Detalle |
|---|---|
| Nombres | `Refrigeración Pastoriza` en **lead 45 (company 33, Polcos)** y **lead 46 (company 35, San Fernando del Valle de Catamarca)** |
| Nodo OSM | `node/12366362002` (2024-11-23, usuario `SPalferro`, changeset 159480794) y `node/12366379159` (2024-11-23, mismo usuario, changeset 159481135) |
| Prueba de identidad | **Ambos nodos declaran `contact:facebook = https://www.facebook.com/refrigeracionpastoriza`** |
| Teléfonos | Distintos (`+5493834332008` y `+543834009080`), direcciones distintas (Av. Presidente Castillo vs Av. Colón 1167) |

Conclusión: **es el mismo negocio** cargado dos veces (dos locales o dos nodos
del mismo comercio mapeados el mismo día). No hay evidencia de que sean dos
razones sociales. **Acción:** contactar una sola vez; unificar en la base es una
decisión del responsable del Sales Agent, no de este informe (no se modificó
nada).

**Resto de los controles: sin duplicados.**

| Control | Resultado |
|---|---|
| Mismo dominio normalizado entre las 417 | 0 pares |
| Mismo teléfono entre empresas distintas | 0 casos |
| Mismo email entre empresas distintas | 0 casos |
| Nombres normalizados idénticos en las 70 | 1 par (Pastoriza) |
| Similitud ≥ 0,86 + misma provincia en las 417 | 13 pares, **12 fuera de la lista objetivo** |

Los 12 pares fuera de la lista son ruido de calidad de datos de OSM, no
candidatas: `puerta` (333/334/335), `Matafuegos` (257/259/261), `Alfa Aberturas`
(310/315), `Kingvox` (267/269), `Tablero 2` (235/243), `Luis A. Cuadrado`
(43/44) y `Servicio Técnico SB` (358/360). Ninguno tiene lead DOVEXO. El caso
`MC Electrónica` (385) vs `CS Electrónica` (389) tiene ratio 0,929 pero son
nombres distintos: **no** es duplicado.

Aclaración de alcance: la base no tiene columna `possible_duplicate`. El
"sin duplicados" del corte se refiere al contador `search_runs.duplicates` (49
descartados sobre 466 hallazgos durante el descubrimiento), que **no** cubre
duplicados entre campañas ni similitud de nombres. Por eso el par Pastoriza pasó.

---

## 4. Hallazgo 3 — Rubros: 21 de las 70 están mal clasificadas o no son ICP

El rubro se asigna desde el tag de OSM (`craft`, `shop`) o por palabras del
sitio. Eso produce tres errores sistemáticos.

### 4.1 "Seguridad electrónica" captura matafuegos (5 casos)

`Matafuegos Zs - Carga Segura` (11), `Funes Matafuegos` (32), `Extinfuego` (42),
`Servimas Matafuegos` (50) —y en menor medida `Lacar` (18), que es fabricante de
material contra incendio—. OSM los etiqueta `shop=security` y de ahí heredan el
rubro. Son negocios de recarga y venta de matafuegos: **servicio real de campo
con mantenimiento recurrente, pero de otro rubro**. No están en `target_sectors`
de DOVEXO. Se descartan para esta campaña y quedan anotados como candidatos si
ARVOKTA decide abrir el rubro seguridad contra incendio.

### 4.2 "Automatización de portones" captura aberturas y herrería (4 casos)

`Eurolock` (22, fabrica puertas blindadas), `PVC Evolution` (35, ventanas de
PVC), `Aberturas y Herrerias Carlos` (43, herrería), `Attuale` (40,
`shop=doors` sin más datos). Ninguno automatiza portones. `HDB` (17) sí hace
automatización de portones y es el caso que el rubro pretendía capturar.

### 4.3 "Reparación de electrodomésticos" e "Instalaciones eléctricas" capturan
fabricantes, distribuidores y otros nichos

| Empresa | Rubro asignado | Actividad real (evidencia) |
|---|---|---|
| Peisa (7) | Refrigeración y climatización | Fabricante de calderas y calefacción (`peisa.com.ar`, "líder… 30 años") |
| Sigmatron (16) | Instalaciones eléctricas | Fabrica equipamiento electrónico para deportes desde 1982 |
| Garzón y CÍA (27) | Reparación de electrodomésticos | Distribuidor autorizado Atlas Copco (aire comprimido industrial) |
| Catamarca Frío (14) | Refrigeración y climatización | Distribuidor de repuestos e insumos, con e-commerce |
| Calviño / ncrefrigeración (15) | Refrigeración y climatización | "Repuestos, materiales y herramientas para refrigeración" |
| Lacar (18) | Seguridad electrónica | Fabricación y comercialización de material contra incendio |
| Eurolock (22) | Portones | Fabricación de puertas blindadas y antibala |
| Pizarro Climatización (21) | Refrigeración y climatización | Cadena retail con e-commerce y sucursales |
| Climastore (12) | Refrigeración y climatización | Retail multimarca con dos sucursales |
| A&T Computers (33) | Seguridad electrónica | Oficinas en AR/US/CO/ES, +3.000 cámaras |
| Bobinados de Motores (67) | Instalaciones eléctricas | Taller de bobinado (tag OSM `electrician`) |
| Gea / Panozzo (56/65) | Instalaciones eléctricas / HVAC | Electricidad y aire del automotor |

**Conteo final de las 70:** 11 `ICP probable`, 13 `demasiado grande/marca`,
9 `fuera de rubro`, 34 `sin evidencia suficiente`, 2 `demasiado pequeña/no
encaja`, 1 `duplicado`.

Nota: `Prof Instalaciones` (1) pasó de `ICP probable` a `demasiado grande/marca`
por revisión del tech lead (ver el aviso al inicio y §7).

---

## 5. Hallazgo 4 — Calidad de contacto: los "2 WhatsApp verificados" no resisten el control

Este punto es material para la campaña, porque el canal previsto es WhatsApp.
Los dos registros con `verification_status='verified'` pertenecen a empresas que
hoy están **fuera de la lista final**: Prof Instalaciones (retirada, ver §7) y CV
Refrigeración (sin evidencia suficiente). Es decir: **la campaña no tiene ningún
WhatsApp verificado**.

```sql
SELECT id, company_id, contact_type, original_value, verification_status,
       label, verified_at, created_at
FROM contacts WHERE verification_status = 'verified';
-- 6 | 8 | whatsapp | +542374629339 | verified | Confirmado manualmente | NULL | 2026-11-27 21:19:56
-- 7 | 5 | whatsapp | +543534084290 | verified | Confirmado manualmente | NULL | 2026-11-27 21:30:13
```

1. **Son números fijos.** `+54 237 462-9339` (Moreno, el mismo teléfono que OSM
   publica como `phone`) y `+54 353 408-4290` (Villa María, el `phone` del nodo
   `9466021356`). Ninguno tiene el `9` de los móviles argentinos.
2. **`verified_at` está vacío** en ambos: el sistema no registró una
   verificación con fecha.
3. **Los timestamps coinciden con la sesión del simulador** (21:19:56 y
   21:30:13), la misma noche en que se generaron `whatsapp_threads` de prueba
   (`+543510000000`, `+543510000001`, `+5493510000099`).
4. **No hay envío real detrás:** `outreach_messages` de los leads 1 y 3 tienen
   `status='approved'` y `sent_at = NULL`; los mensajes salientes de WhatsApp
   están en `status='simulated'`.

**Conclusión (hipótesis fuerte, no certeza):** los 2 "verificados" son un
artefacto de la prueba de consola y no una verificación humana independiente.
Para la campaña hay que tratarlos como **publicados, no verificados**. La
verificación real de WhatsApp requiere un teléfono con la app y no se hizo.

**Los 2 leads "replied" tampoco son respuestas reales.** Los leads 1 y 3 están
en `replied` porque se inyectaron mensajes entrantes
(`whatsapp_messages.direction='in'`, p. ej. "Hola, si, me interesa una demo de
DOVEXO") inmediatamente después de un envío simulado. No hubo envío
(`sent_at NULL`), así que no puede haber respuesta. **Estado de CRM
contaminado por simulación**: hay que normalizarlo antes de usarlos.

**Formatos de teléfono inválidos (9 contactos):** `Climastore`
`+180045856987` y `+5447770409` (0800/0810 mal parseados), `Eurolock`
`+1145860606`, `A&T` `+17863278213`, `+573124638066`, `+573504541414`,
`+34605280702` (extranjeros), `CS Electrónica` `+05493515392654`.

**Cobertura de canales en las 70:** 138 contactos teléfono/WhatsApp, 31 emails,
39 empresas sin web, 48 sin email, 0 empresas sin teléfono.

---

## 6. Verificación de sitios públicos (2026-11-28, sólo GET)

| # | Empresa | URL consultada | Resultado | Qué se confirmó |
|---|---|---|---|---|
| 1 | Prof Instalaciones | profinstalaciones.com.ar | 200 | Ingeniería eléctrica industrial, ISO 9001, BMS Schneider, 350 proyectos, clientes Ford/Abbott/Hospital Alemán, oficina comercial en Moreno (**retirada de la lista final, ver §7**) |
| 4 | Leonel Refrigeración | refrigeracionesleonel.com.ar | 200 | Instalaciones, mantenimiento preventivo, calderas, AA de equipos móviles, "técnicos instaladores matriculados" |
| 6 | LeoTV | serviceleotv.com.ar | 200 | Taller de TV/electrónica, consulta de orden de reparación, representación Samsung (noticias de 2015) |
| 7 | Peisa | peisa.com.ar | evidencia guardada | Fabricante; no se re-abrió |
| 8 | Zelarus | zelarus.com | 200 | Soporte IT, abonos, monitoreo, 40 clientes activos, 24 años |
| 9 | Milin | milin.com.ar | 200 | Instalador de AA/calefacción, Lomas de Zamora, desde 1982 |
| 10 | Maytech | may-tech-service.negocio.site | **404** | Sin sitio activo |
| 11 | Matafuegos ZS | cargasegura-zs.com | 200 | Venta, carga, recarga y reparación de matafuegos (rubro distinto) |
| 12 | Climastore | climastore.com.ar | evidencia guardada | Retail, dos sucursales |
| 13 | Siscom | siscom.com.ar | 200 | Integrador de telecomunicaciones desde 1990, servicio autorizado multimarcas, e-commerce |
| 14 | Catamarca Frío | catamarcafrio.com.ar | 200 | Distribuidor de repuestos (desde 1988), e-commerce, envíos |
| 15 | Calviño | ncrefrigeracion.com.ar | evidencia guardada | Distribuidor de repuestos |
| 16 | Sigmatron | sigmatron.com.ar | evidencia guardada | Fabricante |
| 17 | HDB | hdb-se.com.ar/servicios | 200 | 6 líneas de servicio, dirección y WhatsApp en el pie |
| 18 | Lacar | lacarincendio.com.ar | evidencia guardada | Fabricante |
| 19 | Marinozzi | marinozzi.com.ar | 200 | 2.000 clientes, 380 ciudades, central propia, monitoreo mayorista |
| 20 | Jumbo Comunicaciones | (sin web) | — | Sólo OSM `node/6250824785` (v4, 2024-04) |
| 21 | Pizarro | pizarroclimatizacion.com | evidencia guardada | Retail con sucursales |
| 22 | Eurolock | eurolock.com.ar | evidencia guardada | Fabricante de puertas blindadas |
| 23 | ST Máquinas Herramienta | asistencia-tecnica.com.ar | **DNS no resuelve** | Sin sitio |
| 24 | RRF Electricista | instagram.com/rrfelectricista | evidencia guardada | Perfil personal, 339 seguidores |
| 25 | Lazzarino | lazzarino.com.ar | **placeholder de hosting** | Sin información |
| 26 | JJC | jjc.com.ar | **DNS no resuelve** | Sin sitio |
| 27 | Garzón y Cía | garzonycia.com.ar | 200 | Distribuidor autorizado Atlas Copco; el propio sitio tiene el mailto roto (`info@garzonyciua.com`) |
| 28 | Alpha Clima | alphaclima.com.ar | **conexión rechazada** | Sin sitio |
| 30 | 099 Monitoreo | 099monitoreo.com.ar | 200 | 30 años, ISO 9001, CABA + 60 localidades de GBA |
| 31 | Keller Performance | keller-performance.negocio.site | **404** | Sin sitio |
| 32 | Funes Matafuegos | funesmatafuego.negocio.site | **404** | Sin sitio |
| 33 | A&T Computers | aytcomputers.com | evidencia guardada | Oficinas en AR/US/CO/ES |
| 35 | PVC Evolution | pvcevolution.com | evidencia guardada | Aberturas de PVC |
| 36 | Reyco | reyco.com.ar | 200 | Servicio oficial Fujifilm, laboratorio propio en San Martín |

Los 6 fallos coinciden con 6 de los 19 jobs `enrich_company` en `failed`
(company 347 → HTTP 404; 348 → DNS; 398 → DNS; 107 → 404; 288 → 404; 294 → 404).
Es decir: **el sistema ya sabía que esos sitios no existían** y aun así las
empresas quedaron en la lista, porque el generador no exige sitio activo.

Además, la consulta a la API de OSM confirmó que los datos de las candidatas sin
web son de 2023–2024 (`Jumbo` 2024-04, `Aguero` 2024-12, `ServiTuc` 2023-07,
`Pastoriza` 2024-11) y reveló un dato faltante: el nodo de **ServiTuc declara
dos teléfonos** (`+5493815039235; +5493815497655`) y la base sólo importó el
primero.

---

## 7. Lista final — 11 empresas para la primera campaña

Orden sugerido de contacto: primero la capa A (7 empresas con evidencia en sitio
propio), después la capa B (4 empresas que sólo tienen OSM/Facebook y requieren
verificación previa). **Ninguna de estas empresas fue contactada: es una
preselección documentada, no una lista de contactos verificados.**

### Capa A — evidencia verificada en sitio público

| # | Empresa | Rubro | Provincia / Localidad | Teléfonos | Email | Web |
|---|---|---|---|---|---|---|
| 1 | **Leonel Refrigeración** | Refrigeración y climatización | Río Negro / Cipolletti | +54 299 464-5066 (WA) | contacto@refrigeracionesleonel.com.ar | refrigeracionesleonel.com.ar |
| 2 | **HDB Servicios Eléctricos** | Instalaciones eléctricas | Córdoba / Arroyito | +54 3576 452-688; WA +54 3576 527-457 | hdb@hdb-se.com.ar; gerencia@hdb-se.com.ar | hdb-se.com.ar |
| 3 | **Reyco** | Serv. técnico B2B (Fujifilm) | Buenos Aires / San Martín | +54 11 6626-0952; WA +54 9 11 5400-3193 | ofuscado por Cloudflare en el sitio | reyco.com.ar |
| 4 | **LeoTV (Servicios Técnicos L. Hidalgo)** | Reparación de electrodomésticos | Buenos Aires / Tandil | +54 249 452-1111 | lrhmvm@hotmail.com.ar | serviceleotv.com.ar |
| 5 | **Zelarus** | Soporte informático | Santa Fe / Rosario | WA +54 9 341 561-9787 | no publica | zelarus.com |
| 6 | **Milin Instalaciones** | Refrigeración y climatización | Buenos Aires / Lomas de Zamora | +54 11 4292-2664; WA +54 9 11 5250-2773 | no visible en el sitio | milin.com.ar |
| 7 | **Siscom** | Serv. técnico autorizado / telecom | Santa Fe / Rosario | +54 341 440-9517; +54 9 341 640-2065; +54 9 341 653-5455 | info@siscom.com.ar; clientes@siscom.com.ar | siscom.com.ar |

### Capa B — sólo OSM/Facebook; verificar antes de contactar

| # | Empresa | Rubro | Provincia / Localidad | Teléfonos | Email | Web |
|---|---|---|---|---|---|---|
| 8 | **Jumbo Comunicaciones** | Reparación de radiocomunicaciones | Santa Fe / Rosario | +54 341 438-3878 | jumbocom@fibertel.com.ar | — (nodo OSM 2024-04) |
| 9 | **Refrigeración Pastoriza** | Refrigeración y climatización | Catamarca / Polcos | +54 9 383 433-2008 | — | facebook.com/refrigeracionpastoriza |
| 10 | **ServiTuc** | Instalación de aires acondicionados | Tucumán / S.M. de Tucumán | +54 9 381 503-9235 (+54 9 381 549-7655 sin importar) | — | — (nodo OSM 2023-07) |
| 11 | **Aguero Refrigeración** | Refrigeración / línea blanca | Catamarca / S.F. del V. de Catamarca | +54 383 443-1110 (fijo) | — | — (nodo OSM 2024-12) |

### Detalle por empresa

**1. Leonel Refrigeración — ICP probable (capa A, mejor candidata)**
Evidencia: sitio propio con páginas de instalaciones, mantenimiento preventivo,
diagnóstico/reparación, AA de equipos móviles y calderas; declara "técnicos
instaladores matriculados con más de 5 años". Fuentes:
`openstreetmap.org/node/8463927279` + 5 páginas del sitio.
Motivo: servicio de campo con equipo, en ciudad intermedia, con contacto web y
OSM coherentes y WhatsApp móvil publicado.
Riesgos: dotación no verificada; sin email corporativo (usa gmail vía sitio);
los "abonos de mantenimiento" que ofrece son exactamente el dolor que DOVEXO
ordena, pero también pueden estar cubiertos por una planilla.

**2. HDB Servicios Eléctricos — ICP probable (capa A)**
Evidencia: sitio con seis líneas (electricidad domiciliaria, alarmas, CCTV,
puesta a tierra, cableado estructurado, automatización de portones y control de
acceso), dirección, teléfono, email y WhatsApp en el pie.
Motivo: es la combinación de rubros que DOVEXO ordena (visitas, presupuestos,
órdenes) en una empresa chica de interior.
Riesgos: dos dominios de email (`hdb-se.com.ar` y `hdbse.com.ar`): confirmar la
casilla antes de escribir; representa marcas (AVIATEL, TELCOMA), lo que puede
sesgar su proceso de venta.

**3. Reyco — ICP probable (capa A)**
Evidencia: "Servicio Técnico Oficial Fujifilm Argentina Paraguay Uruguay",
laboratorio propio en San Martín, repuestos originales, 20+ años, único centro
autorizado. Fuentes: `node/2880305130` + reyco.com.ar.
Motivo: volumen de órdenes de reparación por equipo, con repuestos y logística.
Riesgos: email ofuscado por Cloudflare (no se pudo extraer); nicho acotado a
equipos Fujifilm; puede depender de un sistema del fabricante.

**4. LeoTV — ICP probable (capa A)**
Evidencia: taller de TV/monitores, consulta pública de estado de reparación por
número de orden, representación Samsung de línea blanca y celulares.
Motivo: el flujo de "orden de reparación consultable" es el caso de uso central
de DOVEXO.
Riesgos: el sitio no se actualiza desde 2015; email personal (`hotmail`); puede
estar inactivo o semi-retirado. Verificar por teléfono antes de invertir tiempo.

**5. Zelarus — ICP probable (capa A)**
Evidencia: soporte IT con abonos, mantenimiento preventivo/correctivo de
servidores, monitoreo de redes, ciberseguridad; 40 clientes activos declarados;
desde 2002 en Rosario.
Motivo: servicio recurrente con visitas y abonos; empresa con equipo.
Riesgos: no publica email (sólo WhatsApp/formulario); perfil más remoto (MSP)
que de campo; perfil técnico que podría construir su propia herramienta.

**6. Milin Instalaciones — ICP probable (capa A)**
Evidencia: instalación de AA central/VRF, calefacción, bombas, climatizadores;
sección "Instaladores"; balance térmico; Lomas de Zamora desde 1982.
Motivo: instalador con obra y mantenimiento, contacto directo y WhatsApp.
Riesgos: perfil instalador-distribuidor de marcas (Peisa, Rehau), más cerca del
distribuidor que del service puro; sitio antiguo; email no visible.

**7. Siscom — ICP probable (capa A)**
Evidencia: integrador de telecomunicaciones desde 1990, servicio técnico
autorizado multimarcas de celulares, venta de radios Motorola/Hytera/Yaesu.
Motivo: servicio autorizado con volumen de reparaciones y clientes empresariales.
Riesgos: híbrido integrador + e-commerce: puede necesitar ERP antes que CRM de
servicio; compite por atención entre proyectos y taller.

**8. Jumbo Comunicaciones — ICP probable (capa B)**
Evidencia OSM: `craft=electronics_repair`, descripción "Reparaciones de equipos
de radiocomunicacion VHF UHF", teléfono y email publicados, nodo v4 de 2024-04.
Motivo: servicio técnico de nicho con contacto directo.
Riesgos: sin web ni segunda fuente; email de ISP (`fibertel`); datos de 2024.

**9. Refrigeración Pastoriza — ICP probable (capa B, unificar con lead 46)**
Evidencia OSM: `craft=hvac` + `shop=hvac`, horarios y móvil; página de Facebook.
Motivo: refrigeración con local y horarios declarados; móvil apto WhatsApp.
Riesgos: duplicado con el lead 46 (misma página de Facebook); sin web ni email;
verificar vigencia del teléfono.

**10. ServiTuc — ICP probable (capa B)**
Evidencia OSM: "Instalación de aires acondicionados", `craft=hvac`, dos
teléfonos, local en Libertad 838, SMT.
Motivo: instalador de AA con local.
Riesgos: nodo de 2023-07; sin web ni email; el segundo teléfono del nodo no está
en la ficha (completar).

**11. Aguero Refrigeración — ICP probable (capa B)**
Evidencia OSM: `craft=hvac`, descripción "reparacion heladeras, lavarropas".
Motivo: reparación de línea blanca y refrigeración, servicio de campo.
Riesgos: sólo teléfono fijo (sin formato móvil → no sirve para WhatsApp), sin
web ni email; tamaño mínimo presumible pero **no verificado**.

### Retirada de la primera campaña

**Prof Instalaciones SRL (lead 1) — `demasiado grande/marca` (revisión del tech lead)**

Evidencia que sostiene la reclasificación (`profinstalaciones.com.ar`, consultado
el 2026-11-28):

- "Más de 40 años en el mercado" y certificación **ISO 9001:2015** (IRAM/IQNET)
  con certificado PDF publicado.
- **"Más de 350 proyectos"** en industria farmacéutica, salud, automotriz e
  infraestructura corporativa, con casos publicados de **Ford Argentina**
  (planta Pacheco), **Laboratorios Abbott**, **Hospital Alemán**, **Catalent** y
  **Richmond**.
- **Partner certificado EcoXpert de Schneider Electric** y taller propio de
  350 m².
- Estructura declarada: **oficina técnica, oficina de controles, servicio de
  mantenimiento, RRHH y administración**, más oficina comercial en el Polo
  Empresarial K41 (Moreno).

Es una empresa de ingeniería con organización por áreas, clientes corporativos y
proceso de compras formal: no es el "servicio técnico independiente con equipo de
3 a 20 técnicos" del ICP del piloto. Se retira para no gastar la primera campaña
en un ciclo de venta corporativo.

**No se descarta como cuenta a futuro.** Queda en seguimiento: si el piloto
funciona con empresas chicas y aparece un caso de instalador eléctrico grande,
Prof es el primer nombre de la lista. Antes de cualquier movimiento hay que
normalizar su estado de CRM (lead `replied` por simulación) y bajar a
"publicado" el WhatsApp marcado `verified`, que es un número fijo.

### Descartadas notables (y por qué)

| Empresa | Motivo |
|---|---|
| Prof Instalaciones (1) | Retirada de la primera campaña: 40 años, ISO 9001, 350 proyectos, clientes corporativos y organización por áreas → `demasiado grande/marca` (queda en seguimiento) |
| Peisa (7) | Fabricante de calderas; es marca, no servicio |
| Marinozzi (19) | 2.000 clientes, 380 ciudades, monitoreo mayorista |
| 099 Monitoreo (30) | 30 años, ISO 9001, CABA + 60 localidades |
| Climastore (12) / Pizarro (21) | Cadenas retail con e-commerce |
| Catamarca Frío (14) / Calviño (15) | Distribuidores de repuestos |
| Sigmatron (16) / Lacar (18) / Eurolock (22) | Fabricantes |
| Garzón y Cía (27) | Distribuidor autorizado Atlas Copco |
| A&T Computers (33) | Oficinas en 4 países, +3.000 cámaras |
| Matafuegos ZS (11), Funes (32), Extinfuego (42), Servimas (50) | Rubro mal asignado: matafuegos, no seguridad electrónica |
| PVC Evolution (35), Aberturas y Herrerías (43), Attuale (40) | Rubro mal asignado: aberturas, no portones |
| Maytech (10), ST Máquinas Herramienta (23), JJC (26), Lazzarino (25), Alpha Clima (28), Keller (31) | Sitio 404 / DNS inexistente / placeholder / conexión rechazada |
| Reparación y Servicio Técnico (5), RRF Electricista (24) | Taller de consolas / electricista individual; sin equipo |
| CV Refrigeración (3) | Sólo OSM con fijo; estado CRM contaminado |

---

## 8. Limitaciones

1. **No se llamó ni se escribió a nadie.** No se verificó que los teléfonos
   contesten, que los emails existan ni que los WhatsApp tengan cuenta activa.
   Todo lo que figura como "verificado" es verificación de **publicación**, no
   de recepción.
2. **`company_size_estimate` está vacío en las 417 empresas.** Toda afirmación
   de tamaño es inferencia desde texto del sitio o "tamaño no verificado".
3. **13 de los 31 sitios no se re-abrieron hoy:** se clasificaron con la
   evidencia guardada por el enriquecimiento del 2026-11-28. Si alguno cambió en
   las últimas horas, este informe no lo refleja.
4. **El corte es del 2026-11-28.** La base sigue viva: hay 76 jobs de
   enriquecimiento (57 completados, 19 fallidos) y `last_enriched_at` distinto
   según el momento de la copia.
5. **La clasificación ICP es juicio profesional sobre evidencia pública**, no un
   dato del sistema. Las 11 incluidas son "ICP probable"; ninguna está validada
   por una conversación, y la lista es **preselección, no contactos verificados**.
6. **Cobertura geográfica desigual:** 34 de las 70 quedaron en "sin evidencia
   suficiente" porque su única fuente es un nodo de OSM sin sitio. Eso no prueba
   que no sirvan: prueba que **no se puede afirmar nada** con esos datos.
7. **Sesgo de fuente:** OSM sobrerrepresenta comercios con local a la calle y
   subrepresenta empresas que solo tienen Instagram/Facebook o boca a boca.

---

## 9. Próximos pasos sugeridos

1. **Normalizar el lead 1 (Prof) y el 3 (CV Refrigeración)** (estado `replied`
   espurio) y **bajar a "publicado"** los 2 contactos WhatsApp marcados
   `verified`. Son cambios de base: los decide el responsable del Sales Agent, no
   este informe.
2. **Unificar el duplicado Pastoriza** (leads 45 y 46) antes de cargar campaña.
3. **Completar el teléfono faltante de ServiTuc** y corregir los 9 teléfonos con
   formato inválido; agregar al generador un filtro de formato E.164.
4. **Agregar al generador un filtro de evidencia**: excluir candidatas cuyo
   dominio no resuelve o devuelve 404 (6 casos ya detectados por los jobs).
5. **Capa B:** antes de contactar, verificar los 4 casos con una llamada o
   mensaje manual autorizado y registrar la evidencia.
6. **Arrancar la campaña por la capa A** (7 empresas), con un mensaje por
   WhatsApp donde hay móvil publicado y email donde no. Medir respuesta antes de
   escalar al resto del dataset y dejar a Prof Instalaciones como cuenta de
   seguimiento, no de primera ola.
7. **Revisar el rubro de origen** (OSM `shop=security` → matafuegos) para no
   volver a incorporar falsos positivos en las próximas campañas.

---

## Anexo A — Consultas reproducibles

```sql
-- 1. Tamaño del embudo
SELECT COUNT(*) FROM leads;                                  -- 71
SELECT status, COUNT(*) FROM leads GROUP BY status;           -- new 69, replied 2
SELECT COUNT(*) FROM companies;                               -- 417
SELECT COUNT(*), COUNT(DISTINCT company_id) FROM company_sectors; -- 421 / 417

-- 2. Lead fuera del CSV (falta de contacto)
SELECT l.id, c.name, l.compatibility_score,
       (SELECT COUNT(*) FROM contacts x WHERE x.company_id=c.id
          AND x.do_not_contact=0
          AND x.contact_type IN ('phone','whatsapp','email')) contactables
FROM leads l JOIN companies c ON c.id=l.company_id
WHERE l.id NOT IN (<70 ids>);

-- 3. Existencia y antigüedad de los leads
SELECT substr(l.created_at,1,10) d, COUNT(*) FROM leads l GROUP BY d;
-- 2026-11-27: 3 (leads 1-3, prueba de bot) | 2026-11-28: 68 (leads 4-71)

-- 4. Duplicados
SELECT normalized_domain, COUNT(*) FROM companies
 WHERE normalized_domain IS NOT NULL AND normalized_domain<>''
 GROUP BY 1 HAVING COUNT(*)>1;                                -- 0 filas
SELECT normalized_value, COUNT(DISTINCT company_id) FROM contacts
 WHERE contact_type IN ('phone','whatsapp') GROUP BY 1 HAVING COUNT(DISTINCT company_id)>1; -- 0
SELECT lower(normalized_value), COUNT(DISTINCT company_id) FROM contacts
 WHERE contact_type='email' GROUP BY 1 HAVING COUNT(DISTINCT company_id)>1;                -- 0

-- 5. Contactos "verificados" y su origen
SELECT id, company_id, contact_type, normalized_value, verification_status, verified_at, created_at
FROM contacts WHERE verification_status='verified';

-- 6. Mensajes: ¿hubo envío real?
SELECT id, lead_id, channel, status, sent_at FROM outreach_messages;
SELECT id, thread_id, direction, status, substr(body,1,40) FROM whatsapp_messages;

-- 7. Jobs de enriquecimiento fallidos (por qué no hay evidencia)
SELECT id, json_extract(payload,'$.company_id') cid, error_message
FROM jobs WHERE job_type='enrich_company' AND status='failed';

-- 8. Cobertura de contacto de las 70
SELECT c.contact_type, c.verification_status, COUNT(*)
FROM contacts c WHERE c.company_id IN (<70 company_id>)
GROUP BY 1,2;
```

Parámetros del corte: 417 empresas, 421 asignaciones sectoriales, 71 leads
(69 `new`, 2 `replied`), 70 filas en el CSV, 24 de 70 enriquecidas, 76 jobs de
enriquecimiento (57 `completed`, 19 `failed`), 0 supresiones.

---

## Anexo B — Clasificación de las 70 candidatas

Nota: los 70 son las filas del CSV `dovexo_targets_2026-11-28.csv`. El lead 2
(Servis Rosell) no aparece porque no tiene contacto.

| lead | empresa | rubro asignado | provincia/localidad | web | teléfono(s) | email | clasificación ICP | score | motivo |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Prof Instalaciones SRL | Instalaciones eléctricas | Buenos Aires | https://www.profinstalaciones.com.ar/ | +542374629339; +5491133546107; +5491166022832 | prof@profinstalaciones.com.ar; comercial@profinstalaciones.com.ar | demasiado grande/marca | 81 | Retirada de la primera campaña por revisión del tech lead: 40 años, ISO 9001, 350 proyectos, clientes Ford/Abbott/Hospital Alemán y organización por áreas (oficina técnica, RRHH, administración) → estructura corporativa, fuera del ICP del piloto. Queda en seguimiento. |
| 3 | CV Refrigeración | Refrigeración y climatización | Córdoba | — | +543534084290 | — | sin evidencia suficiente | 50 | CV Refrigeracion (Cordoba): solo OSM con un telefono fijo; sin web ni descripcion. Ademas el lead figura 'replied' por una simulacion, no por una respuesta real. |
| 4 | Leonel Refrigeración | Refrigeración y climatización | Río Negro/Cipolletti | https://refrigeracionesleonel.com.ar/ | +542994645066 | contacto@refrigeracionesleonel.com.ar | ICP probable | 75 | Refrigeración/AA en Cipolletti (RN). Sitio verificado con instalaciones, mantenimiento preventivo, calderas y equipo técnico propio. |
| 5 | Reparacion y Servicio Tecnico | Reparación de electrodomésticos | Ciudad Autónoma de Buenos Aires/Ciudad Autónoma de Buenos Aires | http://budaservice.wix.com/bs | +541132218170 | budaservices@gmail.com | demasiado pequeña/no encaja | 75 | Sitio 404 (job 136) y sólo OSM. Descripción: reparación de consolas de videojuegos; sin servicio de campo ni equipo. |
| 6 | LeoTV | Reparación de electrodomésticos | Buenos Aires/Tandil | http://www.serviceleotv.com.ar | +542494521111 | lrhmvm@hotmail.com.ar | ICP probable | 75 | Taller de electrónica y TV en Tandil, representante Samsung de línea blanca y celulares. Sitio activo, sin actualizaciones desde 2015. |
| 7 | Peisa | Refrigeración y climatización | Ciudad Autónoma de Buenos Aires/Ciudad Autónoma de Buenos Aires | https://www.peisa.com.ar/ | +548102227378; +5491135116785; +5491141075200 | obras@peisa.com.ar; club@peisa.com.ar; info@peisa.com.ar | demasiado grande/marca | 73 | PEISA es fabricante de calderas/calefacción (marca). No es empresa de servicios técnicos. |
| 8 | Zelarus | Reparación de electrodomésticos; Soporte informático | Santa Fe/Rosario | https://zelarus.com/ | +543415619787; +5493415619787 | — | ICP probable | 73 | Soporte informático con abonos y mantenimiento de servidores en Rosario; 40 clientes activos declarados. Sitio verificado. |
| 9 | Milin | Refrigeración y climatización | Buenos Aires | http://www.milin.com.ar/ | +541142922664; +541152502773 | — | ICP probable | 66 | Milin Instalaciones (Lomas de Zamora): instalador de AA/calefacción desde 1982, balance térmico, obra y planos. Sitio verificado. |
| 10 | Maytech-Service | Reparación de electrodomésticos | La Rioja/Anguinán | https://may-tech-service.negocio.site/ | +543825538505 | — | sin evidencia suficiente | 66 | Sitio 404 (job 51) y sólo OSM: un teléfono fijo, sin descripción de servicios ni web activa. |
| 11 | Matafuegos Zs - Carga Segura | Seguridad electrónica | Santa Fe/Rosario | https://www.cargasegura-zs.com/ | +543414340184 | cargasegurazs@hotmail.com | fuera de rubro | 66 | Vende y recarga matafuegos (no seguridad electrónica). Servicio real de 40 años, pero el rubro asignado es incorrecto. |
| 12 | Climastore | Refrigeración y climatización | Ciudad Autónoma de Buenos Aires/Ciudad Autónoma de Buenos Aires | https://www.climastore.com.ar | +180045856987; +5447770409; +541166390080 | info@climastore.com.ar | demasiado grande/marca | 60 | Retail multimarca de climatización con e-commerce y dos sucursales (Palermo y Martínez). |
| 13 | Siscom | Reparación de electrodomésticos | Santa Fe/Rosario | http://www.siscom.com.ar/ | +543414409517; +5493416402065; +5493416535455 | info@siscom.com.ar; clientes@siscom.com.ar | ICP probable | 60 | SISCOM (Rosario): servicio técnico autorizado multimarcas de celulares y radios, integrador desde 1990. Sitio verificado. |
| 14 | Catamarca Frío | Refrigeración y climatización | Catamarca/San Fernando del Valle de Catamarca | https://catamarcafrio.com.ar/ | +543834436499; +543834577055 | catamarcafrio@gmail.com | demasiado grande/marca | 60 | Distribuidor de repuestos e insumos de refrigeración con e-commerce y catálogo; no presta servicio de campo. |
| 15 | Calviño Refrigeración | Refrigeración y climatización | Santa Fe | https://ncrefrigeracion.com.ar/ | +543417252307; +543415858323; +543413574590 | ventas@ncrefrigeracion.com.ar | demasiado grande/marca | 60 | ncrefrigeracion.com.ar: repuestos, materiales y herramientas para refrigeración (distribuidor). Nombre comercial distinto al de la ficha. |
| 16 | Sigmatron | Instalaciones eléctricas | Ciudad Autónoma de Buenos Aires/Ciudad Autónoma de Buenos Aires | https://www.sigmatron.com.ar/ | +5491120688896 | info@sigmatron.com.ar | demasiado grande/marca | 60 | Sigmatron fabrica equipamiento electrónico deportivo desde 1982; el tag OSM 'electrician' no refleja su actividad. |
| 17 | HDB servicios Eléctricos | Instalaciones eléctricas | Córdoba/Arroyito | https://hdb-se.com.ar/ | +543576452688; +543576527457; +5493576446412 | hdb@hdbse.com.ar; hdb@hdb-se.com.ar; gerencia@hdb-se.com.ar | ICP probable | 60 | HDB Servicios Eléctricos (Arroyito, Córdoba): electricidad, alarmas, CCTV, puesta a tierra, cableado y automatización de portones. Sitio verificado con servicios y contacto. |
| 18 | Lacar | Seguridad electrónica | Buenos Aires/Villa Maipú | https://www.lacarincendio.com.ar/ | +5491166355403; +541147558300; +541166355403 | ventas@lacarincendio.com.ar; sergioadriangil@gmail.com; info@lacarincendio.com.ar | demasiado grande/marca | 60 | Lacar Incendio: fabricación y comercialización de productos contra incendio. |
| 19 | Marinozzi Sistemas de Seguridad | Seguridad electrónica | Santa Fe/Rafaela | https://marinozzi.com.ar/ | +543492430106; +5493492276344 | ventas@marinozzi.com.ar | demasiado grande/marca | 60 | Marinozzi (Rafaela): 2.000 clientes, cobertura en 380 ciudades, central de monitoreo propia y monitoreo mayorista. |
| 20 | Jumbo Comunicaciones | Reparación de electrodomésticos | Santa Fe/Rosario | — | +543414383878 | jumbocom@fibertel.com.ar | ICP probable | 60 | Jumbo Comunicaciones (Rosario): reparación de equipos de radiocomunicación VHF/UHF. Sólo OSM (teléfono + email), sin web. |
| 21 | Pizarro Climatización | Refrigeración y climatización | Catamarca/San Fernando del Valle de Catamarca | https://pizarroclimatizacion.com/ | +543816503524; +543816503525; +543814695546; +543815113201; +543812345591; +543813196512 | — | demasiado grande/marca | 58 | Cadena de climatización con e-commerce, tienda online y sucursales en varias provincias. |
| 22 | Eurolock | Automatización de portones y accesos | Ciudad Autónoma de Buenos Aires/Ciudad Autónoma de Buenos Aires | https://eurolock.com.ar/ | +5491165116191; +541145860606; +1145860606 | — | demasiado grande/marca | 58 | Eurolock / Aberturas Alta Seguridad: fabrica puertas blindadas y antibala. Rubro de portones mal asignado. |
| 23 | Servicio Técnico de Máquinas Herramienta | Reparación de electrodomésticos | Ciudad Autónoma de Buenos Aires/Ciudad Autónoma de Buenos Aires | https://asistencia-tecnica.com.ar/ | +541145519128 | — | sin evidencia suficiente | 58 | El dominio asistencia-tecnica.com.ar no resuelve (job 137). El perfil (CNC/electrónica industrial) sería interesante, pero no hay evidencia verificable. |
| 24 | RRF Electricista | Instalaciones eléctricas | Buenos Aires/Villa Gesell | https://www.instagram.com/rrfelectricista/ | +5492255601202 | — | demasiado pequeña/no encaja | 58 | Electricista individual en Villa Gesell; sólo Instagram (339 seguidores). Sin evidencia de equipo ni estructura. |
| 25 | Lazzarino Ingeniería | Seguridad electrónica | Santa Fe/Santa Fe | http://www.lazzarino.com.ar/ | +543424537729 | — | sin evidencia suficiente | 58 | lazzarino.com.ar muestra sólo la página por defecto del hosting; sin información de servicios. |
| 26 | JJC Servicio Técnico | Reparación de electrodomésticos | Córdoba/Salsipuedes | https://JJC.COM.AR | +543543493000 | — | sin evidencia suficiente | 58 | El dominio jjc.com.ar no resuelve (job 141); sólo un teléfono en OSM. |
| 27 | Garzón y CÍA | Reparación de electrodomésticos | Córdoba/Villa Los Aromos | https://garzonycia.com/ | +5493516160881; +5493512139111 | %20info@garzonyciua.com; info@garzonycia.com | demasiado grande/marca | 58 | Distribuidor autorizado Atlas Copco (aire comprimido industrial) con clientes corporativos. Rubro mal asignado; email del sitio con typo. |
| 28 | Alpha Clima Refrigeracion | Refrigeración y climatización | Córdoba | https://www.alphaclima.com.ar/ | +543534614014 | — | sin evidencia suficiente | 58 | alphaclima.com.ar no responde (conexión rechazada); sólo tags OSM y un teléfono. |
| 29 | ServiTuc – Instalación de aires acondicionados | Refrigeración y climatización | Tucumán/San Miguel de Tucumán | — | +5493815039235 | — | ICP probable | 58 | ServiTuc (San Miguel de Tucumán): instalación de aires acondicionados. Sólo OSM; el nodo declara dos teléfonos y el sistema importó uno. |
| 30 | 099 Monitoreo | Seguridad electrónica | Ciudad Autónoma de Buenos Aires | https://099monitoreo.com.ar/ | +541145248500; +548108880099; +541167937654; +541130198085 | — | demasiado grande/marca | 58 | 099 Monitoreo: 30 años, ISO 9001, 48 barrios de CABA + 60 localidades de GBA, app propia y estructura de marketing. |
| 31 | Keller Performance | Seguridad electrónica | Córdoba | https://keller-performance.negocio.site/ | +543534094232 | — | sin evidencia suficiente | 58 | keller-performance.negocio.site devuelve 404 (job 126); sólo OSM. |
| 32 | Funes Matafuegos | Seguridad electrónica | Santa Fe | https://funesmatafuego.negocio.site/ | +543414935954 | — | sin evidencia suficiente | 58 | funesmatafuego.negocio.site devuelve 404 (job 129); además el rubro (matafuegos) no es seguridad electrónica. |
| 33 | A&T Computers | Seguridad electrónica | Santa Fe | https://aytcomputers.com/ | +543414930848; +543415984564; +5493415761757; +5492615547415; +17863278213; +573124638066; +573504541414; +34605280702 | contacto@aytcomputers.com | demasiado grande/marca | 58 | A&T Computers: oficinas en Argentina, EE.UU., Colombia y España; +3.000 cámaras y monitoreo propio. Teléfonos extranjeros en la ficha. |
| 34 | Aguero Refrigeracion | Refrigeración y climatización | Catamarca | — | +543834431110 | — | ICP probable | 53 | Aguero Refrigeración (Catamarca): 'reparacion heladeras, lavarropas' según OSM. Sólo teléfono fijo, sin web. |
| 35 | PVC Evolution | Automatización de portones y accesos | Ciudad Autónoma de Buenos Aires | https://www.pvcevolution.com/ | +541147865846; +541123235873 | — | fuera de rubro | 53 | PVC Evolution: aberturas y ventanas de PVC (shop=doors). No es automatización de portones. |
| 36 | Servicio Técnico Computación - Reyco | Reparación de electrodomésticos; Soporte informático | Buenos Aires | https://www.reyco.com.ar | +541166260952; +5491154003193 | — | ICP probable | 53 | Reyco (San Martín, BA): servicio técnico oficial Fujifilm, laboratorio propio, repuestos originales y soporte en todo el país. Sitio verificado. |
| 37 | Monea Service Lavarropas | Reparación de electrodomésticos | Córdoba | — | +543534010017 | — | sin evidencia suficiente | 53 | Monea Service Lavarropas: sólo OSM, sin descripción, sin web. |
| 38 | Ahecal | Refrigeración y climatización | Buenos Aires/General San Martín | — | +541147552324 | ahecal@ssdnet.com.ar | sin evidencia suficiente | 52 | Ahecal: sólo OSM con teléfono y email; nombre opaco, sin evidencia de servicios. |
| 39 | COMERCIAL ELECTRONICA/COMETRONICA | Reparación de electrodomésticos | Mendoza/Ciudad de Mendoza | — | +542613837093 | comercialelectronicasrl@gmail.com | sin evidencia suficiente | 52 | COMETRONICA (Mendoza): sólo OSM, sin web ni descripción de servicios. |
| 40 | Attuale | Automatización de portones y accesos | Buenos Aires | — | +542323426854 | aberattuale@hotmail.com | fuera de rubro | 52 | Attuale: shop=doors según OSM, sin web ni descripción; no hay evidencia de automatización de portones. |
| 41 | Tecnicel Rosario | Reparación de electrodomésticos | Santa Fe | — | +543412126289 | tecnicel.rosario@gmail.com | sin evidencia suficiente | 52 | Tecnicel Rosario: sólo OSM, sin web ni descripción. |
| 42 | Extinfuego | Seguridad electrónica | Buenos Aires/Martinez | — | +541147665954 | — | fuera de rubro | 50 | Extinfuego: extinguidores (descripción OSM), no seguridad electrónica; sin web. |
| 43 | Aberturas y Herrerias Carlos | Automatización de portones y accesos | Ciudad Autónoma de Buenos Aires/Ciudad Autónoma de Buenos Aires | — | +541146026777 | — | fuera de rubro | 50 | Aberturas y Herrerías Carlos: puertas, ventanas, rejas y herrería (shop=doors). No es automatización de portones. |
| 44 | Refrigeración Industrial | Refrigeración y climatización | Buenos Aires/Munro | — | +541147605470 | — | sin evidencia suficiente | 50 | Refrigeración Industrial (Munro): nombre genérico, dos nodos OSM, sin web ni descripción. |
| 45 | Refrigeración Pastoriza | Refrigeración y climatización | Catamarca/Polcos | — | +5493834332008 | — | ICP probable | 50 | Refrigeración Pastoriza (Polcos, Catamarca): hvac. Sólo OSM + Facebook. Duplicado con la ficha 46 (misma página de Facebook): unificar antes de contactar. |
| 46 | Refrigeración Pastoriza | Refrigeración y climatización | Catamarca/San Fernando del Valle de Catamarca | — | +543834009080 | — | duplicado | 50 | Mismo negocio que la ficha 45 (misma página de Facebook, misma jornada de mapeo). No contactar por separado. |
| 47 | Brys | Refrigeración y climatización | Misiones/Posadas | — | +54376658289 | — | sin evidencia suficiente | 50 | Brys (Posadas): sólo OSM, sin web ni descripción. |
| 48 | Refrigeración Ariel | Refrigeración y climatización | Misiones/San Vicente | — | +543755272524 | — | sin evidencia suficiente | 50 | Refrigeración Ariel (San Vicente, Misiones): sólo OSM, sin web ni descripción. |
| 49 | Tomasino Termomecanica | Refrigeración y climatización | Ciudad Autónoma de Buenos Aires/Ciudad Autónoma de Buenos Aires | — | +541148620379 | — | sin evidencia suficiente | 50 | Tomasino Termomecánica: sólo un way de OSM con teléfono, sin web ni descripción. |
| 50 | Servimas Matafuegos | Seguridad electrónica | Santa Fe | — | +5493412678925 | — | fuera de rubro | 50 | Servimas Matafuegos: recarga de matafuegos y seguridad vial, no seguridad electrónica. |
| 51 | Serví Centro Malvinas | Reparación de electrodomésticos | Buenos Aires/Monte Grande | — | +541122520520 | — | sin evidencia suficiente | 50 | Serví Centro Malvinas (Monte Grande): sólo OSM, sin web ni descripción. |
| 52 | SI-TEC | Reparación de electrodomésticos | Santa Fe/Santa Fe | — | +543424792927 | — | sin evidencia suficiente | 50 | SI-TEC (Santa Fe): sólo OSM, sin web ni descripción. |
| 53 | FC Servicios Electrónicos | Reparación de electrodomésticos | Santa Fe/Rosario | — | +543413355525 | — | sin evidencia suficiente | 50 | FC Servicios Electrónicos (Rosario): sólo OSM, sin web ni descripción. |
| 54 | RGD Electrónica | Reparación de electrodomésticos; Soporte informático | Santa Fe | — | +543414931515 | — | sin evidencia suficiente | 50 | RGD Electrónica: sólo OSM ('Servicio Técnico. Venta de Accesorios'), sin web. |
| 55 | Machín | Refrigeración y climatización | Buenos Aires | — | +5491145917387 | — | sin evidencia suficiente | 50 | Machín: sólo OSM, sin web ni descripción. |
| 56 | Gea Electricidad del Automotor | Instalaciones eléctricas | Córdoba | — | +543534089075 | — | fuera de rubro | 50 | Gea Electricidad del Automotor: electricidad del automotor, nicho distinto al de DOVEXO; sólo OSM. |
| 57 | Electricista Matriculado | Instalaciones eléctricas | Córdoba | — | +543512079320 | — | sin evidencia suficiente | 50 | Electricista Matriculado: nombre genérico de OSM, sin web ni descripción. |
| 58 | El Paraguayo | Instalaciones eléctricas | Santa Fe | — | +543414932275 | — | sin evidencia suficiente | 50 | El Paraguayo: nombre opaco, sólo un way de OSM con teléfono. |
| 59 | Rodríguez Sistemas de Seguridad | Seguridad electrónica | Córdoba | — | +543534537938 | — | sin evidencia suficiente | 50 | Rodríguez Sistemas de Seguridad: dos nodos OSM, sin web ni descripción. |
| 60 | Rossi Televisión | Reparación de electrodomésticos | Buenos Aires | — | +541147980552 | — | sin evidencia suficiente | 50 | Rossi Televisión (BA): sólo OSM, sin web ni descripción. |
| 61 | E&G Technology | Reparación de electrodomésticos | Córdoba | — | +543547654709 | — | sin evidencia suficiente | 50 | E&G Technology (Córdoba): sólo OSM, sin web ni descripción. |
| 62 | MC Electrónica | Reparación de electrodomésticos | Córdoba | — | +543534016336 | — | sin evidencia suficiente | 50 | MC Electrónica (Córdoba): sólo OSM, sin web ni descripción. |
| 63 | Zona Tecno Andino | Reparación de electrodomésticos | Santa Fe | — | +543476593947 | — | sin evidencia suficiente | 50 | Zona Tecno Andino (Santa Fe): sólo OSM, sin web ni descripción. |
| 64 | A & C Soluciones | Instalaciones eléctricas | Buenos Aires | — | +541163823050 | ayc.solucionesya@gmail.com | sin evidencia suficiente | 47 | A & C Soluciones (BA): sólo OSM, sin web ni descripción. |
| 65 | Panozzo | Refrigeración y climatización | Entre Ríos | — | +5493456522004 | — | fuera de rubro | 45 | Panozzo: electricidad y aire acondicionado del automotor; nicho distinto; sólo OSM. |
| 66 | Refrigeraciones Moroni | Refrigeración y climatización | Córdoba | — | +5435374536012 | — | sin evidencia suficiente | 45 | Refrigeraciones Moroni (Córdoba): tres nodos OSM sin web ni descripción. |
| 67 | Bobinados de Motores | Instalaciones eléctricas | Buenos Aires | — | +541157810973 | — | fuera de rubro | 45 | Bobinados de Motores: taller de bobinado; el tag OSM 'electrician' no corresponde a instalaciones eléctricas. |
| 68 | Winser Seguridad Industrial | Seguridad electrónica | Córdoba | — | +543534251100 | — | sin evidencia suficiente | 45 | Winser Seguridad Industrial (Córdoba): sólo OSM, sin web ni descripción. |
| 69 | Electrónica Grasso | Reparación de electrodomésticos | Córdoba | — | +543534521366 | — | sin evidencia suficiente | 45 | Electrónica Grasso (Córdoba): sólo OSM, sin web ni descripción. |
| 70 | CS Electrónica | Reparación de electrodomésticos | Córdoba | — | +05493515392654 | — | sin evidencia suficiente | 45 | CS Electrónica (Córdoba): teléfono malformado (+05493515392654), sin web ni descripción. |
| 71 | Electromecánica Angelino | Reparación de electrodomésticos | Córdoba | — | +543584636036 | — | sin evidencia suficiente | 45 | Electromecánica Angelino (Córdoba): sólo OSM, sin web ni descripción. |

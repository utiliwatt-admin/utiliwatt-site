# UtiliWatt public website ⇄ backend API — v1.0 (locked frontend proposal)

Status: **v1.0, Dec 18, 2026: locked frontend proposal for Codex (Backend Lead) sign-off.** Every former open question now has a frontend position (§5), and the frontend codes to these defaults. Nothing is agreed until Codex signs off; Codex may rename or reshape anything. The frontend will code against whatever is agreed, through one adapter file, so changes stay cheap.

Scope rule (GG command, §1): the frontend never computes eligibility, incentives, sizing, recommendations or catalog facts. It renders what these endpoints return. Synthetic fixtures exist only for staging development and are blocked in production (§9).

---

## 1. Conventions

| Topic | Proposal |
|---|---|
| Base | `https://api.<agreed-host>/v1` (or same-origin `/api/v1` behind the site's host). Versioned in the path; breaking change = `/v2`. |
| Format | JSON, UTF-8. `Content-Type: application/json`. Times ISO 8601 with offset; dates `YYYY-MM-DD` in America/New_York. |
| Methods | **All customer-data requests are POST** (address text, coordinates, answers, contact) so nothing private lands in URLs, logs of query strings, referrers or analytics. GET only for public, cacheable data (catalog, programs). |
| CORS | Allow-list `https://utiliwatt.com`, `https://www.utiliwatt.com`, and the private staging origin. No credentials/cookies needed. |
| Session | `session_ref`: opaque random ≥128-bit token from `POST /sessions`. Contains no personal data. Kept by the browser in **sessionStorage only** (dies with the tab). Server-side idle expiry 24 h (proposal). |
| References | `property_ref`, `sizing_ref`, `reco_ref`: opaque, server-issued, bound to the session, same expiry. The frontend never sends raw property data back; it sends refs. |
| Errors | One shape everywhere: `{"error":{"code":"…","message":"customer-safe text","retryable":true,"fields":{"mobile":"…"}}}` |
| Status codes | 200 OK · 201 created · 202 accepted (async) · 400 malformed · 404 unknown/expired ref · 409 idempotency conflict · 410 session expired · 422 validation (with `fields`) · 429 rate limit (`Retry-After`) · 500 internal · 502/503/504 upstream or unavailable (`Retry-After` when known). |
| Timeouts (client) | address 4 s · reverse 6 s · incentives 6 s · sizing 10 s · recommendations 10 s · lead 12 s. |
| Retries (client) | Network error / 502 / 503 / 504 only. Address & read-only: 1 automatic retry after 600 ms, then customer-visible "Try again". Sizing / recommendations: 1 automatic retry. **Lead: never retried with a new key** — retries reuse the same `Idempotency-Key`; after one automatic retry the customer sees Retry / Call / Text / Email. 4xx are never retried automatically. |
| Idempotency | `Idempotency-Key: <uuid v4>` header on `POST /leads` (required) and `POST /sessions` (optional). Same key + same body within 24 h → same response (replay). Same key + different body → 409. |
| Data versions | Every computed response carries `data_version` (catalog / incentive dataset / engine). The frontend shows nothing past an entry's `expires_at`. |
| Rate limits | Server's choice; the frontend debounces address search (250 ms) and cancels stale requests (AbortController). |

## 2. Endpoints

### 2.1 `POST /sessions`
Request `{}` (optional `{"source":"home|city-<slug>","utm":{…}}` — utm_* only).
Response 201 `{"session_ref":"s_…","expires_at":"…"}`.

### 2.2 `POST /address/suggest`
Request `{"session_ref":"…","text":"95 Vernon St, Brockton","max":5}`
Response 200
```json
{"suggestions":[{"candidate_ref":"c_…","line1":"95 Vernon St","town":"Bridgewater","zip":"02324","precision":"address|street|town"}],
 "no_exact_match": false, "provider":"massgis|photon", "attribution":"Address suggestions: MassGIS, Commonwealth of Massachusetts"}
```
Rules wanted from the server (they are business logic, so they live with Codex): house-number and town matching, no wrong-street offers, MA-only, MassGIS first and Photon fallback.

### 2.3 `POST /address/reverse`
Request `{"session_ref":"…","lat":42.4184,"lon":-71.1062,"accuracy_m":35}`
Response 200 `{"candidates":[…same shape as suggestions…],"outside_ma":false}` · 404 `{"error":{"code":"NO_ADDRESS_HERE",…}}`.

### 2.4 `POST /address/confirm`
Request `{"session_ref":"…","candidate_ref":"c_…"}` **or** manual `{"session_ref":"…","manual":{"line1":"…","town":"…","zip":"…"}}`
Response 200
```json
{"property_ref":"p_…","display":"95 Vernon St, Bridgewater, MA 02324","town":"Bridgewater","zip":"02324",
 "utility":{"name":"National Grid","confidence":"verified|likely|unknown"},
 "match":"exact|street|manual_unverified"}
```

### 2.5 `POST /incentives/check`
Request `{"session_ref":"…","property_ref":"p_…"}`
Response 200
```json
{"status":"verified|pending|not_eligible|unknown","data_version":"inc-2026-12-18.1",
 "programs":[{"program_id":"csplus-ngrid","name":"ConnectedSolutions+","geography":"National Grid CS+ area","amount_text":"Up to $7,500 upfront + $300/kW",
   "basis":"performance, per summer","conditions":["…"],"deadline":{"type":"interconnection_start|enrollment","date":"YYYY-MM-DD"},   // internal register only: never rendered publicly (owner, Dec 18)
   "source_url":"https://…","verified_on":"2026-12-10","expires_at":"2027-01-01T00:00:00-05:00"}],
 "banner":null,"notes":["A website inquiry does not start interconnection or enrollment."]}
```
`pending` = show "verification pending", no figure. Held rates (Foxborough, Nantucket), unconfirmed Lynn dates and HEAT Loan claims are simply never returned until approved.

### 2.6 `GET /content/programs` (public)
The approved program table for homepage block 09, city pages and metadata, with `expires_at` per entry and `data_version`. Built into the static pages at build time **and** re-checked at runtime: an entry past `expires_at` is hidden client-side even if the page is stale.

### 2.7 `GET /catalog` (public)
The approved models for block 04 and the wizard: `model_id, brand, name, category (battery|inverter|battery+inverter), photo{src,alt,credit}, nominal_kwh, usable_kwh, continuous_kw{dc,ac}, warranty_text, also_needs[], existing_solar{ac_coupled,dc_coupled,notes}, spec_url (manufacturer domain only), catalog_version`. Brand set and order are data, not code.

### 2.8 `POST /sizing`
Request
```json
{"session_ref":"…","property_ref":"p_…",
 "loads":{"selected":["heating_cooling","refrigerator","well_pump","sump_pump","medical","lights","internet","garage_door","ev"],
          "details":{"heating":{"type":"gas_forced_air|oil|heat_pump|electric_baseboard|unknown"},"well_pump":{"hp":"unknown"},"ev":{"charge":"overnight_only"}}},
 "home":{"type":"single_family|condo|multi","panel_amps":"unknown","backup_hours":"overnight|1_day|2_3_days|unknown","priorities":["…"]},
 "solar":{"status":"existing|planned|none","kw_dc":null,"inverter":"unknown"}}
```
Response 200
```json
{"sizing_ref":"z_…","status":"ok|needs_input|professional_review","engine_version":"…",
 "kw":{"min":7.2,"max":9.6},"kwh_required":{"min":18,"max":27},
 "runtime_hours":{"no_solar":{"min":14,"max":22},"with_solar":{"min":20,"max":40,"basis":"…"}},
 "supported_loads":["…"],"conditional_loads":[{"load":"ev","reason":"…"}],
 "assumptions":["…"],"review_flags":["medical: independent emergency plan required"],"missing_inputs":[]}
```
`needs_input` → the wizard asks only for `missing_inputs`. `professional_review` → the wizard says so; no numbers invented. No AI sizing.

### 2.9 `POST /recommendations`
Request `{"session_ref":"…","sizing_ref":"z_…"}`
Response 200 `{"reco_ref":"r_…","options":[ up to 3 complete systems: {option_id, title, components:[{model_id,qty,role}], usable_kwh, continuous_kw_ac, runtime_hours{…}, solar_compat, warranty_limits, incentive_terms_ref, rationale, review_needs[]} ], "fewer_reason":null, "catalog_version":"…"}`. No prices.

### 2.10 `POST /leads` (Idempotency-Key required)
Request
```json
{"session_ref":"…","property_ref":"p_…","sizing_ref":"z_…","reco_ref":"r_…","selected_option_id":"…",
 "contact":{"first_name":"Ana","mobile":"(781) 555-0123","response_preference":"call|text|email","callback":"asap|morning|afternoon|evening"},
 "authorization":{"request_contact":true,"text_shown":"…","version":"REQ-1"},
 "consent_automated":{"granted":false,"text_shown":"…","version":"LE-8.3-v1"},
 "page":"/","attribution":{"utm_source":"…"}}
```
Responses: **201** `{"receipt_id":"L-…","accepted_at":"…","notification":"queued|sent|failed"}` only after the record is durably stored (read-back). **200** on idempotent replay (same receipt). 422 with `fields`. 409 key reuse with a different body. 503 with `Retry-After`. The frontend shows a receipt **only** on 201/200 with a `receipt_id`; `notification:"failed"` is shown as "Received — our team will follow up" (stored, notification pending), never as a failure; any non-2xx keeps the form filled with Retry / Call / Text / Email.

## 3. What the browser keeps (privacy boundary)
- sessionStorage (tab only): `session_ref`, current step, non-personal answers (load choices, home type, solar status), refs. **Never** name, phone, email, or coordinates.
- No personal data in URLs, localStorage, cookies or analytics. Address text is sent only in POST bodies.
- Explicit "Start over" clears the tab state after confirmation and requests a new session.

## 4. Fixtures and the production guard
- Synthetic fixtures live in `fixtures/` in the frontend repo (fictional addresses on fictional streets, `@example.invalid` emails, 555-01xx numbers), one file per endpoint and scenario (ok, pending, needs_input, review, fewer-than-3, 422, 429, 503, timeout, idempotent replay).
- The adapter has two modes, `live` and `fixture`. **The production build refuses to complete** if fixture mode is set or any fixture file is in the output, and at runtime fixture mode is disabled on `utiliwatt.com` / `www.utiliwatt.com` (it renders "service unavailable" instead of simulated success).
- Staging pages in fixture mode show a visible "STAGING · SYNTHETIC DATA" ribbon.

## 5. Frontend positions on the former open questions (Codex accepts or counter-proposes)
| # | Question | Frontend position (v1.0 default) | Who decides |
|---|---|---|---|
| 1 | Host and path | Same-origin `/api/v1` behind the site host, so no CORS and no third-party cookie. The adapter reads one base URL (`UW_API_BASE`), and production refuses to build without an https base. `api.utiliwatt.com/v1` works unchanged if Drayton prefers it. | Drayton (hosting), Codex |
| 2 | Session expiry; is `POST /sessions` needed | Keep `POST /sessions` as an explicit first call. Sessions expire after 24 h idle and are kept in page memory only, never in storage (§3). An expired ref returns `401 session_expired`, and the frontend opens a new session once and retries once. | Codex |
| 3 | Merge `address/confirm` + `incentives/check` | Keep them separate. Confirm returns the utility and territory the visitor sees and corrects; check runs only on a confirmed address. A combined call can follow in v1.1 as an optimisation, with the same response fields. | Codex |
| 4 | Enumerations | Use the identifiers the form sends today (`src/app.js`). **Loads:** `heating_cooling, refrigerator, well_pump, sump_pump, medical, lights, internet, garage_door, ev` (Dot's C_01 icons map 1:1). **Heating detail (step 2):** `gas_forced_air, gas_boiler, oil, heat_pump, electric_baseboard, unknown`. **Home heating (step 3):** `gas, oil, heat_pump, electric, unknown`. **Cooling:** `central, heat_pump, window, none, unknown`. **Panel:** `100, 150, 200, unknown`. **Large equipment (multi):** `range, dryer, water_heater, pool`. **Well:** `small, large, unknown`. **EV:** `overnight_only, full, unknown`. **Backup duration:** `overnight, 1_day, 2_3_days, unknown`. **Priority:** `essentials, most, whole, unknown`. **Home type:** `single_family, multi, condo, unknown`. **Solar:** `existing, planned, none`; **inverter:** `enphase, tesla, other, unknown`. **Response preference:** `call, text`. **Best time:** `asap, morning, afternoon, evening`. Unknown values return `422 field`. | Codex |
| 5 | Catalog photo hosting | Product photos are Dot-approved files served from the site's own `/assets/img`, never hotlinked. The catalog returns `photo_key` only (e.g. `brand-franklinwh`), so there are no external URLs and no click-outs, per the owner's Dec 18 directive. Licensing of manufacturer imagery stays with GG and Dot. | GG / Dot |
| 6 | Notification states; can `202` happen | The frontend issues a receipt only on a durable `201` (new) or `200` (idempotent replay). A `202` would render as "received, not yet confirmed: please call or text" with no reference number. Codex should avoid `202` in v1. Notification delivery state is server-side only and never shown to the visitor. | Codex |
| 7 | Staging base + fixture sync | Staging base is `UW_API_BASE` for the staging host. `fixtures/v1.json` is generated from Codex's contract-test examples (one source), and the build refuses fixtures in production (§4). Until Codex publishes examples, the frontend fixtures are the reference and are marked synthetic. | Codex |

### 5.1 Public-copy constraints on server-supplied text (owner, Dec 18)
- No year-end or other deadline is rendered publicly. `deadline` may exist in the data for GG's internal register; the frontend never displays it.
- No wording that frames battery rental or leasing negatively, in any field the frontend renders.
- No prices, ever. Figures come only from approved program records; held or pending towns return no figures.
- The catalog carries no outbound links that the frontend would render. Brand cards expand in place.

## 6. Existing reference
`backend/` in the pkg21/pkg22 source zip is an earlier prototype built on this side (Starlette + SQLite, 70 tests, uw.lead.v1). Under the new team structure it is **reference material for Codex only**; the frontend will not extend or deploy it.

## 10. GET /content/reviews (added Dec 19, v27, frontend ready)

Purpose: show real Google reviews automatically once the UtiliWatt Google Business Profile has them. The section stays
hidden while `total` is 0, on any error, or if `place_url` is not a Google link.

Response 200:
```json
{"source": "google", "place_url": "https://maps.app.goo.gl/…", "write_review_url": "https://g.page/r/…/review",
 "rating": 4.8, "total": 23, "fetched_at": "2026-12-19T12:00:00Z",
 "reviews": [{"author": "…", "rating": 5, "relative_time": "2 weeks ago", "text": "…"}]}
```
Backend notes (Codex):
- Source: Google Places API (Place Details: rating, user_ratings_total, reviews). Server-side key only; cache 6–24 h;
  never expose the key to the browser. Return reviews exactly as Google gives them, in Google's order, no filtering
  or editing (Google terms; and our rule: nothing typed by hand). Up to 5–6 reviews.
- Places API needs a Google Cloud billing account (free monthly credit, but billing must be enabled):
  MONEY DECISION FOR DRAYTON — do not enable without his OK.
- Until configured, return `{"source":"google","total":0,"reviews":[]}` (or 404): the site shows nothing.

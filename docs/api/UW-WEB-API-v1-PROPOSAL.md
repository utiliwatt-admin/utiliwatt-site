# UtiliWatt public website ⇄ backend API — v1 PROPOSAL

Status: **proposal from the frontend (Claude) for Codex (Backend Lead).** Nothing here is agreed until Codex signs off; Codex may rename or reshape anything. The frontend will code against whatever is agreed, through one adapter file, so changes stay cheap.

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

## 5. Open questions for Codex
1. Host and path (`api.utiliwatt.com/v1` vs same-origin `/api/v1`) — depends on Drayton's hosting decision.
2. Session expiry (24 h idle proposed) and whether `POST /sessions` is needed or the first call issues the ref.
3. Whether `address/confirm` and `incentives/check` merge into one call.
4. Exact enumerations for loads, heating types, backup duration, response preference, callback windows.
5. Catalog photo hosting (who serves the authentic product photos, and their licence).
6. Notification states and whether `202` (accepted, async store) can ever happen — the frontend treats only durable 201/200 as a receipt.
7. Staging base URL and how fixtures are kept in sync with your contract tests.

## 6. Existing reference
`backend/` in the pkg21/pkg22 source zip is an earlier prototype built on this side (Starlette + SQLite, 70 tests, uw.lead.v1). Under the new team structure it is **reference material for Codex only**; the frontend will not extend or deploy it.

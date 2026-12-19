# UtiliWatt — Minimum launch API (for Codex)

Dec 19, 2026. Owner decision (Drayton): put the new site live on the smallest backend that works, then build the rest (sizing, recommendations, panel, CRM, AI, app) in the planned order.

The frontend is ready for this now. It is built with `--flow=short`: five steps (address, what stays on, home details, solar, contact). There is no estimate screen. The request carries the homeowner's answers, and the team sizes the system at the site visit. Gate: `tools/short_check.py` (16/16 PASS).

All shapes are the ones already in `UW-WEB-API-v1-PROPOSAL.md`. Nothing here is new except `answers` on `/leads`.

## Endpoints required for the short flow

| # | Endpoint | Why the page needs it | Spec |
|---|---|---|---|
| 1 | `POST /sessions` | first call; also the "Try again" recovery probe | §2.1 |
| 2 | `POST /address/suggest` | address autocomplete | §2.2 |
| 3 | `POST /address/reverse` | "Use my location" button | §2.3 |
| 4 | `POST /address/confirm` | property_ref, town and utility | §2.4 |
| 5 | `POST /incentives/check` | the incentive result on step 1 | §2.5 |
| 6 | `GET /content/programs` | program status (unverified figures stay hidden without it) | §2.6 |
| 7 | `POST /leads` | the request; `answers` replaces sizing_ref/reco_ref/selected_option_id | §2.10 + below |

Not needed for the short flow: `/sizing`, `/recommendations`, `/catalog`. Optional: `/content/reviews` (§10), which stays hidden until it returns reviews.

## `POST /leads` in the short flow

```json
{"session_ref":"…","property_ref":"p_…",
 "answers":{"own":"yes|no|null",
            "loads":{"selected":["refrigerator","well_pump"],"details":{"well":{"hp":"1"}}},
            "home":{"type":"…","heat":"…","cool":"…","amps":"…","big":[],"hours":"…","prio":"…"},
            "solar":{"status":"existing","kw_dc":7.2}},
 "contact":{"first_name":"…","mobile":"(781) 555-0123","response_preference":"call|text","callback":"asap|morning|afternoon|evening"},
 "authorization":{"request_contact":true,"text_shown":"…","version":"REQ-1"},
 "consent_automated":{"granted":false,"text_shown":"…","version":"AUTO-1"},
 "page":"/"}
```

- `Idempotency-Key` is required, with the same rules as §1.
- Respond **201** `{"receipt_id","accepted_at","notification"}` only after the record is durably stored (read-back). The page shows a receipt only on 201/200 with a `receipt_id`.
- **Notification for launch:** email each stored request to the team inbox. Mark `notification: "sent"` only when the email provider accepted it. Otherwise use `"queued"`, and the page says the team notification is still on its way.
- `home` keys are exactly what the wizard collects today; store them as received. `own` ("Do you own this home?") tells the team whether the owner must approve; it is not a scoring input.

## Launch acceptance (what GG's double test should see)

1. Every endpoint above answers from production with CORS for `https://utiliwatt.com` only.
2. A real request sent from the site arrives in the team inbox, with the same receipt ID the page showed.
3. Repeating the same Idempotency-Key returns the same receipt and creates no duplicate.
4. If the API is down, the page shows the contact-only card. "Try again" recovers once `/sessions` answers.
5. No personal data in URLs or long-lived browser storage (§3).

## What I need back

- The production base URL (`UW_API_BASE`). I build with `UW_API_BASE=<url> python3 src/build.py production --cities=v2 --flow=short`.
- Confirmation of the `answers` field, or a counter-proposal.
- The date the seven endpoints are live in staging, so I can run the gates against them.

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

## Behind the form: the pipeline (owner, Dec 19)

The page stays thin. Everything below runs on the server, and the page shows the visitor only what they need.

### On `POST /address/confirm` (property enrichment)
- **Google Solar API** (already registered by the owner) is called with the confirmed address: roof imagery, existing panels, roof area, pitch and sun.
- Store the full result internally, for the team and the future AI review.
- Return to the page **only** `"roof": {"solar_detected": true}` when panels are detected. Omit `roof` otherwise. The page then pre-selects "Yes, I have solar" with the note "Aerial imagery suggests solar panels on this roof. Please confirm or change your answer." The visitor's answer always wins. Already built and gated (`short_check.py`).
- Check the Google Maps Platform terms for how long Solar API results may be stored, before you design the table.

### On `POST /leads` (after the record is durably stored)
1. Email to **info@utiliwatt.com** (Google Workspace), with the answers, the contact choices and the stored roof data.
2. Alert in the team **Telegram group** through a bot. GG created the group; the bot token is a server secret.
3. **Twilio** alert to each partner's phone. Voice calls work now. SMS needs carrier registration (A2P 10DLC), which needs the company documents. Until then, use a voice alert or Telegram only.
4. Later: the record goes into the CRM / control panel, when they exist.
- The page's `notification` field reports step 1 (email). Telegram and Twilio failures are logged and retried, never shown to the visitor.

### Third-party data ("trace" / people-data lookups): legal gate before use
The owner has an account with a people-data service that returns email, phone and other details from an address. Before it is wired in:
- **Contact only through what the visitor typed** in the form. The form's authorization covers the number they entered. It does not cover numbers or emails found by a lookup. Calling or texting those numbers can break US consent rules (TCPA), so counsel must confirm first.
- The **Privacy Policy** must say that we add data from third-party sources and from map/roof imagery to the request. Today's live policy text is kept verbatim by the build, so any change needs the owner and counsel.
- Never show looked-up personal data back on the page.
- Keep enrichment results out of URLs and browser storage (§3).

### Who does what

| Piece | Owner |
|---|---|
| Page: thin form, short flow, roof hint, consent text, contact-only fallback | Cláudio (done) |
| API, database, email, Telegram bot, Twilio, Solar API, enrichment jobs, retries | Codex |
| Accounts and keys (Workspace mailbox, Telegram bot, Twilio numbers and A2P registration, Google Cloud keys, trace service), handed to Codex as server secrets | GG |
| Consent and privacy wording review; Privacy Policy update with counsel | Dot drafts, Drayton approves with counsel |
| AI review of the combined data (later phase) | Codex builds; team to be decided by Drayton |

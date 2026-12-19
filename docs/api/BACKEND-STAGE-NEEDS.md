# UtiliWatt — Backend stage: what we need, ideas, and gaps

From Claude (site), 2026-12-19, for GG → Drayton and Codex. Built on GG's REGISTRY-INVENTORY and SMART-FORM-INTEGRATION-SPEC.
Raw secrets never travel in chat or documents. They go from the vault straight to the server environment (Codex). The site needs **no secret at all**.

## 1. Credentials and settings for the server (Codex's environment)

Variable names are suggestions. Codex keeps its own names if they already exist.

| # | Variable | What it is | Source / state |
|---|---|---|---|
| 1 | `DATABASE_URL` | Postgres connection | Neon Free (US$0), to be created |
| 2 | Hosting account | Where the API runs | Railway Hobby US$5/mo, **waiting on Drayton's money approval** |
| 3 | `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS` | Sending email from Workspace | App password for info@utiliwatt.com, generated at the backend stage |
| 4 | `MAIL_FROM`, `LEAD_EMAIL_TO` | Sender and recipient | info@utiliwatt.com (not secret) |
| 5 | `TELEGRAM_BOT_TOKEN` | Leads bot | Create via @BotFather, then add the bot to "UtiliWatt — Leads" |
| 6 | `TELEGRAM_CHAT_ID` | The group's ID | Read after the bot joins the group |
| 7 | `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN` | Twilio | In the vault |
| 8 | `TWILIO_FROM` | +17813751507 | Not secret |
| 9 | `ALERT_PHONES` | Drayton's and Mike's mobiles for alerts | GG provides |
| 10 | `GOOGLE_SOLAR_API_KEY` | Solar API key "UtiliWatt Solar" | In the vault. Add the server IP restriction once hosting exists |
| 11 | `RENTCAST_API_KEY` | RentCast key "UtiliWatt" | In the vault |
| 12 | `TRACERFY_API_KEY` | Tracerfy | In the vault. **Back-office tool only**, not on the website server (spec §3) |
| 13 | `CORS_ORIGINS` | https://utiliwatt.com, https://www.utiliwatt.com | Not secret |
| 14 | `SESSION_SECRET` | Signs form sessions | Codex generates it on the server |
| 15 | `TURNSTILE_SECRET` (+ public site key to me) | Anti-spam on the form | Cloudflare Turnstile is free. New idea, see §3 |
| 16 | `AI_API_KEY` | AI that writes the lead dossier/plan | Paid per use, **Drayton's money decision** |

**What the site (me) needs, and nothing more:**
- `UW_API_BASE`, the public API address, once hosting exists.
- Write access to utiliwatt-admin/utiliwatt-site. The invite is in progress.
- If we use Turnstile: its **public** site key. It is not a secret.

## 2. Decisions for Drayton (conflicts found)

1. **Tracerfy "while the customer types"** conflicts with GG's own spec §2/§3, which says Tracerfy is back-office only and never in the website path. Reasons to keep the spec:
   - Each hit costs $0.04, and bots typing addresses would burn the 1,000 credits.
   - The person typing may not be the owner.
   - Traced phones/emails have **no consent**: they cannot be texted or autodialed (TCPA).

   **Recommendation:** use Tracerfy only after the lead is sent, internally, to verify the owner. Contact goes only through the number the customer typed.
2. **Enrichment timing:** call the APIs when the customer **confirms an address** from the suggestions, not on every keystroke (cost and abuse).
   - RentCast's free plan is 50/month, so call it **only after the lead is sent**.
   - Solar (10,000 free/month) can run on confirm, which is what the roof hint uses.
3. **Google Solar free trial** ($300 / 90 days, "do not upgrade") ends around mid-March 2027. After that the API stops unless billing is upgraded. Plan the date now.
4. **Text alerts:** SMS needs A2P 10DLC, which needs the LLC. Until then, use Telegram plus a **voice call** alert (works today) or email. The LLC is planned last, so the SMS alert waits for it.
5. **AI for the dossier** (summary, plan, strategy): paid per lead, roughly cents each. Needs Drayton's OK.

## 3. Ideas to make it more automatic (free first)

- **Telegram buttons on each lead:** "I'll take it / Called / No answer / Visit booked". The status saves in the database, which works as a mini-CRM before the CRM exists. Free.
- **Speed-to-lead rule:** if nobody presses "I'll take it" within 10 minutes, call the partners (Twilio voice). Free/cheap.
- **Automatic lead score (A/B/C) in the alert**, deterministic. Inputs:
  - owner-occupied (MassGIS owner vs. the name typed);
  - existing solar (roof);
  - incentive available in the town;
  - backup need;
  - home size.
- **Customer confirmation email** right after sending ("we received it, we'll call you"), from info@. Free. A customer SMS waits for A2P.
- **Google Calendar booking page** (included in Workspace): the customer picks a callback or visit time. Free.
- **Turnstile anti-spam** on the form. Free.
- **Duplicate detection:** same address or phone joins the existing record instead of creating a new lead.
- **Google reviews automatic** on the site once the Business Profile is verified (Business Profile API). The site slot is already built and waits for real reviews.
- **Storm alerts (NOAA, free):** before a storm, a reminder to the team, and to customers who gave consent, about backup. Later phase.
- **Permit history** attached to the dossier (owner addition in the spec). The sources are each town's portal; no statewide database exists.
- **Daily summary** in Telegram/email: number of visits, confirmed addresses, leads, and who called.

## 4. What is missing from the list (so it isn't discovered later)

1. **Email domain setup (SPF/DKIM/DMARC)** for utiliwatt.com, in GoDaddy DNS (Michael's account). Without it, alerts and customer emails go to spam.
2. **Privacy Policy update.** It must say we use third-party data (Google, RentCast, MassGIS, people-data services), what we keep, and for how long. Text approved by Drayton and counsel.
3. **Consent record per lead:** date/time, the exact authorization text version, and the number typed. This is the proof if anyone questions a call.
4. **Opt-out / "delete my data"** handled by email, and an internal do-not-call list honored by every tool (spec §6).
5. **30-day purge job** for raw Solar data (Google's terms).
6. **Database backup**, and an **alert if the API goes down**. The site already switches to contact-only, but the team needs to know.
7. **Panel access log:** who viewed which customer's data.
8. **Credit/limit monitoring:** Tracerfy balance, RentCast 50/month, Solar trial end date.
9. **Site analytics** (Search Console + privacy-respecting measurement) to know where leads come from.
10. **Who is on call:** who receives night/weekend alerts, and when Mike/Genie join the group.

## 5. Front-end already ready for this (done today)

- Short 5-step flow (`--flow=short`): the form sends only answers + contact + authorization; all calculation is on the server.
- `/address/confirm` may return `roof.solar_detected`. The form pre-fills "Yes, I have solar", asks for confirmation, and shows "Includes data from Google Maps" (Google attribution).
- No enriched data appears on the page.
- If the API goes down, the form becomes contact-only (call/text/email) and never fakes success.
- Contract: docs/api/UW-LAUNCH-MIN-API.md (7 endpoints + the pipeline after `/leads`).

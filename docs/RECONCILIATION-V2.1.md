# cp7: reconciliation against Master Plan V2.1 (Dec 18, 2026)

Governing plan: UtiliWatt_Website_Master_Plan_V2_1_GG_2026-12-18.pdf (Drive 1yhS1CUGxvk9LIq_4DeknJFdrNJH1rig7). Where cp6 and V2.1 differed, V2.1 won.
Staging only. Nothing is deployed.

## Section by section

| § | V2.1 requires | cp6 had | cp7 now | Status |
|---|---|---|---|---|
| Header | Home Backup / How It Works / Incentives / Service Areas / FAQ, telephone, one primary action. M: three-action bar | How it works / Batteries / Incentives / Installation / Questions, plus Call and Text in the desktop header | V2.1 anchors in header, menu and footer. Desktop: Check My Incentives plus the phone number. Phone bar: Check My Incentives / Call / Text (hidden while typing, as before) | Done. **GG:** "Home Backup" points to #systems; confirm, or name a different target |
| Hero | Original structure, Golden Left art only, about 20% shorter, "Check My Home" | V2 scene; button "Check My Incentives" | Button reads "Check My Home"; return links keep "Check My Incentives" | Art and height on HOLD until Golden Left is cleared |
| Confidence strip | 4 statements incl. "Own your home backup system"; D 4 across, T/M 2×2 | 4 statements, old wording | Automatic switch-over (qualified: "when the system is designed for it") / Own your home backup system / With or without solar / Local team (bases) | Done (copy for Dot/GG) |
| §02 What stays on | C_01 nine loads, same labels and order in homepage and planner; "Plan my backup" | Same nine, same order; CTA "Use these in my plan" | CTA now "Plan my backup" | Done |
| How it works | One diagram, Grid On/Outage, optional solar, three concise steps, static first frame | Diagram and toggles, no steps | Three steps added under the caption | Done |
| Equipment | Photo, family/model, fit note, at most 2 figures, expand in place, no click-out, compare up to 3; M one active card, neighbours dissolve, details below | Brand cards (type tag, 2 figures), models open in place below, compare 3, no click-out | Unchanged (meets V2.1). Product photos are wired but not shown until all five same-size photos arrive | Photos pending from Dot |
| Seasons | ONE frame with four small tabs, default by MA date, 150–220 ms crossfade on user change only, no height shift | Four-card carousel | One frame plus four labelled tabs; opens on the current NY-time season; 180 ms crossfade; all four panels share one grid cell, so the height is constant (tested) | Done |
| Installation | Garage / Exterior; D two images side by side plus shared checklist; M segmented control, one image, short checklist; credentials hidden | Three tabs (outside wall / garage / utility room); checklist behind a disclosure on phone | Garage / Exterior only. Desktop: both images side by side; phone/tablet: segmented control, one frame. Checklist always visible | Done. The utility-room view is withheld ("technical area only if supported") |
| Ownership | Essential / Expanded / Whole-Home; positive only; D three cards, M three selectors and one description | Cut | New section: three levels plus four ownership points (written quote, warranties as documented, check on sale). No leasing language | Done; copy for Dot/GG |
| Process | Six stages named in V2.1, responsibilities labelled, no schedule; D 3×2, T 2×3, M short vertical list, no horizontal timeline | Six steps (old names) in a carousel | V2.1 stage names, each tagged You / UtiliWatt / Installing contractor / Your utility; vertical list on phone, 2×3 tablet, 3×2 desktop; "none comes with a set date" | Done |
| Commitments | Four groups (Communication, Written terms, Program and ownership, Installation and support); D 2-column accordion cards, M four slim accordions, one open; Written terms visible by default; unapproved items out | Credential grid plus 5+5 commitment list | Four accordions, one open, Written terms open by default. The credential grid ("Licensed electrical work", etc.) is removed; credential slot still prepared and empty. "Respond promptly" is dropped (response time needs approval) | Done |
| Incentives | One action to the planner; approved values only | Programs carousel, no action | Same programs plus "Check My Incentives" back to the planner | Done |
| Cities | "Some of the Communities We Serve", all 15; M rail with dissolve, random once per session and stable, "See all cities"; D chips/shallow grid | Rail with a random order on every load | Order is held in sessionStorage (town slugs only, no personal data) and stays stable on reload/back/resize. "See all cities" shows the same 15 links without swiping. Desktop 5×3 grid | Done |
| FAQ | 15 topics, filters System / Installation / Cost & incentives / Ownership & privacy plus All, one open, deep links, readable without JS | 11 questions, "show more" | 15 topics in V2.1 order, five filters, one open at a time, #q-N deep links; answers stay readable without JS and fold once JS runs | Done; 4 new answers for Dot/GG |
| Contact | "Save UtiliWatt contact" vCard QR, Call/Text/email, planner CTA | Same, other labels | Labels now "Save UtiliWatt contact"; QR payload unchanged, decode-verified | Done |
| Footer | Wordmark, "East Bridgewater and Dedham, MA", phone/email, anchors, FB/IG/Threads/TikTok, Privacy, Terms, copyright; light | Light; logo, links, fine print | Matches V2.1. Duplicate incentive disclaimer removed (the incentives section carries it) | Done |
| Planner | Three customer steps, contact optional after the plan, DB plus email/SMS/Telegram | Codex domain | Unchanged on my side | Codex / GG (SMS number and Telegram group ID at activation) |

## Gates (cp7 build)
- proto_flow: 101/101. New checks cover seasons (one frame, constant height, 180 ms), process list, accordions, installation, ownership, FAQ filters, session-stable cities and See all cities.
- city_check: 30/30 page-views. cred_slots: 38/38. QR: decoded OK.
- carousel_motion: PASS (brands, programs, cities).
- wizard_shots: symmetric margins at every width.
- Inventory: 16 pages, 180 sections, 0 spacing findings.
- Regression greps: no Dec 31 or deadline; no leasing or rental text; no 857 number; no click-outs in cards; no credential claims.

## Length (390 × 844)
Home is 10,311 px, about 12.2 viewports (V2.1 budget 18, cap 20). It grew from cp6's 8,331 because V2.1 adds the Ownership section, 4 more FAQ topics, the vertical process list and the footer contact block.

## Open items for GG
1. Confirm the target of the "Home Backup" anchor (now #systems).
2. Golden Left hero clearance, with hashes.
3. Five same-size brand product photos.
4. Copy review (Dot): confidence strip, ownership levels, process stage text, four commitment groups, four new FAQ answers.
5. The privacy FAQ text (facts.PRIVACY_FAQ, unchanged) mentions "the licensed contractor who installs your system". Keep it, or align it with the credential rule?

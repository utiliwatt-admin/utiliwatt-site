# UtiliWatt v2: checkpoint 1 for GG and Dot (staging only)

**Revision:** branch `rebuild/v2`, commit `889e529`, on top of the baseline tag `baseline-pkg21-pkg22` (`18f1fb2`).
**Status:** staging prototype for review. Nothing was deployed, published, registered or sent outside. Production remains pkg21 (3bc3658).
**Purpose (command §3):** "Present the first integrated hero, icons, diagram, placement scene and measured page structure to GG and Dot before propagating the visual pattern." The 15 city pages, Privacy Policy and Terms are still the pkg21 versions, untouched, until you approve this pattern.

---

## 1. What you are reviewing

One continuous twelve-block homepage with one responsive DOM and one customer form (inside the hero):

| # | Block | State in this prototype |
|---|---|---|
| 01 | Hero, wizard and benefits | Exact H1 and subtitle. Dot's Night Comfort art served in all 3 formats (941×1672 / 1448×1086 / 1672×941). Address label, Use my location, Check My Incentives, approved number, "Based in East Bridgewater and Dedham, Massachusetts." Four benefits: Automatic backup, Yours from day one, With or without solar, Local Massachusetts support. No CS+ banner (needs an approved active territory). |
| 02 | Protect what matters most | 9 accessible toggles in a 3-column phone grid: heating and cooling, refrigerator, well pump, sump pump, medical equipment, lights, internet, garage door, EV charging. State is shown by a check mark plus border and weight, not only color. Two-way sync with wizard step 2, including choices made before the address. |
| 03 | How home backup works | Grid on / Power outage × No solar / With solar. Utility visibly isolated in both outage states, no export in any state. Motion starts only after a tap and never with reduced motion. Each state has a short caption, plus the qualifier. **Interim drawing by me, labeled as such, until Dot's layered SVG arrives.** Layer ids are fixed so Dot's art drops in without code changes. |
| 04 | Explore battery systems | Tabs in the required order: FranklinWH, Enphase, EG4, Sol-Ark, Tesla. Exactly the 9 models. Shows category (inverter-only / battery-only), stored energy, continuous power, warranty, "Also needs", existing-solar compatibility and the manufacturer link. Compare up to 3, with the 4th disabled and explained. No photos yet (authentic product photos pending). |
| 05 | Seasons | One scene at a time (Dot's winter, spring, summer and fall art). Default season by America/New_York date. A manual choice is kept for the session and never overridden. Boundaries and year rollover are tested. |
| 06 | Installation and safety | Garage / Outside wall / Placement and clearances. Dot's photos are labeled "Illustrative scene". **The plan view is my interim simplified plan, with no distances and labeled "not to scale", until Dot supplies hers.** |
| 07 | Your power. Your property. | Compact 5-row comparison (owner vs. rent/lease), with terms qualified "by agreement". No column references, no pricing. |
| 08 | Six steps | The six titles exactly as written, plus a link to the wizard. |
| 09 | Incentives | Two separate program records (CS+ and ConnectedSolutions), each with geography, basis, deadline type, source link and verified date. Shows no total and no stacking. Expiry is applied from server data at runtime; when a program has expired, it shows "verification pending" with no figure. Foxborough/Nantucket holds, Lynn dates and HEAT Loan are absent. |
| 10 | Trust | 4 credentials + 5 commitments + "Show 11 more commitments" (one control, accurate aria-expanded). |
| 11 | Communities and FAQ | Exact heading. 15 static chips to the existing city URLs. "Don't see yours? Check your address" links to the wizard. "Straight answers." with 15 disclosures, as real buttons with associated regions. |
| 12 | Closing and footer | "Ready to protect your home?" + one Check My Incentives action. Official white logo, description, bases, approved contacts, the 4 approved social links, Privacy Policy, Terms, disclosures and the current year. No QR. |

**Navigation:**
- **Phone:** logo + Menu header, and a fixed bottom bar with exactly Check My Incentives (widest), Call and Text.
- **Desktop:** slim sticky bar with the same actions.
- **Removed:** header phone controls, floating arrows and back-to-top.
- **Built in:** skip link, Escape and focus return on the menu, safe-area padding, and the bottom bar hides while the virtual keyboard is open.

**Wizard (6 steps, one form):**
- **Step 1:** debounced, cancelable POST address search. Suggestions are in the page flow, so they never cover the actions (tested). Keyboard selection. "Use as typed" handles incomplete or no-match addresses. Every GPS state (locating, permission, success, denied, timeout, unavailable, reverse failure) is announced in a live region. The customer confirms the candidate address before results show. Incentives show as verified programs or "verification pending".
- **Steps 2–4:** questions with "I'm not sure" options and no duplicate questions; the heating question appears only once.
- **Step 5:** numbers come from the API only, with the no-solar baseline and the solar scenario shown separately.
- **Step 6:** three configurations, then first name, mobile, response preference and best time. The authorization checkbox is required; the automated-consent checkbox is separate and unchecked. The receipt appears only after 201/200 acceptance, and a pending notification is distinguished from a failure. On failure the inputs are kept and Retry, Call, Text and Email are offered. One idempotency key per request, so a double tap or a retry cannot create a duplicate.

**Session and privacy:**
- One app state with progress kept across hash links, Back/Forward, reloads and the bottom-bar CTA.
- Start over asks for confirmation first.
- No personal data in URLs. Contact fields are never stored.

## 2. Measured page structure (command method: scrollHeight ÷ viewport, not rounded down, initial wizard, disclosures closed)

| Viewport | pkg21 live (before) | v2 prototype | Target / cap |
|---|---|---|---|
| 390 × 844 | 29.45 | **13.12** | 18 / 20 |
| 360 × 800 | 32.16 | **14.40** | 18 / 20 |
| 412 × 915 | 26.80 | **11.89** | 18 / 20 |

The first-screen Check My Incentives button ends at y = 662 / 702 / 674 px, above the bottom bar at all three sizes.

Block heights at 390 (px): hero 989 · protect 596 · how 741 · systems 786 · seasons 606 · installation ~870 · ownership 980 · steps 751 · incentives 1183 · trust 877 · communities 454 · FAQ 1002 · closing 230.

Horizontal overflow: none at 320, 360, 390, 412, 430, 768, 1024, 1280, 1440 and 1920. Runtime errors: none.

Forms per document: **1 (was 5 on the pkg21 homepage; each pkg21 city page has 2).**

## 3. Automated checks (synthetic fixtures)
**`tools/proto_flow.py`: 48 / 48 PASS.** It covers:
- toggle sync in both directions;
- suggestion position;
- selection closing the list;
- hash change + Back keeping the step;
- reload keeping progress;
- no contact data in storage;
- step validation;
- numeric sizing;
- three options;
- the unchecked consent box;
- failure → Retry/Call/Text/Email with inputs preserved;
- receipt only after acceptance;
- confirmed Start over;
- GPS success and denial messages;
- season boundaries and year rollover;
- the four diagram states with the utility isolated and no grid flow;
- the compare limit;
- tab order;
- FAQ expanded state;
- 11 more commitments;
- menu Escape focus return;
- zero runtime errors.

**Production guard (tested):**
- `build.py production` **refuses** without a Codex HTTPS API base.
- With one, it outputs no fixtures folder, no staging ribbon and no approval markers.
- At runtime, fixture mode is disabled on utiliwatt.com.

**Not run yet (honestly):** Lighthouse, axe/WCAG audit, real-device tests, slow-network runs, joint tests against Codex staging. These come before the full handoff.

## 4. The 8 tracked defects

| # | Defect | Status in v2 prototype |
|---|---|---|
| 1 | Autocomplete clearance | Fixed by design (list in flow, not overlay); automated check passes. Real-device confirmation still needed. |
| 2 | Retained progress | One state; hash, Back/Forward, reload and CTA keep the step; automated checks pass. City-page navigation pending propagation. |
| 3 | Visible GPS status | All states announced; success and denial are tested. Timeout and unavailable are coded but not yet tested. |
| 4 | Complete arrow removal | No floating arrow or back-to-top anywhere in the v2 page. City pages still pkg21 until propagation. |
| 5 | Black viewport | **Not investigated yet.** Plan: reproduce on pkg21 and v2 with fast/extended scrolling, direction changes, restored tabs, throttled media and memory pressure; compare against fixed layers (header, bottom bar) and hero compositing. No fix is claimed. |
| 6 | Numeric sizing | Step 5 shows numbers from the API only (fixtures now, Codex later). |
| 7 | Privacy-source accuracy | Pending: the Privacy Policy must name the services Codex actually uses (MassGIS/Photon via Codex). It will be updated when Codex confirms. |
| 8 | Approved delivery | Pending Codex `/leads` (durable 201 + notification). The frontend side is done and tested on fixtures. |

## 5. Needs approval / dependencies

**GG approval (marked in staging with a dashed "GG approval" chip, removed in production):**
- every operational promise in block 10 (4 credentials, 5 + 11 commitments);
- the installation points in block 06;
- the incentives explanatory sentence in block 09 (interconnection vs. enrollment);
- the session mechanism: tab-scoped sessionStorage holding the step, answers and the confirmed address display; never contact details.

**Dot:**
- the layered SVG for block 03;
- the simplified placement plan for block 06;
- authentic product photos for block 04 (or confirmation that they come from Codex's catalog);
- tablet crops of the season art (the desktop crop is used at tablet width for now);
- feedback on the phone hero composition, where the house sits behind the form card to keep the CTA in the first screen.

**Codex:** the 7 open questions in `docs/api/UW-WEB-API-v1-PROPOSAL.md`. The main ones:
- API host;
- session expiry;
- load/heating enumerations;
- the catalog photo source;
- staging URL for joint tests.

**Owner (via GG):** nothing new. HEAT Loan and the $400 holds remain off.

## 6. Rollback
Production is unchanged (pkg21). Staging rollback: `git checkout baseline-pkg21-pkg22`. Every v2 change is isolated on `rebuild/v2`.

## 7. Files
- `src/`
  - `build.py`: generator. It reuses the baseline `facts.py`, `cities.py` and `equipment.py` as the single sources.
  - `content.py`: block copy.
  - `icons.py`: 40-glyph fine-line set.
  - `diagram.py`: interim block 03 SVG and block 06 plan.
  - `style.css`
  - `app.js`: state, adapter and wizard.
  - `fixtures/v1.json`: synthetic data.
- `tools/`
  - `inventory.py`: baseline inventory.
  - `proto_check.py`: heights and widths.
  - `proto_flow.py`: 48 browser checks.
- `docs/`
  - `baseline/BASELINE-REPORT.md` plus its JSON and screenshots;
  - `api/UW-WEB-API-v1-PROPOSAL.md`;
  - `proto/shots/`: prototype screenshots and measurements.

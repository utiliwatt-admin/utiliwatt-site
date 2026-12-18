# Checkpoint 4: UtiliWatt v2 frontend (staging), Dec 18, 2026

Branch `rebuild/v2`, staging only. Nothing is deployed; GG publishes.

**Hero HOLD (owner, ~10:11 EST):** the night hero (V2) is NOT final. Hero V3 (light) is being made by Dot. This checkpoint covers the non-hero blocks only and is **not a publication package**. When GG delivers V3 with hashes, the swap is a constants change in `src/build.py` (`HERO_FILES`, `HERO_SHA`, `HERO_BATTERY`), and `tools/hero_proof.py` re-proves battery visibility at all widths.

## 1. Owner and GG directives in this checkpoint

| Directive | Status | Proof |
|---|---|---|
| Rental/lease never framed negatively (10:01) | Done. Hero strip: "When you buy, the system is yours from installation." Ownership block: rewritten as four ownership-positive cards, with no rent/lease column and no fine print. Commitments: "Payment terms explained clearly before you sign." | `grep -wiE 'rent|rental|renting|lease|leased|leasing|escalator|buyout'` over all of `out/staging` (index, 15 cities, privacy, terms, 404, JS, JSON) = **0**. The build fails on any recurrence. |
| Year-end deadline off the public site (10:16) | Done. The deadline rows on the homepage and city incentive cards are removed, the wizard result no longer prints a deadline, and `data-expires` is removed. CS+ figures (up to $7,500 + $300/kW) and the National Grid source stay. | `grep -iE 'December 31|Dec\.? 31|2026-12-31|12/31'` over all output = **0**. Build guard added. |
| Installation blocker (GG gate 2) | Resolved with Dot's C_03 set. Three tabs: Outside wall / Garage / Utility room. Device WebPs are byte-identical and SHA-256-checked against Dot's manifest. Natural aspect, no crop, one view at a time. The garage plan stand-in is removed. | `tools/install_capture.py`: 3 tabs × 390/768/1440 = 9 views, each served the device file, **0 blank images**. Shots: `docs/cp4/install/`. |
| C_01 load icons | Integrated. Dot's nine symbols replace the frontend glyphs (same ids, hash-pinned vendor file). One selection state, the same `#protect` buttons and `S.loads`. | proto_flow (load selection, wizard sync, medical note) PASS. |
| C_02 energy illustration | Integrated. One inline SVG, root `id="dg"`, no `class="dg"`; the legacy `.dg *` rules are deleted. Dot's callback is in the radios handler. The note about compatible solar and variable backup duration is kept. | proto_flow: 4 states, isolation shown in outage, no mains route in outage, `desc` follows state, **exactly one animated energy graphic**. |
| C_04 seasons (15/18, then RealWinter V2 → 18/18) | **BLOCKED on download, not integrated.** Both archives exceed the Drive connector's 10 MB limit (C_04 31.3 MB, RealWinter V2 12.5 MB). The season cards ship icon-only until then (complete, no empty frames). | Request in §4. |
| Equipment: one card per brand (10:04) | Done. Five cards (FranklinWH, Enphase, EG4, Sol-Ark, Tesla), same size, light. Short facts on the card (type, models, stored energy or power, warranty). **Expands in place** to show the models, each with "Compare" (up to three; the comparison table stays in the section). **No external links in the section.** | proto_flow: order, no click-out, expand/collapse, 4th compare disabled at three. |
| Brand product photos | **MISSING, flagged.** No per-brand product shots from Dot exist in Website Research or locally. Nothing substituted (no scene photos, no external images). The build renders photos only when all five `brands/<slug>.webp` exist at one identical size, otherwise none. | §4 request. |
| Mobile: page short to travel; pattern per section (10:06/10:08) | Done for the non-hero blocks. Patterns per section in §2. User-controlled only: no autoplay, no rotation. Desktop keeps grids. | Phone length (screens): 390×844 **13.45 → 11.65**, 360×800 **14.71 → 12.55**, 412×915 **12.22 → 10.61**. No overflow 320–1920. |
| Cities in random order | Done. City cards shuffle on every visit (client-side, Fisher–Yates). No-JS order = build order. | proto_flow: 15 city cards present. |
| Propagation to the 15 city pages | Built and passing with `--cities=v2`. **Final propagation polish is paused** with the hero hold; the hero image on city pages follows V3. | city_check: **30/30 PASS** (15 cities × 390/1440): 1 form, H1, CTA above the bottom bar, no overflow, one graphic, held towns show no figures, canonical. |

## 2. Section patterns (phone/tablet < 900 px) for GG's gate

One design language: white cards, 1.5 px line border, the same radius, green accents, the same 40 px round arrow buttons under every swipe row.

| Section | Pattern | Why |
|---|---|---|
| 01 Hero | unchanged (hero hold) | — |
| 02 What stays on | unchanged 3×3 toggle grid | already compact; it is the input |
| 03 How it works | segmented controls + one illustration | four states share one figure |
| 04 Battery systems | **swipe row of five brand cards** → expand in place | owner directive |
| 05 Seasons | **swipe row**; the current season card is brought into view inside the row on load (no page scroll) | 4 cards stacked → 1 row |
| 06 Installation | **tabs** (3 views) + **expand in place** for the checklist ("What every installation follows"); always open on desktop | one view at a time, per Dot |
| 07 Ownership | **swipe row** of 4 cards | stacked rows → 1 row |
| 08 Steps | **swipe row** of numbered step cards | 6 rows → 1 row |
| 09 Incentives | **swipe row** of program cards | 2 tall cards side by side |
| 10 Trust | unchanged (2×2 credentials, existing "Show 11 more commitments") | already compact |
| 11 Communities | **3-row swipe grid** of city cards (random order) | 15 cities in about 3 rows |
| 11 FAQ | accordion; **first 6 shown**, "Show 9 more questions" expands in place | 15 → 6 rows |

Keyboard: every rail is focusable (`tabindex=0`, arrow keys scroll it). Its arrow buttons are pointer helpers (`aria-hidden`, out of tab order) because each card's own controls are reachable by Tab.

## 3. Gates run on this build

| Gate | Result |
|---|---|
| proto_flow (home, functional) | **61/61 PASS** |
| proto_check (3 phones + 320–1920) | PASS: 1 form, no overflow, 0 console errors over http; CTA bottom 706/779, 696/735, 730/850 |
| hero_proof (V2, unchanged) | PASS: battery visible, bytes identical (V2 is held, not final) |
| install_capture | PASS: 9/9 views rendered, 0 blank |
| city_check | 30/30 PASS |
| Production build | Refuses without an https `UW_API_BASE`; with one, 16 pages, 0 `fixtures/` / `STAGING` |
| Copy greps | rent/lease 0 · deadline 0 · `857` 0 (the embedded C_02 art bytes are masked before the check) · BYD/LinkedIn/YouTube/Nextdoor/$400 0 |

Note for GG: the C_02 SVG embeds the Precision Glass master as a data URI (≈170 KB), so the homepage HTML is now ≈269 KB (it was ≈86 KB). That is Dot's spec ("embedded master face"). If GG wants it lighter, Dot can supply the face as a separate WebP and the SVG can reference it.

## 4. Requests to GG

1. **C_04 Seasons + RealWinter V2:** please drop the approved WebPs loose in Website Research, or split each archive into parts under 10 MB, plus the C_04 readme (placement for Support / Lifestyle / Assessment). I already hold the RealWinter V2 hashes from its manifest (Desktop 964786…, Mobile bc1111…, Tablet 6d3195…) and will verify on arrival.
2. **Brand product photos (5):** one clean product shot per brand at one identical size and format. They plug in with no code change.
3. **Hero V3:** on arrival with hashes, the swap and re-proof take about 15 minutes.
4. **C_02 on a light page:** the illustration is Dot's dark-ground schematic inside a white frame. It passed the Brand Book; flagging it only because of the owner's "light, never dark" line. Dot may want a light-ground variant.

## 5. Other status

- **S1 API contract:** v1.0 locked frontend proposal in `docs/api/UW-WEB-API-v1-PROPOSAL.md`. Every former open question has a frontend position (§5), the enumerations are taken from the live form, and the public-copy constraints are added (no deadline, no rent/lease framing, no prices, no outbound catalog links). Awaiting Codex sign-off.
- **Black viewport:** the investigation agent is still running; no conclusion is claimed here.

# Checkpoint 5: owner mandate pass + QR contact card (Dec 18, 2026)

Branch `rebuild/v2` @ 12d5b94, staging only. **Hero hold continues:** V2 is not final, V3 White was rejected and is not integrated, and V4 is awaited. Nothing here depends on the hero.

## 1. Owner mandate: no duplications, no discrepancies, no pollution

Method: a text audit of the rendered pages (exact plus near-duplicate sentences, and keyword counts) on the homepage and the city pages, then cuts.

| Cut or changed | Why |
|---|---|
| **Ownership block removed** | Ownership was said 4 ways (hero strip, block subtitle, card, commitment). The hero strip ("Yours from day one") keeps it, and the FAQ covers selling a home. |
| Commitments: "The system is yours…" and "Local support from East Bridgewater and Dedham" removed; "milestones with dates" and "time to think it over" promoted | They repeated the hero strip |
| More commitments: 11 → 5 (cut: payment terms, every promise in writing, service coordination, "only genuine reviews", plus the two promoted) | Each repeated another line; "genuine reviews" was a claim with no job |
| FAQ: 15 → 11 (cut: incentives, where installed, who installs, warranty) | Each restated a section on the page |
| "Licensed independent contractors" ×5 → ×1 (in credentials, together with UtiliWatt's role: sells, designs, coordinates, supports) | Repetition |
| Footer: blurb, bases line and contact column removed. It is now logo, links and legal | The bases are in the hero strip, contacts are in the contact card |
| Hero line: "Prefer to talk? **Call** or **text** us." (tappable, number not repeated); the separate "Based in…" line is removed | The number appears once, in the contact card; the bases appear once, in the strip. Text only, no change to the hero layout. |
| Extra CTAs removed: "Start with your address" (steps), "Check My Incentives" (incentives block, city programs) | The same action already sits in the header (desktop), the bottom bar (phone), the form and the contact section |
| City pages: the 3-item "reasons" list cut on all 15, and local sentences that repeat a listed fact or the installation copy are dropped; the block heading is now "About {City}." | The reasons restated each city's intro and local text; the old heading echoed the H1 |
| Step texts reworded (steps 4–6) | They echoed commitments |
| `.hero-base` CSS and the old green close-band and footer CSS deleted | Dead code |

What still repeats, deliberately: the action label "Check My Incentives" (header on desktop / bottom bar on phone, form submit, contact section). Model specifications shared by sibling models (e.g. two EG4 WallMounts have the same 12.86 kWh) are data, not copy. The brand card shows a one-line summary of the models behind its "See models" button.

## 2. Contact section with QR (owner idea, 10:27)

- Order: **headline → one line → Check My Incentives → contact card**. The section is light (mist), never dark.
- The card is white with a 1.5 px green outline and a subtle shadow. It holds UtiliWatt, the phone (Call · Text), the e-mail, "@utiliwatt on Facebook, Instagram, Threads and TikTok", an **"Add our contact"** button (downloads `assets/utiliwatt.vcf`), and the QR with "Scan to add our contact".
- **QR content = the vCard**: FN/ORG UtiliWatt; TEL +17813751507; EMAIL info@utiliwatt.com; URL https://utiliwatt.com; X-SOCIALPROFILE for Facebook, Instagram, Threads and TikTok (the exact URLs from the site's single social source).
- **Verification**:
  - The matrix was encoded offline (Kazuhiko Arase's encoder, bundled with npm) and is pinned in `src/vendor/contact-qr.json`: version 14, level L, 73 modules, 453 bytes.
  - `tools/qr_verify.py` is an **independent decoder** sharing no code with the encoder. It checks the format and version info, the finder and timing patterns, unmasks, reads in zigzag order, de-interleaves, confirms all Reed–Solomon syndromes are zero, and parses the payload. Result: **PASS**, byte-identical.
  - The build asserts that the pinned payload equals the vCard built from the site facts, so any change to the phone, e-mail or socials stops the build until the QR is re-encoded.
  - A test confirms that the rendered SVG on the home and city pages rebuilds the identical matrix, and that the `.vcf` download has the same bytes as the QR payload.
- Size: 104 px (phone, below the details), 120 px (tablet), 152 px (desktop). Small and only in the contact area, never in the hero.

## 3. Hierarchy and rhythm

- Section padding is 32 px on phone (was 40) and 60 px on desktop (was 80).
- The swipe-row arrow buttons are hidden on touch screens (swipe plus the peek of the next card carry it) and kept for mouse and trackpad.
- One H2 per section, one supporting line, then content, then at most one action. There are no competing buttons inside sections.

| Length | Start of day (cp3) | Now |
|---|---|---|
| Phone 390×844 | 13.45 screens | **10.53** |
| Phone 360×800 | 14.71 | **11.34** |
| Phone 412×915 | 12.22 | **9.59** |
| Desktop 1440 | 7,959 px | **6,877 px** |

## 4. Black-viewport investigation: result

68 instrumented runs (old live pkg21 vs new staging, mobile and desktop, 10 scenarios, GPU-flag variants). **No near-black frame reproduced.** Nothing in either build paints black; the highest near-black share in any frame was 11.6%, from the dark hero photos. Full report: `docs/black-viewport/REPORT.md`.

Ranked suspects, none proven:
1. A real-device GPU or compositor glitch on the old 25k-px phone page with fixed and `backdrop-filter` layers (cannot be tested headless).
2. QA reading the long navy sections and footer as "black" (cheap to confirm with a screen recording).
3. Tab restore or discard.
4. Slow hero decode under memory pressure.

The new build is about 9.6k px on phone with a short navy footer and no `backdrop-filter`. One real staging defect was found and **fixed**: the "Start over?" dialog now closes on Escape (wherever focus is), on a backdrop tap, on a hash change and on a bfcache restore. The menu also closes on a hash change. Two tests were added. **Recommended:** GG or QA tries the old and new pages on the original device and sends a screen recording if it recurs.

## 5. Gates on 12d5b94

proto_flow **65/65** · proto_check PASS (3 phones, 320–1920: 1 form, no overflow, 0 errors) · city_check **30/30** · hero_proof PASS (V2, held; re-run on this build) · install_capture **9/9** rendered, 0 blank (re-run on this build) · qr_verify PASS · copy greps: rent/lease **0**, deadline **0**, banned brands/networks **0** · the production build refuses without an https API and ships no fixtures.

## 6. Still waiting on

C_04 seasons and RealWinter V2 (both over the 10 MB connector limit: please drop the WebPs loose or in parts under 10 MB, plus the C_04 readme) · five per-brand product photos at one size · Hero V4 with hashes.

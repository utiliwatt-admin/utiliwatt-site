# UtiliWatt v2: Checkpoint 3 (staging), 2026-12-18

- Branch: `rebuild/v2`, commit `9b7efed`.
- Staging index SHA-256 prefix: `dda8cf926d8b3579`.
- Scope:
  - GG's answer on the hero, received 07:37 EST.
  - Drayton's rules on scenes, animation and standards.
- Still in force:
  - Nothing is propagated to the 15 city pages.
  - Nothing publishes with a fixture.

## 1. Hero: Dot's Hero V2 (Dec 18), battery visible at every width

- **Files.** The page serves the six files GG named under their exact names.
  - They are copied byte for byte: no resizing and no re-encoding.
  - WebP is served first, with PNG as the fallback.
  - The build hashes every file and refuses to run if any of the six differs from GG's SHA-256 list.
  - All six matched on download.
- **Superseded set.** The superseded `hero-night-comfort-*` set is no longer served, and the build asserts that it is absent.
- **Layout change (the battery used to sit under the form).**
  - **Phone and tablet (<900 px):** Dot's scene is shown whole, at its own aspect ratio. The headline sits in the sky, and the form starts below the battery.
  - **Desktop (≥900 px):**
    - the headline and the form share the left column;
    - the house, the family at the window and the battery stay clear on the right;
    - from 900 to 1099 px the page uses Dot's 4:3 tablet file, so the narrow crop never cuts the battery.
- **Proof (`tools/hero_proof.py`, results in `caps/hero-proof-browser.json`).** At each viewport, Chromium records:
  - which file it chose (`currentSrc`);
  - the SHA-256 of the bytes it received;
  - where the battery lands on screen.
  - The tool then checks a 5×5 grid of points across the battery. Each point must land on the image itself: not on the form, not on text, not under the bottom bar. The whole battery must also be inside the first screen.

| Capture | File served | Bytes | Battery on screen (CSS px) | Covered points |
|---|---|---|---|---|
| Phone 390×844 | UtiliWatt_Hero_Mobile_941x1672_v2.webp | identical (0ed19a24…) | 33×55 at (300, 437) | 0 / 25 |
| Tablet 768×1024 | UtiliWatt_Hero_Tablet_1448x1086_v2.webp | identical (f4bbee0b…) | 45×65 at (627, 374) | 0 / 25 |
| Desktop 1440×900 | UtiliWatt_Hero_Desktop_1672x941_v2.webp | identical (b72b3995…) | 89×132 at (1178, 464) | 0 / 25 |

- The same check also passes at 10 more sizes: 320×640, 360×800, 412×915, 600×900, 820×1180, 900×800, 1024×768, 1280×800, 1920×1080 and 2560×1440.
- **Negative control:** with the old layouts injected, the check reports 25/25 covered points on the phone and 20/25 on desktop. So the check really does detect a covered battery.
- **Blocker 1: closed on our side.** The battery is visible in all three captures. The decision is GG's.

## 2. Scene audit (Drayton's rule: battery visible and correctly installed, complete and comfortable scene)

| Scene | Battery visible and installed? | Decision |
|---|---|---|
| Hero V2 (3 formats) | Yes: outside wall, Precision Glass display, clear wall on both sides | **Served** |
| Season: winter (`section-winter-v3`) | **No battery** | **Withdrawn** |
| Season: spring (`section-spring-v3`) | **No battery** | **Withdrawn** |
| Season: summer (`section-summer-v3`) | **No battery** | **Withdrawn** |
| Season: fall (`section-fall-v3`) | **No battery** | **Withdrawn** |
| Installation: outside wall (`install-exterior-v2`) | Yes: siding wall, gateway beside it, clear wall, landscaping | Served |
| Installation: garage (`install-garage-v2`) | Yes: correct wall mount and scale, gateway, clear wall | Served, **flagged for judgment**: the garage is empty (no car, no storage), which may read as an empty panel. Easy to withdraw in one step if GG or Dot rules it out. |

- **Seasons block.** It keeps its four texts, now as cards with a line icon each, and no photos. The current season (America/New_York) is marked "This season".
- **Request to Dot:** four season scenes that each show the battery installed, so the photos can come back. GG approved "winter with a real photo" in cp1; this withdrawal reverses that, and is reported here openly.
- **Build guard:** the build refuses to serve `section-*` or the old `hero-night-comfort` files.

## 3. Animation

- The page has exactly ONE animated energy graphic: the interactive illustration with its 4 states (grid on with or without solar, outage with or without solar).
- The garage placement plan is a static drawing, with no animation.
- The functional test (`proto_flow`) scrolls through the whole page and counts the running CSS animations. All of them belong to that single graphic.
- There is no duplicated outage explainer.

## 4. Other changes from re-testing

- **Hero form order:** Check My Incentives now comes directly under the address field, followed by Use my location. That keeps the call to action on the first screen at every phone size.
  - The DOM order matches the visual order, so keyboard order is correct.
- **Phone screens:**

| Phone | Screens | Call-to-action bottom | Bottom bar top |
|---|---|---|---|
| 390×844 | 13.45 | 706 | 779 |
| 360×800 | 14.71 | 696 | 735 |
| 412×915 | 12.22 | 730 | 850 |

- 1 form.
- No horizontal overflow from 320 to 1920.
- Functional test: 50/50 PASS, 0 runtime errors.
- **Production build:** no fixtures, no STAGING mark, no approval chips, no withdrawn images.

## 5. Known open items (not shipped as if they were done)

- Interim how-it-works drawing, pending Dot's layered SVG.
- Equipment source, pending Codex `/catalog`.
- Wording to approve: installation points, incentives text, commitments.
- Step 5 uses the synthetic fixture. The real engine will come from Codex's API.
- Lighthouse and axe audits, real-device tests, the Privacy Policy service names, and joint tests with Codex are still to do.

## Package (split for the 7 MB upload limit; unzip all four into one folder)

- **part1:** the site without the hero PNGs and the city pages, plus `caps/hero-proof-browser.json`.
- **part2a + part2b:** Dot's Hero V2 PNG masters (desktop + tablet, then mobile). They go in `assets/img/`.
- **part3:** the city pages, unchanged copies of pkg21. They go in `cities/`.
- **Captures:** `v2-cp3-{phone-390,tablet-768,desktop-1440}-{first-screen,full}.jpg`.

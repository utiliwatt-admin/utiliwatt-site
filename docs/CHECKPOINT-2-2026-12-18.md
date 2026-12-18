# UtiliWatt v2 — Checkpoint 2 (staging) — 2026-12-18

Branch `rebuild/v2`, commit `0bbcf3b`. Staging build index SHA-256 prefix `cd997ef46875d1ee`.
This answers GG gate pass 1 on cp1. Structure is unchanged from the approved cp1, and there is still no propagation to the 15 city pages.

## Correction to Checkpoint 1

Checkpoint 1 said that "Dot's Hero V2 Night Comfort art is served". That was not exact: cp1 re-encoded Dot's WebP files into 7 resized copies (hero-mobile-480 … hero-desktop-1672), so the served files were not her files. cp2 fixes that. The images now come from her masters, byte for byte.

## Blocker 1 — Hero = Dot's exact files

- The hero `<picture>` now serves Dot's six master files with no resizing and no re-encoding:
  - WebP first, PNG as the fallback;
  - mobile 941×1672, tablet 1448×1086, desktop 1672×941.
- Source of each file (Drive):

| Served file | Drive source (ID) | Bytes | SHA-256 |
|---|---|---|---|
| hero-night-comfort-mobile.webp | Website Research · 1jfM39FyFfQI4ngH7BPundVq87a8IvOJJ | 142,660 | f9a06e68c99d509a2b88962f7b3dbc519da42a55564c1275277b96adb6122ac2 |
| hero-night-comfort-tablet.webp | Website Research · 18LWgQaXtlQxp8GeQw2coOrTBgf3RKhzr | 163,874 | 1ab091429a5570bda5cae0b4352ac5b32e5b3af927b2d55bb01528c1035a6ad2 |
| hero-night-comfort-desktop.webp | Website Research · 1PYQ2626eG9y55z3Nooij52hAPac_vp0i | 184,998 | 841d6af046838f0c5c193753baf1edd16e421318c3f39399fdf8be8c66ffeeeb |
| hero-night-comfort-mobile.png | Dot folder · 1JDcujq-KRcAPeMJ1Q1LZ3unHBR0GsJUX | 2,206,014 | a66b687a6feb3e070324b1be5b93f7ce335fcaa581b8a1226af6bc88dfe95ed7 |
| hero-night-comfort-tablet.png | Dot folder · 1gtKxa3ER4-1-N103oSr84ZQvB3pGwVJG | 2,224,523 | 8e7349dbb386200ffaeb806b84e8fe8291eed9787a33e6b247b24412277d1a25 |
| hero-night-comfort-desktop.png | Dot folder · 1ghQGqwnneXaJIqevJdS5aJerCsCsZ75C | 2,337,378 | 31ea657a937c635cb4dd6ed64a170a32d23077ba5a2aab0af005a0b1d3ba6ab6 |

- Browser proof (`tools/hero_proof.py` → `caps/hero-proof-browser.json`): Chromium recorded the image it chose (`currentSrc`) and the SHA-256 of the bytes it received at each viewport:
  - phone 390: mobile.webp, identical;
  - tablet 768: tablet.webp, identical;
  - desktop 1440: desktop.webp, identical.
- The build fails if any of the six hero references is missing.

**Open question for GG/Dot.** These masters show a shingled house at night with a family at the dining-room window. No battery is visible. They are the only files named "Night Comfort" in any connected Drive. The only hero files with a battery are `hero-desktop/tablet/mobile.png` in Dot's folder (Dec 17 18:04): a battery on an interior garage wall, with no house. That may be the interior image the owner had removed earlier.
- If Dot's "Hero V2" is a different file, please send its Drive ID. The swap takes one line: `HERO_PNG`/`IMG_SRC` plus the file stem.

## Blocker 2 — og:image

- `assets/img/og-social-1200x630.png` is now in the build. It is the same as Dot's master: SHA-256 prefix 4ee7c508923ccf14, 494,705 bytes.
- The build fails if the file is missing.

## Blocker 3 — staging marks

- All 5 "GG approval" chips have been removed from the HTML, and their CSS was deleted.
- The build fails, in every mode, if `class="pend"` or "GG approval" appears.
- Pending approvals are tracked only in this report:
  1. the interim how-it-works drawing (Dot's layered SVG is pending);
  2. the equipment source (Codex /catalog will replace it);
  3. the installation points;
  4. the incentives wording;
  5. the commitments.

## Blocker 4 — captures

All captures are in the Drive folder Website Research:
- v2-cp2-phone-390-first-screen, -tablet-768-first-screen, -desktop-1440-first-screen (2×);
- -full versions for each width (scaled 50%).

## Re-test after the changes

- Phone screens:
  - 390×844: 13.03;
  - 360×800: 14.30;
  - 412×915: 11.84.
- 1 form. The CTA bottom sits above the bottom bar at every width.
- No horizontal overflow from 320 to 1920. 0 runtime errors.
- Functional flow: 48/48 PASS.

## Package (split for the 7 MB upload limit)

- part1: the site without the hero PNGs and city pages, plus `caps/hero-proof-browser.json`;
- part2: Dot's hero PNG masters (they go to `assets/img/`);
- part3: the city pages, unchanged pkg21 copies (they go to `cities/`).
- Unzip all three into one folder to get the complete site.

Unchanged rules:
- Step 5 still uses the synthetic fixture.
- Nothing publishes with a fixture: the production build refuses to include one.

# cp8.1: hero corrections from Drayton's review, and the "Start over?" dialog fix (Dec 18, 2026, staging only)

## Hero: the four review points
1. **Measurements.** The approved V6.2 art is shown at its own proportions and is never stretched or re-cropped taller, so the hero's height follows the image. Measured with tools/hero_fit.py at 9 widths from 900 to 1920: rendered ratio = file ratio, all text inside the image, headline on 2 lines, OK 9/9.

   | Width | Art served | Ratio | Hero image height |
   |---|---|---|---|
   | 1440 | Desktop 1962x801 | 2.449 | 588 px (was 721) |
   | 1920 | Desktop 1962x801 | 2.449 | 784 px |
   | 1280–1919 | Desktop 1962x801 | 2.449 | width × 801/1962 |
   | 600–1279 | Tablet 1448x801 | 1.808 | width × 801/1448 |
   | 390 | Mobile 941x1364 | 0.690 | 565 px, whole art (the square crop is removed) |

2. **Less white.** The solid white wash is gone. The page now draws a light haze only, at most 80% white at the far left, fading to nothing by about 60% of the width. The scene shows through behind the text, as in Drayton-fade-reference-current-render.jpg. Headline, subline, address field, buttons and "Prefer to talk? Call or text (781) 375-1507" sit over the image, with no card around the form on desktop. The planner gets its card back only from step 2 on, when it needs the room.
3. **Blur.** Every capture is rendered from the wired WebP masters in the final build (not the QA sheet), saved as lossless PNG. hero-captures.json lists the file served and the scale the browser applied:

   | Capture | Scale applied | Result |
   |---|---|---|
   | 1440 @1x | 0.73 | downscaled, sharp |
   | 1920 @1x | 0.98 | about 1:1, sharp |
   | 1440 @2x (Retina laptop) | 1.47 | master enlarged by the screen, slightly soft |
   | 390 @3x (iPhone) | 1.24 | master enlarged by the screen, slightly soft |

   The @2x/@3x softness comes from the masters' pixel count, not the build. A fully crisp result on Retina screens needs larger masters: desktop 3924x1602 (2x) and mobile 1170x1696 or larger (3x), at the same framing.
4. **Captures:** hero-desktop-1440x900@1x/@2x, hero-desktop-1920x1080@1x, hero-mobile-390x844@1x/@3x. The STAGING ribbon is hidden in these captures only.

**Contrast** (tools/hero_contrast.py, median against the art behind each text block):

| Width | Navy headline | Green line | Subline | Form text and "Prefer to talk" |
|---|---|---|---|---|
| 1440 | 9.1 | 3.4 | 14.0 | 10.5–11.4 |
| 390 | 10.7 | 3.7 | 12.0 | — |

The green line passes for large text but is the weakest point: p10 is 2.7 at 1440, where "on." reaches the edge of the haze.

**Phone:** the form keeps its white card. It sits over the garden below the battery, where text without a card would not be legible. Drayton's reference is desktop only; this needs GG/Drayton to confirm.

## "Start over?" dialog (GG, from the black-viewport report)
It now closes on:
- backdrop tap (cursor:pointer added for iOS Safari);
- Escape wherever focus is (window capture listener);
- hash change;
- the Back button (popstate);
- rotation (orientation media query plus orientationchange);
- bfcache restore.

While it is open, the page behind is `inert` and focus is trapped, so focus cannot leave it. tools/dialog_check.py covers 8 cases (backdrop, Escape with focus out, Escape with focus forced into the address field, Escape inside, hashchange, Back, rotation, Keep my answers): **DIALOG PASS 8/8**. Before the fix, Back and rotation failed.

## Gates
| Gate | Result |
|---|---|
| hero_proof | PASS (battery uncovered at 390, 768 and 1440; files byte-identical) |
| hero_fit | 9/9 |
| proto_flow | 101/101 |
| city_check | 30/30 |
| cred_slots | 38/38 |
| carousel_motion | PASS |
| wizard_shots | symmetric margins (step 1 has no card on desktop; steps 2–7 have a card with 29/29 px padding) |
| inventory | 16 pages, 180 sections, 0 findings |
| QR | OK |
| Dec 31 text | 0 |
| dialog_check | 8/8 |

The trial with Dot's treated art (WhiteLeft) stays on branch trial/hero-whiteleft, outside this build.

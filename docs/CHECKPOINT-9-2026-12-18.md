# Checkpoint 9: craft round (Drayton's cp8 rejection)

Staging only. Nothing is published. The plan and copy are unchanged; this round changes layout, spacing, icons and patterns.
Branch `rebuild/v2`. The hero is the same as cp8.1 (the R2 versus cp8.1 decision is still open).

## The nine points

| # | Point | What changed |
|---|---|---|
| 1 | Global spacing | Section padding is now 36 px on phone and 56 px on desktop. Heading blocks are tighter. Nothing stretches to fill: the inventory found 0 empty bands across 16 pages and 180 sections. |
| 2 | Batteries | Uses Dot's five verified 1200x900 photos, served byte for byte and checked against SHA256SUMS. There is one card per brand. The card itself opens in place to a short list of models: name, kWh and kW, a Compare box, and "Also needs" written once per brand. There is no separate panel and no nested carousel. |
| 3 | FAQ | Desktop: topics on the left, then the questions, then one answer panel. Phone: a 2x2 topic grid and a short accordion. The FAQ is 417 px at 1440, down from 1096 px (38 %). A `#q-N` deep link switches to that topic. All 15 answers stay in the HTML. |
| 4 | Commitments | Four columns, each with a C_01 icon badge. All 14 commitments are visible, with no accordions. Phone: a carousel of cards. |
| 5 | Installation | Garage and Exterior are image cards, with one checklist of four items using specific icons (service, parking, openings, drainage) plus the code note. The tabs are gone. Phone: a carousel of cards. Only the four placement files that are used are shipped. |
| 6 | Icons | One two-tone set in the C_01 line language: navy line, green accent, round caps. Dot's nine load symbols are kept. New icons: Facebook, Instagram, Threads, TikTok, user-plus, car, door, drop, wrench and others. The socials appear in the contact card and the footer. |
| 7 | Energy animation | The dark square is gone. A light line drawing (grid, home with solar, battery and gateway) sits on the section background with no frame. It keeps the same id, states, captions and the single user-triggered animation. On phone the labels are larger. |
| 8 | Mobile | Brands, installation, process, commitments, programs and cities are carousels with dissolving edges. The seasons and ownership sections stay as single tabbed frames. The phone page is 8939 px, down from 10169. |
| 9 | Contact and QR | One card with three zones: message and CTA, contact rows and socials, and a framed QR with a save button. Tablet uses two zones. The QR is navy on white with a 4-module quiet zone and is decoded by `qr_verify`. |

## Heights (px): cp8 and cp9

| Section | 1440 cp8 | 1440 cp9 | 768 cp8 | 768 cp9 | 390 cp8 | 390 cp9 |
|---|---|---|---|---|---|---|
| installation | 812 | 558 | 1089 | 891 | 1342 | 941 |
| steps | 566 | 435 | 663 | 371 | 870 | 438 |
| faq | 1096 | 417 | 1018 | 534 | 1082 | 529 |
| footer | 241 | 207 | 410 | 374 | 466 | 426 |
| **page** | **7808** | **7028** | **8586** | **7790** | **10169** | **8939** |

## Gates (final build)

| Gate | Result |
|---|---|
| `proto_flow` | 105/105. Updated for the cp9 patterns: brand in-place list, FAQ master-detail and deep link, commitments all visible, phone carousels. |
| `city_check` | 30/30 |
| `cred_slots` | 38/38 |
| `carousel_motion` | PASS |
| `hero_proof` | PASS |
| `hero_fit` | 9/9 |
| `dialog_check` | 8/8 |
| `inventory` | 0 findings |
| QR | OK |
| Banned text | Dec 31, 857, BYD and LinkedIn/YouTube/Nextdoor: 0 in the text |

## Open items and flags

- **Brand photos rights gate.** Dot's README says "Internal review … Not approved for public use" until the manufacturer, distributor or partner rights are confirmed. They are wired on staging only.
- **QR Brand Book rules.** These are not in Drive. The QR follows navy on white with a 4-module quiet zone.
- **Energy drawing.** The frontend drew it in the C_01 line language, so Dot needs to review it as art.
- **Hero.** The R2 versus cp8.1 decision is still open, and so is the phone form card.

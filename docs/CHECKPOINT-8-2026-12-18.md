# cp8: Hero V6.2 Panorama integrated (Dec 18, 2026, staging only)

- **Art:** Dot's three WebP files, served byte for byte. The build refuses any file whose SHA-256 differs.
  - Desktop 1962x801: 5f2d8ff1…6ee01
  - Tablet 1448x801: ade78c54…0e0fe
  - Mobile 941x1364: 55fa860b…a47ba

  All three match UtiliWatt_Hero_V6_2_Panorama_SHA256SUMS.txt. The superseded V2 hero files are no longer copied, and a build guard blocks them. There is no PNG fallback: WebP is supported by every target browser, and I do not convert official art.
- **Treatment (Drayton's directive):**
  - Desktop: full-bleed scene with a soft white fade on the left and the full text block over it: "Power goes out." (navy) / "Your life goes on." (green), the subline, the address field, "Check My Incentives", "Use my location", and "Prefer to talk? Call or text (781) 375-1507".
  - Phone and tablet: the same text on white, the scene below it with a soft white fade at its top, and the form starting below the battery.
  - Phone: the scene sits in a square frame that trims only sky from the top, so the button stays in the first screen.
- **Battery** (tools/hero_proof.py): visible and uncovered in the first screen at 390, 768 and 1440; files byte-identical. **PASS.**
- **Gates:**

  | Gate | Result |
  |---|---|
  | proto_flow | 101/101 |
  | city_check | 30/30 (button above the bottom bar on all 15 cities) |
  | cred_slots | 38/38 |
  | carousel_motion | PASS |
  | wizard_shots | symmetric margins |
  | inventory | 16 pages, 180 sections, 0 spacing findings |
  | QR | decoded OK |
  | Dec 31 / deadline text | 0 |

- **Also in cp8:**
  - The header stays on one line at 900–1199 px.
  - The licensed-wording guard ignores the credential slots, so real documents can drop in later.
- **Still pending:** the five per-brand card photos (GG/Dot).

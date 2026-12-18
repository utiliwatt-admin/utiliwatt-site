# Company credential slots: prepared, empty

Owner note (Dec 18): UtiliWatt is not registered yet. Registration comes after the site, panel and CRM.
The site therefore displays **no** license, registration, HIC, insurance or legal-entity line, and invents none.

## Where the slots are
Single source: `src/credentials.py` (`CREDS`, all `None`).

| Slot | Public label | Renders in |
|---|---|---|
| legal_name | (the name itself) | footer, JSON-LD `legalName` |
| sos_id | Massachusetts business ID | footer, JSON-LD `identifier` |
| hic | Massachusetts Home Improvement Contractor Reg. | trust block, footer, JSON-LD `identifier` |
| csl | Construction Supervisor License | trust block, footer |
| electrical | Massachusetts electrical license | trust block, footer |
| insurance | General liability insurance | trust block |

Trust block = one line under the four credential cards in "Done properly, and on paper." Footer = one fine-print line above the copyright.
Same on home and all 15 city pages (one template).

## Filling a slot (after GG hands over the documents)
`"hic": {"value": "<exactly as printed>", "doc": "<document name>", "issued": "YYYY-MM-DD", "expires": "YYYY-MM-DD"}`.
The build refuses a value without document name and issue date, or one that does not look like a real document number.
Labels and placement can be adjusted to the real documents at that time (for example if the electrical work stays with the contractor's license, that slot stays empty).

## Guards
- Empty slots render nothing: no markup, no text, no structured data (build guard).
- While a slot is empty, the build rejects copy that would claim it: HIC / home improvement contractor, construction supervisor, business ID, electrical license / master electrician / Lic. #, insured / bonded / liability insurance, LLC / Inc. / Corp.
- `tools/cred_slots.py`: 38/38. Empty slots render nothing on 16 pages; a throwaway build with fake TEST values (temp dir, deleted) puts each value in exactly its prepared places on 16 pages; the guard blocks all six invented claims.
- `docs/cred-slots/*.png`: preview of the filled layout with the fake TEST values. **Not a deliverable for the site.**

## Existing copy (unchanged, GG-approved)
"Licensed independent contractors install it." It describes the installing contractors, not UtiliWatt, and does not claim a UtiliWatt license.

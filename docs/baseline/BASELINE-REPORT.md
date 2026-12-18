# Baseline inventory: live pkg21 (top commit 3bc3658)

Recorded 2026-12-18 from the byte-verified copy of the live site in `baseline/pkg21-live` (index SHA-256 prefix e47f14ee3ce759e0). The pkg22 candidate and its source are kept beside it in `baseline/pkg22-candidate` and `baseline/src-pkg22`; git tag `baseline-pkg21-pkg22` marks the untouched baseline.

Heights are full-document scrollHeight ÷ viewport height after fonts and lazy media settle, not rounded down. Command budget: target 18 phone screens, cap 20.

## Route map and measurements

| Route | Title | H1 | Forms | Address inputs | 390×844 | 360×800 | 412×915 | Fixed layers |
|---|---|---|---|---|---|---|---|---|
| /index.html | UtiliWatt — Home Battery Backup in Massachusetts | Power goes out. Your life goes on. | 5 | 3 | 29.45 | 32.16 | 26.80 | hdr, bbar, toTop |
| /404.html | Page not found — UtiliWatt | This page isn't here. | 0 | 0 | 1.67 | 1.79 | 1.49 | hdr, bbar, toTop |
| /cities/bridgewater.html | Home Battery Backup in Bridgewater, MA — UtiliWatt | Home battery backup in Bridgewater. | 2 | 1 | 6.13 | 6.69 | 5.53 | hdr, bbar, toTop |
| /cities/cohasset.html | Home Battery Backup in Cohasset, MA — UtiliWatt | Home battery backup in Cohasset. | 2 | 1 | 5.89 | 6.34 | 5.39 | hdr, bbar, toTop |
| /cities/dover.html | Home Battery Backup in Dover, MA — UtiliWatt | Home battery backup in Dover. | 2 | 1 | 5.89 | 6.32 | 5.36 | hdr, bbar, toTop |
| /cities/foxborough.html | Home Battery Backup in Foxborough, MA — UtiliWatt | Home battery backup in Foxborough. | 2 | 1 | 5.87 | 6.42 | 5.34 | hdr, bbar, toTop |
| /cities/lexington.html | Home Battery Backup in Lexington, MA — UtiliWatt | Home battery backup in Lexington. | 2 | 1 | 5.89 | 6.38 | 5.39 | hdr, bbar, toTop |
| /cities/lynn.html | Home Battery Backup in Lynn, MA — UtiliWatt | Home battery backup in Lynn. | 2 | 1 | 5.87 | 6.41 | 5.37 | hdr, bbar, toTop |
| /cities/malden.html | Home Battery Backup in Malden, MA — UtiliWatt | Home battery backup in Malden. | 2 | 1 | 6.08 | 6.66 | 5.53 | hdr, bbar, toTop |
| /cities/medford.html | Home Battery Backup in Medford, MA — UtiliWatt | Home battery backup in Medford. | 2 | 1 | 5.90 | 6.41 | 5.40 | hdr, bbar, toTop |
| /cities/nantucket.html | Home Battery Backup in Nantucket, MA — UtiliWatt | Home battery backup in Nantucket. | 2 | 1 | 5.98 | 6.60 | 5.44 | hdr, bbar, toTop |
| /cities/needham.html | Home Battery Backup in Needham, MA — UtiliWatt | Home battery backup in Needham. | 2 | 1 | 5.92 | 6.34 | 5.38 | hdr, bbar, toTop |
| /cities/newton.html | Home Battery Backup in Newton, MA — UtiliWatt | Home battery backup in Newton. | 2 | 1 | 5.95 | 6.38 | 5.41 | hdr, bbar, toTop |
| /cities/plainville.html | Home Battery Backup in Plainville, MA — UtiliWatt | Home battery backup in Plainville. | 2 | 1 | 6.02 | 6.57 | 5.48 | hdr, bbar, toTop |
| /cities/weston.html | Home Battery Backup in Weston, MA — UtiliWatt | Home battery backup in Weston. | 2 | 1 | 5.92 | 6.40 | 5.39 | hdr, bbar, toTop |
| /cities/winchester.html | Home Battery Backup in Winchester, MA — UtiliWatt | Home battery backup in Winchester. | 2 | 1 | 5.89 | 6.35 | 5.39 | hdr, bbar, toTop |
| /cities/worcester.html | Home Battery Backup in Worcester, MA — UtiliWatt | Home battery backup in Worcester. | 2 | 1 | 5.90 | 6.42 | 5.37 | hdr, bbar, toTop |
| /demo/smart-form.html | Smart form demo (test page) — UtiliWatt | See your three battery options. | 2 | 1 | 1.83 | 1.99 | 1.67 | hdr, bbar, toTop |
| /privacy-policy.html | Privacy Policy — UtiliWatt | Privacy Policy | 0 | 0 | 6.95 | 7.65 | 6.27 | hdr, bbar, toTop |
| /terms.html | Terms & Conditions — UtiliWatt | Terms & Conditions | 0 | 0 | 6.85 | 7.67 | 6.10 | hdr, bbar, toTop |

**Over the 20-screen cap today:** /index.html.

## Homepage forms (one allowed after the rebuild)

- `s1` (pl-s): address
- `s6` (pl-s): first_name, mobile, email, consent_auto
- `incForm` (—): address
- `finForm` (addr): address
- `shortForm` (short): given-name, mobile, zip, checkbox

## Metadata kept for the rebuild

- Canonical: https://utiliwatt.com/; robots meta: None
- JSON-LD types: HomeAndConstructionBusiness, FAQPage
- Contacts found: tel:+17813751507, sms:+17813751507, mailto:info@utiliwatt.com
- Social hosts: www.facebook.com, www.tiktok.com, www.instagram.com, www.threads.com
- robots.txt: `User-agent: * / Allow: / /  / Sitemap: https://utiliwatt.com/sitemap.xml`

## Rollback

Production is untouched: utiliwatt.com still serves pkg21 (3bc3658). All rebuild work lives on branch `rebuild/v2` in staging. Rolling back the staging work = `git checkout baseline-pkg21-pkg22`. Nothing has been deployed, and GG remains the only publisher.

Screenshots: `docs/baseline/shots/` (first screen at 390 for every route, full homepage, 1440 first screen for home and Medford).

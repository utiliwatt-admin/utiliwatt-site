# UtiliWatt • S05 seasonal illustrations

Use all four as AI-assisted illustrations. Winter is the replacement blue exterior with the lit porch. All 12 original WebPs have been matched to source checksums and renamed with digest prefixes. No real customer installation is claimed.

1. Copy assets/img/seasons into the built assets/img directory as its seasons subfolder. Include it in the build copy list so a clean rebuild keeps the files.
2. Replace only the section returned from b05 with seasons.html. Read the fragment before city path rewriting. Retain the IDs. Retire the previous C.SEASONS description strings. Keep the keys winter, spring, summer, fall in that order.
3. Append seasons.css after the existing styles and seasons.js after the existing date and tab code in app.js. The supplied adapter only loads pictures. It relies on the site's existing tab selection and America/New_York initialization. No extra slider, timer or event handler for clicks.
4. Use the current tab first. Only the active picture loads initially. Keep the visible Illustration label. Desktop uses 16:9, tablet uses 4:3 and 380–599 px phones use a portrait beside the text. Below 380 px a 4:3 picture sits above the copy to avoid a tall narrow column. Each view shows the entire artwork.
5. Check date boundaries on March 1, June 1, September 1 and December 1 at New York midnight. Check keyboard arrows, manual selection, zoom and reduced motion. Verify the current-season badge follows the date while the selected tab follows the user. Check that each panel exposes one image and the page keeps a stable height.

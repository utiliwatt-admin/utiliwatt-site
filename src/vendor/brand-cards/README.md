# UtiliWatt • S04 • Five equipment card faces

Open Preview.html locally. It shows the five card faces only. Manufacturer names and captions are HTML. The original markings on the equipment remain intact. Photos share a 4:3 white frame, with each product at its own proportions. Equipment size is illustrative across cards.

## Integration
1. Copy WebP/ and SHA256SUMS under src/vendor/brand-cards/. Keep this folder out of public static copying. The existing build copies the five verified WebPs into assets/img/.
2. From the project root, check and apply cards.patch to the cp9 src/build.py using git apply --check and git apply. If the baseline moved, port only the indicated brand resource path, file map, card text, descriptions, captions and type tags. Keep layout changes from later checkpoints. Append cards.css to src/style.css.
3. Use the updated card images without additional wordmark graphics or whole-card scaling. Preserve all nine model rows, filtering, compare state, detail buttons and existing model data. The Sol-Ark view isolates the 15K from the reviewed source composition, preserving its proportions. Do not show the bank or present it as included. Enphase shows alternatives. EG4 shows only the outdoor 314Ah example. Do not reuse a photo to identify an unpictured SKU.
4. Check all five active cards at 360, 390, 768 and 1440 px, keyboard focus, 200% text zoom, disclosure, comparison and multi-line labels. Purge or version the previous image cache.

## Rights

Internal review only. The equipment in these images comes from the five-brand review pack. ATTRIBUTION.csv identifies the upstream sources. Source identification does not grant marketing rights. GG must record clearance for each image, including the distributor image and the isolated inverter view, before public use. Keep the equipment specs controlled by the catalog.

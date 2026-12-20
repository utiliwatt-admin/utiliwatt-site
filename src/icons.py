"""Fine-line icon set (24 x 24, 1.5 stroke, round joins, currentColor). One inline <symbol> sprite per page.
Interim set by the frontend for the GG/Dot review; Dot may replace any glyph without touching markup (ids stay)."""

# One set in Dot's C_01 line language (GG/Drayton, Dec 18 cp9): round caps and joins, one weight, navy line with a green
# accent stroke. Each entry is (main, accent). The main line takes currentColor (navy by default, white on a filled
# button); the accent takes --ic-a (green). Pure UI glyphs (check, chevrons, close, plus, menu) have no accent.
P = {
 "bolt":     ('', '<path d="M13 2.75 5.5 13.25h5.75L10.5 21.25 18.5 10.5h-5.75z"/>'),
 "home":     ('<path d="M3.75 10.5 12 3.75l8.25 6.75"/><path d="M5.75 9v11.25h12.5V9"/>', '<path d="M10 20.25v-5.5h4v5.5"/>'),
 "sun":      ('<circle cx="12" cy="12" r="3.75"/>', '<path d="M12 2.75v2M12 19.25v2M2.75 12h2M19.25 12h2M5.4 5.4l1.4 1.4M17.2 17.2l1.4 1.4M5.4 18.6l1.4-1.4M17.2 6.8l1.4-1.4"/>'),
 "sun-off":  ('<circle cx="12" cy="12" r="3.75"/><path d="M12 2.75v2M2.75 12h2M19.25 12h2M5.4 5.4l1.4 1.4M17.2 6.8l1.4-1.4"/>', '<path d="m4 20 16-16"/>'),
 "tier-1":   ('<path d="M3.75 10.5 12 3.75l8.25 6.75"/><path d="M5.75 9v11.25h12.5V9"/>', '<path d="M8.75 17.5h6.5"/>'),
 "tier-2":   ('<path d="M3.75 10.5 12 3.75l8.25 6.75"/><path d="M5.75 9v11.25h12.5V9"/>', '<path d="M8.75 17.5h6.5M8.75 14.5h6.5"/>'),
 "tier-3":   ('<path d="M3.75 10.5 12 3.75l8.25 6.75"/><path d="M5.75 9v11.25h12.5V9"/>', '<path d="M8.75 17.5h6.5M8.75 14.5h6.5M8.75 11.5h6.5"/>'),
 "battery":  ('<rect x="6.75" y="4.75" width="10.5" height="16.5" rx="2"/><path d="M10 2.75h4"/>', '<path d="m12.75 9-2 3.5h2.5l-2 3.5"/>'),
 "shield":   ('<path d="M12 3 5.25 5.75v5.5c0 4.25 2.85 7.6 6.75 9.25 3.9-1.65 6.75-5 6.75-9.25v-5.5z"/>', '<path d="m9 12 2.1 2.1L15.25 10"/>'),
 "pin":      ('<path d="M12 21s-6.25-5.6-6.25-11A6.25 6.25 0 0 1 18.25 10C18.25 15.4 12 21 12 21z"/>', '<circle cx="12" cy="10" r="2.25"/>'),
 "locate":   ('<circle cx="12" cy="12" r="6.25"/><path d="M12 2.75v3M12 18.25v3M2.75 12h3M18.25 12h3"/>', '<circle cx="12" cy="12" r="1.75"/>'),
 "phone":    ('<path d="M7.6 3.75H5.25a1.5 1.5 0 0 0-1.5 1.6c.6 8.15 6.75 14.3 14.9 14.9a1.5 1.5 0 0 0 1.6-1.5V16.4l-3.75-1.5-1.9 1.9a11.2 11.2 0 0 1-4.9-4.9l1.9-1.9z"/>', ''),
 "text":     ('<path d="M4.75 5.75h14.5v10H10l-4 3.5v-3.5H4.75z"/>', '<path d="M8.25 9.5h7.5M8.25 12.5h4.5"/>'),
 "mail":     ('<rect x="3.75" y="5.75" width="16.5" height="12.5" rx="1.5"/>', '<path d="m4.5 7 7.5 6 7.5-6"/>'),
 "check":    ('<path d="m5 12.5 4.25 4.25L19 7"/>', ''),
 "menu":     ('<path d="M4 7h16M4 12h16M4 17h16"/>', ''),
 "close":    ('<path d="m6 6 12 12M18 6 6 18"/>', ''),
 "chev":     ('<path d="m9 5.5 6.5 6.5L9 18.5"/>', ''),
 "chev-d":   ('<path d="m5.5 9 6.5 6.5L18.5 9"/>', ''),
 "chev-u":   ('<path d="m5.5 15 6.5-6.5 6.5 6.5"/>', ''),
 "info":     ('<circle cx="12" cy="12" r="8.75"/>', '<path d="M12 11v5.5M12 7.75v.01"/>'),
 "warn":     ('<path d="M12 3.75 2.75 19.75h18.5z"/>', '<path d="M12 10v4.5M12 17v.01"/>'),
 "doc":      ('<path d="M6.25 3.25h8l3.5 3.5v14H6.25z"/><path d="M14 3.25v3.75h3.75"/>', '<path d="M9 12h6M9 15.5h6"/>'),
 "calendar": ('<rect x="3.75" y="5.25" width="16.5" height="15" rx="1.5"/><path d="M3.75 9.75h16.5M8 3v4M16 3v4"/>', '<path d="M8 13.5h2M14 13.5h2M8 16.75h2"/>'),
 "key":      ('<circle cx="8" cy="14.5" r="3.75"/><path d="m10.75 11.75 8.5-8.5"/>', '<path d="M16.25 6.25l2 2M14 8.5l1.75 1.75"/>'),
 "wrench":   ('<path d="M14.5 4a4.5 4.5 0 0 0-4.1 6.35L3.75 17v3.25H7l6.65-6.65A4.5 4.5 0 0 0 20 9.5l-2.75 2.75-3.5-.75-.75-3.5L15.75 5.25A4.5 4.5 0 0 0 14.5 4z"/>', ''),
 "permit":   ('<path d="M6.25 3.25h11.5v17.5H6.25z"/><path d="M9 8h6M9 11.25h6"/>', '<path d="m9.25 15.75 1.75 1.75 3.5-3.5"/>'),
 "listed":   ('<circle cx="12" cy="12" r="8.75"/>', '<path d="M8.75 8.25v5a3.25 3.25 0 0 0 6.5 0v-5"/>'),
 "hand":     ('<path d="M7.75 11.5V6.25a1.5 1.5 0 0 1 3 0v4.5M10.75 10V4.75a1.5 1.5 0 0 1 3 0V10M13.75 10.25V6a1.5 1.5 0 0 1 3 0v6.5c0 4.25-2.5 7.75-6.25 7.75-2.5 0-4-1.25-5.25-3.5l-1.9-3.4a1.45 1.45 0 0 1 2.4-1.6l2 2.25"/>', ''),
 "heat":     ('<path d="M12 21c-3.6 0-6.25-2.6-6.25-6 0-3.75 3.5-5.75 3.5-9.25 2.5 1.25 3.75 3.5 3.75 5.75 1-.5 1.75-1.5 2-2.75 1.75 1.5 3.25 3.75 3.25 6.25 0 3.4-2.65 6-6.25 6z"/>', ''),
 "fridge":   ('<rect x="6.25" y="2.75" width="11.5" height="18.5" rx="1.75"/><path d="M6.25 10h11.5"/>', '<path d="M9.25 5.75v2M9.25 12.75v3"/>'),
 "well":     ('<path d="M5 9.25h14M6.75 9.25v11.5M17.25 9.25v11.5M4.75 20.75h14.5M8 9.25 12 4.25l4 5"/>', '<path d="M12 9.25v4.25M10.75 13.5h2.5v2.5h-2.5z"/>'),
 "sump":     ('<rect x="8.25" y="5.25" width="7.5" height="5.5" rx="1"/><path d="M12 2.75v2.5M12 10.75v8.5M9 20.75h6"/>', '<path d="M3.75 13.5c1.5 0 1.5 1 3 1s1.5-1 3-1 1.5 1 3 1 1.5-1 3-1 1.5 1 3 1 1.5-1 1.5-1"/>'),
 "medical":  ('<path d="M12 20.25S3.75 15.5 3.75 9.25A4.25 4.25 0 0 1 12 7a4.25 4.25 0 0 1 8.25 2.25c0 6.25-8.25 11-8.25 11z"/>', '<path d="M7 12.25h2.75l1.5-2.5 2 4.5 1.25-2h2.5"/>'),
 "bulb":     ('<path d="M12 3.25a6 6 0 0 0-3.5 10.9c.6.45.75 1.1.75 1.85v1.25h5.5V16c0-.75.15-1.4.75-1.85A6 6 0 0 0 12 3.25z"/>', '<path d="M9 17.25h6M9.75 20.25h4.5"/>'),
 "wifi":     ('<path d="M3 9.25a13 13 0 0 1 18 0M6 12.5a8.6 8.6 0 0 1 12 0"/>', '<path d="M9 15.75a4.25 4.25 0 0 1 6 0M12 19v.01"/>'),
 "garage":   ('<path d="M3.25 9.5 12 4l8.75 5.5v11.25H3.25z"/>', '<path d="M6.75 20.75V12h10.5v8.75M6.75 14.75h10.5M6.75 17.75h10.5"/>'),
 "ev":       ('<path d="M4.75 15.25V11l1.75-4.25h8.25L16.5 11v4.25z"/><path d="M4.75 11H16.5M7.25 15.25v2M14 15.25v2"/>', '<path d="M19.25 7v4.25a1.25 1.25 0 0 1-2.5 0M18 4.25V7M20.5 4.25V7"/>'),
 "snow":     ('<path d="M12 3v18M4.2 7.5l15.6 9M4.2 16.5l15.6-9"/>', '<path d="m9.5 4.5 2.5 2 2.5-2M9.5 19.5l2.5-2 2.5 2"/>'),
 "leaf":     ('<path d="M5 19c0-8 4.5-13.25 14-14.25C19 13.5 14 18.25 6.5 18"/>', '<path d="M5 19c2.5-4 5.5-6.5 9-8.5"/>'),
 "storm":    ('<path d="M7 15.75a4 4 0 0 1-.6-7.95 5.5 5.5 0 0 1 10.6 1.2 3.4 3.4 0 0 1 .25 6.75"/>', '<path d="m12.5 13-2 3.5h3l-2 4"/>'),
 "grid":     ('<path d="M12 3 7.5 21M12 3l4.5 18M5 6.5h14"/>', '<path d="M8.75 9h6.5M7.5 14.25h9"/>'),
 "plus":     ('<path d="M12 5v14M5 12h14"/>', ''),
 "minus":    ('<path d="M5 12h14"/>', ''),
 "restart":  ('<path d="M4.75 12a7.25 7.25 0 1 0 2.2-5.2"/>', '<path d="M4.75 4.25v4.5h4.5"/>'),
 "clock":    ('<circle cx="12" cy="12" r="8.75"/>', '<path d="M12 7.5V12l3 2"/>'),
 "people":   ('<circle cx="9" cy="8.5" r="3"/><path d="M3.75 19.25a5.25 5.25 0 0 1 10.5 0"/>', '<circle cx="16.5" cy="9.25" r="2.5"/><path d="M15.25 14.25a4.5 4.5 0 0 1 5 5"/>'),
 "star":     ('<path d="m12 3.75 2.5 5.25 5.75.75-4.25 4 1.1 5.75L12 16.75 6.9 19.5 8 13.75l-4.25-4 5.75-.75z"/>', ''),
 # cp9 additions
 "panel":    ('<rect x="5.25" y="3.25" width="13.5" height="17.5" rx="1.5"/><path d="M8.5 7h7M8.5 17h7"/>', '<path d="M10.25 10.5v3M13.75 10.5v3"/>'),
 "car":      ('<path d="M3.75 16.25v-4l2-5h12.5l2 5v4z"/><path d="M3.75 12.25h16.5M6.5 16.25v2M17.5 16.25v2"/>', '<path d="M7.25 14.25h1.5M15.25 14.25h1.5"/>'),
 "door":     ('<path d="M6.25 20.75V3.25h9.5v17.5M3.75 20.75h16.5"/>', '<path d="M13 12.25v.01M18.75 8v8.5"/>'),
 "drop":     ('<path d="M12 3.25s-6 6.5-6 10.75a6 6 0 0 0 12 0C18 9.75 12 3.25 12 3.25z"/>', '<path d="M9.25 14.25a2.75 2.75 0 0 0 2.75 2.75"/>'),
 "ruler":    ('<rect x="2.75" y="8.25" width="18.5" height="7.5" rx="1.25"/>', '<path d="M6.5 8.25v3M10.25 8.25v2M14 8.25v3M17.75 8.25v2"/>'),
 "tag":      ('<path d="M3.75 12.6V4.75a1 1 0 0 1 1-1h7.85l7.65 7.65a1.25 1.25 0 0 1 0 1.75l-6.1 6.1a1.25 1.25 0 0 1-1.75 0z"/>', '<circle cx="8.5" cy="8.5" r="1.5"/>'),
 "clipboard":('<rect x="5.25" y="4.75" width="13.5" height="16.5" rx="1.5"/><path d="M9 3.25h6v3H9z"/>', '<path d="M8.5 11.5h7M8.5 15h4.5"/>'),
 "handshake":('<path d="m2.75 11.5 3-3.75 4 1.5 2.5-1.5 3.75 0 5.25 4.25"/><path d="m5.75 7.75-3 3.75 6.75 6.5a1.5 1.5 0 0 0 2.1-.05l5.6-5.95"/>', '<path d="m12.25 7.75-2.75 2.5a1.4 1.4 0 0 0 1.9 2l2.35-1.85"/>'),
 "qr":       ('<rect x="3.75" y="3.75" width="6.5" height="6.5" rx="1"/><rect x="13.75" y="3.75" width="6.5" height="6.5" rx="1"/><rect x="3.75" y="13.75" width="6.5" height="6.5" rx="1"/>', '<path d="M14 14h2.5v2.5H14zM18 18h2.25M18 14v2M14 20.25v-.01"/>'),
 "user-plus":('<circle cx="10" cy="8.25" r="3.75"/><path d="M3.25 20.25a6.75 6.75 0 0 1 13.5 0"/>', '<path d="M19 8.5v5M16.5 11h5"/>'),
 "facebook": ('<rect x="3.25" y="3.25" width="17.5" height="17.5" rx="5"/>', '<path d="M15.25 7.75H14a2.25 2.25 0 0 0-2.25 2.25v10.75M9.25 12.75h5.5"/>'),
 "instagram":('<rect x="3.25" y="3.25" width="17.5" height="17.5" rx="5"/>', '<circle cx="12" cy="12" r="3.75"/><path d="M16.75 7.25v.01"/>'),
 "threads":  ('<rect x="3.25" y="3.25" width="17.5" height="17.5" rx="5"/>', '<path d="M15.5 10.6c-.4-1.9-1.7-2.85-3.55-2.85-2.3 0-3.7 1.75-3.7 4.35 0 2.65 1.45 4.15 3.75 4.15 1.75 0 3-.9 3-2.3 0-1.35-1.1-2.05-2.65-2.05-1.35 0-2.2.6-2.2 1.5 0 .85.75 1.35 1.65 1.35 1.85 0 2.8-1.5 2.8-3.85"/>'),
 "youtube":  ('<rect x="3.25" y="3.25" width="17.5" height="17.5" rx="5"/>', '<path d="M10.25 8.9v6.2l5.25-3.1z"/>'),
 "tiktok":   ('<rect x="3.25" y="3.25" width="17.5" height="17.5" rx="5"/>', '<path d="M13 6.75v7.5a2.25 2.25 0 1 1-2.25-2.25M13 6.75c.35 1.6 1.55 2.75 3.25 2.9"/>'),
 # form option icons (owner, Dec 20: professional icons on every choice), same C_01 line grammar
 "flame":    ('<path d="M12 21c-3.4 0-6-2.5-6-5.9 0-3.6 3.3-5.6 3.3-9.1 2.4 1.2 3.6 3.4 3.6 5.6 1-.5 1.7-1.4 1.9-2.6 1.7 1.4 3.2 3.6 3.2 6.1 0 3.4-2.6 5.9-6 5.9z"/>', '<path d="M12 18.25a2 2 0 0 1-2-2c0-1.4 2-2.75 2-2.75s2 1.35 2 2.75a2 2 0 0 1-2 2z"/>'),
 "furnace":  ('<rect x="5.25" y="3.25" width="13.5" height="17.5" rx="1.5"/><path d="M5.25 9.25h13.5M8.5 6.25h3"/>', '<path d="M12 18c-1.5 0-2.5-1-2.5-2.4 0-1.5 1.4-2.3 1.4-3.85 1.1.55 1.6 1.45 1.6 2.4.4-.2.75-.6.85-1.1.75.6 1.15 1.55 1.15 2.55 0 1.4-1 2.4-2.5 2.4z"/>'),
 "boiler":   ('<rect x="6.25" y="3.25" width="11.5" height="15.5" rx="3"/><path d="M9 18.75v2M15 18.75v2"/>', '<path d="M9 9.5c1-1 2-1 3 0s2 1 3 0M9 13c1-1 2-1 3 0s2 1 3 0"/>'),
 "heat-pump":('<rect x="3.25" y="5.25" width="17.5" height="12.5" rx="1.5"/><path d="M6 17.75v1.75M18 17.75v1.75M16.5 8.25v6.5M18.5 8.25v6.5"/>', '<circle cx="9.75" cy="11.5" r="3.5"/><path d="M9.75 8v7M6.25 11.5h7"/>'),
 "baseboard":('<rect x="2.75" y="12.25" width="18.5" height="6.5" rx="1.25"/><path d="M4.75 18.75v1.5M19.25 18.75v1.5"/>', '<path d="M6.75 14.5v2M9.75 14.5v2M12.75 14.5v2M15.75 14.5v2M8 4.25c-1 1.25 1 2.25 0 3.5M12 4.25c-1 1.25 1 2.25 0 3.5M16 4.25c-1 1.25 1 2.25 0 3.5"/>'),
 "unsure":   ('<circle cx="12" cy="12" r="8.75"/>', '<path d="M9.6 9.4a2.5 2.5 0 0 1 4.85.85c0 1.65-2.45 2.2-2.45 3.6M12 16.75v.01"/>'),
 "moon":     ('<path d="M19.5 14.6A7.75 7.75 0 0 1 9.4 4.5a7.75 7.75 0 1 0 10.1 10.1z"/>', '<path d="M16 4.25v2.5M14.75 5.5h2.5"/>'),
 "sunrise":  ('<path d="M3.25 18.25h17.5M7.25 18.25a4.75 4.75 0 0 1 9.5 0"/>', '<path d="M12 7.25v3M5.6 11.1l1.6 1.6M18.4 11.1l-1.6 1.6"/>'),
 "building": ('<path d="M4.75 20.75V5.75l7.25-2.5v17.5M12 7.25l7.25 2.5v11M3.25 20.75h17.5"/>', '<path d="M7.5 9h1.5M7.5 12.5h1.5M7.5 16h1.5M15 12.5h1.5M15 16h1.5"/>'),
 "townhouse":('<path d="M2.75 11 7.25 6.75 11.75 11M12.25 11l4.5-4.25L21.25 11M4.25 9.75v11h15.5v-11M12 11v9.75"/>', '<path d="M6.25 20.75v-4h2.25v4M15.5 20.75v-4h2.25v4"/>'),
 "window-ac":('<rect x="3.75" y="4.75" width="16.5" height="14.5" rx="1.25"/><path d="M3.75 10.25h16.5"/>', '<path d="M7 13.25h10M7 15.75h10"/>'),
 "none":     ('<circle cx="12" cy="12" r="8.75"/>', '<path d="m5.8 5.8 12.4 12.4"/>'),
 "range":    ('<rect x="4.75" y="3.25" width="14.5" height="17.5" rx="1.5"/><path d="M4.75 8.25h14.5"/>', '<rect x="7.75" y="11.25" width="8.5" height="6" rx="1"/><path d="M8 5.75h.01M11 5.75h.01M14 5.75h2"/>'),
 "dryer":    ('<rect x="4.75" y="3.25" width="14.5" height="17.5" rx="1.5"/><path d="M4.75 7.25h14.5M8 5.25h.01M10.5 5.25h.01"/>', '<circle cx="12" cy="14" r="4.25"/><path d="M10 14.5c.7-.9 1.4-.9 2 0s1.3.9 2 0"/>'),
 "water-heater":('<path d="M6.75 5.5a5.25 2.25 0 0 1 10.5 0v13a5.25 2.25 0 0 1-10.5 0z"/><path d="M10 3.4V1.75M14 3.4V1.75"/>', '<path d="M12 9.5s-2 2.2-2 3.6a2 2 0 0 0 4 0c0-1.4-2-3.6-2-3.6z"/>'),
 "pool":     ('<path d="M8.25 16V5.25a2 2 0 0 1 4 0M15.75 16V5.25a2 2 0 0 1 4 0M8.25 8.5h7.5M8.25 12h7.5"/>', '<path d="M2.75 19c1.5 0 1.5 1 3 1s1.5-1 3-1 1.5 1 3 1 1.5-1 3-1 1.5 1 3 1 1.5-1 3-1"/>'),
 "g-1":      ('<path d="M4.25 17.25a7.75 7.75 0 1 1 15.5 0"/>', '<path d="M12 17.25 7.5 13.5"/><circle cx="12" cy="17.25" r="1"/>'),
 "g-2":      ('<path d="M4.25 17.25a7.75 7.75 0 1 1 15.5 0"/>', '<path d="M12 17.25V10"/><circle cx="12" cy="17.25" r="1"/>'),
 "g-3":      ('<path d="M4.25 17.25a7.75 7.75 0 1 1 15.5 0"/>', '<path d="M12 17.25l4.5-3.75"/><circle cx="12" cy="17.25" r="1"/>'),
 "pump-s":   ('<path d="M12 6.25s-4.25 4.6-4.25 7.6a4.25 4.25 0 0 0 8.5 0c0-3-4.25-7.6-4.25-7.6z"/>', '<path d="M3.75 20.25h16.5"/>'),
 "pump-l":   ('<path d="M9 4.25s-4.75 5.1-4.75 8.5a4.75 4.75 0 0 0 9.5 0C13.75 9.35 9 4.25 9 4.25z"/>', '<path d="M17 9.75s-2.75 3-2.75 5a2.75 2.75 0 0 0 5.5 0c0-2-2.75-5-2.75-5zM3.75 20.75h16.5"/>'),
 "inverter": ('<rect x="5.25" y="3.25" width="13.5" height="17.5" rx="1.75"/><path d="M8.75 17.25h1.5M13.75 17.25h1.5"/>', '<path d="M8.25 10.5c1.25-2.5 2.5-2.5 3.75 0s2.5 2.5 3.75 0"/>'),
}


import pathlib as _pl, re as _re, hashlib as _hl
_VD = _pl.Path(__file__).parent / "vendor"
VENDOR_SHA = {'dot-loads.svg': '1d6a2620516608957fd921f729f49bb24ab5699331a7ecd6f70d447284275633', 'Energy.svg': '08c9302244b204b544fb1d498971dae424471a26c88b740dca89ccb4be0e186a', 'CP3-callback.js.txt': 'e0dd41d387987c3a9f17c5ecd484f5989339969e6a45566fa14f35199cec36ff'}
for _n, _h in VENDOR_SHA.items():
    assert _hl.sha256((_VD / _n).read_bytes()).hexdigest() == _h, "vendor file changed: " + _n
# Dot's C_01 load icons (GG Brand Book PASS, Dec 18): 48 x 48 symbols with their own colors; they replace the
# frontend glyphs with the same ids. Everything else in the sprite stays the frontend set.
DOT = {m.group(2): m.group(1) for m in _re.finditer(r'(<symbol id="i-([a-z-]+)".*?</symbol>)', (_VD / "dot-loads.svg").read_text(), _re.S)}
assert sorted(DOT) == sorted(["heat", "fridge", "well", "sump", "medical", "bulb", "wifi", "garage", "ev"]), sorted(DOT)
# Form v3 (owner, Dec 20): same drawing and the same default colors, but the line follows currentColor and the accent
# follows --ic-a, so a selected tile can show the glyph white on its black circle. The vendor file stays untouched.
DOT = {k: v.replace('stroke="#09283E"', 'stroke="currentColor"').replace('stroke="#087C33"', 'style="stroke:var(--ic-a,#087C33)"')
       for k, v in DOT.items()}


# FAQ topic icons (Dec 19), drawn by the frontend in Dot's exact C_01 grammar so they sit with her load icons:
# 48 x 48, stroke 2.35, round caps and joins, navy #09283E line with one green #087C33 accent. Main line follows
# currentColor so a selected tab can stay navy and an idle one grey; the accent stays green.
D48 = {
 "t-cost":    ('<path d="M25 5H9a4 4 0 0 0-4 4v16l19 18 19-18z"/>', '<circle cx="15" cy="15" r="3.5"/><path d="M21 31l10-10"/>'),
 "t-backup":  ('<rect x="13" y="8" width="22" height="36" rx="4"/><path d="M19 4h10"/>', '<path d="M26 15l-6 10h8l-6 10"/>'),
 "t-install": ('<path d="M33 5.5a9.5 9.5 0 0 0-9 12.6L6.8 35.3a4.3 4.3 0 0 0 6.1 6.1l17.2-17.2A9.5 9.5 0 0 0 42.6 13l-5.8 5.8-6.1-1.5-1.5-6.1z"/>', '<path d="M10.2 38h.1M37 30l4 4M33 34l4 4"/>'),
 "c-grid":    ('<path d="M15 44 21 6h6l6 38M11 12h26M16 22h16M15 32h18M17 22l15 10M31 22 16 32"/>', '<path d="M8 11v4M40 11v4"/>'),
 "c-home":    ('<path d="M6 22 24 7l18 15"/><path d="M10 19v23h28V19"/>', '<path d="M20 42V30h8v12"/>'),
 "s-storm":   ('<path d="M14 28h22a8 8 0 0 0 1-16 11 11 0 0 0-21-3 9.5 9.5 0 0 0-2 19z"/>', '<path d="M26 25l-5 8h7l-5 9"/>'),
 "s-outsun":  ('<rect x="26" y="14" width="15" height="27" rx="3.5"/><path d="M30.5 10h6"/>', '<circle cx="12" cy="18" r="5"/><path d="M12 6v3M12 27v3M0.5 18h3M20.5 18h3M4 10l2 2M18 24l2 2M4 26l2-2M18 12l2-2M35 20l-3.5 6h4.5l-3.5 6"/>'),
 "s-sunny":   ('<path d="M11 28h30l-4 14H7z"/><path d="M9 35h30M20.5 28l-2.5 14M31 28l-2.5 14"/>', '<circle cx="24" cy="12" r="5"/><path d="M24 1.5v2.5M13 12h3M32 12h3M16 4l2 2M32 4l-2 2"/>'),
 "s-event":   ('<path d="M9 44 14 14h5l5 30M6 19h21M11 29h11M12 29l9 9M21 29l-9 9"/>', '<rect x="31" y="26" width="12" height="18" rx="2.5"/><path d="M35 23h4M37 6v12M32 11l5-5 5 5"/>'),
 "s-evening": ('<path d="M5 30 19 19l14 11"/><path d="M9 27v15h20V27"/>', '<path d="M37 5a8.5 8.5 0 1 0 7 13 7 7 0 0 1-7-13z"/><path d="M16 42v-7h6v7"/>'),
 "sea-winter": ('<path d="M24 5v38M7.5 14.5l33 19M7.5 33.5l33-19"/>', '<path d="m19 8 5 5 5-5M19 40l5-5 5 5M8 20.5l7-1.5-2-7M40 27.5l-7 1.5 2 7M8 27.5l7 1.5-2 7M40 20.5l-7-1.5 2-7"/>'),
 "sea-spring": ('<path d="M24 44V24"/><path d="M24 31C15 31 9 25 9 16c9 0 15 6 15 15z"/>', '<path d="M24 25c0-10 6-16 15-16 0 10-6 16-15 16z"/>'),
 "sea-summer": ('<circle cx="24" cy="24" r="8"/>', '<path d="M24 4v5M24 39v5M4 24h5M39 24h5M9.9 9.9l3.5 3.5M34.6 34.6l3.5 3.5M9.9 38.1l3.5-3.5M34.6 13.4l3.5-3.5"/>'),
 "sea-fall":   ('<path d="M41 7C23 7 9 17 9 32c0 3 1 6 2 8 15 0 30-11 30-33z"/>', '<path d="M5 43 30 18M17 31h9M22 26v-9"/>'),
 "t-own":     ('<path d="M24 4 8 10v11c0 9.5 6.8 17 16 21 9.2-4 16-11.5 16-21V10z"/>', '<path d="m17 23 5 5 9-10"/>'),
 # Explore battery systems (brand cards): key-figure labels and the category tag
 "b-energy":   ('<rect x="4" y="13" width="36" height="22" rx="4.5"/><path d="M44 20.5v7"/>', '<path d="M11.5 20v8M18.5 20v8M25.5 20v8"/>'),
 "b-power":    ('<path d="M6 36a18 18 0 1 1 36 0"/><path d="M14.1 26.1l2.1 2.1M24 22v3M33.9 26.1l-2.1 2.1"/>', '<path d="M24 36l7-10"/><circle cx="24" cy="36" r="2.6"/>'),
 "b-warranty": ('<circle cx="24" cy="19" r="13"/><path d="M17 29.5 14 44l5-3 3.5 3.5 1.5-12.7M31 29.5 34 44l-5-3-3.5 3.5-1.5-12.7"/>', '<path d="m18.5 19.5 4 4 7.5-8"/>'),
 "b-system":   ('<rect x="12" y="4" width="24" height="40" rx="4.5"/><path d="M12 18h24M19 26h10M19 31.5h10M19 37h10"/>', '<path d="M16.5 11.5c2.5-4 5-4 7.5 0s5 4 7.5 0"/>'),
 "b-battery":  ('<rect x="5" y="13" width="38" height="28" rx="4.5"/><path d="M12 13V8.5h7V13M29 13V8.5h7V13"/>', '<path d="M12.5 27h7M16 23.5v7M28.5 27h7"/>'),
 "b-inverter": ('<rect x="7" y="5" width="34" height="38" rx="4.5"/><path d="M15 35h5M28 35h5"/>', '<path d="M13 21c2.75-6 8.25-6 11 0s8.25 6 11 0"/>'),
}


def sprite():
    body = "".join('<symbol class="u" id="i-%s" viewBox="0 0 24 24">%s%s</symbol>' % (k, m, ('<g class="a">%s</g>' % a) if a else "")
                   for k, (m, a) in P.items() if k not in DOT)
    return ('<svg xmlns="http://www.w3.org/2000/svg" style="display:none" aria-hidden="true">'
            '<defs><style>symbol.u{fill:none;stroke:currentColor;stroke-width:1.35;stroke-linecap:round;stroke-linejoin:round}'
            'symbol.u .a{stroke:var(--ic-a,#087C33)}</style></defs>'
            + body + "".join(DOT.values())
            + "".join('<symbol id="i-%s" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.35" stroke-linecap="round" stroke-linejoin="round">%s<g stroke="#087C33">%s</g></symbol>' % (k, m, a) for k, (m, a) in D48.items())
            + '</svg>')


def icon(name, cls="ic", label=None):
    assert name in P or name in D48, name
    a = ('role="img" aria-label="%s"' % label) if label else 'aria-hidden="true" focusable="false"'
    return '<svg class="%s" %s><use href="#i-%s"/></svg>' % (cls, a, name)

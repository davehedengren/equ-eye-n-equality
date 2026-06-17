# Equ-Eye-ne Equality 🐴👓

> A satirical charity website dedicated to restoring the sacred **1:1
> eye-to-leg ratio** in horses — one corrective pair of glasses at a time.

Humans have it (2:2). Pirates have it (1:1). Spiders have it (8:8). Horses,
tragically, sit at **4 legs : 2 eyes** — a devastating ratio of 0.5. A single
pair of glasses adds two lenses (two new "eyes"), lifting horses to a perfect
4:4. This is, of course, a **comedy bit** — a parody site born from a stand-up
routine. No real donations are collected.

This is a fully static site: just open `index.html`. No build step, no server.

## Files

| File | Purpose |
|------|---------|
| `index.html` | The whole site (nav, hero, data chart, science, impact, tiers, voices, FAQ, footer, donate modal). |
| `styles.css` | All styling. Fraunces (display) · Hanken Grotesk (body) · Caveat (the hand-drawn chart). |
| `script.js` | Sticky nav, scroll reveals, stat counters, the interactive "give this horse glasses" ratio fixer, and the joke donate modal. |
| `generate_assets.py` | Regenerates all imagery via Gemini **Nano Banana Pro** (`gemini-3-pro-image-preview`). |
| `assets/` | Generated PNGs (hero, logo emblem, before/after, 3 testimonial portraits, favicon). |
| `.env` | Holds `GEMINI_API_KEY` (and other keys). Not needed to view the site — only to regenerate assets. |

## Preview locally

```bash
# Option A: just open the file
open index.html

# Option B: serve it (nicer; avoids any file:// quirks)
python3 -m http.server 8000
# then visit http://localhost:8000
```

## Regenerating the imagery

All images are produced by Gemini's Nano Banana Pro. The script reads
`GEMINI_API_KEY` from `.env`, skips files that already exist, and runs
generations in parallel.

```bash
pip install google-genai pillow      # one-time
python3 generate_assets.py           # generate anything missing
python3 generate_assets.py --force   # regenerate everything
python3 generate_assets.py --only hero   # just the hero image
```

Edit the `JOBS` list in `generate_assets.py` to change prompts, add assets, or
tweak aspect ratios.

## Hosting as a static site

Drop the whole folder onto any static host — no configuration required:

- **GitHub Pages** — push the repo, enable Pages on the branch root.
- **Netlify / Vercel** — drag-and-drop the folder, or connect the repo (no
  build command; publish directory is the folder itself).
- **Cloudflare Pages / S3 + CloudFront / Surge** — upload as-is.

`index.html` is the entry point; everything else is referenced with relative
paths, so it works from any subdirectory.

## A note on the bit

This is satire. Equ-Eye-ne Equality is not a real charity, the "Donate"
buttons open a friendly joke, and no money is processed. Please do not send
funds to put glasses on horses. Do, however, feel free to tell people the
spiders are at 8:8.

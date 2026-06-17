#!/usr/bin/env python3
"""Generate all image assets for the Equ-Eye-ne Equality parody charity site
using Google's Gemini Nano Banana Pro (gemini-3-pro-image-preview).

A satirical nonprofit dedicated to restoring the sacred 1:1 eye-to-leg ratio
in horses by fitting them with corrective eyewear (two lenses = two extra
"eyes" → 4 eyes : 4 legs, matching humans 2:2, pirates 1:1, spiders 8:8).

Reads GEMINI_API_KEY from the .env file (the user calls it "the.n file").

Usage:
    python3 generate_assets.py              # generate everything missing
    python3 generate_assets.py --only hero  # filter jobs by name substring
    python3 generate_assets.py --force      # regenerate even if files exist

Re-run safely: existing files are skipped unless --force is passed.
Output: assets/*.png  (+ a derived favicon.png)
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENV_FILE = ROOT / ".env"
OUT_DIR = ROOT / "assets"

MODEL = "gemini-3-pro-image-preview"          # Nano Banana Pro
FALLBACK_MODEL = "gemini-2.5-flash-image"     # Nano Banana (cheaper fallback)


def load_env() -> None:
    if not ENV_FILE.exists():
        return
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and v and k not in os.environ:
            os.environ[k] = v


# ---------------------------------------------------------------------------
# Shared style language so every asset reads as one cohesive brand: warm,
# editorial, premium-nonprofit photography with a parchment/racing-green feel.
# ---------------------------------------------------------------------------
PHOTO_STYLE = (
    "Editorial fine-art photograph, premium nonprofit campaign quality. "
    "Warm golden natural light, shallow depth of field, gentle film grain. "
    "Muted palette of cream, parchment, deep racing green, saddle tan and "
    "soft brass. Dignified, sincere, emotionally warm, cinematic. "
    "The eyeglasses are tasteful, well-fitted and clearly the focal point. "
    "Absolutely NO text, NO letters, NO logos, NO watermarks anywhere in the image."
)

JOBS = [
    {
        "name": "hero-horse",
        "aspect": "16:9",
        "prompt": (
            "A majestic chestnut horse standing in a sunlit meadow at golden "
            "hour, wearing a pair of elegant tortoiseshell eyeglasses perched "
            "perfectly on its long nose. The horse gazes thoughtfully into the "
            "distance with quiet intelligence and dignity, as if it has just "
            "finished reading something profound. Soft warm bokeh of a green "
            "pasture and distant hills behind. Wide cinematic hero composition "
            "with room on the left for a headline. " + PHOTO_STYLE
        ),
    },
    {
        "name": "logo-emblem",
        "aspect": "1:1",
        "prompt": (
            "A clean vintage charity crest LOGOMARK on a flat solid cream "
            "background: the side profile silhouette of a noble horse head "
            "wearing round eyeglasses, rendered as a two-color emblem in deep "
            "racing green and warm brass. Heraldic, balanced, minimal, like the "
            "seal of a distinguished old foundation. Centered, simple, flat "
            "vector illustration style, generous even margins. NO text, NO "
            "letters, NO words anywhere — symbol only. Square composition."
        ),
    },
    {
        "name": "before",
        "aspect": "4:5",
        "prompt": (
            "A gentle bay horse in soft daylight squinting and peering with a "
            "slightly worried, uncertain expression, NOT wearing any glasses, "
            "its eyes a little strained as it struggles to focus on something "
            "far away in a green field. Sympathetic documentary portrait that "
            "evokes mild concern, the 'before' photo of a charity transformation. "
            "Vertical portrait composition. " + PHOTO_STYLE
        ),
    },
    {
        "name": "after",
        "aspect": "4:5",
        "prompt": (
            "The same gentle bay horse, now wearing a smart pair of "
            "rectangular eyeglasses, looking confident, bright-eyed, calm and "
            "happy, standing tall in the same green field with crisp clarity. A "
            "joyful 'after' transformation portrait, full of relief and dignity. "
            "Vertical portrait composition. " + PHOTO_STYLE
        ),
    },
    {
        "name": "testimonial-1",
        "aspect": "1:1",
        "prompt": (
            "Close-up portrait of a dignified older grey horse wearing thin "
            "round gold wire-frame eyeglasses, looking wise and scholarly like a "
            "retired professor, soft studio light against a warm parchment "
            "backdrop. Square headshot composition, the face and glasses "
            "filling the frame. " + PHOTO_STYLE
        ),
    },
    {
        "name": "testimonial-2",
        "aspect": "1:1",
        "prompt": (
            "Close-up portrait of a cheerful young palomino pony wearing bold "
            "chunky colourful acetate eyeglasses, looking playful and stylish "
            "like a creative hipster, soft studio light against a warm "
            "parchment backdrop. Square headshot composition, the face and "
            "glasses filling the frame. " + PHOTO_STYLE
        ),
    },
    {
        "name": "testimonial-3",
        "aspect": "1:1",
        "prompt": (
            "Close-up portrait of a powerful black Clydesdale draft horse "
            "wearing classic gold aviator sunglasses, looking effortlessly cool "
            "and confident, soft studio light against a warm parchment backdrop. "
            "Square headshot composition, the face and glasses filling the "
            "frame. " + PHOTO_STYLE
        ),
    },
]


def extract_png(resp) -> bytes | None:
    for cand in resp.candidates or []:
        for part in cand.content.parts:
            inline = getattr(part, "inline_data", None)
            if inline and getattr(inline, "data", None):
                return inline.data
    return None


def generate_one(client, types, job, force=False) -> str:
    out = OUT_DIR / f"{job['name']}.png"
    if out.exists() and not force:
        return f"SKIP {out.name} (exists — use --force to regen)"

    for attempt, model in enumerate([MODEL, FALLBACK_MODEL]):
        try:
            # Prefer native aspect-ratio control; fall back gracefully if the
            # installed client/model build doesn't support image_config.
            cfg_kwargs = {"response_modalities": ["IMAGE", "TEXT"]}
            try:
                cfg_kwargs["image_config"] = types.ImageConfig(
                    aspect_ratio=job.get("aspect", "1:1")
                )
            except Exception:
                pass

            t0 = time.time()
            try:
                resp = client.models.generate_content(
                    model=model,
                    contents=[job["prompt"]],
                    config=types.GenerateContentConfig(**cfg_kwargs),
                )
            except Exception:
                # Retry without image_config in case the field is rejected.
                resp = client.models.generate_content(
                    model=model,
                    contents=[job["prompt"]],
                    config=types.GenerateContentConfig(
                        response_modalities=["IMAGE", "TEXT"]
                    ),
                )
            png = extract_png(resp)
            if not png:
                raise RuntimeError("no image bytes in response")
            out.write_bytes(png)
            kb = out.stat().st_size // 1024
            return f"OK   {out.name} ({kb} KB, {model}, {time.time()-t0:.1f}s)"
        except Exception as e:
            if attempt == 0:
                continue  # fall back to the cheaper model
            return f"FAIL {job['name']}: {str(e)[:160]}"
    return f"FAIL {job['name']}: exhausted models"


def make_favicon() -> str:
    """Derive a square favicon from the logo emblem."""
    src = OUT_DIR / "logo-emblem.png"
    if not src.exists():
        return "SKIP favicon (logo-emblem.png missing)"
    try:
        from PIL import Image
        img = Image.open(src).convert("RGBA")
        side = min(img.size)
        left = (img.width - side) // 2
        top = (img.height - side) // 2
        img = img.crop((left, top, left + side, top + side)).resize((256, 256), Image.LANCZOS)
        img.save(OUT_DIR / "favicon.png")
        return "OK   favicon.png (256x256)"
    except Exception as e:
        return f"FAIL favicon: {str(e)[:120]}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="filter jobs by substring of name")
    ap.add_argument("--force", action="store_true", help="overwrite existing")
    args = ap.parse_args()

    load_env()
    if "GEMINI_API_KEY" not in os.environ:
        print("error: GEMINI_API_KEY not set (looked in .env and environment)", file=sys.stderr)
        return 1

    from google import genai
    from google.genai import types

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    jobs = JOBS if not args.only else [j for j in JOBS if args.only in j["name"]]
    if not jobs:
        print("No jobs match.")
        return 1

    print(f"Generating {len(jobs)} asset(s) with {MODEL} (fallback {FALLBACK_MODEL})...")
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(generate_one, client, types, j, args.force): j for j in jobs}
        for f in as_completed(futures):
            print(" ", f.result())

    # Favicon depends on the logo emblem existing on disk.
    print(" ", make_favicon())
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

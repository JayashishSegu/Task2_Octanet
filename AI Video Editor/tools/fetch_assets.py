#!/usr/bin/env python3
"""
Telugu 3D Reels - asset fetcher (CC0 only, no attribution needed).

Downloads once into 2_assets/:
  fonts/NotoSansTelugu.ttf      (OFL, Google Fonts)
  polyhaven/hdris/<id>.hdr      (CC0, Poly Haven)
  polyhaven/textures/<id>/*     (CC0, Poly Haven)
  polyhaven/models/<id>/*       (CC0, Poly Haven, .blend)

Everything is skipped if it already exists, so re-running is cheap and safe.

Usage:
    python tools/fetch_assets.py              # starter set from the skill
    python tools/fetch_assets.py --res 4k     # bigger textures/HDRIs
    python tools/fetch_assets.py --hdri sunset_fairway --texture cobblestone_floor_04
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

# Poly Haven returns 403 without a User-Agent.
UA = "TeluguReelStudio/1.0 (Blender asset fetcher)"
API = "https://api.polyhaven.com"

FONT_URL = (
    "https://raw.githubusercontent.com/google/fonts/main/ofl/notosanstelugu/"
    "NotoSansTelugu%5Bwdth%2Cwght%5D.ttf"
)

STARTER_HDRIS = ["kloofendal_overcast", "approaching_storm"]
STARTER_TEXTURES = [
    "asphalt_02",
    "painted_plaster_wall",
    "concrete_wall_003",
    "brown_mud",
    "grass_ground",
]
STARTER_MODELS = ["street_lamp_01", "tree_small_02", "potted_plant_01"]

# Texture maps worth having; anything else in the asset is skipped.
WANTED_MAPS = ("Diffuse", "diff", "nor_gl", "Rough", "rough", "AO", "Displacement", "arm")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "2_assets")


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f}{unit}" if unit == "B" else f"{n:.1f}{unit}"
        n /= 1024.0


def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    return data if binary else json.loads(data.decode("utf-8"))


def download(url, dest):
    """Download url -> dest. Returns True if it fetched, False if already there."""
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        print(f"    ok (already there)  {os.path.relpath(dest, ROOT)}")
        return False
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".part"
    try:
        data = get(url, binary=True)
    except urllib.error.HTTPError as e:
        print(f"    FAILED {e.code}  {url}")
        return False
    except Exception as e:  # noqa: BLE001 - report and keep going
        print(f"    FAILED {e}  {url}")
        return False
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, dest)
    print(f"    got {human(len(data)):>8}  {os.path.relpath(dest, ROOT)}")
    return True


def pick(node, res, formats):
    """node = {resolution: {format: {'url': ...}}}; return the first match."""
    if res not in node:
        res = sorted(node.keys())[0]
    at_res = node[res]
    for fmt in formats:
        if fmt in at_res and "url" in at_res[fmt]:
            return at_res[fmt]
    return None


def fetch_hdri(asset_id, res):
    print(f"  HDRI {asset_id}")
    files = get(f"{API}/files/{asset_id}")
    entry = pick(files.get("hdri", {}), res, ("hdr", "exr"))
    if not entry:
        print("    FAILED: no hdr/exr in this asset")
        return
    ext = ".hdr" if entry["url"].endswith(".hdr") else ".exr"
    download(entry["url"], os.path.join(ASSETS, "polyhaven", "hdris", asset_id + ext))


def fetch_texture(asset_id, res):
    print(f"  texture {asset_id}")
    files = get(f"{API}/files/{asset_id}")
    out = os.path.join(ASSETS, "polyhaven", "textures", asset_id)
    hit = False
    for map_name, node in files.items():
        if map_name not in WANTED_MAPS or not isinstance(node, dict):
            continue
        entry = pick(node, res, ("jpg", "png", "exr"))
        if not entry:
            continue
        ext = os.path.splitext(entry["url"])[1]
        download(entry["url"], os.path.join(out, f"{asset_id}_{map_name}{ext}"))
        hit = True
    if not hit:
        print("    FAILED: no usable maps")


def fetch_model(asset_id, res):
    print(f"  model {asset_id}")
    files = get(f"{API}/files/{asset_id}")
    entry = pick(files.get("blend", {}), res, ("blend",))
    if not entry:
        print("    FAILED: no .blend in this asset")
        return
    out = os.path.join(ASSETS, "polyhaven", "models", asset_id)
    download(entry["url"], os.path.join(out, asset_id + ".blend"))
    # Textures the .blend links to, kept at their relative paths.
    for rel, inc in (entry.get("include") or {}).items():
        safe = rel.replace("\\", "/").lstrip("/")
        if ".." in safe.split("/"):
            continue
        download(inc["url"], os.path.join(out, *safe.split("/")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default="2k", help="2k (default), 4k, 8k")
    ap.add_argument("--hdri", action="append", default=[])
    ap.add_argument("--texture", action="append", default=[])
    ap.add_argument("--model", action="append", default=[])
    ap.add_argument("--skip-font", action="store_true")
    a = ap.parse_args()

    extra = a.hdri or a.texture or a.model
    hdris = a.hdri if extra else STARTER_HDRIS
    textures = a.texture if extra else STARTER_TEXTURES
    models = a.model if extra else STARTER_MODELS

    if not a.skip_font:
        print("Font (Noto Sans Telugu, OFL)")
        download(FONT_URL, os.path.join(ASSETS, "fonts", "NotoSansTelugu.ttf"))

    if hdris:
        print(f"HDRIs ({a.res}, CC0)")
        for i in hdris:
            fetch_hdri(i, a.res)
    if textures:
        print(f"Textures ({a.res}, CC0)")
        for i in textures:
            fetch_texture(i, a.res)
    if models:
        print(f"Models ({a.res}, CC0)")
        for i in models:
            fetch_model(i, a.res)

    print("\nDone. Assets live in 2_assets/")
    return 0


if __name__ == "__main__":
    sys.exit(main())

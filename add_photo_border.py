#!/usr/bin/env python3
"""
add_photo_border.py
-------------------
Scans all sub-folders inside a given root folder, finds every picture,
and writes a copy with a classic white photo-print border into a new
"border" directory that mirrors the original folder structure.

Usage:
    python add_photo_border.py [root_folder]

If no folder is given the current working directory is used.

Requirements:
    pip install Pillow
"""

import os
import sys
import argparse
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    print("ERROR: Pillow is not installed. Run:  pip install Pillow")
    sys.exit(1)

# ── Supported image extensions ────────────────────────────────────────────────
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif", ".webp"}

# ── Border settings (tweak these to taste) ────────────────────────────────────
BORDER_COLOR       = "white"      # classic white photo-print border
BORDER_SIDE_PCT    = 0.035        # side & top border  ≈  3.5 % of the longer edge
BORDER_BOTTOM_PCT  = 0.065        # bottom is a bit larger, like old lab prints


def compute_border(img: Image.Image) -> tuple[int, int, int, int]:
    """Return (left, top, right, bottom) border widths in pixels."""
    longer = max(img.width, img.height)
    side   = max(10, int(longer * BORDER_SIDE_PCT))
    bottom = max(18, int(longer * BORDER_BOTTOM_PCT))
    return (side, side, side, bottom)   # left, top, right, bottom


def add_border(src_path: Path, dst_path: Path) -> None:
    """Open an image, add a white border, and save it to dst_path."""
    with Image.open(src_path) as img:
        # Preserve original mode; convert palette images to RGB
        if img.mode in ("P", "RGBA"):
            img = img.convert("RGBA" if img.mode == "RGBA" else "RGB")

        border = compute_border(img)
        bordered = ImageOps.expand(img, border=border, fill=BORDER_COLOR)

        dst_path.parent.mkdir(parents=True, exist_ok=True)
        bordered.save(dst_path)


def find_images(root: Path):
    """Yield (src_path, relative_path) for every image in root's sub-folders."""
    for folder in sorted(root.iterdir()):
        if not folder.is_dir():
            continue                       # skip files at the root level
        if folder.name.lower() == "border":
            continue                       # never recurse into our own output dir

        for dirpath, dirnames, filenames in os.walk(folder):
            # Skip the "border" output folder if it happens to sit deeper
            dirnames[:] = [d for d in dirnames if d.lower() != "border"]
            for filename in sorted(filenames):
                ext = Path(filename).suffix.lower()
                if ext in IMAGE_EXTENSIONS:
                    src = Path(dirpath) / filename
                    yield src, src.relative_to(root)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Add a classic white photo-print border to every picture "
                    "found in the sub-folders of ROOT_FOLDER."
    )
    parser.add_argument(
        "root_folder",
        nargs="?",
        default=".",
        help="Folder whose sub-folders will be searched (default: current directory)",
    )
    parser.add_argument(
        "--border-dir",
        default="border",
        metavar="NAME",
        help="Name of the output directory created inside ROOT_FOLDER (default: border)",
    )
    args = parser.parse_args()

    root       = Path(args.root_folder).resolve()
    border_dir = root / args.border_dir

    if not root.is_dir():
        print(f"ERROR: '{root}' is not a directory.")
        sys.exit(1)

    print(f"Root folder : {root}")
    print(f"Output dir  : {border_dir}")
    print()

    processed = 0
    skipped   = 0

    for src, rel in find_images(root):
        dst = border_dir / rel
        try:
            add_border(src, dst)
            print(f"  ✓  {rel}")
            processed += 1
        except Exception as exc:
            print(f"  ✗  {rel}  →  {exc}")
            skipped += 1

    print()
    if processed == 0 and skipped == 0:
        print("No images found in any sub-folder.")
    else:
        print(f"Done!  {processed} image(s) saved to '{border_dir}'.")
        if skipped:
            print(f"       {skipped} image(s) could not be processed (see errors above).")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""One-off: copy vendor logos from MikroE general_packages into assets/logos.

    git clone --filter=blob:none --no-checkout --depth 1 --sparse \
        https://github.com/MikroElektronika/general_packages.git /tmp/gp
    git -C /tmp/gp sparse-checkout set images/mcu && git -C /tmp/gp checkout
    python scripts/import_logos.py /tmp/gp/images/mcu

Logos are trimmed to their visible pixels and scaled to 48 px height (2x the
displayed size), saved under the core_packages vendor folder name.
Needs Pillow; generate_svgs.py itself does not.
"""
import sys
from pathlib import Path

from PIL import Image

# core_packages vendor key -> file name in general_packages/images/mcu
SOURCES = {
    "abov": "abov", "adi": "ad", "arterytek": "arterytek", "cmsemicon": "cmsemicon",
    "espressif": "espressif", "geehy": "geehy", "gigadevice": "gigadevice", "hdsc": "hdsc",
    "holtek": "holtek", "infineon": "infineon", "microchip": "microchip",
    "mindmotion": "mindmotion", "nordic": "nordic", "nuvoton": "nuvoton", "nxp": "nxp",
    "renesas": "renesas", "silabs": "silabs", "sonix": "sonix", "stm": "stm32", "ti": "ti",
    "toshiba": "toshiba",
}
HEIGHT, MAX_WIDTH = 48, 240
# Logos whose wordmark is unreadable on dark: keep only the square symbol on the left.
SYMBOL_ONLY = {"nordic"}


def main() -> None:
    src = Path(sys.argv[1])
    out = Path(__file__).resolve().parent.parent / "assets" / "logos"
    out.mkdir(parents=True, exist_ok=True)
    for key, name in SOURCES.items():
        im = Image.open(src / f"{name}.png").convert("RGBA")
        bbox = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        if bbox:
            im = im.crop(bbox)
        if key in SYMBOL_ONLY:
            im = im.crop((0, 0, im.height, im.height))
        scale = min(HEIGHT / im.height, MAX_WIDTH / im.width)
        im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
        im.save(out / f"{key}.png", optimize=True)
        print(f"{key:<11} {im.width}x{im.height}  {(out / f'{key}.png').stat().st_size} B")


if __name__ == "__main__":
    main()

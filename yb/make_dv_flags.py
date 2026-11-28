"""Make the YB fork's Dolby Vision profile flags (P5, P7 FEL, P7 MEL, P7, P8).

Usage (from the repo root):
    python3 yb/make_dv_flags.py <path to signde's color/hdr/dolbyvision.png>

signde's media flags (resource.images.mediaflags.signde) only say "Dolby Vision" and color-code
FEL (green) and MEL (orange). This keeps the white "Dolby" logo from that flag and replaces the
"VISION" line with the profile, in the skin's own Inter Bold, so the flags stay the same size
(161 x 109) and line up with the other flags. Output: extras/yb/flags/dv/*.png.
The source image is in the resource add-on's zip, under resources/color/hdr/dolbyvision.png.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "extras" / "yb" / "flags" / "dv"
FONT = ROOT / "fonts" / "Inter-Bold.ttf"

LOGO_BOTTOM = 69  # rows 0-68 hold the "Dolby" logo; "VISION" sits below
TEXT_TOP, CAP_HEIGHT = 71, 21  # where signde's "VISION" line sits, and its cap height
CENTER_X = 80  # the logo's center
MAX_WIDTH = 150
COLOR = (236, 236, 236, 255)  # same white as signde's flag

FLAGS = {
    "p5": "P5",
    "p7_fel": "P7 FEL",
    "p7_mel": "P7 MEL",
    "p7": "P7",
    "p8": "P8",
}


def font_for_cap_height(cap: int) -> ImageFont.FreeTypeFont:
    size = cap
    while True:
        font = ImageFont.truetype(str(FONT), size + 1)
        if font.getbbox("H")[3] - font.getbbox("H")[1] > cap:
            return ImageFont.truetype(str(FONT), size)
        size += 1


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = Image.open(sys.argv[1]).convert("RGBA")
    logo = src.crop((0, 0, src.width, LOGO_BOTTOM))
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in FLAGS.items():
        font = font_for_cap_height(CAP_HEIGHT)
        while font.getlength(text) > MAX_WIDTH:
            font = ImageFont.truetype(str(FONT), font.size - 1)
        img = Image.new("RGBA", src.size, (0, 0, 0, 0))
        img.paste(logo, (0, 0))
        draw = ImageDraw.Draw(img)
        left, top, right, _ = draw.textbbox((0, 0), text, font=font)
        x = CENTER_X - (right - left) / 2 - left
        y = TEXT_TOP - font.getbbox("H")[1]
        draw.text((x, y), text, font=font, fill=COLOR)
        img.save(OUT / f"{name}.png", optimize=True)
        print(OUT / f"{name}.png")


if __name__ == "__main__":
    main()

"""Render Tsukcord app icons and installer artwork from the supplied tsukcord-logo.png.

Needs Pillow with PNG, ICO and ICNS support. Run after the logo changes and commit the
results. Packaging reads the generated files directly.

    python scripts/package/make_art.py
"""

import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
GUI = ROOT / "crates/tsukcord-installer-gui/assets"
LOGO = GUI / "icon/tsukcord-logo.png"
if not LOGO.exists():
    GUI = ROOT / "crates/phoecord-installer-gui/assets"
    LOGO = GUI / "icon/tsukcord-logo.png"
FONT = GUI / "fonts/Onest-SemiBold.ttf"
FONT_REGULAR = GUI / "fonts/Onest-Regular.ttf"
OUT = GUI / "installer"

# The window's palette (src/theme.rs).
BG = (0x0E, 0x0A, 0x0B)
TEXT = (0xF6, 0xED, 0xEE)
MUTED = (0xA8, 0x94, 0x9A)
ACCENT = (0xA3, 0x18, 0x2F)
ICON_BG = (0x23, 0x1F, 0x3E)


def render(size: int, logo: Image.Image) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle(
        (0, 0, size - 1, size - 1), radius=round(size * 0.22), fill=(*ICON_BG, 255)
    )
    inset = round(size * 0.07)
    mark = ImageOps.contain(logo, (size - inset * 2, size - inset * 2), Image.Resampling.LANCZOS)
    im.alpha_composite(mark, ((size - mark.width) // 2, (size - mark.height) // 2))
    return im


def glow(size: tuple[int, int], center: tuple[int, int], radius: int, alpha: int) -> Image.Image:
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x, y = center
    d.ellipse((x - radius, y - radius, x + radius, y + radius), fill=(*ACCENT, alpha))
    return layer.filter(ImageFilter.GaussianBlur(radius / 2))


def canvas(w: int, h: int, mark_at: tuple[int, int], mark: int, logo: Image.Image) -> Image.Image:
    im = Image.new("RGBA", (w, h), (*BG, 255))
    im = Image.alpha_composite(im, glow((w, h), mark_at, int(mark * 1.1), 150))
    icon = render(mark, logo)
    im.alpha_composite(icon, (mark_at[0] - mark // 2, mark_at[1] - mark // 2))
    return im


def text(im: Image.Image, xy, s: str, size: int, fill, font=FONT, anchor="la") -> None:
    ImageDraw.Draw(im).text(xy, s, font=ImageFont.truetype(str(font), size), fill=fill, anchor=anchor)


def bmp(im: Image.Image, name: str) -> None:
    im.convert("RGB").save(OUT / name, "BMP")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    with Image.open(LOGO) as source:
        logo = source.convert("RGBA")
    # Thicken the original thin strokes for small icons; leave the supplied PNG unchanged.
    alpha = logo.getchannel("A").filter(ImageFilter.MaxFilter(5))
    mark = Image.new("RGBA", logo.size, "white")
    mark.putalpha(alpha)
    logo = mark.crop(alpha.getbbox())

    # Generate every filename used by the window, shortcuts and package formats.
    icon = render(1024, logo)
    icon.save(GUI / "icon/icon-1024.png")
    icon.resize((256, 256), Image.Resampling.LANCZOS).save(GUI / "icon/icon-256.png")
    icon.save(
        GUI / "icon/icon.ico",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    icon.save(GUI / "icon/icon.icns")
    for name in ("icon-256.png", "icon-1024.png", "icon.ico"):
        shutil.copyfile(GUI / "icon" / name, GUI / "icon" / f"tsukcord-{name}")

    # NSIS: welcome / finish sidebar (164x314) and the page header (150x57).
    side = canvas(164, 314, (82, 120), 72, logo)
    text(side, (82, 186), "Tsukcord", 20, TEXT, anchor="ma")
    text(side, (82, 214), "Discord, your way", 11, MUTED, FONT_REGULAR, anchor="ma")
    bmp(side, "nsis-sidebar.bmp")
    head = canvas(150, 57, (124, 28), 34, logo)
    text(head, (10, 19), "Tsukcord", 18, TEXT)
    bmp(head, "nsis-header.bmp")

    # DMG window background (640x400): the app on the left, Applications on the right. Finder
    # draws the icon labels in black, so this one is light.
    paper, ink, soft = (0xFB, 0xF6, 0xF6), (0x2A, 0x14, 0x19), (0x8A, 0x6E, 0x74)
    dmg = Image.new("RGBA", (640, 400), (*paper, 255))
    dmg = Image.alpha_composite(dmg, glow((640, 400), (180, 190), 110, 46))
    dmg.alpha_composite(render(40, logo), (193, 43))
    text(dmg, (349, 46), "Install Tsukcord", 22, ink, anchor="ma")
    text(dmg, (320, 98), "Drag Tsukcord into Applications", 13, soft, FONT_REGULAR, anchor="ma")
    d = ImageDraw.Draw(dmg)
    d.line((266, 190, 370, 190), fill=(*ACCENT, 255), width=2)
    d.polygon([(370, 184), (381, 190), (370, 196)], fill=(*ACCENT, 255))
    dmg.convert("RGB").save(OUT / "dmg-background.png")
    print("written: icon-{256,1024}.png, icon.ico, icon.icns, tsukcord-icon-{256,1024}.png, tsukcord-icon.ico")
    print("written: nsis-sidebar.bmp, nsis-header.bmp, dmg-background.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())

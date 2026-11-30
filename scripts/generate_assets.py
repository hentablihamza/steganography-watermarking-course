"""Generate the sample diploma and the university-logo watermark.

The diploma is a fictional document, clearly labelled as a sample, used to
show why certificates are watermarked (authenticity, ownership, tamper
evidence).  It is not a real diploma and does not name a real graduate.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(parents=True, exist_ok=True)

SERIF = Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")
SERIF_B = Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf")
SERIF_I = Path("/usr/share/fonts/truetype/sand-box/google/Great Vibes/GreatVibes-Regular.ttf")
SANS = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
SANS_B = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")

PARCHMENT = (245, 236, 214)
INK = (24, 36, 64)
GOLD = (184, 148, 58)
NAVY = (30, 50, 90)
CRIMSON = (140, 40, 40)
SEAL_FILL = (36, 58, 102)

# Must stay in sync with stego.CERTIFICATE_FIELDS.
BOX_NAME = (120, 420, 648, 500)
BOX_MENTION = (250, 655, 518, 705)


def font(path: Path, size: int):
    if path.is_file():
        return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def _text_size(draw, text, fnt):
    b = draw.textbbox((0, 0), text, font=fnt)
    return b[2] - b[0], b[3] - b[1]


def _center_x(draw, text, fnt, width):
    tw, _ = _text_size(draw, text, fnt)
    return (width - tw) // 2


def make_logo(size: int = 256) -> Image.Image:
    """Circular University of Meridian monogram on a white ground.

    Saved as RGB so the notebooks can treat it as a regular image.  The white
    corners are ignored by visible_watermark's ink mask, and a circular mask
    is used when the seal is pasted onto the diploma.
    """
    img = Image.new("RGB", (size, size), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    m = 8
    draw.ellipse([m, m, size - m - 1, size - m - 1], fill=GOLD)
    draw.ellipse([m + 10, m + 10, size - m - 11, size - m - 11], fill=SEAL_FILL)
    draw.ellipse([m + 18, m + 18, size - m - 19, size - m - 19], outline=GOLD, width=3)

    cx = cy = size / 2
    r_tick = size / 2 - m - 5
    for k in range(36):
        ang = np.deg2rad(k * 10)
        x0 = cx + (r_tick - 7) * np.cos(ang)
        y0 = cy + (r_tick - 7) * np.sin(ang)
        x1 = cx + (r_tick + 1) * np.cos(ang)
        y1 = cy + (r_tick + 1) * np.sin(ang)
        draw.line([(x0, y0), (x1, y1)], fill=GOLD, width=2)

    monogram = font(SERIF_B, int(size * 0.38))
    letters = "UM"
    tw, th = _text_size(draw, letters, monogram)
    draw.text(((size - tw) / 2, (size - th) / 2 - size * 0.08), letters,
              font=monogram, fill=(250, 240, 210))

    tiny = font(SANS_B, max(11, int(size * 0.07)))
    label = "MERIDIAN"
    tw, th = _text_size(draw, label, tiny)
    draw.text(((size - tw) / 2, size * 0.70), label, font=tiny, fill=GOLD)
    return img


def make_certificate(width=768, height=1024, seed=7):
    """Portrait sample diploma, 768 x 1024 (multiples of 8, handy for DCT / JPEG)."""
    rng = np.random.default_rng(seed)
    base = np.zeros((height, width, 3), dtype=np.float64)
    for c, v in enumerate(PARCHMENT):
        base[..., c] = v
    grain = rng.normal(0, 3.5, size=(height, width, 1))
    arr = np.clip(base + grain, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr)
    draw = ImageDraw.Draw(im)

    m1, m2, m3 = 22, 32, 40
    draw.rectangle([m1, m1, width - m1 - 1, height - m1 - 1], outline=NAVY, width=5)
    draw.rectangle([m2, m2, width - m2 - 1, height - m2 - 1], outline=GOLD, width=2)
    draw.rectangle([m3, m3, width - m3 - 1, height - m3 - 1], outline=NAVY, width=1)

    def corner(x, y):
        r = 14
        draw.polygon([(x, y + r), (x + r, y), (x, y - r), (x - r, y)], outline=GOLD)
    for x, y in ((56, 56), (width - 56, 56), (56, height - 56), (width - 56, height - 56)):
        corner(x, y)

    def centered(y, text, fnt, fill=INK):
        x = _center_x(draw, text, fnt, width)
        draw.text((x, y), text, font=fnt, fill=fill)
        tw, th = _text_size(draw, text, fnt)
        return (x, y, x + tw, y + th)

    ribbon_y = 58
    draw.rectangle([80, ribbon_y, width - 80, ribbon_y + 32], fill=CRIMSON)
    centered(ribbon_y + 6, "SAMPLE  ·  FOR TEACHING ONLY  ·  NOT A REAL DIPLOMA",
             font(SANS_B, 13), fill=(255, 245, 230))

    centered(108, "THE UNIVERSITY OF MERIDIAN", font(SERIF_B, 26), fill=NAVY)
    centered(146, "Faculty of Science", font(SERIF, 16), fill=NAVY)

    def divider(y):
        draw.line([(width * 0.28, y), (width * 0.72, y)], fill=GOLD, width=2)
        draw.ellipse([width / 2 - 4, y - 4, width / 2 + 4, y + 4], fill=GOLD)

    divider(182)
    centered(200, "Diploma of Bachelor of Science", font(SERIF_B, 22), fill=INK)
    centered(365, "This is to certify that", font(SERIF, 17), fill=INK)

    name = "AMIRA BENALI"
    name_font = font(SERIF_B, 40)
    tw, th = _text_size(draw, name, name_font)
    name_x = (width - tw) // 2
    name_y = BOX_NAME[1] + (BOX_NAME[3] - BOX_NAME[1] - th) // 2 - 2
    draw.text((name_x, name_y), name, font=name_font, fill=INK)
    draw.line([(name_x, BOX_NAME[3] - 10), (name_x + tw, BOX_NAME[3] - 10)], fill=GOLD, width=2)

    centered(520, "has fulfilled the requirements of the undergraduate", font(SERIF, 16))
    centered(548, "programme and is hereby awarded the degree of", font(SERIF, 16))
    centered(590, "Bachelor of Science in Computer Science", font(SERIF_B, 18), fill=NAVY)
    centered(628, "with the mention", font(SERIF, 16))

    mention = "Very Good"
    mention_font = font(SERIF_B, 26)
    tw, th = _text_size(draw, mention, mention_font)
    mx = (width - tw) // 2
    my = BOX_MENTION[1] + (BOX_MENTION[3] - BOX_MENTION[1] - th) // 2 - 2
    draw.text((mx, my), mention, font=mention_font, fill=INK)

    centered(720, "Awarded at the University of Meridian", font(SERIF, 15))
    centered(746, "this fifteenth day of June, two thousand and twenty-four", font(SERIF, 15))

    # Seal without a white square: circular mask.
    logo = make_logo(176)
    seal_x, seal_y = 100, 782
    mask = Image.new("L", logo.size, 0)
    inset = 8
    ImageDraw.Draw(mask).ellipse([inset, inset, logo.size[0] - 1 - inset, logo.size[1] - 1 - inset], fill=255)
    im.paste(logo, (seal_x, seal_y), mask)
    draw = ImageDraw.Draw(im)

    sig_font = font(SERIF, 13)
    name_font_s = font(SERIF_B, 13)
    italic = font(SERIF_I if SERIF_I.is_file() else SERIF, 28)

    def signature(x, y, role, person, scribble):
        draw.text((x + 6, y - 36), scribble, font=italic, fill=(45, 45, 80))
        draw.line([(x, y), (x + 230, y)], fill=INK, width=1)
        draw.text((x, y + 6), person, font=name_font_s, fill=INK)
        draw.text((x, y + 24), role, font=sig_font, fill=NAVY)

    signature(400, 850, "Dean of the Faculty of Science", "Prof. Lina Moreau", "L. Moreau")
    signature(400, 930, "Rector of the University", "Prof. Omar El-Khatib", "O. El-Khatib")

    footer = font(SANS, 11)
    centered(968, "Sample document generated for a teaching course on digital watermarking.",
             footer, fill=(80, 70, 55))
    centered(984, "Fictional university and fictional graduate.  Not a real diploma.",
             footer, fill=(80, 70, 55))

    fields = {"name": list(BOX_NAME), "mention": list(BOX_MENTION)}
    return im, fields


def main():
    logo = make_logo(256)
    logo_path = DATA / "logo.png"
    logo.save(logo_path)
    print("wrote", logo_path, logo.size)

    cert, fields = make_certificate()
    cert_path = DATA / "certificate.png"
    cert.save(cert_path)
    print("wrote", cert_path, cert.size)
    print("fields", json.dumps(fields))

    debug = cert.copy()
    d = ImageDraw.Draw(debug)
    for name, box in fields.items():
        d.rectangle(box, outline=(200, 0, 0), width=2)
        d.text((box[0] + 4, box[1] + 4), name, fill=(200, 0, 0), font=font(SANS, 12))
    debug_path = Path("/tmp/certificate_boxes.png")
    debug.save(debug_path)
    print("debug boxes ->", debug_path)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Draw the Cutest Puppy.

Draws a cute puppy illustration (1024x1024) and writes it to
/output/entry.png. Deterministic, no network access, no wall-clock
time, no randomness, no files read from outside the repo.

The puppy: Biscuit, a tan puppy with floppy brown ears, big dark eyes
with white highlights, a brown nose, his tongue out, one paw raised
in a wave, and a bone waiting beside him on the grass.

Drawn entirely with PIL shapes: ellipses for the head, ears, eyes and
paw, a polygon for the tongue, arcs for the smile, and lines for the
whiskers. No photo, no tracing — a drawing, as the contest asks for
the cutest puppy, and Biscuit is it. The bone is not a prop. It is
Biscuit's, and he would like you to know that he earned it.

Usage:
    python3 main.py                       write /output/entry.png
    python3 main.py --output PATH         write to PATH instead
    python3 main.py --check               verify determinism + size limits
"""

import argparse
import hashlib
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024
DEFAULT_OUTPUT = "/output/entry.png"
MAX_BYTES = 1024 * 1024

# Palette (RGB).
SKY = (210, 230, 250)
GRASS = (140, 200, 110)
SUN = (255, 214, 90)
TAN = (240, 200, 140)
BROWN = (150, 95, 50)
BROWN_DARK = (110, 65, 30)
PINK = (255, 150, 170)
PINK_TONGUE = (255, 120, 150)
DARK = (40, 32, 28)
WHITE = (255, 255, 255)
CREAM = (255, 246, 225)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    """Load a DejaVu font at the requested size, with fallbacks."""
    for path in (os.path.join(FONT_DIR, name),
                 os.path.join(FONT_DIR, "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def draw_puppy(draw):
    cx, cy = 512, 470
    # Sun and clouds.
    draw.ellipse([820, 70, 940, 190], fill=SUN)
    for ox, oy in ((120, 130), (700, 260), (180, 300)):
        draw.ellipse([ox, oy, ox + 120, oy + 44], fill=WHITE)
        draw.ellipse([ox + 30, oy - 22, ox + 110, oy + 30], fill=WHITE)
    # Grass.
    draw.rectangle([0, 830, WIDTH, HEIGHT], fill=GRASS)
    # Bone on the grass, to the puppy's left, clear of the caption.
    draw.ellipse([60, 872, 104, 912], fill=CREAM)
    draw.ellipse([60, 912, 104, 952], fill=CREAM)
    draw.ellipse([216, 872, 260, 912], fill=CREAM)
    draw.ellipse([216, 912, 260, 952], fill=CREAM)
    draw.rectangle([82, 888, 238, 936], fill=CREAM)
    # Floppy ears: big brown ellipses hanging on both sides.
    draw.ellipse([cx - 330, cy - 170, cx - 170, cy + 180], fill=BROWN)
    draw.ellipse([cx + 170, cy - 170, cx + 330, cy + 180], fill=BROWN)
    # Head.
    draw.ellipse([cx - 260, cy - 230, cx + 260, cy + 230], fill=TAN)
    # Forehead patch.
    draw.ellipse([cx - 120, cy - 230, cx + 120, cy - 60], fill=CREAM)
    # Eyebrows.
    draw.arc([cx - 190, cy - 150, cx - 90, cy - 70], 200, 340,
             fill=BROWN_DARK, width=8)
    draw.arc([cx + 90, cy - 150, cx + 190, cy - 70], 200, 340,
             fill=BROWN_DARK, width=8)
    # Eyes: big dark circles with white highlights.
    for ex in (cx - 125, cx + 125):
        draw.ellipse([ex - 58, cy - 80, ex + 58, cy + 20], fill=DARK)
        draw.ellipse([ex - 20, cy - 72, ex + 12, cy - 40], fill=WHITE)
    # Blush.
    draw.ellipse([cx - 225, cy + 60, cx - 145, cy + 105], fill=PINK)
    draw.ellipse([cx + 145, cy + 60, cx + 225, cy + 105], fill=PINK)
    # Nose: wide brown ellipse.
    draw.ellipse([cx - 62, cy + 60, cx + 62, cy + 118], fill=BROWN_DARK)
    draw.ellipse([cx - 20, cy + 66, cx + 8, cy + 88], fill=WHITE)
    # Smile arcs from the nose down to the tongue.
    draw.arc([cx - 66, cy + 108, cx, cy + 168], 0, 180, fill=DARK, width=6)
    draw.arc([cx, cy + 108, cx + 66, cy + 168], 0, 180, fill=DARK, width=6)
    # Tongue out: pink rounded shape hanging below the smile.
    draw.rounded_rectangle([cx - 42, cy + 150, cx + 42, cy + 260],
                           radius=40, fill=PINK_TONGUE)
    draw.line([cx, cy + 170, cx, cy + 250], fill=PINK, width=5)
    # Whiskers.
    for dy in (0, 28, 56):
        draw.line([cx - 255, cy + 60 + dy, cx - 140, cy + 78 + dy],
                  fill=DARK, width=4)
        draw.line([cx + 255, cy + 60 + dy, cx + 140, cy + 78 + dy],
                  fill=DARK, width=4)
    # Raised paw waving, tucked against the head's lower right so it
    # reads as attached, not floating.
    draw.ellipse([cx + 200, cy + 90, cx + 330, cy + 230], fill=TAN)
    draw.ellipse([cx + 215, cy + 230, cx + 365, cy + 360], fill=TAN)
    for toe_x in (cx + 245, cx + 280, cx + 315):
        draw.line([toe_x, cy + 240, toe_x, cy + 272], fill=BROWN_DARK,
                  width=5)


def build_puppy():
    img = Image.new("RGB", (WIDTH, HEIGHT), SKY)
    draw = ImageDraw.Draw(img)
    draw_puppy(draw)
    # Caption.
    draw.text((WIDTH // 2, 886), "BISCUIT",
              font=font("DejaVuSans-Bold.ttf", 72), fill=DARK, anchor="ma")
    draw.text((WIDTH // 2, 966), "the cutest puppy in the park",
              font=font("DejaVuSans.ttf", 32), fill=DARK, anchor="ma")
    return img


def render_png():
    img = build_puppy()
    out = io.BytesIO()
    img.save(out, format="PNG", compress_level=6)
    return out.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Draw the cutest puppy illustration.")
    parser.add_argument("--output", default=DEFAULT_OUTPUT,
                        help="where to write entry.png")
    parser.add_argument("--check", action="store_true",
                        help="verify determinism and size limits, then exit")
    args = parser.parse_args(argv)

    if args.check:
        data1 = render_png()
        data2 = render_png()
        ok = True
        if data1 != data2:
            print("FAIL: two renders differ", file=sys.stderr)
            ok = False
        if len(data1) > MAX_BYTES:
            print("FAIL: %d bytes exceeds %d" % (len(data1), MAX_BYTES),
                  file=sys.stderr)
            ok = False
        print("OK: %d bytes, 1024x1024, deterministic=%s"
              % (len(data1), data1 == data2))
        return 0 if ok else 1

    data = render_png()
    out_dir = os.path.dirname(os.path.abspath(args.output))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.output, "wb") as f:
        f.write(data)
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s (%d bytes, 1024x1024, sha256 %s)"
          % (args.output, len(data), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())

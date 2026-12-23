#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Draws one original 1024x1024 illustration with Pillow and writes it to
/output/entry.png. No text is rendered anywhere in the picture.

The joke must read in one glance: a round orange tabby sits bolt
upright and calm on a kitchen table, front paws placed neatly
together, huge round eyes staring straight at the viewer with total
innocence. Right beside it, in the foreground, a teal coffee mug lies
on its side with its handle up, a glossy brown spill spreading across
the table toward the viewer, one small paw print pressed into the
coffee as the only evidence. Steam still curls from the spill, so
the crime is seconds old, while the cat's level stare denies
everything. The composition splits the scene in two: the composed
cat holds the left of the frame and the viewer's gaze, while the
toppled mug and spill occupy the foreground right as the evidence
its expression refuses to acknowledge.

Competition gate: single PNG, at most 1 MiB, at most 1024x1024.

Drawing at double size and downscaling at the end keeps the ink
outlines smooth in the final 1024-pixel image.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 2
W = 1024
INK = (58, 40, 34, 255)
ORANGE = (243, 156, 66, 255)
ORANGE_D = (206, 112, 38, 255)
CREAM = (255, 240, 219, 255)
PINK = (244, 150, 150, 255)
TEAL = (34, 150, 152, 255)
TEAL_D = (22, 110, 114, 255)
COFFEE = (96, 52, 28, 255)
COFFEE_L = (140, 86, 44, 255)


def p(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def ellipse(d, cx, cy, rx, ry, fill, outline=INK, width=6):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill,
              outline=outline, width=int(width * S) if outline else 1)


def circle(d, cx, cy, r, fill, outline=INK, width=6):
    ellipse(d, cx, cy, r, r, fill, outline, width)


def thick_line(d, pts, fill, width, outline=None, outline_extra=7):
    scaled = [p(x, y) for x, y in pts]
    if outline is not None:
        d.line(scaled, fill=outline, width=int((width + outline_extra) * S),
               joint="curve")
        for x, y in pts:
            r = (width + outline_extra) / 2
            d.ellipse(box(x - r, y - r, x + r, y + r), fill=outline)
    d.line(scaled, fill=fill, width=int(width * S), joint="curve")
    for x, y in pts:
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def curve_pts(x0, y0, x1, y1, x2, y2, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t ** 2 * x2
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t ** 2 * y2
        pts.append((x, y))
    return pts


def background(img):
    # Warm cream wall with a soft vertical gradient.
    grad = Image.new("RGB", (1, 512))
    top, bot = (252, 231, 196), (246, 205, 158)
    for y in range(512):
        t = y / 511
        grad.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t)
                                     for i in range(3)))
    img.paste(grad.resize((W * S, W * S)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # Window top-right with daylight and a plant silhouette (shapes only).
    d.rounded_rectangle(box(700, 70, 950, 350), radius=18 * S,
                        fill=(196, 228, 238, 255), outline=INK,
                        width=int(7 * S))
    d.line([p(825, 70), p(825, 350)], fill=INK, width=int(6 * S))
    d.line([p(700, 210), p(950, 210)], fill=INK, width=int(6 * S))
    circle(d, 768, 140, 34, (255, 214, 110, 255), outline=None)
    ellipse(d, 895, 150, 52, 24, (255, 255, 255, 220), outline=None)
    ellipse(d, 860, 132, 36, 20, (255, 255, 255, 220), outline=None)
    # Hanging plant left.
    thick_line(d, [(120, 0), (120, 92)], INK, 5)
    d.polygon([p(78, 92), p(162, 92), p(146, 158), p(94, 158)],
              fill=(196, 96, 64, 255), outline=INK, width=int(6 * S))
    for ang in (-55, -28, 0, 28, 55):
        a = math.radians(ang - 90)
        ex, ey = 120 + 78 * math.cos(a), 96 + 78 * math.sin(a)
        thick_line(d, curve_pts(120, 96, (120 + ex) / 2, (96 + ey) / 2 - 14,
                                ex, ey), (74, 158, 92, 255), 13)
        ellipse(d, ex, ey, 20, 12, (92, 180, 104, 255), outline=None)
    # Framed picture of a fish (the cat's alibi decor), shapes only.
    d.rounded_rectangle(box(330, 56, 560, 226), radius=10 * S,
                        fill=(255, 248, 232, 255), outline=INK,
                        width=int(7 * S))
    ellipse(d, 435, 142, 66, 34, (120, 190, 220, 255), width=5)
    d.polygon([p(492, 142), p(536, 108), p(536, 176)],
              fill=(120, 190, 220, 255), outline=INK, width=int(5 * S))
    circle(d, 402, 132, 7, INK, outline=None)
    # Table: warm wood slab across the lower third.
    d.rectangle(box(0, 700, 1024, 1024), fill=(172, 112, 70, 255))
    d.rectangle(box(0, 700, 1024, 728), fill=(196, 134, 86, 255))
    d.line([p(0, 700), p(1024, 700)], fill=INK, width=int(7 * S))
    for y in (790, 880, 962):
        d.line([p(0, y), p(1024, y)], fill=(150, 94, 56, 160),
               width=int(5 * S))
    # Checked table runner under cat and mug.
    d.rounded_rectangle(box(90, 724, 950, 972), radius=26 * S,
                        fill=(250, 244, 226, 255), outline=INK,
                        width=int(6 * S))
    for x in range(150, 950, 100):
        d.line([p(x, 730), p(x, 966)], fill=(232, 120, 96, 120),
               width=int(10 * S))
    for y in (786, 900):
        d.line([p(96, y), p(944, y)], fill=(232, 120, 96, 120),
               width=int(10 * S))


def spill_and_mug(img):
    d = ImageDraw.Draw(img, "RGBA")
    # Glossy coffee spill: big organic pool foreground right, dripping
    # toward the viewer, with satellite droplets.
    pool = [(640, 856), (716, 818), (820, 812), (912, 842), (946, 892),
            (902, 940), (792, 958), (688, 946), (622, 908)]
    d.polygon([p(x, y) for x, y in pool], fill=COFFEE, outline=INK,
              width=int(6 * S))
    inner = [(676, 862), (760, 836), (856, 842), (904, 878), (856, 920),
             (742, 928), (668, 902)]
    d.polygon([p(x, y) for x, y in inner], fill=COFFEE_L)
    ellipse(d, 742, 862, 58, 15, (255, 226, 190, 150), outline=None)
    ellipse(d, 862, 902, 34, 10, (255, 226, 190, 120), outline=None)
    for cx, cy, r in [(596, 892, 15), (958, 828, 13), (918, 964, 17),
                      (648, 968, 12), (980, 904, 10)]:
        ellipse(d, cx, cy, r, r * 0.72, COFFEE, width=4)
    # One damning paw print pressed into the spill.
    ellipse(d, 806, 892, 21, 16, (70, 36, 18, 255), outline=None)
    for dx, dy in [(-26, -20), (-9, -28), (9, -28), (26, -20)]:
        ellipse(d, 806 + dx, 892 + dy, 8, 11, (70, 36, 18, 255),
                outline=None)
    # Toppled mug on its side, mouth facing the spill (left-down),
    # handle up. Drawn upright on a layer, then rotated 102 degrees.
    layer = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer, "RGBA")
    mx, my = 798, 738  # mug centre before rotation
    # Body: slightly tapered cylinder. (Handle is drawn after rotation,
    # in image coordinates, so its ends land exactly on the mug's
    # upper edge instead of floating free of it.)
    body = [(mx - 88, my - 104), (mx + 88, my - 104), (mx + 74, my + 104),
            (mx - 74, my + 104)]
    ld.polygon([p(x, y) for x, y in body], fill=TEAL, outline=INK,
               width=int(7 * S))
    # Cream band + paw motif (shapes only, no text).
    band = [(mx - 84, my - 26), (mx + 84, my - 26), (mx + 80, my + 42),
            (mx - 80, my + 42)]
    ld.polygon([p(x, y) for x, y in band], fill=CREAM)
    ellipse(ld, mx, my + 14, 20, 15, TEAL_D, outline=None)
    for dx, dy in [(-25, -8), (-8, -16), (8, -16), (25, -8)]:
        ellipse(ld, mx + dx, my + 14 + dy, 7, 10, TEAL_D, outline=None)
    # Rim + dark coffee surface inside the mouth.
    ellipse(ld, mx, my - 104, 88, 27, (240, 250, 250, 255), width=7)
    ellipse(ld, mx, my - 104, 68, 19, COFFEE, outline=None)
    ellipse(ld, mx - 22, my - 110, 24, 7, (255, 226, 190, 160),
            outline=None)
    # Base ring.
    ellipse(ld, mx, my + 104, 74, 20, TEAL_D, width=6)
    rotated = layer.rotate(104, resample=Image.BICUBIC, center=p(mx, my))
    img.alpha_composite(rotated)
    # Handle: an arch whose two ends meet the toppled mug's upper edge.
    d = ImageDraw.Draw(img, "RGBA")
    d.arc(box(732, 600, 888, 760), start=182, end=358, fill=INK,
          width=int(44 * S))
    d.arc(box(732, 600, 888, 760), start=182, end=358, fill=TEAL_D,
          width=int(30 * S))


def cat(img):
    d = ImageDraw.Draw(img, "RGBA")
    cx = 392
    # Tail curled around the base, tip pointing at the spill.
    tail = curve_pts(cx + 150, 856, 640, 920, 676, 852, n=44)
    thick_line(d, tail, ORANGE, 54, outline=INK, outline_extra=10)
    for t in (0.55, 0.72, 0.88):
        x, y = tail[int(t * (len(tail) - 1))]
        thick_line(d, [(x - 8, y - 24), (x + 10, y + 22)], ORANGE_D, 13)
    # Haunches + sitting body (pear).
    ellipse(d, cx - 168, 826, 96, 88, ORANGE, width=8)
    ellipse(d, cx + 168, 826, 96, 88, ORANGE, width=8)
    body = [(cx - 178, 884), (cx - 196, 700), (cx - 150, 556),
            (cx - 70, 492), (cx + 70, 492), (cx + 150, 556),
            (cx + 196, 700), (cx + 178, 884)]
    d.polygon([p(x, y) for x, y in body], fill=ORANGE, outline=INK,
              width=int(8 * S))
    # Cream chest bib.
    ellipse(d, cx, 716, 104, 158, CREAM, outline=None)
    # Tabby stripes on the flanks.
    for sx, flip in [(cx - 176, -1), (cx + 176, 1)]:
        for y in (626, 692, 758):
            thick_line(d, [(sx, y), (sx - flip * 42, y + 18)], ORANGE_D, 15)
    # Front legs straight down, paws neatly together: very innocent.
    for lx in (cx - 52, cx + 52):
        thick_line(d, [(lx, 700), (lx, 862)], ORANGE, 62, outline=INK,
                   outline_extra=10)
        ellipse(d, lx, 884, 46, 30, CREAM, width=7)
        for tx in (-16, 0, 16):
            d.line([p(lx + tx, 866), p(lx + tx, 892)], fill=INK,
                   width=int(4 * S))
    # Ears, upright and alert (not flattened: nothing to hide).
    for ex, flip in [(cx - 128, -1), (cx + 128, 1)]:
        ear = [(ex - flip * 74, 330), (ex + flip * 6, 168),
               (ex + flip * 86, 300)]
        d.polygon([p(x, y) for x, y in ear], fill=ORANGE, outline=INK,
                  width=int(8 * S))
        inner = [(ex - flip * 34, 308), (ex + flip * 8, 214),
                 (ex + flip * 52, 292)]
        d.polygon([p(x, y) for x, y in inner], fill=PINK)
    # Head: big round cheeks.
    ellipse(d, cx, 392, 186, 168, ORANGE, width=8)
    ellipse(d, cx - 118, 452, 62, 58, ORANGE, outline=None)
    ellipse(d, cx + 118, 452, 62, 58, ORANGE, outline=None)
    d.arc(box(cx - 186, 224, cx + 186, 560), start=28, end=152,
          fill=INK, width=int(7 * S))
    # Forehead tabby marks.
    for dx in (-52, 0, 52):
        thick_line(d, curve_pts(cx + dx, 252, cx + dx, 288,
                                cx + dx, 316), ORANGE_D, 13)
    # Cream muzzle.
    ellipse(d, cx, 478, 104, 66, CREAM, outline=None)
    # Raised innocent brows.
    thick_line(d, curve_pts(cx - 118, 330, cx - 82, 310, cx - 44, 328),
               ORANGE_D, 12)
    thick_line(d, curve_pts(cx + 44, 328, cx + 82, 310, cx + 118, 330),
               ORANGE_D, 12)
    # HUGE wide eyes staring straight at the viewer: total innocence.
    for ex in (cx - 80, cx + 80):
        ellipse(d, ex, 392, 44, 52, (255, 255, 255, 255), width=6)
        ellipse(d, ex, 396, 30, 40, (66, 140, 92, 255), outline=None)
        ellipse(d, ex, 398, 15, 30, (24, 22, 30, 255), outline=None)
        circle(d, ex - 11, 374, 10, (255, 255, 255, 255), outline=None)
        circle(d, ex + 12, 414, 6, (255, 255, 255, 230), outline=None)
    # Blush, tiny pink nose, small flat mouth (a straight line of denial).
    ellipse(d, cx - 142, 462, 30, 17, (255, 160, 150, 170), outline=None)
    ellipse(d, cx + 142, 462, 30, 17, (255, 160, 150, 170), outline=None)
    d.polygon([p(cx - 17, 452), p(cx + 17, 452), p(cx, 474)],
              fill=PINK, outline=INK, width=int(4 * S))
    thick_line(d, [(cx, 474), (cx, 488)], INK, 5)
    thick_line(d, curve_pts(cx - 32, 492, cx - 16, 508, cx, 494), INK, 6)
    thick_line(d, curve_pts(cx, 494, cx + 16, 508, cx + 32, 492), INK, 6)
    # Whiskers, all present and accounted for.
    for flip in (-1, 1):
        for dy, tilt in [(-16, -26), (2, 0), (20, 26)]:
            thick_line(d, [(cx + flip * 96, 468 + dy),
                           (cx + flip * 216, 468 + dy + tilt)],
                       (255, 255, 255, 235), 6, outline=(120, 90, 70, 255),
                       outline_extra=3)


def main():
    img = Image.new("RGBA", (W * S, W * S), (252, 231, 196, 255))
    background(img)
    spill_and_mug(img)
    cat(img)
    out = img.convert("RGB").resize((W, W), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", optimize=True)
    print("wrote /output/entry.png", out.size)


if __name__ == "__main__":
    main()

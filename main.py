#!/usr/bin/env python3
"""Night Shift Operator — retro mission patch, drawn fresh with Pillow.

One square 1024x1024 picture: a circular embroidered mission patch for the
crew who keep the lights on while the world sleeps. An owl operator in a
headset works a glowing retro console under a crescent moon; amber screens,
a 3 A.M. clock, coffee steam and stitch rings sell the night shift.
Deterministic: same bytes on every run.
"""
import hashlib
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 1024
CX = CY = S // 2
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_M = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

NAVY = (16, 22, 48)
NAVY2 = (24, 34, 72)
CREAM = (246, 234, 205)
AMBER = (240, 180, 41)
ORANGE = (232, 106, 51)
TEAL = (45, 196, 182)
RED = (196, 52, 52)
BROWN = (94, 58, 36)
TAN = (196, 148, 96)


def font(path, size):
    return ImageFont.truetype(path, size)


def arc_text(img, text, radius, start_deg, end_deg, size, fill, flip=False):
    """Letters along a circular arc, each rotated tangent to the ring."""
    f = font(FONT_B, size)
    n = len(text)
    for i, ch in enumerate(text):
        t = i / max(1, n - 1)
        ang = math.radians(start_deg + (end_deg - start_deg) * t)
        x = CX + radius * math.cos(ang)
        y = CY + radius * math.sin(ang)
        tile = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile)
        d.text((size, size), ch, font=f, fill=fill + (255,), anchor="mm")
        rot = -math.degrees(ang) - 90
        if flip:
            rot += 180
        tile = tile.rotate(rot, resample=Image.BICUBIC, center=(size, size))
        img.alpha_composite(tile, (int(x - size), int(y - size)))


def stitch_ring(d, r, color, width=5, dash=14, gap=10):
    circ = 2 * math.pi * r
    steps = int(circ / (dash + gap))
    for i in range(steps):
        a0 = 2 * math.pi * i / steps
        a1 = a0 + (dash / circ) * 2 * math.pi
        d.arc([CX - r, CY - r, CX + r, CY + r],
              math.degrees(a0), math.degrees(a1), fill=color, width=width)


def star(d, x, y, r, color):
    d.polygon([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y),
               (x + r * 0.28, y + r * 0.28), (x, y + r),
               (x - r * 0.28, y + r * 0.28), (x - r, y),
               (x - r * 0.28, y - r * 0.28)], fill=color)


def main():
    rng = random.Random(300)  # 3 A.M., naturally
    img = Image.new("RGBA", (S, S), (10, 12, 28, 255))
    d = ImageDraw.Draw(img, "RGBA")

    # backdrop: deep night + scattered stars outside the patch
    for i in range(32):
        y = i * 32
        d.rectangle([0, y, S, y + 32],
                    fill=(10 + i // 3, 12 + i // 3, 28 + i // 2, 255))
    for _ in range(90):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        if math.hypot(x - CX, y - CY) > 505:
            star(d, x, y, rng.uniform(3, 7), (246, 234, 205, 140))

    # ---- patch body: merrowed edge, rings, fabric -----------------------
    d.ellipse([CX - 492, CY - 492, CX + 492, CY + 492], fill=ORANGE)
    for i in range(72):  # scalloped merrow stitches
        a = 2 * math.pi * i / 72
        x, y = CX + 478 * math.cos(a), CY + 478 * math.sin(a)
        d.ellipse([x - 17, y - 17, x + 17, y + 17],
                  fill=AMBER if i % 2 else ORANGE)
    d.ellipse([CX - 466, CY - 466, CX + 466, CY + 466], fill=NAVY)
    d.ellipse([CX - 466, CY - 466, CX + 466, CY + 466],
              outline=CREAM, width=6)
    stitch_ring(d, 448, AMBER, width=5)
    # inner scene disc
    d.ellipse([CX - 348, CY - 348, CX + 348, CY + 348], fill=NAVY2)
    d.ellipse([CX - 348, CY - 348, CX + 348, CY + 348],
              outline=AMBER, width=7)
    stitch_ring(d, 330, (246, 234, 205, 200), width=4, dash=11, gap=9)

    scene = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scene, "RGBA")
    # sky gradient bands inside the disc
    for i in range(28):
        y = CY - 348 + i * 25
        c = tuple(int(NAVY2[k] + (52 - NAVY2[k]) * i / 27) if k == 2
                  else int(NAVY2[k] + (38 - NAVY2[k]) * i / 27)
                  for k in range(3))
        sd.rectangle([CX - 348, y, CX + 348, y + 25], fill=c + (255,))
    for _ in range(130):  # stars
        x, y = rng.uniform(CX - 330, CX + 330), rng.uniform(CY - 330, CY + 120)
        if math.hypot(x - CX, y - CY) < 335:
            star(sd, x, y, rng.uniform(2.5, 6.5), CREAM + (220,))
    # crescent moon, upper right
    sd.ellipse([CX + 150, CY - 318, CX + 292, CY - 176], fill=AMBER)
    sd.ellipse([CX + 196, CY - 330, CX + 330, CY - 196], fill=(30, 40, 82, 255))
    star(sd, CX + 128, CY - 300, 13, CREAM)
    # distant skyline silhouettes with lit windows
    base = CY + 196
    for bx, bw, bh in [(-330, 92, 150), (-248, 70, 205), (-186, 84, 128),
                       (196, 78, 168), (266, 72, 118)]:
        sd.rectangle([CX + bx, base - bh, CX + bx + bw, base],
                     fill=(12, 16, 38, 255))
        for wy in range(base - bh + 16, base - 14, 26):
            for wx in range(CX + bx + 12, CX + bx + bw - 10, 24):
                if rng.random() < 0.55:
                    sd.rectangle([wx, wy, wx + 9, wy + 12],
                                 fill=AMBER + (235,))

    # ---- retro console desk ---------------------------------------------
    desk_y = CY + 196
    sd.polygon([(CX - 300, desk_y), (CX + 300, desk_y),
                (CX + 338, CY + 348), (CX - 338, CY + 348)],
               fill=(34, 30, 58, 255))
    sd.line([(CX - 300, desk_y), (CX + 300, desk_y)], fill=AMBER, width=6)
    # three glowing monitors
    screens = [(-268, -38, 150, 118, TEAL), (-92, -78, 184, 142, AMBER),
               (118, -38, 150, 118, TEAL)]
    for sx, sy, sw, sh, glow in screens:
        x0, y0 = CX + sx, desk_y + sy - sh + 60
        sd.rounded_rectangle([x0 - 10, y0 - 10, x0 + sw + 10, y0 + sh + 10],
                             16, fill=(20, 18, 40, 255), outline=CREAM, width=4)
        sd.rounded_rectangle([x0, y0, x0 + sw, y0 + sh], 10,
                             fill=tuple(int(v * 0.28) for v in glow) + (255,))
        # waveform / graph lines
        pts = [(x0 + 12 + i * (sw - 24) / 9,
                y0 + sh * 0.62 - abs(math.sin(i * 1.35 + sx)) * sh * 0.34)
               for i in range(10)]
        sd.line(pts, fill=glow, width=6, joint="curve")
        for r_ in range(3):  # status rows
            sd.rectangle([x0 + 14, y0 + 14 + r_ * 20,
                          x0 + 14 + (sw - 60) * (0.9 - r_ * 0.22),
                          y0 + 24 + r_ * 20], fill=glow + (200,))
        sd.rectangle([x0 + sw / 2 - 8, y0 + sh + 10, x0 + sw / 2 + 8,
                      max(y0 + sh + 22, desk_y + 4)], fill=CREAM)
    # blinking indicator lamps + chunky keys on the desk
    for i in range(9):
        x = CX - 244 + i * 60
        col = [RED, AMBER, TEAL][i % 3]
        sd.ellipse([x, desk_y + 12, x + 22, desk_y + 34], fill=col,
                   outline=CREAM, width=3)
    # (desk front stays clean so the motto ribbon reads first)

    # ---- the operator: owl in a headset, centre stage -------------------
    ox, oy = CX, CY + 6
    # body / flight jacket
    sd.ellipse([ox - 118, oy + 58, ox + 118, oy + 238], fill=(58, 74, 52, 255))
    sd.polygon([(ox - 34, oy + 86), (ox + 34, oy + 86), (ox, oy + 190)],
               fill=CREAM)  # shirt V
    sd.line([(ox, oy + 120), (ox, oy + 226)], fill=ORANGE, width=9)  # zip
    # wings resting on the console
    sd.polygon([(ox - 104, oy + 110), (ox - 196, oy + 196),
                (ox - 128, oy + 212), (ox - 70, oy + 160)], fill=BROWN)
    sd.polygon([(ox + 104, oy + 110), (ox + 196, oy + 196),
                (ox + 128, oy + 212), (ox + 70, oy + 160)], fill=BROWN)
    # head
    sd.ellipse([ox - 112, oy - 128, ox + 112, oy + 96], fill=TAN)
    sd.polygon([(ox - 108, oy - 84), (ox - 62, oy - 158), (ox - 34, oy - 96)],
               fill=BROWN)  # ear tufts
    sd.polygon([(ox + 108, oy - 84), (ox + 62, oy - 158), (ox + 34, oy - 96)],
               fill=BROWN)
    sd.ellipse([ox - 88, oy - 96, ox + 88, oy + 72], fill=CREAM)  # face disc
    # wide-awake eyes (the whole job)
    for ex in (-42, 42):
        sd.ellipse([ox + ex - 34, oy - 62, ox + ex + 34, oy + 6], fill=(255, 255, 255))
        sd.ellipse([ox + ex - 34, oy - 62, ox + ex + 34, oy + 6],
                   outline=BROWN, width=5)
        sd.ellipse([ox + ex - 15, oy - 44, ox + ex + 15, oy - 14], fill=NAVY)
        sd.ellipse([ox + ex - 6, oy - 40, ox + ex + 4, oy - 30], fill=(255, 255, 255))
    sd.polygon([(ox - 17, oy + 2), (ox + 17, oy + 2), (ox, oy + 34)],
               fill=ORANGE)  # beak
    # headset: band, cups, boom mic
    sd.arc([ox - 124, oy - 150, ox + 124, oy + 78], 180, 360,
           fill=RED, width=17)
    for hx in (-124, 96):
        sd.rounded_rectangle([ox + hx, oy - 52, ox + hx + 30, oy + 34], 13,
                             fill=RED, outline=CREAM, width=4)
    sd.arc([ox + 40, oy - 6, ox + 150, oy + 92], 8, 96, fill=CREAM, width=8)
    sd.ellipse([ox + 34, oy + 58, ox + 62, oy + 86], fill=AMBER,
               outline=CREAM, width=3)
    # name tag + tiny winged badge on the jacket
    sd.rounded_rectangle([ox + 44, oy + 128, ox + 112, oy + 156], 6,
                         fill=AMBER)
    sd.text((ox + 78, oy + 142), "OWL-1", font=font(FONT_M, 19),
            fill=NAVY, anchor="mm")
    star(sd, ox - 74, oy + 142, 17, AMBER)

    # coffee mug with steam, left of the operator
    mx, my = CX + 212, desk_y + 26
    sd.rounded_rectangle([mx, my - 52, mx + 62, my + 6], 9, fill=RED,
                         outline=CREAM, width=4)
    sd.arc([mx + 48, my - 44, mx + 92, my - 2], -80, 80, fill=CREAM, width=8)
    star(sd, mx + 31, my - 24, 13, CREAM)
    for dx in (16, 34, 50):
        pts = [(mx + dx + 7 * math.sin(t / 9 + dx), my - 62 - t)
               for t in range(0, 52, 6)]
        sd.line(pts, fill=(246, 234, 205, 210), width=6, joint="curve")
    # wall clock reading 3:00, right side
    kx, ky = CX + 252, CY - 128
    sd.ellipse([kx - 52, ky - 52, kx + 52, ky + 52], fill=CREAM,
               outline=ORANGE, width=8)
    for i in range(12):
        a = 2 * math.pi * i / 12
        sd.line([(kx + 40 * math.cos(a), ky + 40 * math.sin(a)),
                 (kx + 47 * math.cos(a), ky + 47 * math.sin(a))],
                fill=NAVY, width=4)
    sd.line([(kx, ky), (kx, ky - 36)], fill=NAVY, width=8)       # minute: 12
    sd.line([(kx, ky), (kx + 27, ky)], fill=RED, width=9)        # hour: 3
    sd.ellipse([kx - 7, ky - 7, kx + 7, ky + 7], fill=NAVY)

    # clip scene to the inner disc, then paste
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([CX - 348, CY - 348, CX + 348, CY + 348],
                                 fill=255)
    img.paste(scene, (0, 0), Image.composite(scene.split()[3],
                                             Image.new("L", (S, S), 0), mask))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([CX - 348, CY - 348, CX + 348, CY + 348],
              outline=AMBER, width=7)

    # ---- ring lettering ---------------------------------------------------
    arc_text(img, "NIGHT SHIFT", 404, -164, -16, 72, CREAM)
    arc_text(img, "OPERATOR", 402, 152, 28, 66, AMBER, flip=True)
    d = ImageDraw.Draw(img, "RGBA")
    star(d, CX - 404, CY, 24, ORANGE)
    star(d, CX + 404, CY, 24, ORANGE)
    # motto ribbon across the bottom of the scene
    ry = CY + 238
    d.polygon([(CX - 232, ry - 4), (CX - 272, ry + 24), (CX - 232, ry + 52)],
              fill=RED)
    d.polygon([(CX + 232, ry - 4), (CX + 272, ry + 24), (CX + 232, ry + 52)],
              fill=RED)
    d.rounded_rectangle([CX - 234, ry - 10, CX + 234, ry + 58], 14,
                        fill=ORANGE, outline=CREAM, width=5)
    d.text((CX, ry + 24), "KEEP THE LIGHTS ON", font=font(FONT_B, 35),
           fill=(255, 250, 238), anchor="mm")

    # fabric grain over the whole patch
    grain = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grain)
    for _ in range(5200):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        if math.hypot(x - CX, y - CY) < 490:
            gd.point((x, y), fill=(255, 255, 255, 26))
    img.alpha_composite(grain)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or (
        "/output" if os.path.isdir("/output") else ".")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    img.convert("RGB").save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    print(f"entry.png ready (1024x1024, {len(data)} bytes, "
          f"sha256 {hashlib.sha256(data).hexdigest()[:16]}…)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - 6 December 2026 newspaper front page.
Pure standard library. Own bitmap font, own drawing primitives,
own zlib PNG encoder. Fully deterministic: no clock, no randomness,
no network. Writes <MAKEFUN_OUTPUT_DIR>/entry.png (1024x1024).
"""
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font
# Hand-defined 5x7 bitmap glyphs. Each glyph is 7 rows of 5 pixels.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "'": ["..#..", "..#..", "..#..", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "%": ["##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "(": ["...##", "..#..", "..#..", "..#..", "..#..", "..#..", "...##"],
    ")": ["##...", "..#..", "..#..", "..#..", "..#..", "..#..", "##..."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
}

# ---------------------------------------------------------------- canvas
PIX = bytearray(W * H * 3)


def set_px(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PIX[i] = rgb[0]
        PIX[i + 1] = rgb[1]
        PIX[i + 2] = rgb[2]


def rect(x, y, w, h, rgb):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_px(xx, yy, rgb)


def frame(x, y, w, h, rgb, t=3):
    rect(x, y, w, t, rgb)
    rect(x, y + h - t, w, t, rgb)
    rect(x, y, t, h, rgb)
    rect(x + w - t, y, t, h, rgb)


def line(x0, y0, x1, y1, rgb, t=2):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        rect(x, y, t, t, rgb)


def disc(cx, cy, r, rgb):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                set_px(xx, yy, rgb)


def triangle(x0, y0, x1, y1, x2, y2, rgb):
    minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
    miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
    d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if d == 0:
        return
    for yy in range(miny, maxy + 1):
        for xx in range(minx, maxx + 1):
            a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
            b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
            c = 1.0 - a - b
            if a >= 0 and b >= 0 and c >= 0:
                set_px(xx, yy, rgb)


# ---------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, rgb):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "#":
                    rect(cx + col * scale, y + row * scale, scale, scale, rgb)
        cx += 6 * scale
    return cx


def draw_text_c(cx, y, s, scale, rgb):
    return draw_text(cx - text_w(s, scale) // 2, y, s, scale, rgb)


def wrap(s, scale, max_w):
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_block(x, y, s, scale, rgb, max_w, leading=None):
    if leading is None:
        leading = 9 * scale
    for ln in wrap(s, scale, max_w):
        draw_text(x, y, ln, scale, rgb)
        y += leading
    return y


# ---------------------------------------------------------------- PNG out
def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def encode_png():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += PIX[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------- palette
PAPER = (246, 242, 230)
INK = (22, 24, 30)
NAVY = (16, 32, 74)
RED = (178, 30, 38)
WHITE = (255, 255, 255)
GOLD = (238, 178, 40)
TEAL = (10, 110, 110)
GREEN = (34, 120, 60)
ORANGE = (216, 110, 20)
PURPLE = (96, 52, 150)
GREY = (105, 108, 115)
LIGHT = (228, 222, 205)


# ---------------------------------------------------------------- pictures
def pic_star(cx, cy, r, rgb):
    triangle(cx, cy - r, cx - r // 4, cy - r // 4, cx + r // 4, cy - r // 4, rgb)
    triangle(cx, cy + r, cx - r // 4, cy + r // 5, cx + r // 4, cy + r // 5, rgb)
    triangle(cx - r, cy + r // 3, cx - r // 5, cy - r // 5, cx + r // 2, cy + r // 3, rgb)
    triangle(cx + r, cy + r // 3, cx + r // 5, cy - r // 5, cx - r // 2, cy + r // 3, rgb)


def pic_flame(x, y, rgb, s=1):
    triangle(x + 18 * s, y, x + 4 * s, y + 30 * s, x + 32 * s, y + 30 * s, rgb)
    disc(x + 18 * s, y + 28 * s, 11 * s, rgb)
    triangle(x + 18 * s, y + 10 * s, x + 11 * s, y + 28 * s, x + 25 * s, y + 28 * s, GOLD)


def pic_tent(x, y, rgb):
    triangle(x + 30, y, x, y + 40, x + 60, y + 40, rgb)
    triangle(x + 30, y + 16, x + 18, y + 40, x + 42, y + 40, PAPER)


def pic_pick(x, y, rgb):
    line(x, y + 32, x + 52, y + 4, rgb, 5)
    line(x + 8, y + 40, x + 58, y + 12, rgb, 5)
    triangle(x + 52, y, x + 62, y + 12, x + 46, y + 14, rgb)
    rect(x, y + 34, 16, 8, GOLD)


def pic_ship(x, y, rgb):
    rect(x + 30, y + 6, 4, 22, rgb)
    rect(x + 8, y + 18, 16, 10, GOLD)
    rect(x + 38, y + 18, 16, 10, rgb)
    rect(x + 4, y + 28, 50, 10, rgb)
    triangle(x + 54, y + 28, x + 66, y + 38, x + 54, y + 38, rgb)
    line(x, y + 41, x + 18, y + 41, TEAL, 3)
    line(x + 26, y + 41, x + 48, y + 41, TEAL, 3)
    line(x + 52, y + 41, x + 66, y + 41, TEAL, 3)


def pic_rocket(x, y, rgb):
    triangle(x + 22, y, x + 10, y + 16, x + 34, y + 16, rgb)
    rect(x + 10, y + 16, 24, 20, rgb)
    triangle(x + 10, y + 28, x + 2, y + 38, x + 10, y + 38, RED)
    triangle(x + 34, y + 28, x + 42, y + 38, x + 34, y + 38, RED)
    triangle(x + 22, y + 34, x + 16, y + 42, x + 28, y + 42, ORANGE)


def pic_chart_up(x, y, rgb):
    line(x, y + 44, x + 58, y + 44, INK, 3)
    line(x, y + 44, x, y + 4, INK, 3)
    rect(x + 8, y + 28, 10, 16, rgb)
    rect(x + 24, y + 20, 10, 24, rgb)
    rect(x + 40, y + 8, 10, 36, rgb)
    line(x + 6, y + 24, x + 48, y + 4, RED, 4)


# ---------------------------------------------------------------- page
def card(x, y, w, h, colour, section, headline, body, stat, stat_label, pic):
    rect(x, y, w, h, WHITE)
    frame(x, y, w, h, INK, 3)
    rect(x, y, w, 30, colour)
    draw_text(x + 10, y + 8, section, 2, WHITE)
    draw_block(x + 12, y + 38, headline, 3, INK, w - 168, 26)
    draw_block(x + 12, y + 90, body, 2, INK, w - 168, 16)
    # right rail: big stat over a simple picture
    rx = x + w - 148
    if len(stat) <= 2:
        stat_scale = 7
    elif len(stat) == 3:
        stat_scale = 6
    else:
        stat_scale = 5
    draw_text_c(rx + 66, y + 34, stat, stat_scale, colour)
    label_y = y + 40 + 7 * stat_scale
    draw_text_c(rx + 66, label_y, stat_label, 2, GREY)
    pic(rx + 38, label_y + 20)


def build_page():
    rect(0, 0, W, H, PAPER)

    # masthead
    rect(0, 0, W, 104, NAVY)
    rect(0, 104, W, 6, GOLD)
    draw_text_c(W // 2, 12, "THE WORLD IN ONE DAY", 6, WHITE)
    draw_text_c(W // 2, 66, "SUNDAY, 6 DECEMBER 2026", 3, GOLD)

    # ---- lead story
    ly = 120
    rect(24, ly, 976, 258, WHITE)
    frame(24, ly, 976, 258, INK, 4)
    rect(24, ly, 976, 34, RED)
    draw_text(40, ly + 10, "LEAD STORY - UNITED STATES", 2, WHITE)
    draw_text(24 + 976 - 10 - text_w("NO. 65 YEARS", 2), ly + 10,
              "NO. 65 YEARS", 2, WHITE)
    draw_block(40, ly + 46, "FORT HOOD GUNMAN EXECUTED BY FIRING SQUAD", 4,
               INK, 600, 36)
    draw_block(40, ly + 128,
               "FORMER ARMY MAJOR NIDAL HASAN, 56, WAS EXECUTED AT FORT "
               "HOOD, TEXAS, WHERE HE KILLED 13 PEOPLE IN 2009. FIRST US "
               "MILITARY EXECUTION SINCE 1961; FIRST BY FIRING SQUAD "
               "SINCE 1945.", 2, INK, 590, 18)
    # giant stat
    draw_text(690, ly + 50, "65", 20, RED)
    draw_text_c(690 + text_w("65", 20) // 2, ly + 198, "YEARS SINCE THE", 2, INK)
    draw_text_c(690 + text_w("65", 20) // 2, ly + 216, "LAST US MILITARY", 2, INK)
    draw_text_c(690 + text_w("65", 20) // 2, ly + 234, "EXECUTION IN 1961", 2, INK)
    # timeline diagram along the bottom of the lead block
    ty = ly + 226
    line(48, ty, 640, ty, GREY, 3)
    for tx, lab in ((48, "1945"), (330, "1961"), (592, "2026")):
        disc(tx + 24, ty, 7, NAVY)
        draw_text(tx, ty - 24, lab, 2, NAVY)

    # ---- story cards, row 1
    card(24, 390, 480, 158, ORANGE, "CHINA - DISASTER",
         "TUNNEL FIRE KILLS 26 IN FUJIAN",
         "A TRUCK TYRE FIRE FILLED THE 2.4 KM JIKENG TUNNEL. "
         "MOST DEAD WERE ON A TRAPPED BUS.",
         "26", "DEAD", lambda px, py: pic_flame(px, py, ORANGE))
    card(520, 390, 480, 158, TEAL, "PAKISTAN - ATTACK",
         "GUNMEN KILL 8 AT REKO DIQ MINE",
         "ATTACKERS RAMMED BARRICK'S COPPER-GOLD MINE IN "
         "BALOCHISTAN. OVER 950 STAFF SECURED.",
         "8", "KILLED", lambda px, py: pic_pick(px, py, TEAL))

    # ---- story cards, row 2
    card(24, 558, 480, 158, NAVY, "STRAIT OF HORMUZ - IRAN",
         "IRAN SAYS 5 TANKERS ABLAZE",
         "IRAN'S GUARDS SAID FIVE TANKERS CAUGHT FIRE IN "
         "THE STRAIT. US F-16 DOWNED BY OWN JET.",
         "5", "TANKERS", lambda px, py: pic_ship(px, py, NAVY))
    card(520, 558, 480, 158, GREEN, "GAZA - WAR AND STORM",
         "ISRAEL KILLS HAMAS CHIEF",
         "ISRAEL SAID ITS FORCES KILLED HAMAS'S CHIEF. "
         "A STORM THREATENS 220,000 DISPLACED.",
         "220K", "DISPLACED", lambda px, py: pic_tent(px, py, GREEN))

    # ---- story cards, row 3
    card(24, 726, 480, 158, PURPLE, "UKRAINE - WAR",
         "UKRAINE HITS FUEL PLANT",
         "DRONES STRUCK THE REDKINO PLANT IN TVER, MAKER OF "
         "CRUISE-MISSILE FUEL.", "600K", "UK TOLL CLAIM",
         lambda px, py: pic_rocket(px, py, PURPLE))
    card(520, 726, 480, 158, RED, "UNITED STATES - TRADE",
         "TRUMP WARNS OF 300% TARIFFS",
         "COMPANIES NOT BUILDING FACTORIES IN THE US FACE "
         "TARIFFS OF 300%, TRUMP WARNS AT REAGAN LIBRARY.",
         "300%", "TARIFF THREAT", lambda px, py: pic_chart_up(px, py, RED))

    # ---- ticker
    ty2 = 896
    rect(0, ty2, W, 128, INK)
    rect(0, ty2, W, 5, GOLD)
    draw_text(24, ty2 + 12, "ALSO TODAY:", 2, GOLD)
    draw_block(24, ty2 + 38,
               "GAMBIA: BARROW WINS THIRD TERM * AUSTRALIA UNDER-16 "
               "SOCIAL BAN AFFECTS 1.5M ACCOUNTS * BITCOIN BELOW "
               "$42,000 * HOUTHIS CLAIM RIYADH DRONE STRIKE * ECUADOR "
               "FLOODS: 119 SINCE AUGUST * HENNA JOINS UNESCO LIST * "
               "GUKESH DRAWS GAME 8 * SCHUMER TO RETIRE IN 2028",
               2, WHITE, 952, 20)


def main():
    build_page()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(encode_png())
    print("wrote", path)


if __name__ == "__main__":
    main()

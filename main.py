#!/usr/bin/env python3
"""THE WORLD TODAY - front page of Friday 27 November 2026.

Draws a 1024x1024 newspaper front page summarising the verified world
news of Friday 27 November 2026 and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Pure Python standard library. No network, no randomness, no timestamps:
two runs produce byte-identical output.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 bits ('#' = ink). Lowercase uses the x-height
# rows 2..6, with descenders kept inside the 7-row cell.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01110", "01000", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "01110", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "€": ("00110", "01001", "10000", "11110", "10000", "01001", "00110"),
    "•": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
PAPER = (253, 251, 247)
INK = (17, 17, 17)
RED = (158, 27, 27)
BLUE = (30, 64, 96)
SEA = (46, 95, 122)
SKY = (214, 232, 240)
GREY = (110, 110, 105)
LIGHT = (238, 234, 226)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def text(self, x, y, s, scale, c):
        """Draw text; returns width in px. Unknown chars become spaces."""
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "1":
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx - x

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, y, s, scale, c, cx0=0, cx1=None):
        cx1 = self.w if cx1 is None else cx1
        w = self.text_width(s, scale)
        self.text(cx0 + (cx1 - cx0 - w) // 2, y, s, scale, c)

    def wrap(self, x, y, s, scale, max_w, c, leading=None):
        """Word-wrap text into lines; returns y after the last line."""
        lh = leading if leading is not None else 7 * scale + 4
        words = s.split(" ")
        line = ""
        for wd in words:
            trial = (line + " " + wd).strip()
            if self.text_width(trial, scale) <= max_w or not line:
                line = trial
            else:
                self.text(x, y, line, scale, c)
                y += lh
                line = wd
        if line:
            self.text(x, y, line, scale, c)
            y += lh
        return y


def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- pictures
def draw_ship(cv, x, y, w, h):
    """Stylised bulk carrier at sea, inside a framed panel."""
    cv.rect(x, y, w, h, SKY)
    # sun (top-left, clear of the funnel smoke)
    for dy in range(-14, 15):
        for dx in range(-14, 15):
            if dx * dx + dy * dy <= 196:
                cv.set(x + 34 + dx, y + 26 + dy, (232, 178, 60))
    # sea
    sea_y = y + h - 52
    cv.rect(x, sea_y, w, h - (sea_y - y), SEA)
    for k in range(4):
        wy = sea_y + 10 + k * 11
        for xx in range(x + 8 + (k * 37) % 40, x + w - 8, 46):
            cv.hline(xx, wy, 26, (255, 255, 255), 2)
    # hull
    hx, hy = x + 24, sea_y - 26
    for r in range(26):
        cv.hline(hx + r // 2, hy + r, w - 48 - r, (60, 60, 64))
    cv.rect(hx + 8, hy - 30, w - 64, 30, (120, 40, 36))  # containers
    cv.rect(hx + 8, hy - 30, 4, 30, (200, 200, 200))
    for i in range(5):
        cv.vline(hx + 8 + (i + 1) * ((w - 64) // 5), hy - 30, 30, (200, 200, 200))
    # bridge + funnel with smoke
    cv.rect(x + w - 78, hy - 52, 34, 22, (240, 240, 235))
    cv.rect(x + w - 78, hy - 52, 34, 4, INK)
    cv.rect(x + w - 96, hy - 44, 10, 18, (90, 90, 90))
    for i, (sx, sy, sr) in enumerate(((0, 0, 5), (10, -10, 7), (22, -20, 9),
                                      (36, -28, 11))):
        for dy in range(-sr, sr + 1):
            for dx in range(-sr, sr + 1):
                if dx * dx + dy * dy <= sr * sr:
                    cv.set(x + w - 92 + sx + dx, hy - 52 + sy + dy,
                           (150, 150, 148))
    # caption bar
    cv.rect(x, y + h - 18, w, 18, INK)
    cv.text(x + 8, y + h - 15, "GULF OF OMAN - THE PACIFIC ARCHER", 1,
            (255, 255, 255))


def draw_bars(cv, x, y, w, h, vals, color):
    """Tiny bar chart, values 0..1."""
    cv.rect(x, y, w, h, LIGHT)
    base = y + h - 8
    bw = (w - 16) // len(vals)
    for i, v in enumerate(vals):
        bh = int(v * (h - 16))
        cv.rect(x + 8 + i * bw, base - bh, bw - 4, bh, color)
    cv.hline(x + 4, base, w - 8, INK, 2)


# ---------------------------------------------------------------- page
def build():
    cv = Canvas(W, H, PAPER)
    M = 32                      # margin
    CW = W - 2 * M              # 960 content width

    # ---- top dateline
    cv.text(M, 18, "FRIDAY, 27 NOVEMBER 2026", 2, INK)
    r = "WORLD EDITION"
    cv.text(W - M - cv.text_width(r, 2), 18, r, 2, INK)
    cv.hline(M, 40, CW, INK, 2)

    # ---- masthead
    cv.text_center(46, "THE WORLD TODAY", 6, INK)
    cv.text_center(96, "The day's world news - in one page", 2, GREY)
    cv.hline(M, 120, CW, INK, 3)
    cv.hline(M, 126, CW, INK, 1)

    # ---- LEAD: US disables ship running Iran blockade
    y = 140
    cv.text(M, y, "GULF OF OMAN  •  IRAN BLOCKADE", 2, RED)
    y += 24
    cv.text(M, y, "U.S. JET DISABLES SHIP", 4, INK)
    y += 32
    cv.text(M, y, "RUNNING IRAN BLOCKADE", 4, INK)
    y += 38
    deck_w = 640
    y2 = cv.wrap(M, y,
                 "A U.S. military aircraft fired precision munitions into "
                 "the stern of the Palau-flagged bulk carrier Pacific "
                 "Archer in the Gulf of Oman after it left Bandar Abbas. "
                 "Its propulsion was disabled and the crew was unharmed. "
                 "It was at least the 15th vessel disabled since the "
                 "blockade began.", 2, deck_w, INK, leading=17)
    draw_ship(cv, M + deck_w + 16, y - 6, CW - deck_w - 16, 140)
    y = max(y2, y + 140) + 8
    cv.hline(M, y, CW, INK, 2)
    y += 10

    # ---- two-column story rows
    col_w = (CW - 24) // 2
    x2 = M + col_w + 24

    def story(x, y, kicker, headline, body, head_scale=3, body_lines=3):
        cv.text(x, y, kicker, 2, RED)
        y += 24
        yy = cv.wrap(x, y, headline, head_scale, col_w, INK,
                     leading=7 * head_scale + 5)
        y = yy + 4
        y = cv.wrap(x, y, body, 2, col_w, INK, leading=17)
        return y

    # row 1: Zelenskyy / EU summit
    y_top = y
    y_l = story(M, y_top, "UKRAINE  •  WASHINGTON",
                "Zelenskyy: Trump calling Putin a 'friend' is 'strange'",
                "President Zelenskyy said on Friday he finds it strange "
                "that President Trump called Vladimir Putin a friend, and "
                "urged the U.S. to press Moscow.")
    y_r = story(x2, y_top, "EUROPE  •  BRUSSELS",
                "EU summit fails on 45bn Ukraine loan",
                "Leaders ended their Brussels summit with no deal on the "
                "45bn euro loan for Ukraine or the 2028-2034 budget. 24 "
                "of 27 states backed it; talks resume in December.")
    y = max(y_l, y_r) + 6
    cv.hline(M, y, CW, INK, 1)
    y += 8

    # row 2: markets / trade deficit
    y_top = y
    y_l = story(M, y_top, "MARKETS  •  NEW YORK",
                "Wall Street's best week in over a year",
                "The S&P 500 rose 1.6% to 7,297.49 on Black Friday, "
                "capping a 5.6% weekly gain, its best since April 2025. "
                "Chip stocks led the rebound.")
    draw_bars(cv, x2, y_top + 24, 120, 74,
              (0.35, 0.5, 0.42, 0.62, 0.8, 1.0), BLUE)
    cv.text(x2 + 132, y_top + 24, "S&P 500, +5.6% on the week", 2, INK)
    y_r = cv.wrap(x2 + 132, y_top + 48,
                  "Dow +1.2% to 50,774.94; Nasdaq +2.3% to 24,129.50 in a "
                  "shortened Black Friday session.", 2, col_w - 132, INK,
                  leading=17)
    y = max(y_l, y_r) + 6
    cv.hline(M, y, CW, INK, 1)
    y += 8

    # row 3: Germany budget / Black Friday shopping
    y_top = y
    y_l = story(M, y_top, "GERMANY  •  BERLIN",
                "Bundestag passes 556bn euro budget",
                "Germany passed its 2027 budget of 556 billion euros, "
                "with record defence spending and 11.6bn euros for "
                "Ukraine.")
    y_r = story(x2, y_top, "SHOPPING  •  BLACK FRIDAY",
                "Black Friday: $9.7bn spent online by evening",
                "U.S. online spending hit $9.7bn by 6:30 p.m. ET, up "
                "12.8% on last year, Adobe Analytics said.")
    y = max(y_l, y_r) + 6
    cv.hline(M, y, CW, INK, 2)
    y += 8

    # ---- ticker strip: also today
    cv.text(M, y, "ALSO TODAY", 2, RED)
    y += 20
    y = cv.wrap(M, y,
                "Mexico complains to Washington over a DEA tip line  •  "
                "SAP confirms a security incident  •  Measles deaths hit "
                "a historic low, the UN says", 2, CW, INK, leading=17)
    y += 6
    cv.hline(M, y, CW, INK, 3)
    y += 10

    # ---- footer
    cv.text_center(y, "All events of Friday 27 November 2026", 2, INK)
    y += 18
    cv.text_center(
        y, "Sources: AP, Reuters, BBC, Census Bureau, European Council, "
           "Adobe", 2, GREY)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(build())
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    # Read-back check: the file on disk must be byte-identical to what we
    # just wrote, so a partial or failed write can never pass silently.
    with open(path, "rb") as f:
        if f.read() != data:
            raise SystemExit("entry.png read-back mismatch")


if __name__ == "__main__":
    main()

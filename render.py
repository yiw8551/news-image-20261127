#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261127.

Draws a clean 6x7 grid of 41 verified world-news stories from Friday
27 November 2026, across 10 regions, with a key-numbers strip and a
region legend. Pure Python standard library: the PNG is encoded by hand
with zlib/struct, text is drawn with a built-in 5x7 bitmap font.
Run:  python3 render.py   (writes entry.png next to this file)
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (25, 25, 25)
MUTED = (90, 86, 76)
RED = (179, 38, 30)
TILE_BG = (255, 255, 255)
TILE_LINE = (216, 210, 196)
HEADER_LINE = (179, 38, 30)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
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
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def fill_rect(x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = color


def draw_text(x, y, text, scale, color):
    """Draw text with the 5x7 font; returns width in pixels."""
    text = text.upper()  # the bitmap font carries capitals only
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx - x


def text_width(text, scale):
    return len(text) * 6 * scale


def draw_centered(y, text, scale, color):
    draw_text((W - text_width(text, scale)) // 2, y, text, scale, color)


def wrap(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            if cur and len(cur) + 1 + len(w) > max_chars:
                lines.append(cur)
                cur = w
            elif cur:
                cur = cur + " " + w
            else:
                cur = w
        if cur:
            lines.append(cur)
    return lines


# ---------------------------------------------------------------- regions
REGIONS = {
    "N AMERICA": (29, 78, 216),
    "EUROPE": (109, 40, 217),
    "M EAST": (180, 83, 9),
    "AFRICA": (21, 128, 61),
    "E ASIA": (185, 28, 28),
    "S ASIA": (194, 65, 12),
    "SE ASIA": (14, 116, 144),
    "OCEANIA": (15, 118, 110),
    "LATIN AM": (190, 24, 93),
    "GLOBAL": (71, 85, 105),
}

# (region, headline, subline) — 41 stories, all verified against reporting
# from Reuters / AP / BBC / Al Jazeera / AFP on 27 November 2026.
STORIES = [
    ("AFRICA", "EBOLA PASSES 12,000 CASES",
     "DR Congo outbreak toll nears 5,904 dead; fighting in Ituri forces aid teams to pull out. (AP)"),
    ("N AMERICA", "THANKSGIVING STORM BATTERS US",
     "Macy's parade postponed; 500,000+ lose power; flights cancelled."),
    ("N AMERICA", "TRUMP'S THANKSGIVING ATTACK",
     "President lashes out at foes, immigrants and federal workers."),
    ("N AMERICA", "TRUMP: PUTIN MUST PULL BACK",
     "US president says he asked Putin to ease aggression in Europe."),
    ("N AMERICA", "MUSK TO GIFT SPACEX SHARES",
     "Every US child to get two shares, Musk says."),
    ("N AMERICA", "US ECONOMY GREW 4.3%",
     "Third-quarter GDP revised up; markets steady."),
    ("N AMERICA", "CANADA CURBS FOREIGN STUDENTS",
     "Limits strain Carney's bid to recruit research talent."),
    ("N AMERICA", "CIA 'WATERBOARDED MORE'",
     "Report: agency used technique on more people than disclosed."),
    ("EUROPE", "DE COS TO LEAD ECB",
     "Spain's ex-central bank chief succeeds Lagarde."),
    ("EUROPE", "BANK OF ENGLAND EASES RULES",
     "Capital requirements cut for UK-focused lenders."),
    ("EUROPE", "DEPARDIEU TO FACE RAPE TRIAL",
     "French court orders trial over 2018 allegation."),
    ("EUROPE", "FRENCH STUDENTS TO PROTEST",
     "Nationwide rallies planned over education reforms."),
    ("EUROPE", "POLAND SIGNS PALANTIR DEAL",
     "AI software to aid defence decisions."),
    ("EUROPE", "SWEDEN'S CENTRE BACKS PM",
     "Major shift boosts right-wing government."),
    ("EUROPE", "DUTCH CHALLENGE META GLASSES",
     "Privacy groups ask court to halt smart-glasses sales."),
    ("EUROPE", "UK MIGRATION AT 30-YEAR LOW",
     "Net migration falls sharply, excluding pandemic years."),
    ("EUROPE", "GERMANY: JOBS DIP, AUDI SLUMPS",
     "Unemployment edges down; carmaker profits fall in China."),
    ("EUROPE", "SPAIN RACES TO STOP OIL SPILL",
     "Tanker capsizes off Ibiza; one dead, 7,000 tonnes aboard."),
    ("EUROPE", "HUNTINGDON ATTACKER GUILTY",
     "Knifeman convicted of 14 attempted murders on train."),
    ("EUROPE", "EU BUDGET SUMMIT STALLS",
     "Leaders split on 1.8tn budget and 45bn Ukraine loan."),
    ("M EAST", "TANKERS 'HIT MINES' OFF OMAN",
     "Iran's Guards say two tankers caught fire; third vessel hit."),
    ("M EAST", "ARAMCO REFINERY ATTACKED",
     "Strike on Jazan plant kills worker, halts operations."),
    ("M EAST", "TWO ITALIANS KILLED IN KUWAIT",
     "Attack on site; Iran denies involvement."),
    ("M EAST", "HAMAS WEIGHS GAZA RESPONSE",
     "Israel kills 10; 16 schoolchildren dead in Gaza this month."),
    ("M EAST", "SHIN BET 'TORTURES DETAINEES'",
     "Israeli rights group says confessions forced."),
    ("M EAST", "IRAQ SHUTS KURD CROSSINGS",
     "Baghdad blocks two border posts with Syria and Iran."),
    ("M EAST", "IRAQ JAILS EIGHT FRENCH IS MEN",
     "Life sentences for Islamic State members."),
    ("AFRICA", "KENYA COURT FAULTS EBOLA CENTRE",
     "US-backed quarantine site 'violated constitution'."),
    ("AFRICA", "WFP SEEKS $12.1BN FOR 2027",
     "Appeal to feed 91 million people."),
    ("AFRICA", "GUINEA DECLARES MPOX OVER",
     "Outbreak ends after 42 days without cases."),
    ("E ASIA", "KIM ORDERS MORE NUCLEAR ARMS",
     "North Korea to widen tactical weapons deployment."),
    ("E ASIA", "CHINA PROBES SHANGHAI CHIEF",
     "Party boss Chen Jining investigated for discipline breaches."),
    ("E ASIA", "JAPAN INFLATION 2.9%",
     "Core CPI rises; Bank of Japan meets in December."),
    ("S ASIA", "BANGLADESH GARMENT PROTESTS",
     "Police fire tear gas at striking workers."),
    ("SE ASIA", "INDONESIA MINE FLOOD KILLS 13",
     "Illegal gold mine floods; rescue under way."),
    ("OCEANIA", "NZ ELECTION: COALITION HOLDS",
     "Final count gives coalition 67 of 131 seats."),
    ("OCEANIA", "NZ V INDIA: GILL BATS FIRST",
     "India win toss in 2nd Test; Brar debuts."),
    ("OCEANIA", "AUSTRALIA BRACES FOR FIRES",
     "Severe bushfire season forecast."),
    ("LATIN AM", "ARGENTINA AXES PRIMARIES",
     "Senate votes to suspend 2027 primaries; central bank barred from funding state."),
    ("LATIN AM", "CHILE TAXES ONLINE BETTING",
     "22% levy proposed as opposition pushes ban."),
    ("GLOBAL", "OPEC+ TO HOLD OIL OUTPUT",
     "Producers likely to roll over Q1 targets; Brent $90.97."),
]

KEY_NUMBERS = [
    ("12,000+", "EBOLA CASES, DR CONGO"),
    ("4.3%", "US GDP GROWTH, Q3"),
    ("2.9%", "JAPAN CORE INFLATION"),
    ("$90.97", "BRENT CRUDE"),
]

LEGEND = ["N AMERICA", "EUROPE", "M EAST", "AFRICA", "E ASIA",
          "S ASIA", "SE ASIA", "OCEANIA", "LATIN AM", "GLOBAL"]


# ---------------------------------------------------------------- drawing
def draw_tile(x, y, w, h, region, headline, sub, lead=False):
    color = REGIONS[region]
    fill_rect(x, y, w, h, TILE_BG)
    fill_rect(x, y, w, 4, color)
    # 1px border
    fill_rect(x, y + h - 1, w, 1, TILE_LINE)
    fill_rect(x, y, 1, h, TILE_LINE)
    fill_rect(x + w - 1, y, 1, h, TILE_LINE)
    fill_rect(x, y, w, 1, TILE_LINE)
    pad = 10 if lead else 8
    tag_scale = 2 if lead else 1
    draw_text(x + pad, y + 10, region, tag_scale, color)
    if lead:
        hl_lines = wrap(headline, (w - 2 * pad) // 18)
        yy = y + 34
        for line in hl_lines[:2]:
            draw_text(x + pad, yy, line, 3, INK)
            yy += 24
        sub_lines = wrap(sub, (w - 2 * pad) // 6)
        yy += 4
        for line in sub_lines[:3]:
            draw_text(x + pad, yy, line, 1, MUTED)
            yy += 10
    else:
        hl_lines = wrap(headline, (w - 2 * pad) // 12)
        yy = y + 26
        for line in hl_lines[:3]:
            draw_text(x + pad, yy, line, 2, INK)
            yy += 16
        sub_lines = wrap(sub, (w - 2 * pad) // 6)
        yy += 2
        for line in sub_lines[:3]:
            draw_text(x + pad, yy, line, 1, MUTED)
            yy += 10


def draw():
    fill_rect(0, 0, W, H, PAPER)

    # ---- header
    draw_centered(20, "THE WORLD IN ONE DAY", 2, RED)
    draw_centered(52, "FRIDAY 27 NOVEMBER 2026", 4, INK)
    draw_centered(102, "41 STORIES FROM 10 REGIONS - ALL REPORTED ON 27 NOVEMBER 2026",
                  1, MUTED)
    fill_rect(18, 122, W - 36, 3, HEADER_LINE)

    # ---- key numbers strip
    strip_y = 132
    strip_h = 46
    bw = (W - 36 - 3 * 8) // 4
    for i, (num, label) in enumerate(KEY_NUMBERS):
        bx = 18 + i * (bw + 8)
        fill_rect(bx, strip_y, bw, strip_h, TILE_BG)
        fill_rect(bx, strip_y, bw, 1, TILE_LINE)
        fill_rect(bx, strip_y + strip_h - 1, bw, 1, TILE_LINE)
        fill_rect(bx, strip_y, 1, strip_h, TILE_LINE)
        fill_rect(bx + bw - 1, strip_y, 1, strip_h, TILE_LINE)
        nw = text_width(num, 3)
        lw = text_width(label, 1)
        draw_text(bx + (bw - nw) // 2, strip_y + 6, num, 3, RED)
        draw_text(bx + (bw - lw) // 2, strip_y + 32, label, 1, MUTED)

    # ---- story grid: 6 cols x 7 rows; lead tile spans 2 columns
    gx, gy = 18, 188
    cw, ch, gap = 162, 110, 3
    idx = 0
    for row in range(7):
        for col in range(6):
            if row == 0 and col == 0:
                region, headline, sub = STORIES[idx]
                idx += 1
                draw_tile(gx, gy + row * (ch + gap), cw * 2 + gap, ch,
                          region, headline, sub, lead=True)
                continue
            if row == 0 and col == 1:
                continue  # covered by the lead tile
            if idx >= len(STORIES):
                break
            region, headline, sub = STORIES[idx]
            idx += 1
            draw_tile(gx + col * (cw + gap), gy + row * (ch + gap),
                      cw, ch, region, headline, sub)

    # ---- footer: region legend + sources
    fy = 982
    total = 0
    for name in LEGEND:
        total += 12 + 4 + text_width(name, 1) + 14
    cx = (W - total) // 2
    for name in LEGEND:
        fill_rect(cx, fy + 1, 8, 8, REGIONS[name])
        cx += 12
        draw_text(cx, fy, name, 1, INK)
        cx += text_width(name, 1) + 18
    draw_centered(1004,
                  "SOURCES: REUTERS - AP - BBC - AL JAZEERA - AFP - XINHUA",
                  1, MUTED)


# ---------------------------------------------------------------- PNG encode
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)  # filter: none
        raw += px[yy * W * 3:(yy + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


if __name__ == "__main__":
    assert len(STORIES) == 41, len(STORIES)
    assert len(set(r for r, _, _ in STORIES)) == 10
    draw()
    here = os.path.dirname(os.path.abspath(__file__))
    size = write_png(os.path.join(here, "entry.png"))
    print("entry.png: %d bytes, %dx%d, %d stories, %d regions"
          % (size, W, H, len(STORIES),
             len(set(r for r, _, _ in STORIES))))

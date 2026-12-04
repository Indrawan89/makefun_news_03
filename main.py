#!/usr/bin/env python3
"""news-image-20261203: region-grid poster for Thursday 3 December 2026.

THE WORLD TODAY: 41 stories in a 10-region grid, a lead feature, a
dotted world map with numbered pins, a UTC timeline and a footer
date-check audit. Pure Python 3 standard library: bitmap font of my
own, drawing helpers of my own, PNG encoder of my own. The render is
fully deterministic -- the same bytes on every run.
"""
import hashlib
import math
import os
import struct
import zlib

PAGE_W, PAGE_H = 1024, 1024

# ------------------------------------------------------------------ font
# 5x7 glyphs. Each glyph is 7 rows; each row is a 5-bit integer, bit 4
# is the leftmost pixel. Written for this poster, from scratch.
GLYPH = {
    "A": (0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "B": (0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110),
    "C": (0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110),
    "D": (0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110),
    "E": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111),
    "F": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000),
    "G": (0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111),
    "H": (0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "I": (0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "J": (0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100),
    "K": (0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001),
    "L": (0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111),
    "M": (0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001),
    "N": (0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001),
    "O": (0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "P": (0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000),
    "Q": (0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101),
    "R": (0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001),
    "S": (0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110),
    "T": (0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    "U": (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "V": (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    "W": (0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001),
    "X": (0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001),
    "Y": (0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100),
    "Z": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111),
    "0": (0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    "1": (0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "2": (0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111),
    "3": (0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110),
    "4": (0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    "5": (0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110),
    "6": (0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110),
    "7": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000),
    "8": (0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110),
    "9": (0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0b01100, 0b01100),
    ",": (0, 0, 0, 0, 0b01100, 0b00100, 0b01000),
    ":": (0, 0b01100, 0b01100, 0, 0b01100, 0b01100, 0),
    ";": (0, 0b01100, 0b01100, 0, 0b01100, 0b00100, 0b01000),
    "!": (0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0, 0b00100),
    "?": (0b01110, 0b10001, 0b00001, 0b00110, 0b00100, 0, 0b00100),
    "'": (0b00100, 0b00100, 0b01000, 0, 0, 0, 0),
    '"': (0b01010, 0b01010, 0, 0, 0, 0, 0),
    "-": (0, 0, 0, 0b01110, 0, 0, 0),
    "(": (0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010),
    ")": (0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000),
    "/": (0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000),
    "%": (0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011),
    "$": (0b00100, 0b01111, 0b10100, 0b01110, 0b00101, 0b11110, 0b00100),
    "&": (0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101),
    "+": (0, 0b00100, 0b00100, 0b01110, 0b00100, 0b00100, 0),
    "=": (0, 0, 0b11111, 0, 0b11111, 0, 0),
    "#": (0b01010, 0b01010, 0b11111, 0b01010, 0b11111, 0b01010, 0b01010),
    "*": (0, 0b00100, 0b10101, 0b01110, 0b10101, 0b00100, 0),
    "_": (0, 0, 0, 0, 0, 0, 0b11111),
    "@": (0b01110, 0b10001, 0b10111, 0b10101, 0b10110, 0b10000, 0b01110),
    "~": (0, 0, 0, 0b01101, 0b10010, 0, 0),
}


def measure(text, scale):
    """Pixel width of text at the given integer scale."""
    return len(text) * 6 * scale - scale


def wrap(text, max_width, scale):
    """Greedy word wrap; returns lines that fit max_width."""
    out, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if measure(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------- canvas
class Page:
    """An RGB canvas backed by one flat bytearray."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bg * (w * h))

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = color

    def fill(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, color)

    def hrule(self, x, y, w, color):
        for xx in range(x, x + w):
            self.put(xx, y, color)

    def vrule(self, x, y, h, color):
        for yy in range(y, y + h):
            self.put(x, yy, color)

    def dot(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.put(xx, yy, color)

    def circle(self, cx, cy, r, color):
        for deg in range(360):
            a = math.radians(deg)
            self.put(cx + int(round(r * math.cos(a))),
                     cy + int(round(r * math.sin(a))), color)

    def framed(self, x, y, w, h, fill_color, edge_color):
        self.fill(x, y, w, h, edge_color)
        self.fill(x + 1, y + 1, w - 2, h - 2, fill_color)

    def draw_text(self, x, y, s, scale, color):
        cx = x
        for ch in s.upper():
            rows = GLYPH.get(ch)
            if rows is None:
                cx += 6 * scale
                continue
            for row in range(7):
                bits = rows[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def draw_centered(self, x0, x1, y, s, scale, color):
        w = measure(s, scale)
        self.draw_text(x0 + (x1 - x0 - w) // 2, y, s, scale, color)


# ------------------------------------------------------------------- PNG
def encode_png(page):
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", page.w, page.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = page.w * 3
    for y in range(page.h):
        raw.append(0)
        raw += page.buf[y * stride:(y + 1) * stride]
    body = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", body) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- palette
PAPER = bytes((247, 243, 232))
INK = bytes((26, 26, 26))
NAVY = bytes((20, 38, 74))
RED = bytes((156, 43, 46))
WHITE = bytes((255, 255, 255))
GREY = bytes((90, 90, 86))
LIGHT = bytes((232, 226, 210))
MAPDOT = bytes((40, 62, 92))
GOLD = bytes((176, 124, 24))

REGION_COLORS = [
    bytes((156, 43, 46)),    # 1 Middle East
    bytes((31, 78, 121)),    # 2 Ukraine & E Europe
    bytes((39, 103, 73)),    # 3 Western Europe
    bytes((151, 90, 22)),    # 4 Africa
    bytes((109, 40, 217)),   # 5 South Asia
    bytes((176, 58, 91)),    # 6 East Asia
    bytes((14, 116, 144)),   # 7 SE Asia & Oceania
    bytes((51, 65, 85)),     # 8 North America
    bytes((194, 65, 12)),    # 9 Latin America
    bytes((190, 24, 93)),    # 10 Global
]

# -------------------------------------------------------------------- data
# Every story happened or was first reported on Thursday 3 December 2026.
# Titles fit one line at scale 2 inside a grid cell; summaries fit one
# line at scale 1. Counts are asserted in render() before drawing.
LEAD_TITLE = ["RUSSIAN DRONE HITS KYIV SHOPPING MALL",
              "AT LEAST 4 DEAD ON THIRD DAY OF STRIKES"]
LEAD_BODY = ("A daytime drone strike hit the Oasis mall in Kyiv's Obolon "
             "district on Thursday, killing at least four people and "
             "wounding more than 30. It was the third straight day of "
             "daylight attacks on the capital, a day after the front of "
             "the German embassy was damaged.")

REGIONS = [
    ("MIDDLE EAST", [
        ("TANKER HITS MINE IN HORMUZ, BURNS",
         "IRGC: tanker tried to leave via unauthorised route"),
        ("HOUTHI DEBRIS HITS RIYADH TOWER, 4 HURT",
         "Shrapnel falls on Olaya office tower after interception"),
        ("HOUTHI STRIKE KILLS SYRIA NAVY CHIEF",
         "Four Syrian officers dead in Saudi; drill error blamed"),
        ("GAZA FORCE: 500 TROOPS WITHIN 60 DAYS",
         "US-led force names Morocco, Kosovo, Albania as partners"),
    ]),
    ("UKRAINE & E. EUROPE", [
        ("GERMANY SUMMONS RUSSIA ENVOY",
         "Berlin protests after its Kyiv embassy was damaged"),
        ("UKRAINE HITS TANECO REFINERY",
         "Strike 1,000 km from the front; Moscow claims drones downed"),
        ("RUSSIA HITS TWO CARGO SHIPS IN BLACK SEA",
         "Moscow says vessels carried arms for Ukraine near Odesa"),
        ("EU TO CURB RUSSIAN VISAS",
         "Ministers agree eight-step plan to cut non-essential travel"),
    ]),
    ("WESTERN EUROPE", [
        ("DENMARK JOINS FRANCE NUCLEAR PACT",
         "Frederiksen and Macron sign deterrence declaration in Paris"),
        ("NOBEL PEACE CHIEF REMOVED",
         "Frydnes out after 125 years of unbroken terms; row erupts"),
        ("FRANCE CHARGES ASSAD AIDE OVER SARIN",
         "Bassam al-Hassan held over 2013 chemical attacks in Syria"),
        ("UK TO BAN RANSOM PAYMENTS",
         "Hospitals, schools and power firms barred from paying hackers"),
    ]),
    ("AFRICA", [
        ("UAE QUITS SUDAN PEACE GROUP",
         "Abu Dhabi walks out of US-led Quad over ceasefire rows"),
        ("UN WARNS OF FAMINE IN THREE STATES",
         "Sudan, South Sudan and Somalia at risk, Guterres says"),
        ("1,700 FLEE DR CONGO FIGHTING",
         "Rebels push families over the border into Burundi"),
        ("FIRE HURTS 7 US DEPORTEES IN BANGUI",
         "Thirty housed in a building escape by scaling a fence"),
    ]),
    ("SOUTH ASIA", [
        ("NEPAL: 3,915 FLOOD MISSING DECLARED DEAD",
         "August toll rises to 5,366; families can now claim benefits"),
        ("INDIA BACKS 850-SEAT PARLIAMENT",
         "Rajya Sabha votes 177-65; women's quota a third of seats"),
        ("FRENCH WOMAN KILLED BY ELEPHANT",
         "Tourist dies near a temple in Assam; elephant roams wild"),
        ("ADB LENDS BANGLADESH $350M FOR SCHOOLS",
         "Loan to rebuild classrooms and train teachers nationwide"),
    ]),
    ("EAST ASIA", [
        ("KIM ENDS THREE-DAY CHINA VISIT",
         "Tours Tianjin port and smart factory, then heads home"),
        ("CHINA FLIES PATROLS NEAR JAPAN",
         "Combat readiness patrols over East China Sea, Beijing says"),
        ("JAPAN REJECTS CHINA SEA CLAIMS",
         "Tokyo dismisses Beijing's position in the East China Sea"),
        ("CHINA UNVEILS STEALTH FIGHTER",
         "AVIC shows light single-engine jet, crewed and uncrewed"),
    ]),
    ("SE ASIA & OCEANIA", [
        ("38 DEAD IN PAPUA UNREST",
         "Dormitory attack fuels violence in Indonesia's Papua"),
        ("PNG REJECTS BOUGAINVILLE STATEHOOD",
         "Parliament votes 81-25, far short of the needed majority"),
        ("M5.3 QUAKE SHAKES QUEENSLAND COAST",
         "Offshore tremor off Mackay rattles 1,700 km of coast"),
        ("MALAYSIA CLEARS EX-PM MUHYIDDIN",
         "High court throws out sedition case against ex-premier"),
    ]),
    ("NORTH AMERICA", [
        ("HUANG GRILLED IN SENATE OVER CHINA",
         "Nvidia chief faces bipartisan questions on chips and spies"),
        ("TRUMP SIGNS ENERGY PERMITTING LAW",
         "Bipartisan overhaul promises $1.5 trillion in investment"),
        ("US JOBLESS CLAIMS LOWEST SINCE 1969",
         "Weekly filings fall to 181,000 in a tight labour market"),
        ("WORLD'S BIGGEST WILDLIFE BRIDGE OPENS",
         "$114m crossing over Highway 101 in Los Angeles opens"),
    ]),
    ("LATIN AMERICA", [
        ("GONZALEZ RETURNS TO CARACAS",
         "Opposition leader ends two years of exile in Spain"),
        ("BRAZIL ENACTS SECURITY OVERHAUL",
         "Congress unifies policing and toughens anti-gang laws"),
        ("HAITI FORCE RETAKES POWER PLANT",
         "Joint force seizes Carrefour plant from gangs"),
        ("BAJA FLOODS FORCE EVACUATIONS",
         "Heavy rain floods homes in Mexico's Baja California"),
    ]),
    ("GLOBAL: MARKETS, TECH & SPORT", [
        ("NOVEMBER FIRST MONTH PAST 2C",
         "2.05C above pre-industrial levels, Copernicus data show"),
        ("EL NINO STRONGEST SINCE 1950",
         "WMO: record event to last until at least March 2027"),
        ("GOOGLE LAUNCHES GEMINI 4 LIVE",
         "Real-time AI said to run three times faster"),
        ("BAD BUNNY TOPS SPOTIFY WRAPPED AGAIN",
         "Most-streamed artist for a record fifth time"),
    ]),
]

# Dotted world map: land spans per row, 64 columns x 32 rows, as
# "a-b,c-d" spans. Row 0 is far-north (lat ~75N); hand-drawn
# equirectangular outline.
LAND = [
    "2-4,9-15,22-26,33-56",
    "2-7,8-20,21-27,30-33,34-58",
    "3-7,9-21,22-26,29-29,31-34,35-60",
    "5-8,9-22,23-25,31-31,32-36,37-61",
    "9-21,31-32,33-39,40-62",
    "9-20,32-40,41-62",
    "10-20,31-40,41-62",
    "10-20,31-39,41-61",
    "10-20,31-38,39-60",
    "11-20,29-43,44-58",
    "12-19,29-40,41-44,45-56",
    "13-17,29-41,42-44,46-50,51-55",
    "13-16,29-41,42-44,47-49,50-54",
    "14-17,30-41,42-43,47-48,49-53",
    "15-17,30-40,47-48,49-52",
    "18-24,31-40,49-51",
    "18-25,32-39,49-54",
    "18-25,32-38,49-56",
    "19-25,33-38,50-56",
    "19-25,33-37,51-55,53-58",
    "19-24,33-36,52-59",
    "19-24,33-36,52-59",
    "19-23,33-35,52-58",
    "19-23,33-35,52-58",
    "19-22,34-35,53-57,62-62",
    "19-22,54-56,62-63",
    "19-21,62-63",
    "19-21",
    "19-20",
    "19-20",
    "19-19",
    "",
]

# (lon, lat) of the numbered pins, one per region, in region order.
PINS = [
    (47, 25),    # 1 Riyadh - Middle East
    (31, 50),    # 2 Kyiv - Ukraine & E Europe
    (13, 52),   # 3 Berlin - Western Europe
    (32, 16),    # 4 Khartoum - Africa
    (85, 28),    # 5 Kathmandu - South Asia
    (116, 40),   # 6 Beijing - East Asia
    (107, -6),   # 7 Jakarta - SE Asia & Oceania
    (-77, 39),   # 8 Washington - North America
    (-67, 10),   # 9 Caracas - Latin America
    (0, 51),     # 10 London - Global
]

TIMELINE = [
    ("~02:00 UTC", "RIYADH: HOUTHI DEBRIS HITS TOWER"),
    ("~08:00 UTC", "KYIV: DRONE HITS SHOPPING MALL"),
    ("~10:00 UTC", "INDIA: 850-SEAT BILL PASSES"),
    ("~19:00 UTC", "WASHINGTON: HUANG FACES SENATE"),
]

AUDIT = ("DATE CHECK: 41/41 STORIES HAPPENED OR WERE FIRST REPORTED ON "
         "THURSDAY 3 DECEMBER 2026. REJECTED ON DATE GROUNDS (8): "
         "BUFFETT DIED 2 DEC; EPSTEIN FILES BILL PASSED SENATE 2 DEC; "
         "SUPREME COURT GUN ARGUMENTS 2 DEC; SENEGAL BOAT TOLL REPORTED "
         "2 DEC; ZELENSKYY AIR-DEFENCE APPEAL 2 DEC; UBL TREASURY "
         "CUT-OFF 2 DEC; MYANMAR WEDDING STRIKE REPORTED 4 DEC; ASHA DE "
         "VOS HONOUR 2 DEC.")
SOURCES = ("SOURCES: AP, REUTERS, BBC, THE GUARDIAN, AL JAZEERA, AFP, "
           "CNBC, CNN, WMO, COPERNICUS. NEWS-IMAGE-20261203.")


# ------------------------------------------------------------------ layout
def parse_spans(spec):
    spans = []
    if not spec:
        return spans
    for part in spec.split(","):
        a, b = part.split("-")
        spans.append((int(a), int(b)))
    return spans


def render():
    total = 1 + sum(len(stories) for _, stories in REGIONS)
    assert total == 41, "story count %d != 41" % total
    assert len(REGIONS) == 10, "region count != 10"
    cell_inner = 504 - 16
    for name, stories in REGIONS:
        assert len(stories) == 4, "%s has %d stories" % (name, len(stories))
        for title, summary in stories:
            assert measure(title, 2) <= cell_inner, "title too wide: %s" % title
            assert measure(summary, 1) <= cell_inner, "summary too wide: %s" % summary
    for line in LEAD_TITLE:
        assert measure(line, 3) <= 960, "lead line too wide: %s" % line

    p = Page(PAGE_W, PAGE_H, PAPER)

    # ---- masthead
    p.fill(0, 0, PAGE_W, 58, NAVY)
    p.draw_text(16, 12, "THE WORLD TODAY", 4, WHITE)
    p.draw_text(16, 40, "THURSDAY 3 DECEMBER 2026", 2, GOLD)
    right = "41 STORIES  -  10 REGIONS"
    p.draw_text(PAGE_W - 16 - measure(right, 2), 14, right, 2, WHITE)
    p.draw_text(PAGE_W - 16 - measure("ONE DAY, THE WHOLE WORLD", 1), 40,
                "ONE DAY, THE WHOLE WORLD", 1, WHITE)

    # ---- lead feature
    ly = 62
    p.framed(8, ly, PAGE_W - 16, 118, WHITE, INK)
    p.fill(16, ly + 10, measure("LEAD", 2) + 16, 18, RED)
    p.draw_text(24, ly + 13, "LEAD", 2, WHITE)
    p.draw_text(16, ly + 34, LEAD_TITLE[0], 3, INK)
    p.draw_text(16, ly + 60, LEAD_TITLE[1], 3, RED)
    body = wrap(LEAD_BODY, 992, 1)
    assert len(body) <= 2, "lead body wraps to %d lines" % len(body)
    for i, line in enumerate(body):
        p.draw_text(16, ly + 90 + i * 11, line, 1, INK)

    # ---- region grid: 2 cols x 5 rows
    gx, gy = 8, 184
    cw, chh = 504, 124
    for idx, (name, stories) in enumerate(REGIONS):
        col, row = idx % 2, idx // 2
        x = gx + col * (cw + 8)
        y = gy + row * (chh + 6)
        color = REGION_COLORS[idx]
        p.fill(x, y, cw, chh, WHITE)
        p.fill(x, y, cw, 18, color)
        p.draw_text(x + 8, y + 3, "%d  %s" % (idx + 1, name), 2, WHITE)
        cnt = "4 STORIES"
        p.draw_text(x + cw - 8 - measure(cnt, 1), y + 5, cnt, 1, WHITE)
        for j, (title, summary) in enumerate(stories):
            sy = y + 24 + j * 25
            p.draw_text(x + 8, sy, title, 2, INK)
            p.draw_text(x + 8, sy + 15, summary, 1, GREY)

    # ---- map band
    my = 832
    p.fill(8, my, PAGE_W - 16, 104, WHITE)
    p.draw_text(16, my + 6, "WHERE IT HAPPENED", 2, NAVY)
    mx, mw, mh = 16, 620, 76
    my0 = my + 22
    # Dots on even rows only: 16 dotted rows over 76 px, so the dots
    # stay dots instead of merging into vertical streaks.
    for r, spec in enumerate(LAND):
        if r % 2:
            continue
        cy = my0 + int((r // 2 + 0.5) * mh / 16)
        for a, b in parse_spans(spec):
            for col in range(a, b + 1):
                cx = mx + int((col + 0.5) * mw / 64)
                p.fill(cx - 2, cy - 2, 4, 4, MAPDOT)
    for i, (lon, lat) in enumerate(PINS):
        px = mx + int((lon + 180) / 360 * mw)
        py = my0 + int((75 - lat) / 135 * mh)
        p.dot(px, py, 7, RED)
        p.circle(px, py, 7, WHITE)
        num = str(i + 1)
        p.draw_text(px - measure(num, 1) // 2, py - 3, num, 1, WHITE)

    # ---- timeline panel (right of map)
    tx = 656
    p.vrule(tx - 8, my + 8, 88, LIGHT)
    p.draw_text(tx, my + 6, "THE DAY IN UTC", 2, NAVY)
    for i, (t, ev) in enumerate(TIMELINE):
        yy = my + 28 + i * 13
        p.draw_text(tx, yy, t, 1, RED)
        p.draw_text(tx + 78, yy, ev, 1, INK)
    p.draw_text(tx, my + 84, "AT A GLANCE: 41 STORIES - 10 REGIONS", 1, GREY)

    # ---- footer: date-check audit + sources
    fy = 944
    p.fill(0, fy - 4, PAGE_W, 2, NAVY)
    lines = wrap(AUDIT, 992, 1)
    assert len(lines) <= 5, "audit wraps to %d lines" % len(lines)
    for i, line in enumerate(lines):
        p.draw_text(16, fy + 4 + i * 11, line, 1, INK)
    p.draw_text(16, fy + 4 + len(lines) * 11 + 4, SOURCES, 1, GREY)
    return p


def main():
    page = render()
    data = encode_png(page)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(
        os.path.abspath(__file__))
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s" % path)
    print("bytes: %d" % len(data))
    print("sha256: %s" % hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()

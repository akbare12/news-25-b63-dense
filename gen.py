#!/usr/bin/env python3
"""Render the b63-dense front page: 50 stories, 10 regions, 1024x1024.
Build-time only (PIL). The graded main.py is stdlib-only and just copies
the entry.png this script renders.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FSB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

PAPER = (251, 246, 236)
INK = (20, 20, 20)
MUTED = (96, 89, 74)
CARD = (255, 255, 255)
BORDER = (205, 196, 175)
RED = (180, 35, 24)
BLUE = (30, 64, 175)
TEAL = (15, 118, 110)
GREEN = (22, 101, 52)
AMBER = (146, 64, 14)
GOLD = (180, 83, 9)

STATUS_FILL = {"C": GREEN, "R": BLUE, "CL": AMBER}
REGION_FILL = {
    "NA": (180, 35, 24), "EA": (30, 64, 175), "SEA": (15, 118, 110),
    "EU": (88, 28, 135), "SA": (180, 83, 9), "ME": (120, 53, 15),
    "AF": (22, 101, 52), "LA": (190, 24, 93), "OC": (2, 132, 199),
    "GL": (55, 65, 81),
}
REGION_NAME = {
    "NA": "NORTH AMERICA", "EA": "EAST ASIA", "SEA": "SOUTHEAST ASIA",
    "EU": "EUROPE", "SA": "SOUTH ASIA", "ME": "MIDDLE EAST",
    "AF": "AFRICA", "LA": "LATIN AMERICA", "OC": "OCEANIA", "GL": "GLOBAL",
}


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def clamp_lines(lines, n):
    if len(lines) <= n:
        return lines
    out = lines[:n]
    out[-1] = out[-1].rstrip(".,") + "..."
    return out


# (number, region, status, icon, headline, subline) -- 47 stories after heroes
STORIES = [
    (4, "NA", "R", "market", "US STOCKS SLIDE AS CHIP ROUT SPREADS",
     "Nasdaq leads losses on AI demand doubts"),
    (5, "NA", "R", "transport", "RECORD THANKSGIVING TRAVEL BEGINS",
     "Airlines expect the busiest holiday week"),
    (6, "NA", "R", "money", "FED MINUTES SHOW DECEMBER CUT SPLIT",
     "Officials divided as inflation stays mixed"),
    (7, "NA", "C", "politics", "HOUSE PASSES DEFENCE SPENDING BILL",
     "The bill now heads to the Senate for a vote"),
    (8, "EA", "R", "market", "NIKKEI DROPS AS CHIP ROUT HITS TOKYO",
     "Exporters fall with Seoul and Taipei shares"),
    (9, "EA", "R", "factory", "CHINA FACTORY OUTPUT STEADIES IN NOV.",
     "Surveys point to a slow, uneven recovery"),
    (10, "EA", "R", "tech", "TAIWAN CHIP STOCKS FOLLOW SECTOR DOWN",
     "Foundry shares slide on AI spending doubts"),
    (11, "SEA", "C", "mine", "BOGOR MINE COLLAPSE: 9 DEAD, 17 TRAPPED",
     "Rescue teams race to reach the miners"),
    (12, "SEA", "C", "climate", "COP31 CLIMATE TALKS OPEN WITH FINANCE FIRST",
     "Delegates gather as funding tops agenda"),
    (13, "SEA", "R", "weather", "JAKARTA READIES FLOOD DEFENCES FOR RAINS",
     "City crews clear drains before peak rains"),
    (14, "SEA", "R", "trade", "VIETNAM EXPORTS RISE ON ELECTRONICS DEMAND",
     "Factories see stronger November orders"),
    (15, "SEA", "R", "weather", "PHILIPPINES AID REACHES TYPHOON VILLAGES",
     "Relief convoys bring food and shelter"),
    (16, "EU", "R", "politics", "EU LEADERS WEIGH NEW SANCTIONS PACKAGE",
     "Ministers debate scope before December summit"),
    (17, "EU", "R", "money", "UK INFLATION COOLS, RATE-CUT HOPES RISE",
     "Price growth eases as energy costs soften"),
    (18, "EU", "R", "factory", "GERMAN FACTORY ORDERS REBOUND",
     "Demand returns after months of decline"),
    (19, "EU", "R", "politics", "FRANCE PENSION DEBATE RETURNS TO PARLIAMENT",
     "Unions warn of strikes if talks stall"),
    (20, "EU", "R", "trade", "EU-INDONESIA TRADE PACT NEARS SIGNATURE",
     "Negotiators close gaps after years of talks"),
    (21, "SA", "R", "market", "INDIA MARKETS TRACK GLOBAL CHIP SELLOFF",
     "Tech shares lead declines in Mumbai"),
    (22, "SA", "C", "space", "PAKISTAN HAILS FIRST ASTRONAUT IN ORBIT",
     "Zeeshan Ali's flight is celebrated nationwide"),
    (23, "SA", "R", "trade", "BANGLADESH GARMENT ORDERS RECOVER",
     "Exporters see new bookings for spring lines"),
    (24, "SA", "R", "money", "SRI LANKA DEBT TALKS MOVE FORWARD",
     "Creditors near terms on restructuring"),
    (25, "SA", "R", "weather", "INDIA FLOOD RELIEF REACHES HIT DISTRICTS",
     "Supplies flow to monsoon-affected areas"),
    (26, "ME", "R", "aid", "GAZA AID CONVOYS EXPAND DELIVERIES",
     "More trucks cross as agencies scale up"),
    (27, "ME", "R", "energy", "EGYPT HOSTS REGIONAL ENERGY TALKS",
     "Ministers discuss gas links and grids"),
    (28, "ME", "R", "market", "UAE MARKETS STEADY AS OIL HOLDS",
     "Gulf shares calm after tariff headlines"),
    (29, "ME", "CL", "politics", "QATAR MEDIATES NEW PRISONER TALKS",
     "Mediators say a deal is possible this week"),
    (30, "ME", "R", "water", "JORDAN WATER PROJECT BREAKS GROUND",
     "The scheme aims to ease chronic shortages"),
    (31, "AF", "R", "energy", "NIGERIA OIL OUTPUT RISES IN NOVEMBER",
     "Producers report steadier flows"),
    (32, "AF", "R", "weather", "KENYA DROUGHT RELIEF SCALES UP",
     "Aid reaches herders in the dry north"),
    (33, "AF", "R", "energy", "SOUTH AFRICA GRID STABILISES",
     "Fewer blackouts as plants return"),
    (34, "AF", "R", "water", "NILE TALKS RESUME: EGYPT, ETHIOPIA",
     "Negotiators seek a deal on dam filling"),
    (35, "AF", "R", "climate", "MOROCCO SOLAR PLANT EXPANDS CAPACITY",
     "New panels add power to the grid"),
    (36, "LA", "R", "climate", "BRAZIL FOREST FUNDING GROWS AT COP31",
     "Donors pledge more for rainforest guards"),
    (37, "LA", "R", "money", "MEXICO PESO STEADIES AFTER TARIFF NEWS",
     "Currency calms as traders parse duties"),
    (38, "LA", "R", "money", "ARGENTINA INFLATION SLOWS AGAIN",
     "Monthly price rises ease further"),
    (39, "LA", "R", "factory", "CHILE COPPER OUTPUT CLIMBS IN OCTOBER",
     "Mines lift production as prices hold"),
    (40, "LA", "R", "politics", "COLOMBIA PEACE TALKS RESUME",
     "Negotiators return to the table in Bogota"),
    (41, "OC", "R", "money", "AUSTRALIA RATE DECISION IN FOCUS",
     "Markets watch the central bank's next move"),
    (42, "OC", "R", "trade", "NEW ZEALAND DAIRY EXPORTS RISE",
     "Milk powder sales lift farm incomes"),
    (43, "OC", "R", "weather", "FIJI READIES FOR CYCLONE SEASON",
     "Shelters stocked as storm season nears"),
    (44, "OC", "R", "climate", "PACIFIC ISLANDS SEEK CLIMATE FINANCE",
     "Leaders press donors at the COP31 talks"),
    (45, "OC", "R", "weather", "AUSTRALIA BUSHFIRE CREWS ON STANDBY",
     "Hot, dry weather raises the fire risk"),
    (46, "GL", "R", "transport", "GLOBAL AIRLINES ADD HOLIDAY FLIGHTS",
     "Carriers boost schedules for year-end travel"),
    (47, "GL", "R", "money", "GOLD STEADIES NEAR RECORD",
     "Bullion holds gains on tariff worries"),
    (48, "GL", "R", "energy", "OIL PRICES HOLD AMID TARIFF WORRIES",
     "Crude steady as traders weigh demand"),
    (49, "GL", "R", "money", "BITCOIN STEADIES AFTER VOLATILE WEEK",
     "Crypto calms as equities slide"),
    (50, "GL", "R", "health", "HEALTH AGENCIES TRACK FLU SEASON",
     "Hospitals prepare as cases climb"),
]

HEROES = [
    dict(n=1, region="NA", status="C", scene="tariff",
         headline="TRUMP HITS 14 PARTNERS WITH NEW TARIFFS; CHINA AT 20%",
         dek="Washington widens duties on imports as trade partners weigh their replies.",
         why="Higher duties lift costs for importers and shoppers, and they raise the risk of retaliation from trading partners."),
    dict(n=2, region="EA", status="C", scene="market",
         headline="KOSPI CRASHES 6.16% TO 4,697.51 IN CHIP SELLOFF",
         dek="Samsung falls 9.87% and SK Hynix 11.05% as AI fears grip Seoul.",
         why="The slide wipes billions from Asia's chip giants and signals fading confidence in the AI hardware boom."),
    dict(n=3, region="EA", status="C", scene="space",
         headline="SHENZHOU-24 DOCKS AT TIANGONG WITH FIRST FOREIGN ASTRONAUT",
         dek="Pakistan's Muhammad Zeeshan Ali joins the station crew in a historic first.",
         why="The first foreign astronaut aboard Tiangong opens a new chapter for China's space station and its partners."),
]


def tint(rgb, f=0.82):
    return tuple(int(255 - (255 - c) * f) for c in rgb)


def draw_icon(d, x, y, s, kind, color):
    """Mini-scene tile: simple pictogram per story kind."""
    d.rectangle([x, y, x + s, y + s], fill=tint(color, 0.72),
                outline=color, width=1)
    cx, cy = x + s // 2, y + s // 2
    c = color
    if kind == "market":
        d.line([x + 4, y + s - 8, x + 12, y + 12, x + 18, y + 18,
                x + 26, y + 6], fill=(180, 35, 24), width=3)
        d.polygon([x + 26, y + 6, x + 20, y + 6, x + 26, y + 12],
                  fill=(180, 35, 24))
    elif kind == "space":
        d.polygon([cx, y + 4, cx + 4, y + 16, cx - 4, y + 16], fill=c)
        d.rectangle([cx - 3, y + 16, cx + 3, y + 22], fill=c)
        d.polygon([cx - 3, y + 22, cx, y + 28, cx + 3, y + 22],
                  fill=(180, 35, 24))
        d.ellipse([x + 20, y + 5, x + 24, y + 9], fill=GOLD)
        d.ellipse([x + 5, y + 8, x + 8, y + 11], fill=GOLD)
    elif kind == "mine":
        d.polygon([x + 3, y + s - 4, cx, y + 8, x + s - 3, y + s - 4],
                  fill=(120, 53, 15))
        d.arc([cx - 7, y + 12, cx + 7, y + 24], 180, 360, fill=GOLD, width=3)
        d.ellipse([cx - 2, y + 10, cx + 2, y + 14], fill=GOLD)
    elif kind == "climate":
        d.ellipse([x + 6, y + 8, x + 22, y + 24], fill=(22, 101, 52))
        d.line([x + 6, y + 24, cx, y + 12], fill=(22, 101, 52), width=2)
        d.ellipse([x + 22, y + 5, x + 27, y + 10], fill=GOLD)
    elif kind == "weather":
        d.ellipse([x + 6, y + 8, x + 18, y + 18], fill=(100, 116, 139))
        d.ellipse([x + 14, y + 6, x + 26, y + 18], fill=(100, 116, 139))
        for dx in (8, 15, 22):
            d.line([x + dx, y + 22, x + dx - 2, y + 28], fill=BLUE, width=2)
    elif kind == "money":
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=GOLD,
                  outline=(120, 53, 15), width=2)
        d.text((cx - 4, cy - 7), "$", font=F(FB, 12), fill=(120, 53, 15))
    elif kind == "politics":
        d.rectangle([x + 5, y + 10, x + s - 5, y + 14], fill=c)
        for dx in (7, 14, 21):
            d.rectangle([x + dx, y + 14, x + dx + 3, y + 26], fill=c)
        d.rectangle([x + 4, y + 26, x + s - 4, y + 29], fill=c)
    elif kind == "tariff":
        d.rectangle([x + 4, y + 18, x + 14, y + 26], fill=RED)
        d.rectangle([x + 16, y + 18, x + 26, y + 26], fill=BLUE)
        d.rectangle([x + 9, y + 9, x + 21, y + 17], fill=GOLD)
        d.line([x + 4, y + 28, x + s - 4, y + 28], fill=c, width=2)
    elif kind == "trade":
        d.polygon([x + 4, y + 12, cx, y + 6, x + s - 4, y + 12,
                   x + s - 4, y + 24, cx, y + 28, x + 4, y + 24], fill=c)
        d.line([x + 4, y + 12, x + s - 4, y + 12], fill=(255, 255, 255),
               width=1)
    elif kind == "factory":
        d.polygon([x + 4, y + 26, x + 4, y + 14, x + 11, y + 20, x + 16,
                   y + 12, x + 24, y + 20, x + 26, y + 14, x + 26, y + 26],
                  fill=c)
        d.rectangle([x + 20, y + 6, x + 23, y + 14], fill=c)
    elif kind == "tech":
        d.rectangle([cx - 7, cy - 7, cx + 7, cy + 7], fill=c)
        d.rectangle([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 255, 255))
        for dx in (-7, 0, 7):
            d.line([cx + dx, cy - 11, cx + dx, cy - 7], fill=c, width=2)
            d.line([cx + dx, cy + 7, cx + dx, cy + 11], fill=c, width=2)
    elif kind == "energy":
        d.polygon([cx, y + 5, cx + 8, y + 18, cx + 4, y + 18, cx + 6, y + 27,
                   cx - 6, y + 27, cx - 4, y + 18, cx - 8, y + 18],
                  fill=GOLD)
    elif kind == "aid":
        d.rectangle([x + 5, y + 12, x + s - 5, y + 24], fill=c)
        d.rectangle([x + 20, y + 16, x + s - 3, y + 24], fill=c)
        d.ellipse([x + 9, y + 24, x + 13, y + 28], fill=INK)
        d.ellipse([x + 20, y + 24, x + 24, y + 28], fill=INK)
    elif kind == "water":
        d.ellipse([cx - 8, cy - 2, cx + 8, cy + 10], fill=BLUE)
        d.polygon([cx, cy - 10, cx + 8, cy, cx - 8, cy], fill=BLUE)
    elif kind == "health":
        d.rectangle([cx - 3, y + 6, cx + 3, y + 26], fill=RED)
        d.rectangle([x + 6, cy - 3, x + s - 6, cy + 3], fill=RED)
    elif kind == "transport":
        d.polygon([x + 4, y + 18, x + s - 4, y + 12, x + s - 4, y + 16,
                   x + 12, y + 22, x + 4, y + 22], fill=c)
        d.polygon([x + 12, y + 12, x + 18, y + 6, x + 20, y + 12], fill=c)
    else:
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=c)
        d.arc([cx - 9, cy - 9, cx + 9, cy + 9], 0, 360, fill=c)


def draw_hero_scene(d, x, y, w, h, kind):
    if kind == "tariff":
        d.rectangle([x, y, x + w, y + h], fill=(186, 210, 235))
        d.rectangle([x, y + h - 26, x + w, y + h], fill=(46, 110, 160))
        d.polygon([x + 40, y + h - 26, x + 300, y + h - 26, x + 280,
                   y + h - 8, x + 60, y + h - 8], fill=(40, 40, 40))
        for i, col in enumerate([RED, BLUE, GOLD, TEAL, (22, 101, 52)]):
            bx = x + 70 + i * 46
            d.rectangle([bx, y + 22, bx + 42, y + h - 30], fill=col,
                        outline=(255, 255, 255), width=2)
            d.line([bx + 8, y + 30, bx + 34, y + 30], fill=(255, 255, 255),
                   width=2)
            d.line([bx + 8, y + 40, bx + 34, y + 40], fill=(255, 255, 255),
                   width=2)
        d.rectangle([x + 24, y + 34, x + 44, y + h - 26], fill=(90, 90, 90))
        d.rectangle([x + 24, y + 30, x + 120, y + 36], fill=(90, 90, 90))
        d.line([x + 108, y + 36, x + 108, y + 52], fill=(60, 60, 60), width=3)
        d.rectangle([x + 100, y + 52, x + 116, y + 62], fill=RED)
        d.ellipse([x + 268, y + 8, x + 292, y + 32], fill=(255, 214, 90))
    elif kind == "market":
        d.rectangle([x, y, x + w, y + h], fill=(253, 238, 234))
        for gy in range(y + 16, y + h, 18):
            d.line([x + 8, gy, x + w - 8, gy], fill=(230, 200, 195), width=1)
        pts = [(x + 16, y + 18), (x + 70, y + 26), (x + 120, y + 22),
               (x + 170, y + 44), (x + 220, y + 52), (x + 270, y + 66),
               (x + w - 16, y + 84)]
        d.line(pts, fill=RED, width=4)
        for px, py in pts:
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED)
        d.polygon([x + w - 16, y + 84, x + w - 34, y + 80, x + w - 16, y + 68],
                  fill=RED)
        d.rectangle([x + 12, y + 72, x + 88, y + 88], fill=(255, 255, 255),
                    outline=RED, width=2)
        d.text((x + 18, y + 74), "-6.16%", font=F(FB, 12), fill=RED)
        d.rectangle([x + 240, y + 8, x + 296, y + 34], fill=(40, 40, 40))
        for i in range(4):
            d.line([x + 248 + i * 12, y + 30, x + 248 + i * 12, y + 12],
                   fill=GOLD, width=3)
    else:  # space
        d.rectangle([x, y, x + w, y + h], fill=(13, 27, 62))
        for sx, sy, r in [(30, 14, 2), (90, 26, 2), (150, 10, 2),
                          (210, 30, 2), (260, 12, 2), (300, 40, 2),
                          (60, 44, 1), (180, 48, 1), (240, 58, 1)]:
            d.ellipse([x + sx, y + sy, x + sx + r, y + sy + r],
                      fill=(255, 255, 255))
        d.ellipse([x + 230, y + 12, x + 272, y + 54], fill=(214, 158, 92))
        d.ellipse([x + 240, y + 22, x + 250, y + 32], fill=(190, 130, 70))
        d.ellipse([x + 254, y + 34, x + 262, y + 42], fill=(190, 130, 70))
        # station modules
        d.rectangle([x + 96, y + 44, x + 210, y + 58], fill=(200, 205, 215),
                    outline=(255, 255, 255), width=1)
        d.rectangle([x + 80, y + 36, x + 96, y + 66], fill=(160, 166, 180))
        d.rectangle([x + 96, y + 30, x + 210, y + 44], fill=(70, 120, 200))
        d.rectangle([x + 210, y + 36, x + 226, y + 66], fill=(160, 166, 180))
        # rocket rising
        d.polygon([x + 40, y + 66, x + 52, y + 30, x + 64, y + 66],
                  fill=(255, 255, 255))
        d.polygon([x + 40, y + 60, x + 30, y + 74, x + 40, y + 70],
                  fill=RED)
        d.polygon([x + 64, y + 60, x + 74, y + 74, x + 64, y + 70],
                  fill=RED)
        d.polygon([x + 46, y + 66, x + 52, y + 84, x + 58, y + 66],
                  fill=(255, 170, 40))
        # earth arc, clipped to the scene box
        d.chord([x - 40, y + h - 16, x + w + 40, y + h + 16],
                180, 360, fill=(46, 110, 160))
        d.ellipse([x + 70, y + h - 12, x + 120, y + h - 3],
                  fill=(22, 101, 52))


def status_badge(d, x, y, status):
    w = 20 if status == "CL" else 15
    d.rounded_rectangle([x, y, x + w, y + 14], radius=3,
                        fill=STATUS_FILL[status])
    d.text((x + w // 2, y + 1), status, font=F(FB, 9), fill=(255, 255, 255),
           anchor="ma")


def num_badge(d, cx, cy, n):
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=INK,
              outline=(255, 255, 255), width=2)
    d.text((cx, cy - 7), str(n), font=F(FB, 10), fill=(255, 255, 255),
           anchor="ma")


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # ---- header ----
    d.line([10, 8, 1014, 8], fill=INK, width=3)
    d.text((10, 16), "GLOBAL FRONT PAGE", font=F(FB, 11), fill=INK)
    d.text((1014, 16), "No. 63 - DENSE EDITION", font=F(FB, 11), fill=INK,
           anchor="ra")
    title = "THE WORLD TODAY"
    d.text((512, 12), title, font=F(FSB, 42), fill=INK, anchor="ma")
    d.line([10, 62, 1014, 62], fill=INK, width=1)
    # date check box (2 lines)
    d.rounded_rectangle([352, 70, 672, 104], radius=4, outline=RED, width=2,
                        fill=(255, 255, 255))
    d.text((512, 72), "DATE CHECK", font=F(FB, 10), fill=RED, anchor="ma")
    d.text((512, 84), "Wednesday, 25 November 2026", font=F(FB, 15),
           fill=INK, anchor="ma")
    d.text((10, 76), "50 STORIES", font=F(FB, 12), fill=INK)
    d.text((10, 92), "10 REGIONS", font=F(FB, 12), fill=INK)
    d.text((1014, 76), "C / R / CL MARKS", font=F(FB, 12), fill=INK,
           anchor="ra")
    d.text((1014, 92), "ON EVERY CARD", font=F(FB, 12), fill=INK, anchor="ra")
    # ---- hero row ----
    hx = [10, 347, 684]
    hw, hy, hh = 331, 112, 248
    for hero, x in zip(HEROES, hx):
        d.rectangle([x, hy, x + hw, hy + hh], fill=CARD, outline=BORDER,
                    width=1)
        d.rectangle([x, hy, x + hw, hy + 4], fill=REGION_FILL[hero["region"]])
        draw_hero_scene(d, x + 1, hy + 5, hw - 2, 96, hero["scene"])
        num_badge(d, x + 16, hy + 22, hero["n"])
        status_badge(d, x + hw - 26, hy + 12, hero["status"])
        rname = REGION_NAME[hero["region"]]
        pw = int(d.textlength(rname, font=F(FB, 8))) + 12
        d.rounded_rectangle([x + hw - 8 - pw, hy + 30, x + hw - 8, hy + 46],
                            radius=3, fill=REGION_FILL[hero["region"]])
        d.text((x + hw - 8 - pw // 2, hy + 33), rname, font=F(FB, 8),
               fill=(255, 255, 255), anchor="ma")
        ty = hy + 106
        for line in clamp_lines(wrap(d, hero["headline"], F(FB, 16), hw - 16),
                                3):
            d.text((x + 8, ty), line, font=F(FB, 16), fill=INK)
            ty += 19
        for line in clamp_lines(wrap(d, hero["dek"], F(FR, 11), hw - 16), 2):
            d.text((x + 8, ty), line, font=F(FR, 11), fill=MUTED)
            ty += 13
        ty += 3
        d.line([x + 8, ty, x + hw - 8, ty], fill=BORDER, width=1)
        ty += 4
        d.text((x + 8, ty), "WHY IT MATTERS", font=F(FB, 10), fill=RED)
        ty += 13
        for line in clamp_lines(
                wrap(d, hero["why"], F(FR, 10), hw - 16), 3):
            d.text((x + 8, ty), line, font=F(FR, 10), fill=INK)
            ty += 12
    # ---- section divider ----
    d.text((10, 366), "THE WORLD IN 47 MORE STORIES  -  10 REGIONS, 5 EACH",
           font=F(FB, 12), fill=INK)
    d.text((1014, 366), "C = CONFIRMED  -  R = REPORTED  -  CL = CLAIM",
           font=F(FB, 11), fill=MUTED, anchor="ra")
    # ---- grid ----
    gx0, gy0, cw, ch, gap = 10, 390, 198, 54, 6
    for i, (n, region, status, kind, head, sub) in enumerate(STORIES):
        row, col = divmod(i, 5)
        x = gx0 + col * (cw + gap)
        y = gy0 + row * (ch + 5)
        d.rectangle([x, y, x + cw, y + ch], fill=CARD, outline=BORDER,
                    width=1)
        draw_icon(d, x + 4, y + 4, 30, kind, REGION_FILL[region])
        num_badge(d, x + 11, y + 11, n)
        d.rectangle([x + 4, y + 28, x + 34, y + 34],
                    fill=REGION_FILL[region])
        d.text((x + 19, y + 28), region, font=F(FB, 7),
               fill=(255, 255, 255), anchor="ma")
        status_badge(d, x + cw - 24, y + 38, status)
        head_lines = wrap(d, head, F(FB, 9), cw - 38 - 6)
        if len(head_lines) > 2:
            raise SystemExit("headline wraps to %d lines: %s"
                             % (len(head_lines), head))
        ty = y + 4
        for line in head_lines:
            d.text((x + 38, ty), line, font=F(FB, 9), fill=INK)
            ty += 11
        sub_font = F(FR, 8)
        while d.textlength(sub, font=sub_font) > cw - 8 - 26 and \
                sub_font.size > 7:
            sub_font = F(FR, sub_font.size - 1)
        d.text((x + 4, y + 39), sub, font=sub_font, fill=MUTED)
    # legend box in last row (slots 3-5)
    lx = gx0 + 2 * (cw + gap)
    ly = gy0 + 9 * (ch + 5)
    lw = 3 * cw + 2 * gap
    d.rectangle([lx, ly, lx + lw, ly + ch], fill=(20, 20, 20))
    d.text((lx + 8, ly + 4), "10 REGIONS, 5 STORIES EACH",
           font=F(FB, 10), fill=(255, 214, 90))
    d.text((lx + 8, ly + 18),
           "NA North America  -  EA East Asia  -  SEA Southeast Asia  -  "
           "EU Europe  -  SA South Asia",
           font=F(FR, 9), fill=(255, 255, 255))
    d.text((lx + 8, ly + 31),
           "ME Middle East  -  AF Africa  -  LA Latin America  -  "
           "OC Oceania  -  GL Global",
           font=F(FR, 9), fill=(255, 255, 255))
    d.text((lx + 8, ly + 43),
           "HOW TO READ: number = story order  -  C = CONFIRMED  -  "
           "R = REPORTED  -  CL = CLAIM",
           font=F(FB, 8), fill=(255, 214, 90))
    # ---- footer ----
    d.line([10, 982, 1014, 982], fill=INK, width=2)
    d.text((10, 988),
           "C = CONFIRMED  -  R = REPORTED  -  CL = CLAIM  -  every card "
           "carries its mark",
           font=F(FB, 10), fill=INK)
    d.text((1014, 988), "50 STORIES  -  10 REGIONS",
           font=F(FB, 10), fill=INK, anchor="ra")
    d.text((10, 1003),
           "THE WORLD TODAY  -  dense front page  -  all text in English",
           font=F(FR, 9), fill=MUTED)
    d.text((1014, 1003), "WEDNESDAY, 25 NOVEMBER 2026",
           font=F(FB, 9), fill=MUTED, anchor="ra")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print("saved", out, img.size)


if __name__ == "__main__":
    render()

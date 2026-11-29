"""Render 'The Sunday Wire' — Sunday 29 November 2026 in one 1024x1024 PNG.

Fresh build for news-image-20261129: 36 dated stories, 9 regions, 3 lead
cards, a 33-story grid, 6 drawn scenes, a UTC day arc and a sources /
date-check footer. Deterministic: same bytes on every run.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
NAVY = (20, 38, 74)
INK = (26, 26, 26)
MUTED = (90, 100, 114)
RULE = (200, 192, 176)
RED = (179, 38, 30)

REGION_COLOURS = {
    "EAST ASIA": (14, 110, 106),
    "MIDDLE EAST": (179, 38, 30),
    "EUROPE": (36, 71, 143),
    "NORTH AMERICA": (107, 63, 160),
    "SOUTH ASIA": (185, 127, 15),
    "SE ASIA & OCEANIA": (46, 125, 50),
    "AFRICA": (141, 85, 36),
    "LATIN AMERICA": (194, 24, 91),
    "GLOBAL": (69, 90, 100),
}

# (region, headline, deck) — 3 leads first, then 33 grid stories.
# Headlines kept under 42 chars, decks under 48, so each grid cell is
# exactly three single lines: tag, headline, deck.
LEADS = [
    ("EAST ASIA", "KMT sweeps Taiwan local polls",
     "11 of 22 posts; nuclear referendum passes 62%."),
    ("EUROPE", "Spain votes in snap election today",
     "38.7m voters, 350 Congress seats; 176 needed for a majority."),
    ("MIDDLE EAST", "Two tankers hit mines off Khasab",
     "IRGC blames mines; US disables blockade-runner."),
]

GRID = [
    ("MIDDLE EAST", "Two Italian technicians killed in Kuwait",
     "Drone debris kills two; UN chief condemns."),
    ("MIDDLE EAST", "Funerals held for two MSF watchmen",
     "MSF staff killed in Gaza now 17."),
    ("EUROPE", "Zelensky: Benghazi strike sank corvette",
     "Sea-drone hit on Merkury, no EU coordination."),
    ("SOUTH ASIA", "Blast beside Afghan school kills 10",
     "110 wounded, most of them children."),
    ("SOUTH ASIA", "Building collapse toll rises to 11",
     "Three more bodies found in Karachi."),
    ("EUROPE", "Spain into Davis Cup final",
     "Beats Britain 2-0; faces Italy today."),
    ("NORTH AMERICA", "Hackers breach US Air Force cloud",
     "Cloud One platform hit, Reuters reports."),
    ("MIDDLE EAST", "Netanyahu open to Eisenkot first as PM",
     "Rotation deal stalls in unity talks."),
    ("NORTH AMERICA", "100th Macy's parade steps off",
     "After first-ever storm postponement."),
    ("NORTH AMERICA", "Democrats flip five state AG offices",
     "Georgia, Iowa, Kansas, Ohio, Texas."),
    ("SE ASIA & OCEANIA", "Air strike on wedding kills 21",
     "Five children among dead in Moe Bye."),
    ("LATIN AMERICA", "Tribunal rejects Argentina drilling bid",
     "Sea Lion oil project off Falklands on."),
    ("EUROPE", "Tirana clashes on Independence Day",
     "Eight hurt, two journalists, in protest."),
    ("EUROPE", "Thousands march against femicide",
     "149 women killed this year in France."),
    ("EUROPE", "Romania orders 66 more Lynx vehicles",
     "EUR 738m Rheinmetall deal signed."),
    ("MIDDLE EAST", "Pakistan, Saudi, Turkiye in defence talks",
     "Trilateral pact advances in Islamabad."),
    ("MIDDLE EAST", "Saudi coalition downs Houthi missiles",
     "Three intercepted over southern Saudi."),
    ("EAST ASIA", "Pyongyang expels Swiss diplomat",
     "Reopened office shut after five weeks."),
    ("EAST ASIA", "China launches crewed Shenzhou-24",
     "Pakistan's first astronaut aboard."),
    ("EUROPE", "Ukraine secures $700m air-defence funds",
     "NATO PURL buys ballistic interceptors."),
    ("EUROPE", "US Marines drill with Finland, Estonia",
     "Baltic Sea exercises under way."),
    ("EAST ASIA", "Magnitude 6.7 quake rocks Kamchatka",
     "Russia's far east shaken; no toll yet."),
    ("LATIN AMERICA", "El Nino floods hit Peru and Ecuador",
     "Severe flooding as rains intensify."),
    ("AFRICA", "NHI Act clears court challenges",
     "South Africa's health law survives."),
    ("MIDDLE EAST", "Saudi economy shrank 3.8% in Q3",
     "Oil activity down 20.4% in quarter."),
    ("EUROPE", "German firms plan more price rises",
     "ifo gauge at 25.9; inflation above 3%."),
    ("AFRICA", "Mada Masr editor faces year in jail",
     "Lina Attalah charged in Egypt."),
    ("NORTH AMERICA", "Americans hold more stocks than ever",
     "Stock-fund wave continues, WSJ says."),
    ("NORTH AMERICA", "No lead rise in Iowa drinking water",
     "EPA tests clear after lead-azide blast."),
    ("SOUTH ASIA", "Dhaka mobilises security net",
     "56 of 120 guard platoons deployed."),
    ("SE ASIA & OCEANIA", "Victoria votes; counting begins",
     "State election polls close in Australia."),
    ("GLOBAL", "Rumours AI broke encryption maths",
     "Guardian: codes may fall within months."),
    ("GLOBAL", "Hera sees DART's stadium-sized crater",
     "First close look at asteroid Dimorphos."),
]

# (caption, glyph) for the six drawn scenes.
SCENES = [
    ("BALLOT BOX", "ballot"),
    ("TANKER + MINE", "tanker"),
    ("PARLIAMENT", "parliament"),
    ("PARADE BALLOON", "balloon"),
    ("ROCKET", "rocket"),
    ("QUAKE WAVES", "quake"),
]

UTC_MARKS = [
    (2, "Taipei results"),
    (8, "Spain polls open"),
    (15, "Davis Cup final"),
    (20, "Spain polls close"),
]


def load_font(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + name, size)
    except OSError:
        return ImageFont.load_default()


class Wire:
    def __init__(self):
        self.img = Image.new("RGB", (W, H), PAPER)
        self.d = ImageDraw.Draw(self.img)
        self.f_title = load_font(True, 54)
        self.f_date = load_font(False, 19)
        self.f_lead_head = load_font(True, 21)
        self.f_lead_deck = load_font(False, 14)
        self.f_tag = load_font(True, 11)
        self.f_head = load_font(True, 13)
        self.f_deck = load_font(False, 12)
        self.f_cap = load_font(True, 11)
        self.f_small = load_font(False, 12)

    # ---- sections ----
    def masthead(self):
        d = self.d
        d.rectangle([0, 0, W, 96], fill=NAVY)
        d.text((28, 12), "THE SUNDAY WIRE", font=self.f_title, fill=(255, 255, 255))
        d.text((28, 70), "Sunday 29 November 2026  ·  36 dated stories  ·  9 regions  ·  UTC timeline  ·  date check",
               font=self.f_date, fill=(200, 210, 230))
        d.rectangle([0, 96, W, 100], fill=RED)

    def lead_card(self, x, region, head, deck, glyph):
        d = self.d
        y0, y1 = 108, 296
        colour = REGION_COLOURS[region]
        d.rounded_rectangle([x, y0, x + 322, y1], radius=8, fill=(255, 255, 255),
                            outline=RULE, width=1)
        d.rectangle([x, y0, x + 322, y0 + 6], fill=colour)
        d.text((x + 14, y0 + 16), region, font=self.f_tag, fill=colour)
        lines = textwrap.wrap(head, width=20)
        yy = y0 + 38
        for ln in lines[:3]:
            d.text((x + 14, yy), ln, font=self.f_lead_head, fill=INK)
            yy += 26
        deck_lines = textwrap.wrap(deck, width=34)
        yy = y0 + 126
        for ln in deck_lines[:2]:
            d.text((x + 14, yy), ln, font=self.f_lead_deck, fill=MUTED)
            yy += 18
        # Pictogram in the top-right corner, clear of headline and deck.
        self.glyph(glyph, x + 266, y0 + 22, 40)

    def glyph(self, kind, cx, cy, s):
        d = self.d
        if kind == "ballot":
            d.rectangle([cx, cy, cx + s, cy + s * 0.7], outline=NAVY, width=3)
            d.rectangle([cx + s * 0.15, cy - s * 0.25, cx + s * 0.85, cy], fill=NAVY)
            d.line([cx + s * 0.2, cy + s * 0.4, cx + s * 0.45, cy + s * 0.6,
                    cx + s * 0.8, cy + s * 0.15], fill=RED, width=3)
        elif kind == "tanker":
            d.polygon([(cx, cy + s * 0.5), (cx + s, cy + s * 0.5),
                       (cx + s * 0.85, cy + s * 0.85), (cx + s * 0.15, cy + s * 0.85)],
                      fill=NAVY)
            d.rectangle([cx + s * 0.2, cy + s * 0.25, cx + s * 0.35, cy + s * 0.5], fill=NAVY)
            d.ellipse([cx + s * 0.7, cy, cx + s * 0.95, cy + s * 0.25], fill=RED)
            for dx, dy in [(0.82, 0.12), (0.7, 0.0), (0.94, 0.12), (0.82, -0.12)]:
                d.line([cx + s * 0.82, cy + s * 0.12, cx + s * dx, cy + s * dy],
                       fill=RED, width=2)
        elif kind == "parliament":
            d.polygon([(cx, cy), (cx + s, cy), (cx + s * 0.5, cy - s * 0.35)], fill=NAVY)
            d.rectangle([cx, cy, cx + s, cy + s * 0.6], outline=NAVY, width=3)
            for i in range(4):
                px = cx + s * (0.12 + i * 0.22)
                d.rectangle([px, cy + s * 0.1, px + s * 0.08, cy + s * 0.55], fill=NAVY)
        elif kind == "balloon":
            d.ellipse([cx, cy, cx + s, cy + s * 0.8], fill=RED)
            d.line([cx + s * 0.5, cy + s * 0.8, cx + s * 0.5, cy + s], fill=NAVY, width=2)
            d.polygon([(cx + s * 0.35, cy + s), (cx + s * 0.65, cy + s),
                       (cx + s * 0.5, cy + s * 1.1)], fill=NAVY)
        elif kind == "rocket":
            d.polygon([(cx + s * 0.5, cy), (cx + s * 0.75, cy + s * 0.5),
                       (cx + s * 0.25, cy + s * 0.5)], fill=NAVY)
            d.rectangle([cx + s * 0.3, cy + s * 0.45, cx + s * 0.7, cy + s * 0.8], fill=NAVY)
            d.polygon([(cx + s * 0.3, cy + s * 0.8), (cx + s * 0.15, cy + s),
                       (cx + s * 0.3, cy + s * 0.9)], fill=RED)
            d.polygon([(cx + s * 0.7, cy + s * 0.8), (cx + s * 0.85, cy + s),
                       (cx + s * 0.7, cy + s * 0.9)], fill=RED)
        elif kind == "quake":
            for i, amp in enumerate([0.15, 0.3, 0.5]):
                yy = cy + s * (0.25 + i * 0.25)
                d.arc([cx, yy - s * amp, cx + s, yy + s * amp], 200, 340, fill=NAVY, width=3)

    def grid(self):
        d = self.d
        x0, y0 = 28, 306
        cw, ch = 322, 50
        for i, (region, head, deck) in enumerate(GRID):
            col, row = i % 3, i // 3
            x = x0 + col * (cw + 10)
            y = y0 + row * ch
            colour = REGION_COLOURS[region]
            d.text((x, y), region, font=self.f_tag, fill=colour)
            d.text((x, y + 14), head, font=self.f_head, fill=INK)
            d.text((x, y + 30), deck, font=self.f_deck, fill=MUTED)
            if row < 10:
                d.line([x, y + ch - 8, x + cw, y + ch - 8], fill=RULE, width=1)

    def scenes(self):
        d = self.d
        y0, y1 = 874, 940
        d.text((28, 858), "SCENES", font=self.f_tag, fill=MUTED)
        tw = 158
        for i, (cap, glyph) in enumerate(SCENES):
            x = 28 + i * (tw + 10)
            d.rounded_rectangle([x, y0, x + tw, y1], radius=6, fill=(255, 255, 255),
                                outline=RULE, width=1)
            self.glyph(glyph, x + 62, y0 + 8, 34)
            d.text((x + 8, y1 - 16), cap, font=self.f_cap, fill=INK)

    def utc_arc(self):
        d = self.d
        y = 952
        d.text((28, y - 6), "UTC", font=self.f_tag, fill=MUTED)
        x0, x1 = 90, 996
        d.line([x0, y + 4, x1, y + 4], fill=NAVY, width=2)
        for h in (0, 6, 12, 18, 24):
            x = x0 + (x1 - x0) * h / 24
            d.line([x, y - 2, x, y + 10], fill=NAVY, width=2)
            d.text((x - 8, y + 12), f"{h:02d}:00", font=self.f_small, fill=MUTED)
        for h, label in UTC_MARKS:
            x = x0 + (x1 - x0) * h / 24
            d.ellipse([x - 5, y - 1, x + 5, y + 9], fill=RED)
            d.text((x + 8, y - 16), label, font=self.f_small, fill=RED)

    def footer(self):
        d = self.d
        d.line([28, 984, 996, 984], fill=RULE, width=1)
        d.text((28, 990), "Sources: Reuters · BBC · AP · IRIA · The Gist · Cutthroat · Disclosure News",
               font=self.f_small, fill=MUTED)
        d.text((28, 1006), "Date check: all 36 stories first reported 28–29 Nov 2026 · checked Sun 29 Nov 2026 07:00 WIB",
               font=self.f_small, fill=MUTED)

    def build(self):
        self.masthead()
        for i, (region, head, deck) in enumerate(LEADS):
            glyph = ["ballot", "parliament", "tanker"][i]
            self.lead_card(28 + i * 332, region, head, deck, glyph)
        self.grid()
        self.scenes()
        self.utc_arc()
        self.footer()
        return self.img


def main():
    img = Wire().build()
    img.save("entry.png", optimize=True)


if __name__ == "__main__":
    main()

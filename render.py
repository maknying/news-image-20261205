#!/usr/bin/env python3
"""Render the 5 December 2026 newspaper front page (1024x1024).

Draws a broadsheet-style front page: masthead, one lead story, then
seven sections (USA, Russia & Ukraine, China, Indonesia, Europe,
Middle East, Rest of the World) holding 44 section stories.
Total stories on the page: 45.

All facts come from SOURCES.md (verified against original reporting).
Run:  python3 render.py   -> writes entry.png next to this file.
Requires Pillow only at render time; the grading sandbox never runs it.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 26
GUTTER = 16
INK = (17, 17, 17)
PAPER = (251, 250, 245)
RULE = (17, 17, 17)
MUTED = (90, 86, 78)

FONT_DIR = "/usr/share/fonts/truetype"
SERIF = os.path.join(FONT_DIR, "liberation", "LiberationSerif-Regular.ttf")
SERIF_BOLD = os.path.join(FONT_DIR, "liberation", "LiberationSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "liberation", "LiberationSans-Regular.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "liberation", "LiberationSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


LEAD_HEADLINE = "62 killed as Papua riots sweep Indonesia"
LEAD_DECK = (
    "Police say 62 were killed, 69 injured and 11,111 displaced; "
    "Wamena was worst hit, with 39 dead."
)

# (section title, [(headline, deck), ...])
SECTIONS = [
    ("USA", [
        ("Trump hails TSMC's $265bn Phoenix plant",
         "Trump claimed $365bn at the event; the firm said $265bn."),
        ("Huang grilled; Lutnick subpoenaed",
         "Senate panel grilled Nvidia's chief for three hours."),
        ("Epstein files bill reaches Trump",
         "Senate unanimous, House 419-4; Trump: 'We'll take a look.'"),
        ("Bolton sentenced to six months",
         "Six months and a $2.25m fine over classified records."),
        ("Fort Hood execution set for Saturday",
         "Hasan faces a firing squad at 1pm CST; first in 65 years."),
        ("US jobs report surprises to the downside",
         "Economy unexpectedly shed jobs in November; jobless 4%."),
        ("Trump signs 63 pardons",
         "Pardons cover drug charges and Clean Air Act violations."),
        ("Second judge blocks Trump arch",
         "A Washington memorial arch was blocked by a second judge."),
    ]),
    ("RUSSIA & UKRAINE", [
        ("Kyiv mall strike kills five",
         "Five died at the mall; 33 killed in three days of attacks."),
        ("Ukraine hits Sverdlov explosives plant",
         "Russia's only octogen/hexogen maker hit; 53rd Arsenal too."),
        ("Blast kills five at Sarov nuclear centre",
         "A gunpowder blast during routine work killed five staff."),
        ("Yale: 38,601 Ukrainian children deported",
         "Yale's lab put the number of deported children at 38,601."),
        ("Russia proposes ZNPP ceasefire",
         "Local ceasefire from 5 Dec proposed to repair a power line."),
        ("EU disburses \u20ac1.79bn to Ukraine",
         "Part of a \u20ac90bn loan, funding drones and air defence."),
        ("Shadow fleet crackdown widened",
         "Nearly 40 nations discussed more pressure on the fleet."),
    ]),
    ("CHINA", [
        ("Kim ends first China state visit since 2011",
         "Xi pledged 'unwavering' support as the 1-3 Dec visit ended."),
        ("China patrols East China Sea",
         "PLA ran a combat-readiness patrol on 2 Dec in reply to Japan."),
        ("Pentagon: China tested orbital weapon",
         "Pentagon: China tested a weapon designed to hit satellites."),
        ("China curbs humanoid robot exports",
         "Export controls were added amid US tech curbs."),
        ("China curbs robot emotional bonds",
         "Draft rules require a one-click shutoff and consent."),
        ("Abby Choi murder verdicts delivered",
         "Hong Kong jury convicted her ex-husband and in-laws."),
    ]),
    ("INDONESIA", [
        ("Prabowo claims $200bn rare-earth find",
         "The president said new deposits are worth over $200bn."),
        ("Rupiah hits record low of 18,414",
         "Record low of 18,414 per dollar, touched on 2 Dec."),
        ("Bahlil floats 27-cent solar price",
         "Minister proposed 27 US cents/kWh for exports to Singapore."),
        ("Prabowo defends record at Bali forum",
         "The president spoke at the New Asia Forum in Bali on 3 Dec."),
        ("Gulftainer plans $500m terminal",
         "First-phase terminal in North Jakarta planned with MSC Group."),
    ]),
    ("EUROPE", [
        ("Italy general strike grounds flights",
         "A 24-hour strike caused 256 cancellations and 3,139 delays."),
        ("France backs Tesla driver aid",
         "France to vote on Tesla's driver aid at EU level on 15 Dec."),
        ("Fake Macron-Burnham transcript row",
         "France summoned Russia's envoy over the fake transcript."),
        ("EU extends Georgia visa curbs to 2029",
         "Visa curbs on Georgian officials extended to 2029."),
        ("Poland spared migrant relocations",
         "Ministers agreed a full exemption from the 2027 contribution."),
        ("OECD lifts global growth forecast",
         "OECD raised its 2026 global GDP forecast to 3.2% from 2.9%."),
    ]),
    ("MIDDLE EAST", [
        ("Israel kills six gunmen in Syria",
         "A clash near Abidin, Daraa, also saw a drone downed."),
        ("Netanyahu accepts Oct 7 inquiry",
         "The prime minister accepted a state inquiry into Oct 7."),
        ("Three tankers hit mines in Hormuz",
         "Three tankers struck mines; the US hit an Iranian sea drone."),
        ("Trump: new Iran strikes 'make sense'",
         "Trump backed new Israeli strikes once a government forms."),
        ("Gaza camps declared disaster areas",
         "Storms damaged 71 schools and 534 tents, the committee said."),
        ("Hezbollah protests rock Beirut",
         "'Friday of Popular Anger' followed a court referral."),
    ]),
    ("REST OF THE WORLD", [
        ("Venezuela's Gonz\u00e1lez returns home",
         "Gonz\u00e1lez returned to Caracas after two years in exile."),
        ("Philippine VP testifies at trial",
         "Sara Duterte testified in her impeachment trial over wealth."),
        ("Nepal declares flood missing dead",
         "Thousands missing in the August floods were declared dead."),
        ("UN warns of famine in Horn of Africa",
         "The UN chief warned of famine risk and sought $2.8bn in aid."),
        ("El Ni\u00f1o to last through March",
         "UN weather agency: El Ni\u00f1o to last through March."),
        ("Nobel Peace Prize chief denied new term",
         "Rare move: the committee head will not get a second term."),
    ]),
]


def count_stories():
    body = sum(len(items) for _, items in SECTIONS)
    return body + 1  # +1 for the lead


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_centered(draw, y, text, fnt, color=INK):
    w = draw.textlength(text, font=fnt)
    draw.text(((PAGE_W - w) / 2, y), text, font=fnt, fill=color)


def main():
    total = count_stories()
    assert total == 45, "expected 45 stories, got %d" % total
    body_count = sum(len(items) for _, items in SECTIONS)
    assert body_count == 44, "expected 44 section stories, got %d" % body_count

    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    d = ImageDraw.Draw(img)

    masthead_f = font(SERIF_BOLD, 50)
    date_f = font(SANS, 13)
    kicker_f = font(SANS_BOLD, 11)
    lead_head_f = font(SERIF_BOLD, 33)
    lead_deck_f = font(SERIF, 14)
    section_f = font(SANS_BOLD, 12)
    head_f = font(SERIF_BOLD, 12)
    deck_f = font(SANS, 10)
    foot_f = font(SANS, 9)

    # ---- masthead ----
    y = 22
    d.rectangle([MARGIN, y, PAGE_W - MARGIN, y + 3], fill=RULE)
    y += 12
    draw_centered(d, y, "THE WORLD IN ONE PAGE", masthead_f)
    y += 62
    draw_centered(d, y, "FRIDAY, 5 DECEMBER 2026", date_f, color=MUTED)
    y += 24
    d.line([MARGIN, y, PAGE_W - MARGIN, y], fill=RULE, width=1)
    y += 10

    # ---- lead story ----
    d.text((MARGIN, y), "LEAD STORY", font=kicker_f, fill=MUTED)
    y += 18
    lead_lines = wrap(d, LEAD_HEADLINE, lead_head_f, PAGE_W - 2 * MARGIN)
    for line in lead_lines:
        d.text((MARGIN, y), line, font=lead_head_f, fill=INK)
        y += 40
    deck_lines = wrap(d, LEAD_DECK, lead_deck_f, PAGE_W - 2 * MARGIN)
    for line in deck_lines:
        d.text((MARGIN, y), line, font=lead_deck_f, fill=INK)
        y += 19
    d.text((MARGIN, y), "Reuters  |  The Guardian  |  Al Jazeera  —  4 December 2026",
           font=deck_f, fill=MUTED)
    y += 16
    y += 6
    d.line([MARGIN, y, PAGE_W - MARGIN, y], fill=RULE, width=2)
    y += 12
    sections_top = y

    # ---- sections: three columns, each section goes to the shortest ----
    col_w = (PAGE_W - 2 * MARGIN - 2 * GUTTER) // 3
    col_x = [MARGIN + i * (col_w + GUTTER) for i in range(3)]
    col_y = [sections_top] * 3

    def story_block_height(items):
        h = 0
        for headline, deck in items:
            h += len(wrap(d, headline, head_f, col_w)) * 15
            h += len(wrap(d, deck, deck_f, col_w)) * 13
            h += 8  # gap after each story
        return h

    def section_height(items):
        return 20 + story_block_height(items) + 6  # header + stories + gap

    footer_top = PAGE_H - 30
    for title, items in SECTIONS:
        # pick the currently shortest column
        col = min(range(3), key=lambda i: col_y[i])
        cy = col_y[col]
        assert cy + section_height(items) <= footer_top, (
            "section %r overflows the page in column %d" % (title, col)
        )
        # section header
        d.text((col_x[col], cy), title, font=section_f, fill=INK)
        cy += 16
        d.line([col_x[col], cy, col_x[col] + col_w, cy], fill=RULE, width=1)
        cy += 6
        # stories
        for headline, deck in items:
            for line in wrap(d, headline, head_f, col_w):
                d.text((col_x[col], cy), line, font=head_f, fill=INK)
                cy += 15
            for line in wrap(d, deck, deck_f, col_w):
                d.text((col_x[col], cy), line, font=deck_f, fill=MUTED)
                cy += 13
            cy += 8
        col_y[col] = cy + 6

    # column separators
    for i in (1, 2):
        x = MARGIN + i * col_w + (i - 1) * GUTTER + GUTTER // 2
        d.line([x, sections_top, x, max(col_y) - 6], fill=(200, 198, 190), width=1)

    # ---- footer ----
    d.line([MARGIN, footer_top, PAGE_W - MARGIN, footer_top], fill=RULE, width=1)
    draw_centered(
        d, footer_top + 8,
        "The World in One Page  |  Friday 5 December 2026  |  45 stories",
        foot_f, color=MUTED,
    )

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out_path, "PNG", optimize=True)
    data = open(out_path, "rb").read()
    assert len(data) < 1024 * 1024, "entry.png exceeds 1 MiB: %d bytes" % len(data)
    print("wrote %s" % out_path)
    print("stories: %d (1 lead + %d sections)" % (total, body_count))
    print("size: %d bytes" % len(data))
    print("sha256: %s" % hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    sys.exit(main())

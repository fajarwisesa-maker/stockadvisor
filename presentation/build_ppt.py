"""Build StockAdvisor presentation (Simple English, easy for general audience)."""
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.oxml.ns import qn
from lxml import etree

OUT = sys.argv[1]

NAVY = RGBColor(0x1F, 0x2A, 0x44)
TEAL = RGBColor(0x0E, 0x9F, 0x8E)
ORANGE = RGBColor(0xF2, 0x8C, 0x28)
PURPLE = RGBColor(0x6D, 0x4C, 0xC2)
GREY = RGBColor(0x6B, 0x72, 0x80)
GREYF = RGBColor(0x5B, 0x67, 0x7A)
SLATE = RGBColor(0x47, 0x55, 0x69)
LIGHT = RGBColor(0xF3, 0xF5, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xD6, 0x45, 0x45)
GREEN = RGBColor(0x2E, 0x9E, 0x5B)
DARK = RGBColor(0x1A, 0x1A, 0x1A)
SOFT_TEAL = RGBColor(0xE6, 0xF6, 0xF4)
SOFT_ORANGE = RGBColor(0xFF, 0xF4, 0xE5)
SOFT_RED = RGBColor(0xFD, 0xEC, 0xEC)
SOFT_PURPLE = RGBColor(0xF1, 0xEC, 0xFC)
FONT = "Segoe UI"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SLIDE_NO = [0]


def _font(run, size, bold=False, color=DARK, italic=False, name=FONT):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = name


def text(slide, x, y, w, h, paras, size=16, color=DARK, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=4, font=FONT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    if isinstance(paras, str):
        paras = [paras]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        para.space_after = Pt(spacing)
        runs = p if isinstance(p, list) else [(p, {})]
        for t, o in runs:
            r = para.add_run()
            r.text = t
            _font(r, o.get("size", size), o.get("bold", bold), o.get("color", color),
                  o.get("italic", False), o.get("font", font))
    return tb


def bullets(slide, x, y, w, h, items, size=16, color=DARK, bullet="•", bcolor=TEAL, spacing=9):
    paras = []
    for it in items:
        runs = it if isinstance(it, list) else [(it, {})]
        paras.append([(bullet + "  ", {"color": bcolor, "bold": True})] + runs)
    return text(slide, x, y, w, h, paras, size=size, color=color, spacing=spacing)


def box(slide, x, y, w, h, fill=LIGHT, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
        paras=None, size=14, color=DARK, bold=False, align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE, radius=0.08, lw=1.25, dash=False):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
        if dash:
            s.line.dash_style = 7
    s.shadow.inherit = False
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.10)
    tf.margin_top = tf.margin_bottom = Inches(0.05)
    if paras:
        if isinstance(paras, str):
            paras = [paras]
        for i, p in enumerate(paras):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.alignment = align
            para.space_after = Pt(3)
            runs = p if isinstance(p, list) else [(p, {})]
            for t, o in runs:
                r = para.add_run()
                r.text = t
                _font(r, o.get("size", size), o.get("bold", bold), o.get("color", color),
                      o.get("italic", False), o.get("font", FONT))
    return s


def arrow(slide, x1, y1, x2, y2, color=SLATE, width=2.2, dash=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                   Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    if dash:
        pd = etree.SubElement(ln, qn("a:prstDash"))
        pd.set("val", "dash")
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    return c


def table(slide, x, y, w, h, rows, col_w=None, size=13, header_fill=NAVY,
          highlight_row=None, highlight_fill=RGBColor(0xFF, 0xF1, 0xE0), align_center=True):
    nr, nc = len(rows), len(rows[0])
    gt = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = gt.table
    if col_w:
        for i, cw in enumerate(col_w):
            tbl.columns[i].width = Inches(cw)
    for r in range(nr):
        for c in range(nc):
            cell = tbl.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            val = rows[r][c]
            tf = cell.text_frame
            tf.text = ""
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if (align_center or c > 0) else PP_ALIGN.LEFT
            run = p.add_run()
            run.text = str(val)
            if r == 0:
                _font(run, size, True, WHITE)
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_fill
            else:
                hl = highlight_row is not None and r == highlight_row
                _font(run, size, hl, DARK)
                cell.fill.solid()
                cell.fill.fore_color.rgb = highlight_fill if hl else (
                    WHITE if r % 2 else LIGHT)
    return tbl


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


def new_slide(title, kicker=None, timing=None):
    SLIDE_NO[0] += 1
    s = prs.slides.add_slide(BLANK)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.05))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
    acc = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(1.05), prs.slide_width, Inches(0.06))
    acc.fill.solid(); acc.fill.fore_color.rgb = TEAL; acc.line.fill.background()
    if kicker:
        text(s, 0.5, 0.12, 9.5, 0.35, kicker.upper(), size=11, color=RGBColor(0x9F, 0xE7, 0xDC), bold=True)
        text(s, 0.5, 0.38, 10.7, 0.6, title, size=26, color=WHITE, bold=True)
    else:
        text(s, 0.5, 0.22, 10.7, 0.7, title, size=28, color=WHITE, bold=True)
    text(s, 0.5, 7.08, 7, 0.3, "StockAdvisor · Smart & Transparent Restock Helper", size=10, color=GREY)
    text(s, 12.2, 7.08, 0.7, 0.3, str(SLIDE_NO[0]), size=10, color=GREY, align=PP_ALIGN.RIGHT)
    if timing:
        box(s, 11.35, 0.32, 1.6, 0.42, fill=TEAL, paras=[[("⏱ " + timing, {"color": WHITE, "bold": True, "size": 12})]])
    return s


# =========================================================================
# 1. Title
# =========================================================================
SLIDE_NO[0] += 1
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
side = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.35), prs.slide_height)
side.fill.solid(); side.fill.fore_color.rgb = TEAL; side.line.fill.background()
text(s, 1.0, 1.25, 11, 0.5, "AI AGENT · FINAL PROJECT", size=16, color=RGBColor(0x9F, 0xE7, 0xDC), bold=True)
text(s, 1.0, 1.85, 11.5, 1.2, "📦 StockAdvisor", size=60, color=WHITE, bold=True)
text(s, 1.0, 3.1, 11.5, 0.9, "A Smart Restock Helper for Small Local Shops", size=28, color=WHITE)
text(s, 1.0, 3.9, 11.5, 0.65, "Tells shop owners how many items to buy this week — and explains why in plain English.",
     size=17, color=RGBColor(0xC9, 0xD3, 0xE3))
for i, (lbl, col) in enumerate([
    ("Smart Guess (Bayes)", TEAL),
    ("What-If Check", ORANGE),
    ("Scorecard (SAW)", PURPLE),
    ("Easy Web App", GREYF),
]):
    box(s, 1.0 + i * 2.8, 4.85, 2.55, 0.58, fill=col, paras=[[(lbl, {"color": WHITE, "bold": True, "size": 14})]])
text(s, 1.0, 5.9, 11.5, 0.5, "Team: [Member 1] · [Member 2] · [Member 3] · [Member 4] · [Member 5] · [Member 6]",
     size=16, color=WHITE)
text(s, 1.0, 6.35, 11.5, 0.5, "[Course Name] · [Lecturer] · December 2026", size=14, color=RGBColor(0xC9, 0xD3, 0xE3))
notes(s, """[0:00–0:20 · Presenter: M1]
Good morning everyone. Our project is StockAdvisor — a smart restock helper for small local shops, like neighborhood warungs.
Its job is simple: tell a shop owner how many units to buy this week within their budget, and explain why in plain English — no confusing black-box AI.
(Remember to fill in your team names, course, and lecturer on this slide before presenting.)""")

# =========================================================================
# 2. Problem
# =========================================================================
s = new_slide("The everyday problem: guessing from memory", "Why this matters", "0:40")
box(s, 0.5, 1.4, 6.0, 4.85, fill=LIGHT)
text(s, 0.8, 1.6, 5.5, 0.5, "Meet Bu Sari (everyday shop owner)", size=20, bold=True, color=NAVY)
bullets(s, 0.8, 2.2, 5.4, 3.9, [
    "Runs a small neighborhood shop and restocks once a week",
    "Tracks weekly sales in a simple paper notebook",
    "Brings a fixed amount of cash per trip (about Rp150,000 per item)",
    "Needs quick, clear advice — not complicated math",
    [("Last week she ", {}), ("ran out of instant noodles", {"bold": True}), (" — customers walked to the next shop", {})],
], size=16, spacing=10)
text(s, 0.5, 6.4, 6.0, 0.45, "Millions of small shops face this same weekly guess without software.", size=13, color=SLATE)

text(s, 7.0, 1.45, 5.8, 0.5, "Two painful mistakes when guessing", size=20, bold=True, color=NAVY)
box(s, 7.0, 2.05, 2.8, 2.0, fill=SOFT_RED, line=RED,
    paras=[[("Buy Too Little", {"bold": True, "size": 18, "color": RED})],
           [("Empty shelves.\nCustomers leave and buy elsewhere.", {"size": 13.5})]])
box(s, 10.0, 2.05, 2.8, 2.0, fill=SOFT_ORANGE, line=ORANGE,
    paras=[[("Buy Too Much", {"bold": True, "size": 18, "color": ORANGE})],
           [("Leftover stock.\nCash gets stuck; items can expire.", {"size": 13.5})]])
box(s, 7.0, 4.35, 5.8, 2.4, fill=NAVY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE,
    paras=[[("What Bu Sari really wants to know:", {"bold": True, "size": 14, "color": RGBColor(0x9F, 0xE7, 0xDC)})],
           [("“Based on my past sales, what I still have on the shelf, and my cash today — how many should I buy, and why?”",
             {"size": 17.5, "color": WHITE, "bold": True})]])
notes(s, """[0:20–1:00 · M1]
Meet Bu Sari, a typical small shop owner. Every week she goes to the wholesaler with a fixed amount of cash and guesses how much to buy from memory.
Guessing leads to two painful mistakes: buying too little means empty shelves and losing customers; buying too much means cash is tied up in leftovers.
So our helper answers one practical question: given her past sales, current stock, and cash budget, how many units should she buy this week — and why?""")

# =========================================================================
# 3. Solution overview
# =========================================================================
s = new_slide("Our solution: a clear, honest decision helper", "How it helps", "0:40")
cols = [
    ("1 · Look", TEAL, "Reads her past weekly sales, current stock on the shelf, item price, and cash budget."),
    ("2 · Predict", ORANGE, "Checks if last week was busy or quiet, then estimates the chance next week will be busy."),
    ("3 · Choose", PURPLE, "Scores every affordable order size on shortages, leftovers, and cost — then picks the winner."),
    ("4 · Explain", NAVY, "Shows the exact answer in plain English, plus every step so anyone can double-check it."),
]
for i, (h, c, d) in enumerate(cols):
    x = 0.5 + i * 3.15
    box(s, x, 1.4, 2.95, 0.65, fill=c, paras=[[(h, {"bold": True, "color": WHITE, "size": 18})]])
    box(s, x, 2.05, 2.95, 1.85, fill=LIGHT, paras=[[(d, {"size": 14.5})]], align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE)

text(s, 0.5, 4.2, 12.3, 0.45, "Why we built it this way (no black-box magic)", size=20, bold=True, color=NAVY)
bullets(s, 0.5, 4.75, 6.1, 2.1, [
    [("100% Transparent: ", {"bold": True}), ("Uses two simple, proven methods (Bayes + SAW). No hidden AI guessing.", {})],
    [("Lightweight & Fast: ", {"bold": True}), ("Needs no big data or expensive servers — runs in under 1 second on any laptop.", {})],
], size=15)
bullets(s, 6.85, 4.75, 6.0, 2.1, [
    [("Respects Real Cash Limits: ", {"bold": True}), ("Never recommends buying more than the owner can actually afford.", {})],
    [("Always Gives a Reason: ", {"bold": True}), ("Every number is shown clearly so both shop owners and lecturers can trust it.", {})],
], size=15)
notes(s, """[1:00–1:40 · M1 → hand over to M2]
StockAdvisor works in four natural steps: Look at the shop's numbers, Predict how busy next week might be, Choose the best order size within budget, and Explain the answer in plain English.
Unlike black-box AI that just spits out a number with no reason, our system uses two transparent methods — Bayes and SAW — so anyone can follow the logic from start to finish.""")

# =========================================================================
# 4. PIPELINE FLOWCHART (Required)
# =========================================================================
s = new_slide("How StockAdvisor thinks: step-by-step pipeline", "Flowchart · End-to-End Process", "1:00")
BW, BH = 2.75, 1.32
XS = [0.55, 3.75, 6.95, 10.15]
YS = [1.4, 3.25, 5.1]


def node(col, row, title, line1, line2, color):
    x, y = XS[col], YS[row]
    paras = [[(title, {"bold": True, "size": 14, "color": WHITE})],
             [(line1, {"size": 11.5, "color": WHITE})],
             [(line2, {"size": 10, "color": RGBColor(0xE5, 0xE9, 0xF0), "italic": True})]]
    return box(s, x, y, BW, BH, fill=color, paras=paras)


node(0, 0, "Shop Owner Inputs", "Past sales (≥5 weeks), stock,", "price, cash budget, pack size", GREYF)
node(1, 0, "① Check Inputs", "Make sure numbers make sense", "Bad input → friendly error", GREYF)
node(2, 0, "② Check Last Week", "Compare last week vs. usual", "Label: Quiet / Normal / Busy", TEAL)
node(3, 0, "③ Guess Next Week", "Bayes updates busy chance", "e.g. 50% → 80% busy chance", TEAL)
node(3, 1, "④ Two Future Worlds", "What if Quiet vs. Busy week?", "From shop's own past sales", ORANGE)
node(2, 1, "⑤ List Order Sizes", "Try buying 0, 5, 10 … packs", "Stops once busy week is covered", ORANGE)
node(1, 1, "⑥ Measure Each Size", "Estimate missing items,", "leftovers, and total cost", ORANGE)
node(0, 1, "⑦ Apply Cash Limit", "Keep only affordable options", "Over-budget options crossed out", ORANGE)
node(0, 2, "⑧ Score Each Option", "SAW weighted scorecard:", "50% stock · 30% leftover · 20% cost", PURPLE)
node(1, 2, "⑨ Pick the Winner", "Highest score wins!", "If tied → pick smaller order", PURPLE)
node(2, 2, "⑩ Write Plain Reason", "Turn numbers into clear,", "everyday sentences + warnings", NAVY)
node(3, 2, "Final Advice", "“Buy 35 units (Rp105,000)”", "+ full breakdown & CSV export", NAVY)

mid = BH / 2
for c in range(3):
    arrow(s, XS[c] + BW, YS[0] + mid, XS[c + 1], YS[0] + mid)
arrow(s, XS[3] + BW / 2, YS[0] + BH, XS[3] + BW / 2, YS[1])
for c in range(3, 0, -1):
    arrow(s, XS[c], YS[1] + mid, XS[c - 1] + BW, YS[1] + mid)
arrow(s, XS[0] + BW / 2, YS[1] + BH, XS[0] + BW / 2, YS[2])
for c in range(3):
    arrow(s, XS[c] + BW, YS[2] + mid, XS[c + 1], YS[2] + mid)

lg = [("Data & Check (M1)", GREYF), ("Smart Guess · Bayes (M2)", TEAL), ("What-If & Budget (M3)", ORANGE),
      ("Scorecard · SAW (M4)", PURPLE), ("Explain & App (M5, M6)", NAVY)]
x = 0.55
for lbl, c in lg:
    box(s, x, 6.62, 0.22, 0.22, fill=c, shape=MSO_SHAPE.RECTANGLE)
    text(s, x + 0.27, 6.55, 2.45, 0.35, lbl, size=11, color=SLATE)
    x += 2.5
notes(s, """[1:40–2:40 · M2]  ← REQUIRED FLOWCHART / PIPELINE SLIDE
Here is the complete flowchart of how StockAdvisor thinks from start to finish.
Top row: The owner enters their numbers. Step 1 checks for typos or impossible values. Step 2 compares last week's sales to usual sales to see if it was quiet, normal, or busy. Step 3 uses Bayes to update the chance that next week will be busy.
Middle row: Step 4 imagines two possible futures — a quiet week and a busy week — based on the shop's own history. Step 5 lists possible order sizes in pack steps. Step 6 estimates missing items, leftovers, and cost for each size. Step 7 crosses out anything over the cash budget.
Bottom row: Step 8 scores every affordable option using SAW. Step 9 picks the highest score (if tied, it picks the smaller order to save cash). Step 10 writes a plain-English explanation and displays the final advice.
Notice the colors — each color is owned by one teammate.""")

# =========================================================================
# 5. Bayes Made Simple
# =========================================================================
s = new_slide("Steps ②–③: Guessing next week's demand (Bayes)", "Smart guess under uncertainty", "0:50")
box(s, 0.5, 1.35, 6.2, 1.35, fill=SOFT_TEAL, line=TEAL, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, paras=[
    [("☁️ Everyday Analogy: Checking the Sky", {"bold": True, "size": 15, "color": TEAL})],
    [("Before looking outside, rain might feel 50/50. If you see dark clouds, you raise your guess to 80%. Bayes does the exact same thing with last week's sales!", {"size": 13.5})],
])
text(s, 0.5, 2.9, 6.2, 0.4, "Example: Instant Noodles (past 8 weeks vs. last week)", size=16, bold=True, color=NAVY)
bullets(s, 0.5, 3.35, 6.2, 3.4, [
    [("Starting guess (Prior): ", {"bold": True}), ("50% busy / 50% quiet — half of past weeks were above average, half below.", {})],
    [("New clue (Evidence): ", {"bold": True}), ("Usual weekly sales = ", {}), ("41.5", {"bold": True}), (". Last week = ", {}), ("55", {"bold": True, "color": TEAL}), (" (+33% higher → ", {}), ("Busy clue!", {"bold": True, "color": TEAL}), (")", {})],
    [("Pattern rule: ", {"bold": True}), ("Busy weeks tend to follow busy weeks (60% likely if busy, only 15% if quiet).", {})],
], size=14.5, spacing=10)

box(s, 7.05, 1.35, 5.8, 2.75, fill=NAVY, paras=[
    [("One Simple Formula (Bayes' Theorem)", {"bold": True, "size": 14, "color": RGBColor(0x9F, 0xE7, 0xDC)})],
    [("P(Busy | Clue) =  P(Clue | Busy) × P(Busy)  ÷  P(Clue)", {"size": 14.5, "color": WHITE, "font": "Cambria Math"})],
    [("In plain English:  (Chance of clue if busy × 50%) ÷ All ways to see this clue", {"size": 11.5, "color": RGBColor(0xC9, 0xD3, 0xE3), "italic": True})],
    [("=  (0.60 × 0.50) ÷ (0.60×0.50 + 0.15×0.50)  =  ", {"size": 13.5, "color": WHITE}), ("80%", {"size": 28, "bold": True, "color": ORANGE})],
])

text(s, 7.05, 4.3, 5.8, 0.4, "How the guess changes with last week's sales:", size=15, bold=True, color=NAVY)
for i, (lbl, p, c) in enumerate([
    ("Quiet (28 sold)", 0.1667, RED),
    ("Normal (41 sold)", 0.4615, GREY),
    ("Busy (55 sold)", 0.80, TEAL),
]):
    y = 4.8 + i * 0.7
    text(s, 7.05, y + 0.05, 2.05, 0.4, lbl, size=13.5, bold=(i == 2))
    box(s, 9.15, y, 3.0 * p, 0.44, fill=c, shape=MSO_SHAPE.RECTANGLE)
    text(s, 9.22 + 3.0 * p, y + 0.03, 0.9, 0.4, f"{round(p*100)}%", size=15, bold=True, color=c)
notes(s, """[2:40–3:30 · M2]
How does Bayes work? Think of checking the sky before bringing an umbrella. Normally, a busy week or a quiet week is 50/50.
Then we look at one clue: last week Bu Sari sold 55 packs of noodles, while her usual week is 41.5. That is 33% higher — a strong "busy" clue!
Using Bayes' simple formula — multiplying the clue strength by our 50% starting guess, and dividing by all ways to see that clue — our confidence jumps from 50% to 80%.
Look at the bottom right: if last week had been quiet (only 28 sold), the chance drops to 17%. If normal (41 sold), it stays around 46%.
(If anyone asks about the full likelihood table, jump to Backup A.)""")

# =========================================================================
# 6. Inventory Simulation Made Simple
# =========================================================================
s = new_slide("Steps ④–⑦: Testing every order size before buying", "What-if simulation & budget check", "0:40")
box(s, 0.5, 1.35, 6.2, 1.25, fill=SOFT_ORANGE, line=ORANGE, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, paras=[
    [("🍲 Everyday Analogy: Cooking for Guests", {"bold": True, "size": 15, "color": ORANGE})],
    [("Not sure if few or many guests will come? You check both cases so you don't run out of food — or waste too much!", {"size": 13.5})],
])
text(s, 0.5, 2.75, 6.2, 0.4, "Two possible futures (from Bu Sari's own past sales)", size=15.5, bold=True, color=NAVY)
box(s, 0.5, 3.2, 2.95, 1.4, fill=SOFT_TEAL, line=TEAL, paras=[
    [("Quiet Week", {"bold": True, "size": 16, "color": TEAL})],
    [("~34 packs sold", {"bold": True, "size": 15})],
    [("20% chance", {"size": 13, "color": SLATE})],
])
box(s, 3.75, 3.2, 2.95, 1.4, fill=SOFT_ORANGE, line=ORANGE, paras=[
    [("Busy Week", {"bold": True, "size": 16, "color": ORANGE})],
    [("~49 packs sold", {"bold": True, "size": 15})],
    [("80% chance (from Bayes)", {"size": 13, "color": SLATE})],
])
box(s, 0.5, 4.85, 6.2, 1.9, fill=LIGHT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, paras=[
    [("Starting shelf stock: 10 packs  ·  Sold in bundles of 5", {"bold": True, "size": 14, "color": NAVY})],
    [("For each order size (0, 5, 10 … up to 40), we ask:", {"size": 13.5})],
    [("  1. On average, how many packs might we run short?", {"size": 13.5})],
    [("  2. On average, how many packs might be left over?", {"size": 13.5})],
    [("  3. Can our Rp150,000 budget actually pay for it?", {"size": 13.5})],
])

text(s, 7.05, 1.35, 5.8, 0.4, "Testing order sizes (Price Rp3,000 · Budget Rp150,000)", size=15, bold=True, color=NAVY)
table(s, 7.05, 1.85, 5.8, 3.35, [
    ["Buy", "Total Stock", "Avg Short", "Avg Leftover", "Cost (Rp)", "Budget OK?"],
    ["0", "10", "36.0", "0.0", "0", "✔"],
    ["20", "30", "16.0", "0.0", "60,000", "✔"],
    ["25", "35", "11.2", "0.2", "75,000", "✔"],
    ["30", "40", "7.2", "1.2", "90,000", "✔"],
    ["35", "45", "3.2", "2.2", "105,000", "✔"],
    ["40", "50", "0.0", "4.0", "120,000", "✔"],
], col_w=[0.65, 1.05, 0.95, 1.05, 1.15, 0.95], size=12.5, highlight_row=5)
box(s, 7.05, 5.4, 5.8, 1.35, fill=NAVY, align=PP_ALIGN.LEFT, paras=[
    [("See the trade-off:", {"bold": True, "color": ORANGE, "size": 14.5})],
    [("Buying more lowers empty-shelf risk (36 → 0),", {"color": WHITE, "size": 13.5})],
    [("but raises leftovers (0 → 4) and cash spent (Rp0 → Rp120k).", {"color": WHITE, "size": 13.5})],
])
notes(s, """[3:30–4:10 · M3]
Knowing there's an 80% chance of a busy week is helpful, but Bu Sari needs a concrete number to buy.
Think of cooking for guests when you aren't sure how many will show up. From her past notebook, a quiet week sells about 34 packs (20% chance) and a busy week sells about 49 packs (80% chance).
Since she already has 10 packs on the shelf and buys in bundles of 5, we test buying 0, 5, 10, all the way up to 40 packs.
Look at the table on the right: buying more shrinks the risk of running out, but increases leftovers and cost. Anything above her budget is crossed out. Next, how do we pick the best balance?""")

# =========================================================================
# 7. SAW Made Simple
# =========================================================================
s = new_slide("Steps ⑧–⑨: Picking the best balance (SAW)", "Simple weighted scorecard", "0:50")
box(s, 0.5, 1.35, 6.3, 1.2, fill=SOFT_PURPLE, line=PURPLE, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, paras=[
    [("⭐ Everyday Analogy: Rating a Hotel or Phone", {"bold": True, "size": 15, "color": PURPLE})],
    [("You give each option points on what matters most to you, multiply by importance, and add them up. Highest total wins!", {"size": 13.5})],
])
table(s, 0.5, 2.7, 6.3, 1.85, [
    ["What Matters", "Importance", "Why?"],
    ["Avoid empty shelves", "50%", "Running out loses customers (worst)"],
    ["Avoid leftovers", "30%", "Extra stock ties up cash / expires"],
    ["Keep cost low", "20%", "Cash matters (budget already enforced)"],
], col_w=[2.05, 1.15, 3.1], size=12.5, align_center=False)

box(s, 0.5, 4.75, 6.3, 1.25, fill=NAVY, paras=[
    [("One Simple Formula (SAW Score)", {"bold": True, "size": 13, "color": RGBColor(0x9F, 0xE7, 0xDC)})],
    [("Score = 0.5 × No-Shortage + 0.3 × No-Leftover + 0.2 × Low-Cost", {"size": 13.5, "bold": True, "color": WHITE})],
    [("Each part is rated 0 to 1 (higher = better) · For Buy 35: Score = 0.780", {"size": 11.5, "color": RGBColor(0xC9, 0xD3, 0xE3), "italic": True})],
])
text(s, 0.5, 6.15, 6.3, 0.7, "Why stop at 35 instead of 40? The last 5 packs add more cost and leftover risk than they save in shortages.",
     size=13, color=SLATE)

cd = CategoryChartData()
qs = ["0", "5", "10", "15", "20", "25", "30", "35", "40"]
scores = [0.6400, 0.6650, 0.6900, 0.7150, 0.7400, 0.7618, 0.7708, 0.7798, 0.7760]
cd.categories = qs
cd.add_series("Score", scores)
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.05), Inches(1.35), Inches(5.85), Inches(4.85), cd)
ch = gf.chart
ch.has_legend = False
ch.has_title = True
ch.chart_title.text_frame.text = "Score for Each Order Size (Instant Noodles)"
for r in ch.chart_title.text_frame.paragraphs[0].runs:
    _font(r, 14, True, NAVY)
va = ch.value_axis
va.minimum_scale = 0.60
va.maximum_scale = 0.80
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = RGBColor(0xE0, 0xE4, 0xEA)
va.tick_labels.font.size = Pt(11)
va.tick_labels.number_format = "0.00"
va.tick_labels.number_format_is_linked = False
ca = ch.category_axis
ca.tick_labels.font.size = Pt(12)
ca.has_title = True
ca.axis_title.text_frame.text = "Number of packs to buy"
for r in ca.axis_title.text_frame.paragraphs[0].runs:
    _font(r, 11.5, False, SLATE)
plot = ch.plots[0]
plot.gap_width = 55
ser = plot.series[0]
dl = ser.data_labels
dl.show_value = True
dl.number_format = "0.000"
dl.number_format_is_linked = False
dl.font.size = Pt(10)
dl.font.color.rgb = SLATE
dl.position = XL_LABEL_POSITION.OUTSIDE_END
ser.format.fill.solid()
ser.format.fill.fore_color.rgb = RGBColor(0x9C, 0xC9, 0xC3)
pt = ser.points[7]
pt.format.fill.solid()
pt.format.fill.fore_color.rgb = ORANGE

box(s, 7.05, 6.3, 5.85, 0.58, fill=ORANGE, paras=[
    [("Winner: Buy 35 packs · Costs Rp105,000 of Rp150,000", {"bold": True, "color": WHITE, "size": 14})],
])
notes(s, """[4:10–5:00 · M4]
To pick the best balance, we use SAW — think of it like a weighted scorecard when choosing a hotel or a phone.
We care most about not running out of stock (50%), then avoiding leftovers (30%), and keeping purchase cost low (20%).
Each option gets a 0-to-1 rating on those three things, multiplied by its weight, and added up.
Look at the bar chart: the score climbs up to 35 packs (0.780), then dips at 40 because those last 5 packs add more cost and leftover risk than they save.
So StockAdvisor recommends: Buy 35 packs for Rp105,000! (Full normalization math is in Backup B if asked.)""")

# =========================================================================
# 8. Proof It Really Responds (Sensitivity)
# =========================================================================
s = new_slide("Proof: the advice actually adapts to your shop", "Tested on real-life scenarios", "0:30")
table(s, 0.5, 1.4, 7.65, 3.1, [
    ["Situation", "Last Week", "Busy Chance", "Cash Budget", "Advice"],
    ["Busy week (main)", "55 sold", "80%", "Rp150,000", "Buy 35"],
    ["Normal week", "41 sold", "46%", "Rp150,000", "Buy 25"],
    ["Quiet week", "28 sold", "17%", "Rp150,000", "Buy 25"],
    ["Tight budget", "55 sold", "80%", "Rp60,000", "Buy 20 ⚠"],
    ["Zero budget", "55 sold", "80%", "Rp0", "Buy 0 ⚠"],
], col_w=[1.9, 1.25, 1.3, 1.5, 1.7], size=13.5, highlight_row=1)
text(s, 0.5, 4.65, 7.65, 0.4, "⚠ Friendly warning shown: “Your budget limits the order: without it we would suggest 35 units.”",
     size=12.5, color=SLATE)

box(s, 8.45, 1.4, 4.4, 2.45, fill=SOFT_TEAL, line=TEAL, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, paras=[
    [("✔ Bayes & SAW really work together", {"bold": True, "size": 15.5, "color": TEAL})],
    [("Change ONLY last week's sales (55 → 28), and the advice drops from 35 to 25 packs.", {"size": 14.5})],
    [("Verified automatically in our tests.", {"size": 12, "italic": True, "color": SLATE})],
])
box(s, 8.45, 4.1, 4.4, 2.55, fill=SOFT_ORANGE, line=ORANGE, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, paras=[
    [("✔ Fair scoring, no tricks", {"bold": True, "size": 15.5, "color": ORANGE})],
    [("We use fixed scales so removing unaffordable options never flips the ranking of the rest.", {"size": 14})],
    [("Standard min-max scaling failed this test — it ignored Bayes completely!", {"size": 12, "italic": True, "color": SLATE})],
])

box(s, 0.5, 5.2, 7.65, 1.45, fill=LIGHT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, paras=[
    [("Works for other products too:", {"bold": True, "size": 14.5, "color": NAVY})],
    [("• Cooking Oil (1 L): already 25 on shelf, busy week only needs 15 → Buy 0", {"size": 13.5})],
    [("• Sugar (1 kg): busy week, but tight Rp160,000 budget → Buy 10 (warns 25 is ideal)", {"size": 13.5})],
])
notes(s, """[5:00–5:30 · M4 → hand over to M5]
How do we know Bayes and SAW are truly connected? Look at the table: keeping everything else identical, changing only last week's sales from 55 to 28 drops the busy chance from 80% to 17% — and drops the order from 35 to 25.
If the budget drops to Rp60,000, it safely suggests 20 packs and warns the owner that cash limited the order.
And it works across different products — for cooking oil, where the shelf is already full, it smartly says Buy 0.""")

# =========================================================================
# 9. Built Clean & Tested
# =========================================================================
s = new_slide("Built cleanly & double-checked automatically", "Under the hood", "0:30")
box(s, 0.5, 1.4, 3.05, 0.82, fill=NAVY, paras=[
    [("Web App (Streamlit)", {"bold": True, "color": WHITE, "size": 15})],
    [("Buttons & charts only — no math here", {"color": WHITE, "size": 10.5})],
])
box(s, 0.5, 2.8, 3.05, 0.82, fill=TEAL, paras=[
    [("Main Pipeline", {"bold": True, "color": WHITE, "size": 15})],
    [("Runs all 10 steps in fixed order", {"color": WHITE, "size": 10.5})],
])
arrow(s, 2.02, 2.22, 2.02, 2.8)
mods = [
    ("Data & Check", "M1 · reads & validates", GREYF),
    ("Bayes Guess", "M2 · busy chance", TEAL),
    ("Demand Split", "M3 · quiet vs. busy", ORANGE),
    ("What-If Table", "M3 · stock & cost", ORANGE),
    ("SAW Scorecard", "M4 · scores & winner", PURPLE),
    ("Plain Reason", "M6 · easy sentences", NAVY),
]
for i, (m, d, c) in enumerate(mods):
    x = 0.5 + (i % 3) * 2.1
    y = 4.25 + (i // 3) * 0.96
    box(s, x, y, 1.96, 0.82, fill=c, paras=[[(m, {"bold": True, "color": WHITE, "size": 12})], [(d, {"color": WHITE, "size": 9.5})]])
arrow(s, 2.02, 3.62, 2.02, 4.25)
box(s, 4.15, 1.4, 2.35, 2.22, fill=LIGHT, line=GREY, dash=True, paras=[
    [("Settings Box", {"bold": True, "size": 14, "color": NAVY})],
    [("config.py", {"size": 11, "color": SLATE, "italic": True})],
    [("All starting assumptions kept in one clear place (weights, pack size, prior).", {"size": 11})],
])
arrow(s, 4.15, 3.21, 3.55, 3.21, dash=True, color=GREY)
text(s, 0.5, 6.25, 6.1, 0.55, "Tested on 3 demo items + 10 everyday shop items (eggs, rice, coffee, soap…).", size=11.5, color=SLATE)

box(s, 7.0, 1.4, 5.85, 1.4, fill=GREEN, paras=[
    [("88 / 88 Checks Passed", {"bold": True, "size": 32, "color": WHITE})],
    [("Runs automatically in 1.5 seconds · Same inputs = same answer", {"size": 13, "color": WHITE})],
])
table(s, 7.0, 3.0, 5.85, 3.25, [
    ["What we test automatically", "Example check"],
    ["Smart Guess (Bayes)", "55 → 80%, 41 → 46%, 28 → 17%"],
    ["What-If Simulation", "Matches hand-calculated Excel sheet"],
    ["Scorecard (SAW)", "Ties pick smaller order; weights add to 100%"],
    ["Safety & Typos", "Negative stock, Rp0 price, missing weeks"],
    ["Full Pipeline", "Busy vs. quiet week changes recommendation"],
    ["Plain Explanations", "Text includes the real numbers (55, 80%, 35)"],
], col_w=[2.35, 3.5], size=11.5, align_center=False)
text(s, 7.0, 6.38, 5.85, 0.45, "Every formula is verified by hand and checked by code.", size=11.5, color=SLATE)
notes(s, """[5:30–6:00 · M5]
Under the hood, the app is clean and modular. The web interface has zero math — it calls one central pipeline that connects 6 small building blocks, one per team member. All assumptions live in one settings file.
We also built 88 automated checks that pass in 1.5 seconds. They verify our math against hand calculations and make sure bad inputs like negative stock or zero budget never crash the app.
Now let's see StockAdvisor live!""")

# =========================================================================
# 10. LIVE DEMO
# =========================================================================
s = new_slide("Live demo: trying StockAdvisor in real time", "streamlit run app.py", "4:00")
steps = [
    ("0:00", "Click Demo Mode (Noodles)", "See the main card: Buy 35 packs, 80% busy chance, plain-English reason"),
    ("0:40", "Show Steps 1–2 (Bayes)", "Usual 41.5 vs. last week 55 → Busy clue → 80% chance next week"),
    ("1:20", "Show Steps 3–5 (SAW)", "What-if table, score bar chart, and 1-click CSV download"),
    ("2:00", "Change last week: 55 → 28", "Click Recommend → Busy chance drops to 17%, advice drops to Buy 25"),
    ("2:40", "Lower budget → Rp60,000", "Advice drops to Buy 20 + friendly budget warning"),
    ("3:15", "Load Sugar / try stock −3", "Budget-limited item; invalid input shows clear error, never crashes"),
    ("3:45", "Open Assumptions box", "Show every assumption transparently → back to slides"),
]
for i, (t, a, b) in enumerate(steps):
    y = 1.38 + i * 0.74
    box(s, 0.5, y, 0.95, 0.6, fill=TEAL, paras=[[(t, {"bold": True, "color": WHITE, "size": 14})]])
    box(s, 1.55, y, 3.65, 0.6, fill=NAVY, align=PP_ALIGN.LEFT, paras=[[(a, {"bold": True, "color": WHITE, "size": 13.5})]])
    box(s, 5.3, y, 7.55, 0.6, fill=LIGHT, align=PP_ALIGN.LEFT, paras=[[(b, {"size": 13})]])
text(s, 0.5, 6.68, 12.3, 0.35, "Backup plan if live app hiccups: recorded demo video · pytest screenshot · worked example on slides 5–7",
     size=12, color=SLATE)
notes(s, """[6:00–10:00 · M5 drives the app, M6 narrates]
BEFORE PRESENTING: open terminal in stockadvisor/, run `streamlit run app.py`, zoom browser to 125–150%.

0:00  Click "Demo mode (P1 Mi instan)". Read the summary card and plain-English explanation aloud.
0:40  Scroll to Steps 1–2: point out usual 41.5, last week 55, and the 80% result.
1:20  Scroll to Steps 3–5: show the what-if table, the SAW bar chart, and click Download CSV.
2:00  In sidebar, change last number in Weekly sales from 55 to 28 → click Recommend → 17% chance, Buy 25!
2:40  Put 55 back, change Budget to 60000 → click Recommend → Buy 20 + budget warning.
3:15  Load sample product P3 (Gula pasir) → Buy 10 with budget warning. Try typing stock -3 → friendly error, no crash.
3:45  Open "Asumsi dan keterbatasan" expander → show honesty about assumptions. Switch back to slides.""")

# =========================================================================
# 11. Honest Limits & Next Steps
# =========================================================================
s = new_slide("Honest limits & what comes next", "Being realistic", "0:20")
text(s, 0.5, 1.4, 6.0, 0.45, "Current limits (what it does NOT do yet)", size=19, bold=True, color=RED)
bullets(s, 0.5, 1.95, 6.0, 3.4, [
    "Starting probabilities and weights are smart guesses, not measured from real shops yet",
    "Only uses two demand levels (Quiet / Busy); big holidays need manual adjustment",
    "Sample data is synthetic; assumes items arrive right away when bought",
    "Decides one product at a time (does not split one wallet across 10 items yet)",
], size=15, bcolor=RED, spacing=10)

text(s, 6.9, 1.4, 6.0, 0.45, "What we would build next", size=19, bold=True, color=GREEN)
bullets(s, 6.9, 1.95, 6.0, 3.4, [
    "Learn probabilities automatically once a shop records 12+ weeks of sales",
    "Test on real neighborhood shop records to measure real-world accuracy",
    "Share one total shopping budget across multiple products in one trip",
    "Mobile-first Indonesian interface (or simple WhatsApp bot input)",
], size=15, bcolor=GREEN, spacing=10)

box(s, 0.5, 5.55, 12.35, 1.15, fill=NAVY, paras=[
    [("Important takeaway: ", {"color": ORANGE, "size": 17, "bold": True}),
     ("Our tests prove the math works exactly as designed — ", {"color": WHITE, "size": 17, "bold": True}),
     ("proving real-world forecast accuracy needs real shop data next.", {"color": RGBColor(0xC9, 0xD3, 0xE3), "size": 17})],
])
notes(s, """[≈ 0:20 · M6 — skip straight to slide 12 if right at 10:00]
We want to be honest about limits: our probabilities and weights are starting assumptions, clearly labeled in the app. Correct math does not automatically guarantee real-world prediction accuracy — testing on real shop records and sharing one budget across multiple products are our next steps.""")

# =========================================================================
# 12. Thank You / Q&A
# =========================================================================
SLIDE_NO[0] += 1
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
side = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.35), prs.slide_height)
side.fill.solid(); side.fill.fore_color.rgb = TEAL; side.line.fill.background()
text(s, 1.0, 1.55, 11, 1.2, "Thank you — Any Questions?", size=54, bold=True, color=WHITE)
text(s, 1.0, 2.85, 11.5, 0.65, "Bayes tells us how likely a busy week is.  SAW tells us how many units to buy.",
     size=23, color=RGBColor(0xC9, 0xD3, 0xE3))
for i, (k, v) in enumerate([
    ("80%", "busy-week chance from one week's clue"),
    ("35", "packs recommended, safely within budget"),
    ("88 / 88", "automated checks passing"),
    ("0", "black-box guesses"),
]):
    x = 1.0 + i * 3.0
    text(s, x, 4.05, 2.8, 0.9, k, size=40, bold=True, color=ORANGE)
    text(s, x, 4.95, 2.7, 0.9, v, size=14.5, color=WHITE)
text(s, 1.0, 6.4, 11.5, 0.5, "Try it:  pip install -r requirements.txt  ·  python -m pytest  ·  streamlit run app.py",
     size=14, color=RGBColor(0x9F, 0xE7, 0xDC), font="Consolas")
notes(s, """[Q&A · 7–8 minutes]
Leave this slide up during Q&A.
Technical backup slides follow:
- Slide 13 (Backup A): Full Bayes likelihood table & inventory formulas
- Slide 14 (Backup B): Full SAW normalization math & complete 9-row table
- Slide 15 (Backup C): What we reused from the practice notebooks
- Slide 16 (Backup D): Results on 10 real-style shop products""")

# =========================================================================
# Backup A: Full Bayes & Inventory Math (for technical Q&A)
# =========================================================================
s = new_slide("Backup A · Exact Bayes & inventory formulas", "Technical Appendix (Q&A)")
text(s, 0.5, 1.35, 6.1, 0.4, "1. Evidence & Likelihood Table (assumptions)", size=16, bold=True, color=NAVY)
table(s, 0.5, 1.8, 6.1, 1.35, [
    ["Likelihood", "E = low (<0.8)", "E = normal", "E = high (>1.2)"],
    ["P(E | H)  high demand", "0.10", "0.30", "0.60"],
    ["P(E | L)  low demand", "0.50", "0.35", "0.15"],
], col_w=[2.2, 1.3, 1.3, 1.3], size=12)
box(s, 0.5, 3.35, 6.1, 1.65, fill=LIGHT, align=PP_ALIGN.LEFT, paras=[
    [("Baseline: ", {"bold": True, "size": 13}), ("w₁…w_{n−1} (never includes evidence week w_n)", {"size": 13})],
    [("Ratio: ", {"bold": True, "size": 13}), ("r = w_n / median(baseline)  ·  P1: 55 / 41.5 = 1.325 → high", {"size": 13})],
    [("Posterior: ", {"bold": True, "size": 13}), ("P(H|E) = P(E|H)P(H) / [P(E|H)P(H) + P(E|L)(1−P(H))]", {"size": 12.5, "font": "Cambria Math"})],
    [("Why one observation? ", {"bold": True, "size": 13}), ("Avoids naive independence assumption across days.", {"size": 13})],
])
text(s, 0.5, 5.2, 6.1, 1.5, [
    [("Prior P(H) = 0.5 justification:", {"bold": True, "size": 14, "color": NAVY})],
    [("H and L are defined by splitting past weeks at the median, so half of past weeks are high by construction. Owners can override it in Advanced settings for payday or Ramadan.", {"size": 13})],
], size=13)

text(s, 7.0, 1.35, 5.85, 0.4, "2. Demand Levels & Inventory Formulas", size=16, bold=True, color=NAVY)
box(s, 7.0, 1.8, 5.85, 2.5, fill=NAVY, align=PP_ALIGN.LEFT, paras=[
    [("D_L = round(mean(b ≤ median))   →   34", {"size": 13.5, "color": WHITE, "font": "Cambria Math"})],
    [("D_H = round(mean(b > median))   →   49", {"size": 13.5, "color": WHITE, "font": "Cambria Math"})],
    [("Position:  P = S₀ + q", {"size": 13.5, "color": WHITE, "font": "Cambria Math"})],
    [("ES(q) = p_L·max(0, D_L−P) + p_H·max(0, D_H−P)", {"size": 13, "color": RGBColor(0x9F, 0xE7, 0xDC), "font": "Cambria Math"})],
    [("EX(q) = p_L·max(0, P−D_L) + p_H·max(0, P−D_H)", {"size": 13, "color": RGBColor(0x9F, 0xE7, 0xDC), "font": "Cambria Math"})],
    [("C(q) = q × unit_price  ;   Feasible ⇔ C(q) ≤ budget", {"size": 13, "color": WHITE, "font": "Cambria Math"})],
])
box(s, 7.0, 4.55, 5.85, 2.1, fill=LIGHT, align=PP_ALIGN.LEFT, paras=[
    [("Worked check for q = 35 (S₀ = 10, P = 45, p_H = 0.80):", {"bold": True, "size": 13.5, "color": NAVY})],
    [("ES = 0.2·max(0, 34−45) + 0.8·max(0, 49−45) = 3.2 units", {"size": 13})],
    [("EX = 0.2·max(0, 45−34) + 0.8·max(0, 45−49) = 2.2 units", {"size": 13})],
    [("q_max = max(k, ceil((D_H − S₀)/k)·k) = 40 units", {"size": 13, "color": SLATE})],
])
notes(s, "Backup A: Use if the lecturer asks for exact Bayes likelihoods, prior justification, or expected shortage/excess equations.")

# =========================================================================
# Backup B: Full SAW Math & Complete Table
# =========================================================================
s = new_slide("Backup B · SAW normalization & full worked table", "Technical Appendix (Q&A)")
rows = [["q", "Stock P", "ES", "EX", "Cost (Rp)", "r_S", "r_E", "r_C", "Score"]]
data = [(0, 10, 36.0, 0.0, "0", .280, 1.000, 1.000, .6400), (5, 15, 31.0, 0.0, "15,000", .380, 1.000, .875, .6650),
        (10, 20, 26.0, 0.0, "30,000", .480, 1.000, .750, .6900), (15, 25, 21.0, 0.0, "45,000", .580, 1.000, .625, .7150),
        (20, 30, 16.0, 0.0, "60,000", .680, 1.000, .500, .7400), (25, 35, 11.2, 0.2, "75,000", .776, .996, .375, .7618),
        (30, 40, 7.2, 1.2, "90,000", .856, .976, .250, .7708), (35, 45, 3.2, 2.2, "105,000", .936, .956, .125, .7798),
        (40, 50, 0.0, 4.0, "120,000", 1.000, .920, .000, .7760)]
for d in data:
    rows.append([d[0], d[1], f"{d[2]:.1f}", f"{d[3]:.1f}", d[4], f"{d[5]:.3f}", f"{d[6]:.3f}", f"{d[7]:.3f}", f"{d[8]:.4f}"])
table(s, 0.5, 1.35, 12.3, 4.25, rows, size=13, highlight_row=8)
box(s, 0.5, 5.75, 12.3, 1.15, fill=LIGHT, align=PP_ALIGN.LEFT, paras=[
    [("Fixed-reference ratings: ", {"bold": True, "size": 12.5, "color": NAVY}),
     ("r_S = 1 − ES/U,  r_E = 1 − EX/U  (U = S₀ + q_max = 50),  r_C = 1 − C/C_ref  (C_ref = price × q_max = Rp120,000).", {"size": 12.5})],
    [("Why not min/x or min-max? ", {"bold": True, "size": 12.5, "color": RED}),
     ("min/x divides by zero when cost or ES = 0; min-max picks q = 25 for both P = 0.80 and 0.17 (ignoring Bayes). Ties (|Δ| < 1e−9) pick smaller q.", {"size": 12.5})],
    [("Weight sensitivity: ", {"bold": True, "size": 12.5, "color": NAVY}),
     ("Cost-heavy weights (0.2 / 0.3 / 0.5) → q = 0 (score 0.856), showing why weights must be justified.", {"size": 12.5})],
])
notes(s, "Backup B: Use when asked to verify any row by hand or explain why we chose fixed-reference normalization.")

# =========================================================================
# Backup C: Practice Notebooks
# =========================================================================
s = new_slide("Backup C · What we reused from the practice notebooks", "Technical Appendix (Q&A)")
table(s, 0.5, 1.4, 12.3, 4.9, [
    ["Practice notebook", "Coding pattern we learned", "Where it lives in StockAdvisor"],
    ["Brain_Tumor_Classification", "UI calls one pure function (Gradio)", "app.py → pipeline.recommend()"],
    ["Classification_CIFAR", "Compute first, plot after", "modules compute, app.py only draws"],
    ["Context_Based_QA_Chatbot", "Wrapper returning a dict; session history", "recommend() output dict; history log"],
    ["DL_RNN", "Threshold rule → category; sanity checks", "classify_evidence(); pytest asserts"],
    ["Iris (GaussianNB)", "Prior × likelihood concept (hidden in sklearn)", "explicit posterior_high() shows every term"],
    ["NLP_Classification", "Named-step Pipeline", "fixed step order in pipeline.py"],
    ["Spam_detection_RFT", "One small function per column", "inventory table: position, cost, ES, EX"],
], col_w=[3.0, 4.6, 4.7], size=13, align_center=False)
text(s, 0.5, 6.45, 12.3, 0.45, "We reused clean engineering patterns — not deep learning or LLM models.", size=13, color=SLATE)
notes(s, "Backup C: Answer to 'How did you use the practice notebooks / why no deep learning?'")

# =========================================================================
# Backup D: 10 Real-Style Shop Products
# =========================================================================
s = new_slide("Backup D · Results on 10 everyday shop products", "Technical Appendix (Q&A)")
table(s, 0.5, 1.4, 12.3, 5.0, [
    ["Product", "Last 9 weeks (oldest → newest)", "Clue", "Busy %", "Quiet / Busy", "Buy", "Note"],
    ["Eggs (kg)", "22 25 21 27 24 26 23 25 30", "high", "80%", "23 / 26", "10", "budget-bound (15)"],
    ["Rice 5 kg", "9 11 8 12 10 9 11 10 14", "high", "80%", "9 / 11", "0", "stock covers"],
    ["Coffee sachet", "40 35 42 38 45 36 41 39 37", "normal", "46%", "37 / 42", "10", "budget-bound (20)"],
    ["Bath soap", "18 22 17 25 20 19 23 21 16", "low", "17%", "19 / 23", "0", "stock covers"],
    ["Tea bags", "14 16 13 17 15 18 14 16 22", "high", "80%", "14 / 17", "0", "stock covers"],
    ["Condensed milk", "28 30 27 32 29 31 28 30 26", "normal", "46%", "28 / 31", "0", "stock covers"],
    ["Mineral water 600ml", "60 72 55 80 65 70 58 75 68", "normal", "46%", "60 / 74", "36", "pack of 12"],
    ["Detergent sachet", "12 15 11 16 13 14 12 15 19", "high", "80%", "12 / 15", "10", ""],
    ["Sweet soy sauce", "8 10 7 11 9 10 8 9 6", "low", "17%", "8 / 10", "0", "stock covers"],
    ["Wheat flour 1 kg", "10 13 9 14 11 12 10 13 17", "high", "80%", "10 / 13", "5", ""],
], col_w=[2.2, 3.5, 1.1, 1.0, 1.3, 0.9, 2.3], size=12)
text(s, 0.5, 6.5, 12.3, 0.4, "Source: data/real_products.csv + real_sales.csv, run through pipeline.recommend() with default settings.",
     size=11, color=SLATE)
notes(s, "Backup D: Shows StockAdvisor generalizes across 10 different everyday shop products.")

prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))

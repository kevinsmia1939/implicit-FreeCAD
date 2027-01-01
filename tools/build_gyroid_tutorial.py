# SPDX-License-Identifier: LGPL-2.1-or-later
"""Build the printable gyroid tutorial from screenshots of the matched FreeCAD fork.

Run python3 tools/build_gyroid_tutorial.py with ReportLab and Arimo installed.
Set ARIMO_DIR to the directory containing Arimo-Regular.ttf and Arimo-Bold.ttf
if the fonts are outside the system TrueType directory.
"""
from datetime import datetime, timezone
import os
from pathlib import Path

from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
REPO = "https://github.com/kevinsmia1939/implicit-FreeCAD"
GUIDE = REPO + "/blob/main/docs/"
MODELS = REPO + "/raw/refs/heads/main/examples/gyroids/"
FONT_DIR = Path(os.environ.get("ARIMO_DIR", "/usr/share/fonts/truetype"))
WIDTH, HEIGHT = A4
LEFT, RIGHT = 41, WIDTH - 41
INK, BODY = "#102F42", "#263F4B"
TEAL, MUTED, LINE, MINT = "#006E69", "#475F6E", "#CBD9DE", "#EAF6F4"
CHAPTERS = ("Start", "Build a solid", "1,000 units", "8,000 units", "Part Extrude")
for face in ("Regular", "Bold"):
    pdfmetrics.registerFont(TTFont(face, str(FONT_DIR / f"Arimo-{face}.ttf")))
pdfmetrics.registerFontFamily("Regular", normal="Regular", bold="Bold")


def label(x, y, text, size, color=INK, face="Bold", right=False):
    pdf.setFillColor(HexColor(color))
    pdf.setFont(face, size)
    draw = pdf.drawRightString if right else pdf.drawString
    draw(x, HEIGHT - y, text)


def rect(x, top, width, height, color):
    pdf.setFillColor(HexColor(color))
    pdf.rect(x, HEIGHT - top - height, width, height, stroke=0, fill=1)


def text(x, top, width, bottom, content, size=11.6, leading=16.5, color=BODY):
    style = ParagraphStyle("body", fontName="Regular", fontSize=size, leading=leading,
                           textColor=HexColor(color), splitLongWords=False)
    paragraph = Paragraph(content, style)
    _, height = paragraph.wrap(width, bottom - top)
    if top + height > bottom + .01:
        raise ValueError(f"Text needs {height:g} pt at {top:g} on page {pdf.getPageNumber()}")
    paragraph.drawOn(pdf, x, HEIGHT - top - height)


def image(name, x, top, width):
    source = ImageReader(str(DOCS / "images" / f"{name}.png"))
    w, h = source.getSize()
    height = width * h / w
    pdf.drawImage(source, x, HEIGHT - top - height, width, height, mask="auto")


def link(x, y, title, url):
    size = 10.8
    width = pdfmetrics.stringWidth(title, "Bold", size)
    label(x, y, title, size, TEAL)
    rect(x, y + 2.4, width, .65, TEAL)
    pdf.linkURL(url, (x, HEIGHT - y - 5, x + width, HEIGHT - y + size), thickness=0)


def page(number, title):
    pdf.bookmarkPage(f"page-{number}")
    pdf.addOutlineEntry(title, f"page-{number}")
    # Three projected edges of a unit cube.
    pdf.setStrokeColor(HexColor(TEAL))
    pdf.setLineWidth(1.6)
    pdf.setLineJoin(1)
    x, y = LEFT + 9, HEIGHT - 37
    path = pdf.beginPath()
    path.moveTo(x, y + 10)
    for dx, dy in ((9, 5), (9, -5), (0, -10), (-9, -5), (-9, 5)):
        path.lineTo(x + dx, y + dy)
    path.close()
    path.moveTo(x - 9, y + 5)
    path.lineTo(x, y)
    path.lineTo(x + 9, y + 5)
    path.moveTo(x, y)
    path.lineTo(x, y - 10)
    pdf.drawPath(path, stroke=1, fill=0)
    label(LEFT + 27, 41, "implicit-FreeCAD", 13)
    label(LEFT + 148, 40, "GUI TUTORIAL", 9.4, TEAL)
    label(RIGHT, 41, f"{number:02d}   /   {len(CHAPTERS):02d}", 10.4, MUTED, right=True)
    rect(LEFT, 58, RIGHT - LEFT, .8, LINE)
    label(LEFT, 106, title, 31)
    length = (RIGHT - LEFT) / len(CHAPTERS)
    for i, caption in enumerate(CHAPTERS, 1):
        active = i == number
        color = TEAL if active else MUTED
        x = LEFT + (i - 1) * length
        rect(x, 790, length - 4, 2.5 if active else .75, TEAL if active else LINE)
        label(x, 810, f"0{i}   {caption}", 9.7, color, "Bold" if active else "Regular")
        pdf.linkRect(caption, f"page-{i}", (x, HEIGHT - 816, x + length - 5, HEIGHT - 786),
                     relative=0, thickness=0)


def step(number, top, heading, x=LEFT):
    pdf.setFillColor(HexColor(TEAL))
    pdf.circle(x + 10.5, HEIGHT - top - 10.5, 10.5, stroke=0, fill=1)
    pdf.setFillColor(HexColor("#FFFFFF"))
    pdf.setFont("Bold", 10.8)
    pdf.drawCentredString(x + 10.5, HEIGHT - top - 14.2, str(number))
    label(x + 31, top + 15, heading, 14.5)


def note(top, title, content):
    rect(LEFT, top, RIGHT - LEFT, 768 - top, MINT)
    rect(LEFT, top, 3.2, 768 - top, TEAL)
    label(LEFT + 16, top + 21, title, 12.5, TEAL)
    text(LEFT + 16, top + 29, RIGHT - LEFT - 32, 761, content, 11.1, 15.1)


def start():
    page(1, "Your first gyroid")
    image("gyroid-1-10mm", 298, 104, 262)
    text(LEFT, 134, 247, 232,
         "Make one editable solid in a <b>10 mm cube</b>. "
         "Fit <b>1,000</b> or <b>8,000</b> units in that box, then use <b>Part Extrude</b> "
         "on the original gyroid.", 14.3, 20.2)
    label(LEFT, 256, "Before you start", 13.5, TEAL)
    text(LEFT, 267, 248, 341,
         "Launch <b>implicit-FreeCAD</b> using the Linux AppImage or a local build with "
         "the matching OCCT 8 kernel. This tutorial uses the fork’s native workbench.")
    link(LEFT, 358, "Download, build and launch instructions", GUIDE + "TRY_IT.md")
    rect(LEFT, 393, RIGHT - LEFT, .8, LINE)

    step(1, 416, "Open a document")
    text(72, 444, 214, 503,
         "Press <b>Ctrl+N</b>. In the workbench selector at the top, choose "
         "<b>Implicit Modelling</b>.")
    image("first-gyroid-selector", 312, 441, 169)
    step(2, 510, "Choose the first command")
    text(72, 538, 215, 612,
         "Open the <b>Implicit Modelling</b> menu. "
         "Click <b>Add editable gyroid boundary (10 mm cube)</b>.")
    image("first-gyroid-menu", 312, 513, 242)
    step(3, 607, "Check the Model tree")
    text(72, 635, 217, 692,
         "Wait for one <b>Gyroid boundary</b>. "
         "If you see only <b>Gyroid</b>, undo and use the first menu item.")
    image("first-gyroid-tree", 312, 618, 195)
    note(697, "Did four objects appear?",
         "Press <b>Ctrl+Z</b> and repeat step 2. Choose the first item in the menu. "
         "The second item, <b>Add native gyroid solid</b>, creates four objects.")
    pdf.showPage()


def solid():
    page(2, "Build and verify a solid")
    text(LEFT, 125, 502, 168,
         "The first command creates a boundary. Use the editor to turn it into "
         "one solid and check the result before saving.", 13, 18)
    image("first-gyroid-panel", 283, 181, 271)
    step(4, 180, "Open the editor")
    text(72, 208, 192, 265,
         "Double-click <b>Gyroid boundary</b> or select it and choose <b>Edit native geometry</b>. "
         "Check <b>Build solid</b>.")
    step(5, 272, "Keep the defaults")
    text(72, 300, 193, 399,
         "Leave <b>Length</b>, <b>Width</b>, <b>Height</b> and <b>Period</b> at <b>10 mm</b>. "
         "Keep <b>Gyroid level</b> at <b>0</b>, <b>Operation</b> at <b>Common</b>, "
         "<b>Tolerance</b> at <b>0.1 mm</b> and <b>Volume interval</b> at <b>Automatic</b>.")
    step(6, 409, "Accept the preview")
    text(72, 437, 192, 508,
         "Click <b>Apply</b>. Look for <b>Solids 1</b> at the bottom of the panel. "
         "Click <b>OK</b> to accept the solid.")
    rect(LEFT, 517, RIGHT - LEFT, .8, LINE)
    step(7, 540, "Verify and save")
    text(72, 568, 210, 681,
         "Select <b>Gyroid boundary</b> in the tree. Under <b>Data → Solid result</b>, "
         "check that <b>Solid Count</b> is <b>1</b> and <b>Solid Validated</b> says <b>Yes</b>. "
         "Press <b>Ctrl+S</b> and save the file as <b>First-Gyroid.FCStd</b>.")
    image("first-gyroid-validation", 306, 558, 248)
    note(697, "Try selecting an edge",
         "Click a curved edge in the 3D view after pressing <b>OK</b>. You can also select "
         "a face or a vertex. Selection is disabled while you are previewing an edit.")
    pdf.showPage()


def repeat():
    page(3, "Fit 1,000 units in the same box")
    text(LEFT, 125, 508, 165,
         "<b>Period</b> is the length of one repeat along each axis. A 1 mm period gives "
         "10 repeats on each edge of this cube, so 10 × 10 × 10 = <b>1,000 units</b>.", 13, 18)
    image("gyroid-1000-10mm", 291, 162, 269)
    step(8, 185, "Try eight units first")
    text(72, 213, 214, 298,
         "Double-click <b>Gyroid boundary</b>. Set <b>Period</b> to <b>5 mm</b> and click "
         "<b>Apply</b>. You should see two repeats per edge. "
         "Click <b>Cancel</b> to keep the original solid.")
    step(9, 306, "Set a 1 mm period")
    image("gyroid-period-1mm", 72, 339, 207)
    text(72, 370, 211, 457,
         "Reopen the editor. Set <b>Period</b> to <b>1 mm</b>. Keep <b>Build solid</b> checked. "
         "Click <b>Apply</b>, confirm <b>Solids 1</b>, then click <b>OK</b>.")
    step(10, 463, "Keep both versions")
    text(72, 491, 479, 548,
         "Choose <b>File → Save As</b> and use <b>Gyroid-1000-10mm.FCStd</b>. "
         "The pattern is a single continuous solid. You still have one feature in the tree.")

    label(LEFT, 562, "Period settings for a 10 mm cube", 15)
    rows = (("Period", "Repeats along X, Y, Z", "Total units", "Faces"),
            ("10 mm", "1 × 1 × 1", "1", "13"),
            ("5 mm", "2 × 2 × 2", "8", "25"),
            ("1 mm", "10 × 10 × 10", "1,000", "121"),
            ("0.5 mm", "20 × 20 × 20", "8,000", "241"))
    for i, row in enumerate(rows):
        top = 578 + 29 * i
        if i in (0, 3):
            rect(LEFT, top, RIGHT - LEFT, 29, INK if i == 0 else MINT)
        for column, value in enumerate(row):
            label((54, 166, 438, 539)[column], top + 18.5, value, 11.1,
                  "#FFFFFF" if i == 0 else INK, "Bold" if i in (0, 3) else "Regular",
                  right=column > 1)
        rect(LEFT, top + 28.5, RIGHT - LEFT, .5, LINE)
    text(LEFT, 736, 513, 778,
         "These counts use <b>Common</b>, level <b>0</b> and a <b>0.1 mm</b> tolerance. "
         "Halving the period doubles the repeats on each axis and multiplies the total by eight.",
         10.8, 14.5, MUTED)
    pdf.showPage()


def dense():
    page(4, "Build and check 8,000 units")
    text(LEFT, 125, 506, 169,
         "Start with the 1,000-unit model. Keep the 10 mm box dimensions, level 0 and "
         "0.1 mm tolerance. Only the period needs to change.", 13, 18)
    image("gyroid-8000-10mm", 291, 161, 269)
    step(11, 182, "Halve the period")
    image("gyroid-period-05mm", 72, 215, 207)
    text(72, 246, 215, 340,
         "Double-click <b>Gyroid boundary</b>. Set <b>Period</b> to <b>0.5 mm</b>. "
         "Click <b>Apply</b> and wait for <b>Solids 1</b>. "
         "You now have <b>20 × 20 × 20</b> units. Click <b>OK</b>.")
    step(12, 340, "Check the result")
    text(72, 368, 216, 458,
         "Select the feature. Under <b>Data → Trim result</b>, expect <b>Face Count</b> of "
         "<b>241</b> and a <b>Surface Error Bound</b> of about <b>48.96 µm</b> (0.049 mm).")
    text(LEFT, 466, 512, 520,
         "Choose <b>File → Save As</b> and name the file <b>Gyroid-8000-10mm.FCStd</b>. "
         "The error bound includes display rounding. Manufacturing accuracy needs separate checks.",
         11.4, 16)
    rect(LEFT, 516, RIGHT - LEFT, .8, LINE)
    label(LEFT, 545, "If the preview fails", 15)
    text(LEFT, 557, 507, 625,
         "If you see <b>triangle_budget</b>, click <b>Cancel</b> to keep the last accepted solid. "
         "A 10.5 mm cube with the same 0.5 mm period exceeds the 600,000-triangle limit. "
         "Return to a 10 mm cube or use a larger period that divides each side exactly.")
    text(LEFT, 618, 508, 658,
         "<b>Can’t see the whole model?</b> Click in the 3D view and press <b>V</b>, "
         "then <b>F</b>, to fit it on screen.")
    rect(LEFT, 661, RIGHT - LEFT, 107, MINT)
    label(LEFT + 15, 685, "Download the editable examples", 13.5, INK)
    text(LEFT + 15, 694, 484, 721,
         "Open the saved FCStd files with <b>Ctrl+O</b> in this fork of FreeCAD.", 11.2, 15)
    for x, name, filename in ((56, "1 unit", "First-Gyroid.FCStd"),
                              (139, "1,000 units", "Gyroid-1000-10mm.FCStd"),
                              (251, "8,000 units", "Gyroid-8000-10mm.FCStd")):
        if not (ROOT / "examples" / "gyroids" / filename).is_file():
            raise FileNotFoundError(filename)
        link(x, 740, name, MODELS + filename)
    link(372, 740, "Benchmarks and limits", GUIDE + "periodic-gyroids.md")
    pdf.showPage()


def extrude():
    page(5, "Extrude a flat gyroid face")
    text(LEFT, 125, 512, 165,
         "Reopen <b>First-Gyroid.FCStd</b> from page 2. A flat face where the gyroid meets "
         "the box is called a <b>cap</b>. You’ll extend one cap by 2 mm.", 13, 18)
    x = 299
    width = RIGHT - x
    image("gyroid-cap-selection", LEFT, 178, 240)
    step(13, 178, "Select a cap", x)
    text(x, 208, width, 344,
         "In <b>Implicit Modelling</b>, click the larger flat top region in the 3D view. "
         "Only that region should turn blue.<br/><br/>"
         "Each separate top region is a different face. Part Extrude cannot use the curved "
         "implicit wall directly.")
    rect(LEFT, 355, RIGHT - LEFT, .8, LINE)
    image("gyroid-cap-dialog", LEFT, 366, 240)
    step(14, 366, "Link the face to Part", x)
    text(x, 396, width, 538,
         "Choose <b>Implicit Modelling → Link a native edge, vertex or conventional cap</b>. "
         "FreeCAD creates and selects <b>Native reference</b>.<br/><br/>"
         "Switch to the <b>Part</b> workbench. Choose <b>Part → Extrude</b>. "
         "Check that <b>Native reference</b> is selected in the <b>Shape</b> list.")
    rect(LEFT, 544, RIGHT - LEFT, .8, LINE)
    image("gyroid-cap-result", LEFT, 555, 240)
    step(15, 555, "Create the solid", x)
    text(x, 585, width, 731,
         "Choose <b>Along normal</b>. Set <b>Along</b> to <b>2 mm</b> and <b>Against</b> to "
         "<b>0 mm</b>. If the preview points inward, click <b>Reversed</b>. "
         "Check <b>Create solid</b> and click <b>OK</b>.<br/><br/>"
         "The extension is a separate solid, shown in orange here. Select <b>Extrude</b> and "
         "edit <b>Data → Length Fwd</b> to change its length.")
    filename = "Gyroid-Cap-Extrusion.FCStd"
    if not (ROOT / "examples" / "gyroids" / filename).is_file():
        raise FileNotFoundError(filename)
    rect(LEFT, 733, RIGHT - LEFT, 35, MINT)
    label(LEFT + 14, 755, "Save a separate copy with File → Save As", 11.1)
    link(x, 755, "Download the finished FCStd example", MODELS + filename)
    pdf.showPage()


if __name__ == "__main__":
    # Keep the PDF reproducible at the date of the captured examples.
    edition = datetime(2026, 12, 31, tzinfo=timezone.utc)
    os.environ.setdefault("SOURCE_DATE_EPOCH", str(int(edition.timestamp())))
    rl_config.useA85 = False  # Embed compressed images directly in the PDF.
    pdf = Canvas(str(DOCS / "gyroid-tutorial.pdf"), pagesize=A4, pageCompression=1,
                 invariant=True, initialFontName="Regular", lang="en")
    pdf.setTitle("Your first gyroid in implicit-FreeCAD")
    pdf.setAuthor("implicit-FreeCAD")
    pdf.setSubject("Build one to 8,000 gyroid units and extrude a flat face in Part.")
    pdf.setCreator("implicit-FreeCAD documentation")
    start()
    solid()
    repeat()
    dense()
    extrude()
    pdf.save()

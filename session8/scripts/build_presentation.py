"""Build Session 8 from its five Markdown parts and shared diagram definitions.

The typography, panel/arrow functions and RTL notes follow the Session 7 builder.
Run from the MLOPS root: python session8/scripts/build_presentation.py
"""
from __future__ import annotations

from html import escape
import json
from pathlib import Path
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR, PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
GREEN, INK, MUTED = "196B24", "24292D", "596269"
PALE, NEUTRAL, LINE, WHITE = "F1F7F2", "F5F6F7", "D5DDD6", "FFFFFF"
LEFT, RIGHT = 0.72, 12.61
WIDTH, HEIGHT = 13.3333333333, 7.5


def rgb(value):
    return RGBColor.from_string(value)


def textbox(shapes, text, x, y, w, h, *, size=31, font="Aptos", color=INK,
            bold=False, align="left", vertical="top", space_after=0,
            name="Content::text"):
    shape = shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    shape.name = name
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.margin_left = frame.margin_right = Pt(0)
    frame.margin_top = frame.margin_bottom = Pt(0)
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE if vertical == "middle" else MSO_ANCHOR.TOP
    for index, line in enumerate(text.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = {"left": PP_ALIGN.LEFT, "right": PP_ALIGN.RIGHT,
                               "center": PP_ALIGN.CENTER}[align]
        paragraph.space_before = Pt(0)
        paragraph.space_after = Pt(space_after)
        paragraph.line_spacing = 1.1
        run = paragraph.add_run()
        run.text = line
        run.font.name, run.font.size = font, Pt(size)
        run.font.bold = bold
        run.font.color.rgb = rgb(color)
        run._r.get_or_add_rPr().set("lang", "en-US")
    return shape


def panel(shapes, x, y, w, h, fill=NEUTRAL, line=LINE, name="Panel"):
    shape = shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE,
                             Inches(x), Inches(y), Inches(w), Inches(h))
    shape.name = name
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.line.color.rgb = rgb(line)
    shape.line.width = Pt(1)
    return shape


def arrow(shapes, x1, y1, x2, y2, color=GREEN):
    shape = shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                                 Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.name = "Diagram::editable arrow"
    shape.line.color.rgb = rgb(color)
    shape.line.width = Pt(1.8)
    end = OxmlElement("a:tailEnd")
    end.set("type", "triangle")
    shape.line._get_or_add_ln().append(end)
    return shape


def note_text(block):
    # Keep technical identifiers intact at hyphens, and protect numeric ranges
    # from reversal inside a Hebrew paragraph. Format controls remain invisible.
    text = re.sub(r"`([^`]+)`", lambda match: "\u200e" +
                  match.group(1).replace('-', '\u2060-\u2060') + "\u200e", block["text"])
    text = re.sub(r'\d+–\d+', lambda match: '\u200e' + match.group(0) + '\u200e', text)
    return f'{block["heading"]}: {text}'


def add_notes(slide, blocks, slide_number=None):
    notes = slide.notes_slide
    for shape in list(notes.shapes):
        if shape.is_placeholder and shape.placeholder_format.type == PP_PLACEHOLDER.SLIDE_IMAGE:
            shape._element.getparent().remove(shape._element)
        elif (slide_number is not None and shape.is_placeholder and
              shape.placeholder_format.type == PP_PLACEHOLDER.SLIDE_NUMBER):
            # Materialize inherited geometry before converting the auto-number
            # placeholder into ordinary native text. Part decks then preserve
            # the course-wide number on Notes pages instead of restarting at 1.
            bounds = (shape.left, shape.top, shape.width, shape.height)
            shape.left, shape.top, shape.width, shape.height = bounds
            for placeholder in shape._element.xpath('./p:nvSpPr/p:nvPr/p:ph'):
                placeholder.getparent().remove(placeholder)
            shape.name = "Notes page number"
            shape.text_frame.text = str(slide_number)
            for paragraph in shape.text_frame.paragraphs:
                paragraph.alignment = PP_ALIGN.RIGHT
                paragraph.space_after = Pt(0)
                for run in paragraph.runs:
                    run.font.name, run.font.size = "Arial", Pt(12)
    body = notes.notes_placeholder
    assert body is not None
    body.left, body.top = Inches(0.55), Inches(0.4)
    body.width, body.height = Inches(6.4), Inches(9)
    frame = body.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.margin_left = frame.margin_right = Pt(0)
    frame.margin_top = frame.margin_bottom = Pt(0)
    for index, block in enumerate(blocks):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = PP_ALIGN.RIGHT
        paragraph.space_after = Pt(8)
        paragraph.line_spacing = 1.12
        paragraph._p.get_or_add_pPr().set("rtl", "1")
        heading, text = note_text(block).split(": ", 1)
        for text_value, bold in [(heading + ": ", True), (text, False)]:
            run = paragraph.add_run()
            run.text = text_value
            run.font.name, run.font.size = "Arial", Pt(12)
            run.font.bold = bold
            properties = run._r.get_or_add_rPr()
            properties.set("lang", "he-IL")
            for tag in ["a:cs", "a:ea"]:
                node = OxmlElement(tag)
                node.set("typeface", "Arial")
                properties.append(node)



def diagram(slide, name):
    """Use one set of node locations for all six stages and both output formats."""
    files = ROOT / "assets/diagrams"
    architecture = name.startswith("architecture-")
    source = files / ("architecture.json" if architecture else "lifecycle.json")
    spec = json.loads(source.read_text())
    stage = int(name.rsplit("-", 1)[1]) if architecture else 1
    nodes = {n["id"]: n for n in spec["nodes"] if n.get("stage", 1) <= stage}
    w, h = spec["node_width"], spec["node_height"]
    y = 2.12 if architecture else 2.5
    group = slide.shapes.add_group_shape()
    group.name = f"Diagram::{name}"
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {spec["width"]*72} {spec["height"]*72}" role="img">',
           f'<title>{escape(name)}</title>',
           '<defs><marker id="arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#196B24"/></marker></defs>']
    for start, end in spec["arrows"]:
        if start not in nodes or end not in nodes:
            continue
        a, b = nodes[start], nodes[end]
        ax, ay, bx, by = a["x"]+w/2, a["y"]+h/2, b["x"]+w/2, b["y"]+h/2
        if ay == by:
            direction = 1 if bx > ax else -1
            ax += direction*(w/2+.03)
            bx -= direction*(w/2+.04)
        else:
            direction = 1 if by > ay else -1
            ay += direction*(h/2+.03)
            by -= direction*(h/2+.04)
        arrow(group.shapes, LEFT+ax, y+ay, LEFT+bx, y+by)
        svg.append(f'<line x1="{ax*72}" y1="{ay*72}" x2="{bx*72}" y2="{by*72}" stroke="#196B24" stroke-width="1.8" marker-end="url(#arrow)"/>')
    for key, node in nodes.items():
        x1, y1, label = node["x"], node["y"], node["label"]
        fill = NEUTRAL if architecture and node["stage"] < stage else PALE
        panel(group.shapes, LEFT+x1, y+y1, w, h, fill, GREEN, f"Node::{key}")
        textbox(group.shapes, label, LEFT+x1+.02, y+y1, w-.04, h, size=24,
                align="center", vertical="middle", name=f"Label::{key}")
        svg.extend([f'<rect x="{x1*72}" y="{y1*72}" width="{w*72}" height="{h*72}" fill="#{fill}" stroke="#196B24"/>',
                    f'<text x="{(x1+w/2)*72}" y="{(y1+h/2)*72+8}" text-anchor="middle" font-family="Aptos,Arial,sans-serif" font-size="24" fill="#24292D">{escape(label)}</text>'])
    for tag in spec.get("annotations", []):
        if tag["stage"] <= stage:
            tx, ty, tw, label = tag["x"], tag["y"], tag["w"], tag["label"]
            textbox(group.shapes, label, LEFT+tx, y+ty, tw, .42, size=22,
                    color=MUTED, name="Diagram annotation")
            svg.append(f'<text x="{tx*72}" y="{ty*72+21}" font-family="Aptos,Arial,sans-serif" font-size="22" fill="#{MUTED}">{escape(label)}</text>')
    (files / f"{name}.svg").write_text("\n".join([*svg,"</svg>"])+"\n")


def read_part(part):
    path = ROOT / f"slides/part{part}/CONTENT.md"
    for block in re.split(r"^## Slide ", path.read_text().strip(), flags=re.M)[1:]:
        heading, rest = block.split("\n", 1)
        number, title = heading.split(" — ", 1)
        yield (int(number), title, dict(re.findall(r"^(Minutes|Layout|Diagram): (.+)$", rest, re.M)),
               re.findall(r"^- (.+)$", rest, re.M), " ".join(re.findall(r"^> (.+)$", rest, re.M)))


def add_content(slide, layout, lines, name):
    if layout == "plain":
        for i, text in enumerate(lines):
            textbox(slide.shapes, text, LEFT, 2.13+i*1.34, RIGHT-LEFT, 1.24)
    elif layout == "diagram":
        diagram(slide, name)
        textbox(slide.shapes, lines[0], LEFT, 5.93, RIGHT-LEFT, .95, size=26)
    else:
        for i, text in enumerate(lines):
            title, body = re.fullmatch(r"\*\*(.+?)\*\* (.+)", text).groups()
            if layout == "compare":
                x = LEFT + i*6.02
                panel(slide.shapes,x,2.28,5.85,3.75,PALE if i==0 else NEUTRAL,LINE)
                textbox(slide.shapes,title,x+.25,2.58,5.37,.86,size=28,bold=True,color=GREEN)
                textbox(slide.shapes,body,x+.25,3.62,5.35,2.28,size=29)
            elif layout == "opening":
                y = 2.1+i*2.06
                textbox(slide.shapes,title,LEFT,y,11.85,.53,size=26,bold=True,color=GREEN)
                textbox(slide.shapes,body,LEFT,y+.69,11.85,1.28,size=31)
            else:
                raise ValueError(layout)


def build():
    ppt = Presentation()
    ppt.slide_width, ppt.slide_height = Inches(WIDTH), Inches(HEIGHT)
    ppt.core_properties.title = "AWS MLOps & Final Project"
    ppt.core_properties.author = "MLOps Essentials"
    for part in range(1, 6):
        for n, title, meta, lines, note in read_part(part):
            slide = ppt.slides.add_slide(ppt.slide_layouts[6])
            textbox(slide.shapes, title, LEFT,.58,RIGHT-LEFT,1.1,size=40,font="Aptos Display",bold=True,name="Title")
            accent = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(LEFT), Inches(1.68), Inches(LEFT+.65), Inches(1.68))
            accent.line.color.rgb, accent.line.width = rgb(GREEN), Pt(2.5)
            textbox(slide.shapes,f"Part {part}/5",10.7,.17,1.9,.26,size=13,color=MUTED,align="right",name="Part marker")
            textbox(slide.shapes,str(n),12.05,7.06,.55,.25,size=13,color=MUTED,align="right",name="Slide number")
            add_content(slide, meta["Layout"], lines, meta.get("Diagram"))
            for effect in slide._element.xpath(".//p:style/a:effectRef"):
                effect.set("idx", "0")
            add_notes(slide, [{"heading":"משך","text":meta["Minutes"]+" דקות"},
                              {"heading":"הנחיה","text":note}], n)
    target = ROOT / "presentation/session8.pptx"
    ppt.save(target)
    print(f"{len(ppt.slides)} slides written to {target}")


if __name__ == "__main__":
    build()

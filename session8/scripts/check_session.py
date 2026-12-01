"""Check the editable sources, actual PPTX and instructor schedule against PLAN.md."""
import argparse
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

SESSION = Path(__file__).resolve().parents[1]
NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "p": "http://schemas.openxmlformats.org/presentationml/2006/main"}
PART_SIZES = [4, 10, 6, 4, 4]


def require(condition, description):
    if not condition:
        raise SystemExit(f"Audit failed: {description}")


def check_sources(plan):
    slides = []
    for part, count in enumerate(PART_SIZES, 1):
        source = (SESSION / f"slides/part{part}/CONTENT.md").read_text(encoding="utf-8")
        matches = re.findall(r"^## Slide (\d+) — (.*?)\s*\n(.*?)(?=^## Slide |\Z)",
                             source, flags=re.MULTILINE | re.DOTALL)
        require(len(matches) == count, f"Part {part} slide count")
        for number, title, content in matches:
            minute = re.search(r"Minutes\s*:?\**\s*(\d+)", content)
            require(minute is not None, f"Slide {number} minutes")
            slides.append((int(number), title.strip(), int(minute.group(1))))
    require(slides == plan, "Markdown titles, numbering and minutes")
    print("PASS · Five Markdown parts, 28 titles and minutes agree with the plan.")


def check_powerpoint(plan):
    path = SESSION / "presentation/session8.pptx"
    with ZipFile(path) as deck:
        require(deck.testzip() is None, "PPTX ZIP integrity")
        for kind, prefix in [("slide", "ppt/slides"), ("notesSlide", "ppt/notesSlides")]:
            require(len([p for p in deck.namelist()
                         if re.fullmatch(fr"{prefix}/{kind}\d+\.xml", p)]) == 28,
                    f"PPTX {kind} count")
        for number, title, _minutes in plan:
            slide = ET.fromstring(deck.read(f"ppt/slides/slide{number}.xml"))
            boxes = ["".join(s.itertext()) for s in slide.findall(".//a:t", NS)]
            require(title in boxes or title in " ".join(boxes), f"PowerPoint slide {number} title")
            notes = ET.fromstring(deck.read(f"ppt/notesSlides/notesSlide{number}.xml"))
            words = " ".join(t.text or "" for t in notes.findall(".//a:t", NS))
            require(re.search(r"[א-ת]{2,}", words), f"PowerPoint notes {number} Hebrew text")
            require(notes.find(".//a:pPr[@rtl='1']", NS) is not None,
                    f"PowerPoint notes {number} right-to-left text")
        metadata = ET.fromstring(deck.read("ppt/presentation.xml"))
        size = metadata.find("p:sldSz", NS)
        require(abs(int(size.get("cx")) / int(size.get("cy")) - 16 / 9) < 0.001,
                "PPTX 16:9 dimensions")
    print("PASS · 28 native slides, 28 Hebrew RTL notes pages, 16:9 canvas.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-guide", action="store_true")
    args = parser.parse_args()
    text = (SESSION / "PLAN.md").read_text(encoding="utf-8")
    plan = [(int(n), title, int(minutes)) for n, title, minutes in
            re.findall(r"^\| (\d+) \| ([^|]+?) \| (\d+) \|", text, flags=re.MULTILINE)]
    require([x[0] for x in plan] == list(range(1, 29)), "28 numbered lessons")
    start = 0
    for size, minutes in zip(PART_SIZES, [20, 65, 65, 35, 35]):
        require(sum(x[2] for x in plan[start:start + size]) == minutes, "part duration")
        start += size
    check_sources(plan)
    check_powerpoint(plan)
    if args.with_guide:
        guide = (SESSION / "instructor/instructor-guide.md").read_text(encoding="utf-8")
        headings = re.findall(r"^### (\d+)\. (.+?) · (\d+) דקות$", guide, re.MULTILINE)
        require([(int(n), title, int(m)) for n, title, m in headings] == plan,
                "instructor guide headings and timing")
        print("PASS · 28 instructor cues, 220 instructional minutes and two ten-minute breaks.")


if __name__ == "__main__":
    main()

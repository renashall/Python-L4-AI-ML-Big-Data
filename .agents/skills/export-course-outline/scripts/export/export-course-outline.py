"""Export the course outline using the layout of the retained Word document."""

import argparse
from copy import deepcopy
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile


SKILL = Path(__file__).resolve().parents[2]
MATERIALS = SKILL.parents[2] / "Materials"
TEMPLATE = SKILL / "references" / "templates" / "course-outline.docx"
DOCUMENT = "word/document.xml"
DOCUMENT_RELATIONSHIPS = "word/_rels/document.xml.rels"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
W14 = "{http://schemas.microsoft.com/office/word/2010/wordml}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PACKAGE_RELATIONSHIPS = "http://schemas.openxmlformats.org/package/2006/relationships"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
LESSON = r"## (Lesson [1-9]\d*: \S.*)"
INDEX_ENTRY = r"- \[([^\]]+)\]\(#([^\s)]+)\)"
PAGE_BREAK = "<!-- pagebreak -->"
HYPERLINK = re.compile(r"\[([^\[\]]+)\]\((https://[^\s()<>]+)\)")


@dataclass(frozen=True)
class Lesson:
    heading: str
    summary: str
    task: str
    description: str


@dataclass(frozen=True)
class Information:
    heading: str
    paragraphs: list[tuple[str, str]]


@dataclass(frozen=True)
class Outline:
    title: str
    subtitle: str
    introduction: str
    information: Information | None
    lessons: list[Lesson]
    break_after_index: bool = False


def parse_outline(markdown: str) -> Outline:
    lines = [
        (number, line.rstrip())
        for number, line in enumerate(markdown.splitlines(), start=1)
        if line.strip()
    ]
    remaining = iter(lines)
    line_number, line = next(remaining, (1, ""))

    def take(pattern: str, label: str) -> str:
        nonlocal line_number, line
        match = re.fullmatch(pattern, line)
        if not match:
            raise ValueError(f"Markdown line {line_number}: expected {label}.")
        line_number, line = next(remaining, (lines[-1][0] + 1, ""))
        return match[1]

    prose = r"((?![#*>`]|[-+]\s|\d+[.)]\s)\S[^`*\[\]<>]*)"
    title = take(r"# (\S.*)", "an H1 course title")
    subtitle = take(r"\*\*([^*]+)\*\*", "a bold subtitle")
    introduction = take(prose, "an introductory paragraph")
    information = None
    if line in ("## Information", "## Requirements"):
        heading = take(r"## (Information|Requirements)", "the information heading")
        paragraphs = []
        while line and not line.startswith("## "):
            if match := re.fullmatch(r"\*\*([^*]+)\*\*", line):
                kind, text = "label", match[1]
            elif line.startswith("- "):
                kind, text = "bullet", line[2:]
            else:
                kind, text = "text", line
            if not re.fullmatch(prose, HYPERLINK.sub(r"\1", text)):
                raise ValueError(f"Markdown line {line_number}: expected a bold label, paragraph, or bullet with optional HTTPS links.")
            paragraphs.append((kind, text))
            take(r"(\S.*)", "information content")
        if not paragraphs:
            raise ValueError(f"Markdown line {line_number}: the {heading} section needs content.")
        information = Information(heading, paragraphs)
    take(r"## (Index)", "the Index heading")

    index = []
    while match := re.fullmatch(INDEX_ENTRY, line):
        index.append((line_number, *match.groups()))
        take(INDEX_ENTRY, "a lesson index link")

    break_after_index = line == PAGE_BREAK
    if break_after_index:
        line_number, line = next(remaining, (line_number + 1, ""))

    lessons = []
    while line:
        lessons.append(Lesson(
            take(LESSON, "an H2 lesson heading"),
            take(prose, "a lesson summary"),
            take(r"- \*\*(Task: [^*]+)\*\*", "a bold task bullet"),
            take(rf" {{2,}}- {prose}", "an indented task description bullet"),
        ))
    if not lessons or len(index) != len(lessons):
        raise ValueError("The index must link to every lesson in order.")

    lesson_numbers = set()
    for (index_line, label, anchor), lesson in zip(index, lessons):
        slug = re.sub(r"[^\w\- ]", "", lesson.heading.lower()).replace(" ", "-")
        lesson_number = lesson.heading.split(":", 1)[0]
        if label != lesson.heading or anchor != slug:
            raise ValueError(f"Markdown line {index_line}: expected [{lesson.heading}](#{slug}).")
        if lesson_number in lesson_numbers:
            raise ValueError(f"Markdown line {index_line}: duplicate {lesson_number}.")
        lesson_numbers.add(lesson_number)
    return Outline(title, subtitle, introduction, information, lessons, break_after_index)


def text_of(element: ET.Element) -> str:
    return "".join(node.text or "" for node in element.iter(W + "t"))


def replace_text(element: ET.Element, text: str) -> None:
    if text != text_of(element):
        first, *rest = element.iter(W + "t")
        first.text = text
        for node in rest:
            node.text = None


def linked_paragraph(markdown: str, relationships: ET.Element) -> ET.Element:
    paragraph = ET.Element(W + "p")

    def add_text(parent: ET.Element, text: str) -> ET.Element:
        run = ET.SubElement(parent, W + "r")
        content = ET.SubElement(run, W + "t", {XML_SPACE: "preserve"})
        content.text = text
        return run

    end = 0
    for match in HYPERLINK.finditer(markdown):
        if match.start() > end:
            add_text(paragraph, markdown[end:match.start()])
        relationship_id = f"rIdCourseOutlineLink{len(relationships) + 1}"
        label, target = match.groups()
        ET.SubElement(relationships, f"{{{PACKAGE_RELATIONSHIPS}}}Relationship", {
            "Id": relationship_id,
            "Type": R[1:-1] + "/hyperlink",
            "Target": target,
            "TargetMode": "External",
        })
        link = ET.SubElement(paragraph, W + "hyperlink", {R + "id": relationship_id})
        run = add_text(link, label)
        properties = ET.Element(W + "rPr")
        ET.SubElement(properties, W + "color", {W + "val": "1155CC"})
        ET.SubElement(properties, W + "u", {W + "val": "single"})
        run.insert(0, properties)
        end = match.end()
    if end < len(markdown):
        add_text(paragraph, markdown[end:])
    return paragraph


def information_paragraphs(
    information: Information,
    heading_template: ET.Element,
    bullet_template: ET.Element,
    relationships: ET.Element,
) -> list[ET.Element]:
    heading = ET.Element(W + "p")
    heading.append(deepcopy(heading_template.find(W + "pPr")))
    heading.append(deepcopy(heading_template.find(W + "r")))
    replace_text(heading, information.heading)
    paragraphs = [heading]
    for kind, text in information.paragraphs:
        paragraph = linked_paragraph(text, relationships)
        if kind == "bullet":
            properties = ET.Element(W + "pPr")
            properties.append(deepcopy(bullet_template.find(W + "numPr")))
            properties.append(deepcopy(bullet_template.find(W + "ind")))
            paragraph.insert(0, properties)
        elif kind == "label":
            properties = ET.Element(W + "pPr")
            ET.SubElement(properties, W + "keepNext")
            paragraph.insert(0, properties)
            for run in paragraph.iter(W + "r"):
                formatting = run.find(W + "rPr")
                if formatting is None:
                    formatting = ET.Element(W + "rPr")
                    run.insert(0, formatting)
                formatting.insert(0, ET.Element(W + "bCs"))
                formatting.insert(0, ET.Element(W + "b"))
        paragraphs.append(paragraph)
    paragraphs.append(ET.Element(W + "p"))
    return paragraphs


def replace_body(document: ET.Element, outline: Outline, relationships: ET.Element) -> None:
    body = document.find(W + "body")
    title, subtitle, _, introduction, _, index_heading, index, _, *lesson_slots, section = body
    for paragraph, text in zip((title, subtitle, introduction), (
        outline.title, outline.subtitle, outline.introduction,
    )):
        replace_text(paragraph, text)

    rows = index.find(W + "sdtContent")
    template_rows = list(rows)
    blocks = [lesson_slots[i:i + 4] for i in range(0, len(lesson_slots), 4)]
    assert len(blocks) == len(template_rows) >= 2

    if outline.break_after_index:
        properties = blocks[0][0].find(W + "pPr")
        keep_lines = properties.find(W + "keepLines")
        properties.insert(list(properties).index(keep_lines) + 1, ET.Element(W + "pageBreakBefore"))

    # The TOC field spans the index. Its boundary runs follow the first and last row.
    opening = template_rows[0].find(f"{W}r/{W}instrText/..")
    closing = template_rows[-1][-1]
    template_rows[0].remove(opening)
    template_rows[-1].remove(closing)

    next_id = max(int(node.get(W + "id")) for node in document.iter(W + "bookmarkStart")) + 1
    for row in template_rows:
        rows.remove(row)
    for paragraph in (*lesson_slots, section):
        body.remove(paragraph)

    for position, lesson in enumerate(outline.lessons):
        if position < len(blocks):
            row, block = template_rows[position], blocks[position]
        else:
            row, block = deepcopy((template_rows[-1], blocks[-1]))
            for paragraph in (row, *block):
                paragraph.attrib.pop(W14 + "paraId", None)
            block[0].find(W + "bookmarkStart").attrib.update({
                W + "id": str(next_id), W + "name": f"CourseOutlineExtra{next_id}",
            })
            block[0].find(W + "bookmarkEnd").set(W + "id", str(next_id))
            next_id += 1
            # Word fills the cached page number when it refreshes the TOC field.
            list(row.iter(W + "t"))[-1].text = " "

        for paragraph, text in zip(block, (lesson.heading, lesson.summary, lesson.task, lesson.description)):
            replace_text(paragraph, text)
        link = row.find(W + "hyperlink")
        link.set(W + "anchor", block[0].find(W + "bookmarkStart").get(W + "name"))
        next(link.iter(W + "t")).text = lesson.heading
        rows.append(row)
        body.extend(block)

    rows[0].insert(1, opening)
    rows[-1].append(closing)
    body.append(section)

    if outline.information is not None:
        bullet_template = lesson_slots[2].find(W + "pPr")
        index_position = list(body).index(index_heading)
        body[index_position:index_position] = information_paragraphs(
            outline.information, index_heading, bullet_template, relationships,
        )


def export_outline(outline: Outline, template: bytes) -> bytes:
    with ZipFile(BytesIO(template)) as source:
        original_xml = source.read(DOCUMENT)
        for _, (prefix, uri) in ET.iterparse(BytesIO(original_xml), events=("start-ns",)):
            ET.register_namespace(prefix, uri)
        document = ET.fromstring(original_xml)
        relationships = ET.fromstring(source.read(DOCUMENT_RELATIONSHIPS))
        relationship_count = len(relationships)
        before = ET.tostring(document, encoding="utf-8")
        replace_body(document, outline, relationships)
        after = ET.tostring(document, encoding="utf-8")
        if before == after:
            return template

        changed_parts = {DOCUMENT: after}
        if len(relationships) != relationship_count:
            ET.register_namespace("", PACKAGE_RELATIONSHIPS)
            changed_parts[DOCUMENT_RELATIONSHIPS] = ET.tostring(relationships, encoding="utf-8")
        result = BytesIO()
        with ZipFile(result, "w") as exported:
            for part in source.infolist():
                content = changed_parts.get(part.filename)
                if content is None:
                    content = source.read(part)
                exported.writestr(part, content)
            exported.comment = source.comment
        return result.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=MATERIALS / "Course Outline.md")
    parser.add_argument("--output", type=Path, default=MATERIALS / "Course Outline.docx")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".docx" or args.output.resolve() == TEMPLATE.resolve():
        parser.error("Choose a .docx output path separate from the bundled template.")
    if args.output.resolve() == args.source.resolve():
        parser.error("Choose an output path separate from the Markdown source.")

    try:
        outline = parse_outline(args.source.read_text(encoding="utf-8-sig"))
        result = export_outline(outline, TEMPLATE.read_bytes())
        if args.output.exists() and args.output.read_bytes() == result:
            print(f"Already up to date: {args.output}")
            return 0

        with NamedTemporaryFile(dir=args.output.parent, suffix=".tmp", delete=False) as output:
            temporary_path = Path(output.name)
            try:
                output.write(result)
                output.close()
                temporary_path.replace(args.output)
            finally:
                output.close()
                temporary_path.unlink(missing_ok=True)
    except (ValueError, OSError, BadZipFile, ET.ParseError) as error:
        parser.exit(1, f"Export failed: {error}\n")

    print(f"Exported {len(outline.lessons)} lessons to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

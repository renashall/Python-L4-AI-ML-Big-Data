from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile


SCRIPT = Path(__file__).resolve().parents[1] / "export-course-outline.py"
TEMPLATE = SCRIPT.parents[2] / "references" / "templates" / "course-outline.docx"
DOCUMENT = "word/document.xml"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def read_reference_markdown():
    """Derive a baseline fixture so future edits to the course can export freely."""
    with ZipFile(TEMPLATE) as package:
        body = ET.fromstring(package.read(DOCUMENT)).find(W + "body")
    title, subtitle, _, intro, _, index_heading, index, _, *blocks, _ = body

    def text(element):
        return "".join(node.text or "" for node in element.iter(W + "t"))

    markdown = [f"# {text(title)}", f"**{text(subtitle)}**", text(intro), f"## {text(index_heading)}"]
    for hyperlink in index.iter(W + "hyperlink"):
        label = next(hyperlink.iter(W + "t")).text
        slug = label.lower().replace(":", "").replace(" ", "-")
        markdown.append(f"- [{label}](#{slug})")
    for offset in range(0, len(blocks), 4):
        heading, summary, task, description = blocks[offset:offset + 4]
        markdown.extend((f"## {text(heading)}", text(summary), f"- **{text(task)}**", f"  - {text(description)}"))
    return "\n".join(markdown) + "\n"


class ExportCourseOutlineTest(unittest.TestCase):
    def setUp(self):
        temp_root = Path.cwd() / ".temp"
        if not temp_root.exists():
            temp_root.mkdir()
            self.addCleanup(temp_root.rmdir)
        temp = tempfile.TemporaryDirectory(dir=temp_root)
        self.addCleanup(temp.cleanup)
        self.source = Path(temp.name) / "Edited Course Outline.md"
        self.output = self.source.with_suffix(".docx")
        self.markdown = read_reference_markdown()

    def run_export(self, markdown):
        self.source.write_text(markdown, encoding="utf-8")
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--source", str(self.source), "--output", str(self.output)],
            cwd=self.source.parent, capture_output=True, text=True, check=False,
        )

    def test_reference_markdown_recreates_identical_word_document(self):
        first = self.run_export(self.markdown)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(self.output.read_bytes(), TEMPLATE.read_bytes())
        previous_mtime = self.output.stat().st_mtime_ns
        second = self.run_export(self.markdown)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.output.stat().st_mtime_ns, previous_mtime)

    def test_page_break_marker_starts_only_the_first_lesson_on_a_new_page(self):
        markdown = self.markdown.replace("\n## Lesson 1:", "\n\n<!-- pagebreak -->\n\n## Lesson 1:", 1)
        run = self.run_export(markdown)
        self.assertEqual(run.returncode, 0, run.stderr)

        with ZipFile(self.output) as package:
            document = ET.fromstring(package.read(DOCUMENT))
        page_starts = document.findall(f".//{W}p/{W}pPr/{W}pageBreakBefore/../..")
        self.assertEqual([next(heading.iter(W + "t")).text for heading in page_starts],
                         ["Lesson 1: Machine Learning"])

    def test_edits_add_text_and_linked_lessons_without_changing_layout_parts(self):
        markdown = self.markdown.replace("(Level 4)", "(Advanced)").replace(
            "**Course Outline**", "**Updated Course Outline**",
        ).replace("In this course,", "In this updated course,").replace(
            "Machine Learning](#lesson-1-machine-learning)", "Text Classification](#lesson-1-text-classification)",
        ).replace("## Lesson 1: Machine Learning", "## Lesson 1: Text Classification").replace(
            "Students learn how a model", "Students see how a model",
        ).replace("Classify Vehicle Names", "Classify Vehicle Labels").replace(
            "Turn vehicle names into word counts", "Turn vehicle labels into word counts",
        ).replace("## Lesson 1:", "- [Lesson 11: Evaluation](#lesson-11-evaluation)\n## Lesson 1:")
        markdown += "\n## Lesson 11: Evaluation\n\nReview a model.\n\n- **Task: Review a model**\n  - Record its accuracy.\n"
        run = self.run_export(markdown)
        self.assertEqual(run.returncode, 0, run.stderr)

        with ZipFile(self.output) as output, ZipFile(TEMPLATE) as template:
            self.assertEqual(output.namelist(), template.namelist())
            for part in output.namelist():
                if part != DOCUMENT:
                    self.assertEqual(output.read(part), template.read(part), part)
            document = ET.fromstring(output.read(DOCUMENT))
            expected = []
            for line in markdown.splitlines():
                if line.strip():
                    line = re.sub(r"^\s*(?:#{1,2} |- )|\*\*", "", line)
                    expected.append(re.sub(r"\[([^]]+)\]\(#[^)]+\)", r"\1", line))
            actual = []
            for paragraph in document.iter(W + "p"):
                link = paragraph.find(W + "hyperlink")
                text = next(link.iter(W + "t")).text if link is not None else "".join(
                    t.text or "" for t in paragraph.iter(W + "t")
                )
                if text:
                    actual.append(text)
            self.assertEqual(actual, expected)

            ids = [bookmark.get(W + "id") for bookmark in document.iter(W + "bookmarkStart")]
            self.assertEqual(len(set(ids)), len(ids))
            headings = {
                paragraph.find(W + "bookmarkStart").get(W + "name"): next(paragraph.iter(W + "t")).text
                for paragraph in document.iter(W + "p")
                if paragraph.find(f"{W}pPr/{W}pStyle[@{W}val='Heading3']") is not None
            }
            links = {link.get(W + "anchor"): next(link.iter(W + "t")).text for link in document.iter(W + "hyperlink")}
            self.assertEqual(headings, links)

    def test_single_lesson_keeps_both_index_field_boundaries(self):
        title, _ = self.markdown.split("\n- [Lesson 2:", 1)
        lesson = self.markdown.split("\n## Lesson 1:", 1)[1].split("\n## Lesson 2:", 1)[0]
        run = self.run_export(f"{title}\n\n## Lesson 1:{lesson}")
        self.assertEqual(run.returncode, 0, run.stderr)
        with ZipFile(self.output) as output:
            document = ET.fromstring(output.read(DOCUMENT))
        index, = document.iter(W + "sdtContent")
        self.assertEqual(len(index), 1)
        self.assertEqual([f.get(W + "fldCharType") for f in index.iter(W + "fldChar")], ["begin", "separate", "end"])

    def test_requirements_adds_matching_heading_and_clickable_word_links(self):
        markdown = self.markdown.replace(
            "## Index",
            "## Requirements\n\n[Course Account](https://example.com/signup): "
            "Used for [Course Lab](https://example.com/lab).\n\n## Index",
        )
        run = self.run_export(markdown)
        self.assertEqual(run.returncode, 0, run.stderr)
        with ZipFile(self.output) as output:
            document = ET.fromstring(output.read(DOCUMENT))
            relationships = ET.fromstring(output.read("word/_rels/document.xml.rels"))
        requirement_heading, paragraph, _, index_heading = document.find(W + "body")[5:9]
        self.assertEqual(next(requirement_heading.iter(W + "t")).text, "Requirements")
        self.assertEqual(next(index_heading.iter(W + "t")).text, "Index")
        self.assertEqual(ET.tostring(requirement_heading.find(W + "pPr")), ET.tostring(index_heading.find(W + "pPr")))
        self.assertEqual("".join(t.text for t in paragraph.iter(W + "t")), "Course Account: Used for Course Lab.")
        external_targets = {rel.get("Id"): rel.get("Target") for rel in relationships if rel.get("TargetMode") == "External"}
        self.assertEqual(
            {next(link.iter(W + "t")).text: external_targets[link.get(R + "id")] for link in paragraph.findall(W + "hyperlink")},
            {"Course Account": "https://example.com/signup", "Course Lab": "https://example.com/lab"},
        )

    def test_information_exports_bold_labels_bullets_and_links_across_paragraphs(self):
        markdown = self.markdown.replace(
            "## Index",
            "## Information\n\n**Requirements:**\n\n- Use the [Course Lab](https://example.com/lab).\n\n"
            "**References:**\n\n- GitHub Repository: [https://example.com/repo](https://example.com/repo)\n\n## Index",
        )
        run = self.run_export(markdown)
        self.assertEqual(run.returncode, 0, run.stderr)
        with ZipFile(self.output) as output:
            document = ET.fromstring(output.read(DOCUMENT))
            relationships = ET.fromstring(output.read("word/_rels/document.xml.rels"))
        heading, requirement_label, requirement, reference_label, reference, _, index = document.find(W + "body")[5:12]
        self.assertEqual(next(heading.iter(W + "t")).text, "Information")
        self.assertEqual(next(index.iter(W + "t")).text, "Index")
        self.assertEqual(ET.tostring(heading.find(W + "pPr")), ET.tostring(index.find(W + "pPr")))
        for label, text in ((requirement_label, "Requirements:"), (reference_label, "References:")):
            self.assertEqual(next(label.iter(W + "t")).text, text)
            self.assertIsNotNone(label.find(f"{W}r/{W}rPr/{W}b"))
        external_targets = {rel.get("Id"): rel.get("Target") for rel in relationships if rel.get("TargetMode") == "External"}
        for bullet, url in ((requirement, "https://example.com/lab"), (reference, "https://example.com/repo")):
            self.assertIsNotNone(bullet.find(f"{W}pPr/{W}numPr"))
            self.assertEqual(external_targets[bullet.find(W + "hyperlink").get(R + "id")], url)

    def test_bad_index_does_not_replace_an_existing_export(self):
        self.output.write_bytes(b"previous export")
        run = self.run_export(self.markdown.replace("#lesson-2-image-recognition", "#wrong-anchor"))
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("#lesson-2-image-recognition", run.stderr)
        self.assertEqual(self.output.read_bytes(), b"previous export")


if __name__ == "__main__":
    unittest.main()

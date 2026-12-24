"""Exercise the exporter through its command-line entry point."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image, ImageColor


EXPORTER = Path(__file__).resolve().parents[1] / "export-code-blocks.py"
PALETTES = json.loads(EXPORTER.with_name("python-colors.json").read_text(encoding="utf-8"))
LESSON = "Lesson 1 - Text Classification.ipynb"


def token_color(palette, token):
    color = next(part for part in palette["tokens"][token].split() if part.startswith("#"))
    background = Image.new("RGBA", (1, 1), palette["background"])
    foreground = Image.new("RGBA", (1, 1), color)
    return Image.alpha_composite(background, foreground).convert("RGB").getpixel((0, 0))


class ExportCodeBlocksTest(unittest.TestCase):
    def setUp(self):
        temporary_root = Path.cwd() / ".temp"
        if not temporary_root.exists():
            temporary_root.mkdir()
            self.addCleanup(temporary_root.rmdir)
        temporary = tempfile.TemporaryDirectory(dir=temporary_root)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.output = self.root / ".exports" / "code-block-captures"

    def write_notebook(self, relative_path, cells):
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"nbformat": 4, "nbformat_minor": 5, "cells": cells}), encoding="utf-8")
        return path

    def run_exporter(self, *paths):
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(EXPORTER), "--repo-root", str(self.root), *map(str, paths)],
            cwd=self.root,
            capture_output=True,
            encoding="utf-8",
        )

    def test_recursive_export_renders_only_code_cells_in_notebook_order(self):
        path = self.write_notebook(Path("Current Lessons", LESSON), [
            {"cell_type": "markdown", "source": "```python\nignored()\n```"},
            {"cell_type": "code", "source": ["raise RuntimeError()\n", "# café"], "outputs": ["saved output"]},
            {"cell_type": "raw", "source": "ignored"},
            {"cell_type": "code", "source": ""},
            {"cell_type": "code", "source": "# " + "wide line " * 40},
        ])
        original = path.read_bytes()
        self.write_notebook(Path("Current Lessons", ".ipynb_checkpoints", LESSON), [])
        self.write_notebook(Path("Current Lessons", "Nested", "Lesson 9-10 - Final Project.ipynb"), [
            {"cell_type": "code", "source": "print('final project')"},
        ])

        result = self.run_exporter("Current Lessons", path)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(path.read_bytes(), original)
        captures = self.output / "lesson-1-text-classification"
        self.assertEqual(sorted(item.name for item in captures.iterdir()), [f"code-block-{i}.png" for i in range(1, 4)])
        self.assertTrue((self.output / "lesson-9-10-final-project" / "code-block-1.png").is_file())
        with (Image.open(captures / "code-block-1.png") as first,
              Image.open(captures / "code-block-2.png") as blank,
              Image.open(captures / "code-block-3.png") as wide):
            self.assertEqual(first.format, "PNG")
            self.assertGreater(first.height, blank.height)
            self.assertGreater(wide.width, first.width)
            self.assertGreater(len(first.getcolors(first.width * first.height)), 1)
            self.assertEqual(len(blank.getcolors()), 1)

    def test_python_capture_defaults_to_dark_and_supports_light(self):
        path = self.write_notebook(LESSON, [{
            "cell_type": "code",
            "source": 'def example():\n\t"""Example docstring."""\n\t# comment\n'
                      '\ttext = """first line\n\tsecond line"""\n\treturn text * 12',
        }])
        output = self.output / "lesson-1-text-classification" / "code-block-1.png"
        for theme, options in (("dark", ()), ("light", ("--theme", "light"))):
            with self.subTest(options=options):
                palette = PALETTES[theme]
                tokens = ["Keyword", "Comment", "Literal.String", "Literal.Number"]
                if theme == "dark":
                    tokens.append("Literal.String.Doc")
                syntax_colors = {token_color(palette, token) for token in tokens}
                result = self.run_exporter(*options, path)
                self.assertEqual(result.returncode, 0, result.stderr)
                with Image.open(output) as capture:
                    self.assertEqual(capture.getpixel((0, 0)), ImageColor.getrgb(palette["background"]))
                    colors = {color for _, color in capture.getcolors(capture.width * capture.height)}
                    self.assertTrue(syntax_colors <= colors)

    def test_python_parentheses_and_square_brackets_use_assignment_operator_color(self):
        symbols = ("(", ")", "[", "]", "=")
        path = self.write_notebook(LESSON, [
            {"cell_type": "code", "source": symbol} for symbol in symbols
        ])
        captures = self.output / "lesson-1-text-classification"
        for theme in PALETTES:
            result = self.run_exporter("--theme", theme, path)
            self.assertEqual(result.returncode, 0, result.stderr)
            expected = token_color(PALETTES[theme], "Operator")
            for number, symbol in enumerate(symbols, 1):
                with self.subTest(theme=theme, symbol=symbol):
                    with Image.open(captures / f"code-block-{number}.png") as capture:
                        colors = {color for _, color in capture.getcolors(capture.width * capture.height)}
                        self.assertIn(expected, colors)

    def test_python_dots_match_colon_color(self):
        sources = ("item.attribute", "import urllib.request", ":")
        path = self.write_notebook(LESSON, [
            {"cell_type": "code", "source": source} for source in sources
        ])
        captures = self.output / "lesson-1-text-classification"
        for theme, palette in PALETTES.items():
            result = self.run_exporter("--theme", theme, path)
            self.assertEqual(result.returncode, 0, result.stderr)
            token = "Punctuation" if "Punctuation" in palette["tokens"] else "Token"
            expected = token_color(palette, token)
            for number, source in enumerate(sources, 1):
                with self.subTest(theme=theme, source=source):
                    with Image.open(captures / f"code-block-{number}.png") as capture:
                        colors = {color for _, color in capture.getcolors(capture.width * capture.height)}
                        self.assertIn(expected, colors)

    def test_python_names_use_colors_for_their_roles(self):
        examples = (
            ("import csv", ["blue"]),
            ("from io import TextIOWrapper", ["blue", "purple"]),
            ("from io import TextIOWrapper as wrapper", ["blue", "purple"]),
            ("from urllib.request import urlopen", ["blue"]),
            ('dataset_url = "https://example.test"', ["magenta"]),
            ("urlopen(dataset_url)", ["blue", "magenta"]),
            ("wrapper(stream)", ["purple"]),
            ("UNKNOWN_CALL()", []),
            ("def create_data(): pass", ["blue"]),
            ("dataset_url = create_data()", ["magenta", "blue"]),
            ('"".lower()', ["blue"]),
            ("def test(text='', limit=0): pass", ["blue", "magenta"]),
            ('test("café 😀", limit=1)', ["blue", "pink"]),
            ("(create_data\n    # comment\n    ())", ["blue"]),
            ('"x.strip()"  # test(arg=0)', []),
            ("class local_model: pass", ["purple"]),
            ("model = local_model()", ["magenta", "purple"]),
            ("model: local_model", ["magenta", "purple"]),
            ("values = list()", ["magenta", "purple"]),
            ("reader = csv.DictReader(dataset_file)", ["magenta", "blue", "purple"]),
            ("def ReadData(): pass", ["blue"]),
            ("data = ReadData()", ["magenta", "blue"]),
            ("from fixture_symbols import MAX_RETRIES", ["blue", "magenta"]),
            ("from fixture_symbols import lower_class, UpperFunction", ["blue", "purple"]),
            ("lower_class()", ["purple"]),
            ("UpperFunction()", ["blue"]),
        )
        (self.root / "fixture_symbols.py").write_text(
            "MAX_RETRIES = 3\nclass lower_class: pass\ndef UpperFunction(): pass\n", encoding="utf-8"
        )
        path = self.write_notebook(LESSON, [{"cell_type": "code", "source": source} for source, _ in examples])
        captures = self.output / "lesson-1-text-classification"
        for theme in PALETTES:
            result = self.run_exporter("--theme", theme, path)
            self.assertEqual(result.returncode, 0, result.stderr)
            palette = {
                token_color(PALETTES[theme], "Name.Function"): "blue",
                token_color(PALETTES[theme], "Name.Variable.PythonCapture"): "magenta",
                token_color(PALETTES[theme], "Name.Variable.PythonKeywordArgument"): "pink",
                token_color(PALETTES[theme], "Name.Class.PythonCapture"): "purple",
            }
            for number, (source, expected) in enumerate(examples, 1):
                with self.subTest(theme=theme, source=source):
                    with Image.open(captures / f"code-block-{number}.png") as capture:
                        pixels = capture.load()
                        colors = list(dict.fromkeys(
                            palette[pixels[x, y]]
                            for x in range(capture.width)
                            for y in range(capture.height)
                            if pixels[x, y] in palette
                        ))
                    self.assertEqual(colors, expected)

    def test_refresh_removes_stale_captures_and_preserves_conflicting_folders(self):
        first = self.write_notebook(Path("Current", LESSON), [{"cell_type": "code", "source": "x = 1"}] * 2)
        second = self.write_notebook(Path("Archived", LESSON), [{"cell_type": "code", "source": "x = 2"}])
        captures = self.output / "lesson-1-text-classification"

        collision = self.run_exporter(first, second)
        self.assertEqual(collision.returncode, 1)
        self.assertIn("Both", collision.stderr)
        self.assertFalse(captures.exists())

        result = self.run_exporter(first)
        self.assertEqual(result.returncode, 0, result.stderr)
        before = (captures / "code-block-1.png").read_bytes()
        collision = self.run_exporter(second)
        self.assertEqual(collision.returncode, 1)
        self.assertIn("already contains captures", collision.stderr)
        self.assertEqual((captures / "code-block-1.png").read_bytes(), before)

        self.write_notebook(Path("Current", LESSON), [{"cell_type": "code", "source": "updated = True"}])
        result = self.run_exporter(first)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([item.name for item in captures.iterdir()], ["code-block-1.png"])
        self.assertNotEqual((captures / "code-block-1.png").read_bytes(), before)

    def test_malformed_notebook_leaves_existing_captures_intact(self):
        path = self.write_notebook(LESSON, [{"cell_type": "code", "source": "x = 1"}])
        result = self.run_exporter(path)
        self.assertEqual(result.returncode, 0, result.stderr)
        capture = self.output / "lesson-1-text-classification" / "code-block-1.png"
        before = capture.read_bytes()

        self.write_notebook(LESSON, [{"cell_type": "code", "source": [7]}])
        result = self.run_exporter(path)

        self.assertEqual(result.returncode, 1)
        self.assertIn("Invalid source", result.stderr)
        self.assertEqual(capture.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()

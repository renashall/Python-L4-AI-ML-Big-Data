import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


CONVERTER = Path(__file__).resolve().parents[1] / "convert-to-notebook.py"


class ConversionTest(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        local = self.root / "Materials" / "Homework" / "Local"
        local.mkdir(parents=True)
        self.script = local / "HW 1 - Sample.py"
        self.notebook = local.parent / "HW 1 - Sample.ipynb"

    def convert(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(CONVERTER), str(self.script), *args],
            cwd=self.root,
            encoding="utf-8",
            capture_output=True,
        )

    def read(self):
        return json.loads(self.notebook.read_bytes())

    def test_generates_repeatable_cells_without_running_the_script(self):
        self.script.write_bytes(
            (
                '# A comment can precede the title.\n'
                '#<Title> Notebook Example\n'
                '#<Header 1> HW 1 - Sample\n'
                '#<Body> Read **the example**.\n'
                '#<Cell 1> Import Tools\n'
                '# A teaching comment with an em dash — and trailing spaces.  \n'
                'from pathlib import Path\n'
                '\n'
                '#<Header 2> Define Text\n'
                '#<Body> The next cell defines a string.\n'
                '#<Body>\n'
                '#<Body> It includes a directive as text.\n'
                '#<Cell 2> Define Text\n'
                'text = """A string\n'
                '#<Cell 23> This is part of the string\n'
                '#<Body> This is also part of the string\n'
                '"""\n'
                'raise RuntimeError("the converter must never execute this")\n'
                '#<Body> End of the example.\n'
            ).replace("\n", "\r\n").encode("utf-8-sig")
        )
        missing = self.convert("--check")
        self.assertEqual(missing.returncode, 1, missing.stderr)
        self.assertFalse(self.notebook.exists())

        result = self.convert()
        self.assertEqual(result.returncode, 0, result.stderr)
        produced = self.notebook.read_bytes()
        data = self.read()
        self.assertEqual(data["nbformat"], 4)
        title, imports, narrative, code, closing = data["cells"]
        self.assertEqual(
            [(cell["cell_type"], "".join(cell["source"])) for cell in (title, narrative, closing)],
            [
                ("markdown", "# Notebook Example\n## HW 1 - Sample\n\nRead **the example**."),
                ("markdown", "### Define Text\n\nThe next cell defines a string.\n\nIt includes a directive as text."),
                ("markdown", "End of the example."),
            ],
        )
        self.assertEqual(imports["source"][0], "# A teaching comment with an em dash — and trailing spaces.  \n")
        self.assertIn("#<Cell 23> This is part of the string\n", code["source"])
        self.assertIn("#<Body> This is also part of the string\n", code["source"])
        self.assertEqual(code["source"][-1], 'raise RuntimeError("the converter must never execute this")')

        result = self.convert("--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.notebook.unlink()
        result = self.convert()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.notebook.read_bytes(), produced)

    def test_applies_colab_directives_in_source_order(self):
        self.script.write_text(
            '#<Title> HW 1 - Sample\n'
            '# Colab install: %pip install example-one\n'
            '# Colab install: !pip install example-two\n'
            '#<Cell 1>\n'
            'from pathlib import Path\n'
            '#<Cell 2>\n'
            '# Colab only: %matplotlib inline\n'
            'def dataset_path():\n'
            '    #<Colab Replace> return Path("dataset.csv")\n'
            '    return Path("Materials/Datasets/dataset.csv")\n',
            encoding="utf-8",
        )
        result = self.convert()
        self.assertEqual(result.returncode, 0, result.stderr)
        _, install, imports, setup = self.read()["cells"]
        self.assertEqual(install["source"], ["%pip install example-one\n", "!pip install example-two"])
        self.assertEqual(imports["source"], ["from pathlib import Path"])
        self.assertEqual(
            setup["source"],
            ["%matplotlib inline\n", "def dataset_path():\n", '    return Path("dataset.csv")'],
        )
        result = self.convert("--check")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_updates_code_and_keeps_notebook_narrative_and_metadata(self):
        self.script.write_text(
            "#<Title> New Course\n#<Header 1> HW 1 - Renamed\n#<Body> New introduction\n"
            "#<Cell 1>\nresult = 42\n#<Body> Source note\n#<Cell 2>\nprint(result)\n",
            encoding="utf-8",
        )
        opening = {
            "cell_type": "markdown", "metadata": {}, "id": "headline",
            "source": ["# Python for AI Machine Learning and Big Data (Level 4)\n", "## Old Title\n", "\n", "Introduction"],
        }
        closing = {
            "cell_type": "markdown", "metadata": {}, "id": "generated-1", "source": ["Try another value."],
        }
        raw = {"cell_type": "raw", "metadata": {}, "id": "raw", "source": ["Keep this raw cell."]}
        old_code = {
            "cell_type": "code", "id": "result", "metadata": {"tags": ["example"]},
            "execution_count": 4, "outputs": [{"output_type": "stream", "name": "stdout", "text": "old"}],
            "source": "print('old')",
        }
        self.notebook.write_text(
            json.dumps({
                "cells": [opening, raw, old_code, closing],
                "metadata": {"colab": {"provenance": []}}, "nbformat": 4, "nbformat_minor": 5,
            }),
            encoding="utf-8",
        )
        original = self.notebook.read_bytes()
        stale = self.convert("--check")
        self.assertEqual(stale.returncode, 1, stale.stderr)
        self.assertEqual(self.notebook.read_bytes(), original)
        result = self.convert()
        self.assertEqual(result.returncode, 0, result.stderr)
        data = self.read()
        self.assertEqual(data["metadata"], {"colab": {"provenance": []}})
        title, preserved_raw, first, note, second, exercise = data["cells"]
        self.assertEqual(title["source"][0], "# New Course\n")
        self.assertEqual(title["source"][1], "## HW 1 - Renamed\n")
        self.assertEqual(title["source"][-1], "New introduction")
        self.assertEqual(title["id"], opening["id"])
        self.assertEqual(preserved_raw, raw)
        self.assertEqual(note["source"], ["Source note"])
        self.assertEqual(exercise, closing)
        self.assertEqual(first["metadata"], old_code["metadata"])
        self.assertEqual(first["id"], "result")
        self.assertEqual(first["source"], ["result = 42"])
        self.assertIsNone(first["execution_count"])
        self.assertEqual(first["outputs"], [])
        self.assertEqual(second["source"], ["print(result)"])
        self.assertEqual(len({cell["id"] for cell in data["cells"]}), 6)
        result = self.convert("--check")
        self.assertEqual(result.returncode, 0, result.stderr)

        self.script.write_text(
            self.script.read_text(encoding="utf-8").replace("#<Body> Source note\n", ""),
            encoding="utf-8",
        )
        result = self.convert()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([cell["id"] for cell in self.read()["cells"]], [
            title["id"], raw["id"], first["id"], second["id"], closing["id"],
        ])

    def test_builds_from_cell_markers_without_inserting_a_title(self):
        self.script.write_text("#<Cell 1> First task\nprint('ready')\n", encoding="utf-8")
        result = self.convert()
        self.assertEqual(result.returncode, 0, result.stderr)
        cell, = self.read()["cells"]
        self.assertEqual(cell["cell_type"], "code")
        self.assertEqual(cell["source"], ["print('ready')"])

    def test_bad_source_leaves_existing_notebook_intact(self):
        original = b'{"cells": [], "metadata": {}, "nbformat": 4, "nbformat_minor": 0}'
        self.notebook.write_bytes(original)
        for code, message in (
            ("#<Cell 2>\npass\n", "expected Cell 1"),
            ("#<Cell 1>\nimport os\nprint(os.name)\n", "import-only Cell 1"),
            ("#<Cell 1>\npass\n#<Cell 2>\n#<Colab Replace> print('new')\n", "local code line"),
            ("#<Cell 1>\npass\n#<Cell 2>\n#<Colab Replace>\npass\n", "add code after the Colab directive"),
            ("#<Cell 1>\nif True:\n#<Cell 2>\n    print('split')\n", "Cell 1, line"),
            ("#<Cell 1>\npass\n#<Body> Pause here\nprint(42)\n", "start a '#<Cell N>'"),
            ("#<Header 0> Invalid heading\n#<Cell 1>\npass\n", "valid notebook directive"),
            ("#<Title>\n#<Cell 1>\npass\n", "add text"),
        ):
            with self.subTest(code=code):
                self.script.write_text("#<Title> HW 1 - Sample\n" + code, encoding="utf-8")
                result = self.convert()
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(message, result.stderr)
                self.assertEqual(self.notebook.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()

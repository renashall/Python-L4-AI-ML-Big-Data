---
name: capture-ipynb-code-block
description: Export Jupyter or Colab notebook code cells as individual PNG images. Use when asked to screenshot, capture, or export the code blocks in one or more .ipynb files.
metadata:
  id: "fdb5c7a7efff885ecc858ed2124a831e"
---

# Capture IPYNB Code Blocks

Render notebook source as syntax-highlighted PNG images in the repository's `.exports/code-block-captures/` directory. The exporter reads `.ipynb` files without executing cells or displaying their outputs.

## Export Code Cells

Run the [exporter](scripts/captures/export-code-blocks.py) with the project's Python environment and the dependencies in `requirements.txt`. Python captures use BasedPyright for semantic highlighting, Pygments for syntax, and Pillow for rendering. From the repository root, pass the requested notebook paths or directories. By default, captures use dark mode. Pass `--theme light` when the user asks for light mode. Directory inputs are searched recursively, skipping hidden directories. When current and archived notebooks have the same name, select the intended copy.

```powershell
python .agents/skills/capture-ipynb-code-block/scripts/captures/export-code-blocks.py "Materials/Code/Lesson 1 - Machine Learning.ipynb"
```

The exporter renders every code cell in notebook order, including blank code cells. Other cell types and saved outputs are skipped. For `Lesson 1 - Machine Learning.ipynb`, it creates `.exports/code-block-captures/lesson-1-machine-learning/` and writes `code-block-1.png`, `code-block-2.png`, and so on. Notebook folder names are lowercase and runs of spaces and dashes become a single dash.

Use the printed image counts and paths to verify the export and report where the captures were saved. Rerunning the same notebook refreshes its captures. If a different notebook maps to the same folder, the exporter reports the collision.

## Python Syntax Colors

The exporter loads [python-colors.json](scripts/captures/python-colors.json) for Python notebooks. The `dark` palette uses colors extracted from the single dark VS Code theme in `Materials/Homework/Local/Untitled-1.jsonc`. The `light` palette keeps the existing light colors. The exporter uses the notebook's declared language and defaults to Python.

Each palette defines the image `background` and a `tokens` map. Edit `Token` for the default text color, `Name.Function` for functions, methods, and modules, `Name.Class.PythonCapture` for classes and types, `Name.Variable.PythonCapture` for variables, properties, and parameters, and `Name.Variable.PythonKeywordArgument` for names such as `limit` in `load_data(limit=10)`.

BasedPyright analyzes the Python cells together in notebook order using the exporter's Python environment. Names that it cannot resolve use the default text color. Imports that depend on a package missing from that environment may have less semantic detail.

Token values use a hex color and optional style words such as `bold` or `italic`. More specific tokens inherit style from their parent unless overridden. The exporter composites eight-digit `#RRGGBBAA` colors over the image background. Font weight and italics use the available font faces.

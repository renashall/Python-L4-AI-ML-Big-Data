---
name: python-code-notebook-manager
description: Create or revise Python code and matching Colab notebooks for lessons and homework. Test the local .py, then run the bundled converter to generate the .ipynb.
metadata:
  id: "c4d6b03d2cc9e6515c3c67afde875d2e"
---

# Python Code and Notebook Manager

Treat the local Python script as the source of truth. Build the Colab notebook from the tested script, changing the setup and data access needed for Colab.

## Find the Script and Notebook

Read the applicable project instructions and the existing pair before editing. In this course, use the following paths from the repository root.

| Material | Python Source | Colab Notebook |
| --- | --- | --- |
| Lesson | `Materials/Code/Local/<name>.py` | `Materials/Code/<name>.ipynb` |
| Homework | `Materials/Homework/Local/<name>.py` | `Materials/Homework/<name>.ipynb` |

- Use the same basename for both files. Follow the project's lesson naming rules and retain established homework names such as `HW 5 - NBA Pick Numbers`.
- Use [the Lesson 1 script](../../../Materials/Code/Local/Lesson%201%20-%20Machine%20Learning.py) and [its notebook](../../../Materials/Code/Lesson%201%20-%20Machine%20Learning.ipynb) as the formatting reference. Review matching slides, datasets, and archived counterparts as required by [the course rules](../../../AGENTS.md).
- If the input is a notebook with no script, reconstruct its code and comments in the appropriate `Local` folder first. Preserve relevant narrative and exercises for notebook regeneration. If a script already exists, edit it first and reconcile any notebook-only changes that belong in the shared code.

## Write and Test the Local Python First

Use full-line comment directives at column one to describe notebook content in source order. For example, start the Lesson 1 script with the following directives.

```python
#<Title> Python for AI Machine Learning and Big Data (Level 4)
#<Header 1> Lesson 1 - Machine Learning
#<Body> Train a model to classify vehicle names as **Wheels** or **No Wheels**.

#<Cell 1> Import Tools
import csv
```

- `#<Title>` creates a top-level Markdown heading (`#`). `#<Header 1>` through `#<Header 5>` create nested headings (`##` through `######`).
- `#<Body>` adds a line of Markdown. Use an empty `#<Body>` for a blank line within Markdown. Consecutive Markdown directives form one Markdown cell. Use them between code cells or after the last code cell for explanations and exercises.
- `#<Cell N> Description` starts a code cell with the following Python lines. The optional description labels the section in the script. Start another numbered section before resuming Python after Markdown.

1. Put all Python imports in `#<Cell 1> Import Tools`. This section contains imports, blank lines, and comments about those imports. Begin setup, configuration, data loading, function definitions, and other executable code in later sections. If the script needs no imports, start Cell 1 with the first task.
2. Number code cells with consecutive integers starting at 1. When inserting, removing, or moving a cell, renumber the affected markers and lesson references to match execution order. Keep teaching comments with their code and represent needed notebook magics as comments in the script.
3. Follow the course dataset rules for required datasets, archives, and supporting files. Use the exact filename and an appropriate loader. When a course copy is needed, the script can use a repository-relative path such as `Materials/Datasets/file-name.csv` from the repository root.
4. Check Python syntax and run the script with the project's Python environment and real local inputs. Exercise relevant cases, including supplied input for interactive examples, and verify the results. Fix failures and repeat the checks before writing or updating the notebook. If execution is blocked, report the missing prerequisite and leave conversion pending. Honor any explicit request to pause for review.

## Record Colab Setup in the Script

Use Python comments to declare any Colab-specific commands or data-loading differences. The converter reads these comments while the local Python runtime ignores them.

- Put each `# Colab install: %pip install package-name` after the title and before Cell 1. The converter collects these commands in one unnumbered cell before the imports.
- Put `# Colab only: %matplotlib inline` where a notebook-only line should run after Cell 1. The directive also accepts Python code and shell commands.
- Put `#<Colab Replace> code_here = 0` immediately above the local line it replaces in the notebook. Use the same indentation on both lines. Repeat the directive for each line that needs replacement.
- Use published raw GitHub URLs with the correct owner, repository, ref, path, and filename. Keep the download or extraction where the script loads the corresponding data. Follow the [course dataset rules](../../../AGENTS.md#python-and-colab) for local copies and published links. When a placeholder is needed, use `https://raw.githubusercontent.com/EXAMPLE-USER/EXAMPLE-REPO/main/path/to/file-name.csv` with the actual filename and explain how to replace it.

## Generate and Validate the Colab Notebook

After the script passes its local checks, run the [bundled converter](scripts/conversion/convert-to-notebook.py) from the repository root. It uses the Python standard library.

```sh
python ".agents/skills/python-code-notebook-manager/scripts/conversion/convert-to-notebook.py" "Materials/Code/Local/Lesson 1 - Machine Learning.py"
```

1. Pass the appropriate lesson or homework script. For a script in a `Local` folder, the converter writes the matching `.ipynb` one directory above `Local`. For other inputs it defaults to the source folder. Use `--output` to specify another destination. The converter reads any existing notebook at the destination.
2. The converter renders the source directives, applies Colab directives, and clears execution counts and outputs. On regeneration it replaces Markdown previously generated from the script. It also replaces the legacy opening cell with two headings when the script supplies a title. Move any legacy opening text you want to keep into `#<Body>` directives first. Separately authored Markdown and raw cells stay beside the same numbered code cells.
3. Put new or revised narrative and exercises in the Python source and regenerate. Review placement and references after changing cell order. Run the same conversion command with `--check` to confirm the notebook is current without writing it.
4. Check the code, comments, and lesson references in order, and verify published asset links. Run the notebook in a fresh Colab runtime when available. Report any placeholder URLs or Colab execution that could not be verified.

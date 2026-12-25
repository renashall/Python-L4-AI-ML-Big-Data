# Agent Rules - Python-L4-AI-ML-Big-Data

This repository contains course code and datasets for the **Python for AI Machine Learning and Big Data (Level 4)** course.

## Layout

Course materials live under `Materials/`.

- `Materials/Code/` holds lesson notebooks, with local Python scripts in `Materials/Code/Local/`.
- `Materials/Homework/` holds homework notebooks, with local Python scripts in `Materials/Homework/Local/`.
- `Materials/Datasets/` holds the [course datasets](#datasets).
- `Materials/Course Outline.md` is the source for lesson topics and tasks. Use [export-course-outline](.agents/skills/export-course-outline/SKILL.md) to generate `Materials/Course Outline.docx`.

## Git

Validate task changes and follow the repository's commit and branch rules.

- Commit changes only when the user explicitly requests a commit. Commit on the current active working branch, or on `development` when the user explicitly specifies it. Sync changes to `main` only when the user explicitly requests syncing to `main`. Keep unrelated changes out of the commit.
- Write clear commit subjects in `<prefix>: <description>` format. Use `init:` only for the repository's first commit. For all subsequent commits, use a prefix matching the change, such as `feat:`, `docs:`, `bugfix:`, `refactor:`, `remove:`, `test:`, `chore:`, `build:`, `ci:`, `perf:`, or `revert:`. Other prefixes are permitted when they clearly match the change.

## Python and Colab

Follow the course skills and naming rules for local Python files and Colab notebooks.

- Use the [python-code-notebook-manager](.agents/skills/python-code-notebook-manager/SKILL.md) skill to create or revise course Python scripts and matching Colab notebooks.
- Use the [capture-ipynb-code-block](.agents/skills/capture-ipynb-code-block/SKILL.md) skill to capture or export notebook code cells as PNG images.
- Name lesson notebooks and Python files `Lesson X - Name.ipynb` and `Lesson X - Name.py`. Use `Lesson X-Y - Name` for lesson ranges, such as `Lesson 9-10 - Name.py`, and `HW X - Name` for homework, including ranges where applicable.
- When a lesson or homework item has both a notebook and Python file, keep identical basenames and identical Python code, with the `.py` file authoritative.
- Keep `requirements.txt` limited to direct third-party dependencies needed by course code and repository tools. Update it in the same change whenever those dependencies are added, removed, or need different version constraints.
- Confirm that no course code, notebook, or repository tool still needs a dependency before removing it from `requirements.txt`.

## Datasets

Organize datasets by whether they support lesson work or broader project development.

- Keep `Materials/Datasets/Lessons` for datasets directly referenced or linked through GitHub by lesson projects, and `Materials/Datasets/Main` for additional datasets used to extend or create projects.
- Use lowercase, hyphen-separated dataset basenames while preserving acronyms. Separate words rather than concatenating them, avoid spaces and underscores, and put dates at the end with hyphenated ranges where applicable, such as `body-performance` and `file-name-2022-2023`.

## Maintenance

Update `AGENTS.md` when project rules, directories, naming conventions, workflows, or other documented practices change.

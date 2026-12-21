# Agent Rules - Python-L4-AI-ML-Big-Data

This repository contains course code and datasets for the **Python for AI Machine Learning and Big Data (Level 4)** course.

## Git

Keep project guidance current and validate task changes.

- Update `AGENTS.md` when project rules, directories, naming conventions, workflows, or other documented practices change.
- Commit changes only when the user explicitly requests a commit. Commit on the current active working branch, or on `development` when the user explicitly specifies it. Sync changes to `main` only when the user explicitly requests syncing to `main`. Keep unrelated changes out of the commit.
- Write clear commit subjects in `<prefix>: <description>` format. Use `init:` only for the repository's first commit. For all subsequent commits, use a prefix matching the change, such as `feat:`, `docs:`, `bugfix:`, `refactor:`, `remove:`, `test:`, `chore:`, `build:`, `ci:`, `perf:`, or `revert:`. Other prefixes are permitted when they clearly match the change.

## Python, Colab, and Code

Use these names consistently for local Python files, Colab notebooks, and homework.

- Use the `python-code-notebook-creator` skill when needed to edit `.py` or `.ipynb` files.
- Name lesson notebooks and Python files `Lesson X - Name.ipynb` and `Lesson X - Name.py`. Use `Lesson X-Y - Name` for lesson ranges, such as `Lesson 9-10 - Name.py`, and `HW X - Name` for homework, including ranges where applicable.
- When a lesson or homework item has both a notebook and Python file, keep identical basenames and identical Python code, with the `.py` file authoritative. Store the `.py` file in a `Local` subfolder beside the notebooks.

```text
Code/
├── Local/
│   └── Lesson 1 - Name.py
└── Lesson 1 - Name.ipynb
```

## Datasets

Organize datasets by whether they support lesson work or broader project development.

- Keep `Datasets/Lessons` for datasets directly referenced or linked through GitHub by lesson projects, and `Datasets/Main` for additional datasets used to extend or create projects.
- Use lowercase, hyphen-separated dataset basenames while preserving acronyms. Separate words rather than concatenating them, avoid spaces and underscores, and put dates at the end with hyphenated ranges where applicable, such as `body-performance` and `file-name-2022-2023`.

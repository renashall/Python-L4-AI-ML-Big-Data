"""Generate a Colab notebook from a course Python script."""

import argparse
import ast
import io
import json
import re
import tempfile
import tokenize
from pathlib import Path


NOTEBOOK_DIRECTIVE = re.compile(r"#<(Title|Header [1-5]|Body|Cell [1-9][0-9]*)>(?:[ \t](.*))?")
DIRECTIVE_PREFIX = re.compile(r"#<(?:Title|Header|Body|Cell)\b")
COLAB_INSTALL = "# Colab install:"
COLAB_ONLY = "# Colab only:"
COLAB_REPLACE = "#<Colab Replace>"
COLAB_DIRECTIVE = re.compile("|".join(map(re.escape, (COLAB_INSTALL, COLAB_ONLY, COLAB_REPLACE))))
INSTALL_TAG = "colab-install"
SCRIPT_MARKDOWN_TAG = "script-markdown"


def parse_script(source):
    with tokenize.open(source) as stream:
        script = stream.read()
    compile(script, str(source), "exec")
    lines = script.split("\n")
    # Recognize structural comments without splitting on text inside strings.
    comments = {
        token.start[0]: token
        for token in tokenize.generate_tokens(io.StringIO(script).readline)
        if token.type == tokenize.COMMENT
        and not lines[token.start[0] - 1][:token.start[1]].strip()
    }
    install = []
    sections = []
    python_cells = []
    replace_indent = None
    for number, line in enumerate(lines, start=1):
        comment = comments.get(number)
        marker = NOTEBOOK_DIRECTIVE.fullmatch(line) if comment else None
        directive = COLAB_DIRECTIVE.match(comment.string) if comment else None
        in_code = bool(sections and sections[-1][0] == "code")
        if replace_indent is not None:
            if comment or not line.strip() or line[:len(line) - len(line.lstrip())] != replace_indent:
                raise ValueError(f"line {number}: expected the local code line to replace at the same indentation")
            replace_indent = None
        elif marker:
            kind, content = marker.groups()
            if kind.startswith("Cell "):
                expected = len(python_cells) + 1
                if kind != f"Cell {expected}":
                    raise ValueError(f"line {number}: expected Cell {expected}, found {kind}")
                sections.append(("code", []))
                python_cells.append([])
            else:
                if not sections or in_code:
                    sections.append(("markdown", []))
                append_markdown(sections[-1][1], kind, content, number)
        elif comment and (DIRECTIVE_PREFIX.match(line) or line.startswith("# %% Cell")):
            raise ValueError(f"line {number}: expected a valid notebook directive such as '#<Cell 1>'")
        elif directive:
            prefix = directive.group()
            payload = comment.string[directive.end():]
            code = payload[1:]
            if not payload.startswith(" ") or not code.strip():
                raise ValueError(f"line {number}: add code after the Colab directive")
            indent = line[:comment.start[1]]
            if prefix == COLAB_INSTALL:
                if python_cells or indent or not code.startswith(("%pip install ", "!pip install ")):
                    raise ValueError(f"line {number}: put Colab pip installs before Cell 1")
                install.append(code)
            elif not in_code or len(python_cells) < 2:
                raise ValueError(f"line {number}: put Colab setup after Cell 1")
            else:
                sections[-1][1].append(indent + code)
                python_cells[-1].append(indent + ("pass" if code.startswith(("%", "!")) else code))
                if prefix == COLAB_REPLACE:
                    replace_indent = indent
        elif in_code:
            sections[-1][1].append(line)
            python_cells[-1].append(line)
        elif line.strip() and not comment:
            raise ValueError(f"line {number}: start a '#<Cell N>' section before adding Python code")

    if replace_indent is not None:
        raise ValueError("expected the local code line after the Colab replace directive")
    if not python_cells:
        raise ValueError("no '#<Cell N>' markers found")
    code_sections = (lines for kind, lines in sections if kind == "code")
    for index, (cell, python_lines) in enumerate(zip(code_sections, python_cells), start=1):
        while cell and not cell[-1].strip():
            cell.pop()
        if not any(line.strip() for line in cell):
            raise ValueError(f"Cell {index} is empty")
        try:
            tree = ast.parse("\n".join(python_lines))
        except SyntaxError as error:
            raise ValueError(f"Cell {index}, line {error.lineno}: {error.msg}") from error
        imports = (ast.Import, ast.ImportFrom)
        if any(isinstance(node, imports) for node in ast.walk(tree)):
            if index != 1 or any(not isinstance(node, imports) for node in tree.body):
                raise ValueError("Python imports must be in an import-only Cell 1")
    return sections, install


def append_markdown(lines, kind, content, number):
    if kind == "Body":
        if lines and re.match(r"#{1,6} ", lines[-1]):
            lines.append("")
        lines.append(content or "")
        return

    if not content or not content.strip():
        raise ValueError(f"line {number}: add text after '#<{kind}>'")
    level = 1 if kind == "Title" else int(kind.split()[1]) + 1
    lines.append(f"{'#' * level} {content}")


def source_lines(text):
    return text.splitlines(keepends=True)


def code_cell(lines, previous):
    return {
        **previous,
        "cell_type": "code",
        "execution_count": None,
        "metadata": previous.get("metadata", {}),
        "outputs": [],
        "source": source_lines("\n".join(lines)),
    }


def with_tag(cell, tag):
    metadata = cell.get("metadata", {})
    tags = metadata.get("tags", [])
    return {**metadata, "tags": tags if tag in tags else [*tags, tag]}


def build_notebook(sections, install, previous):
    old_code = []
    old_markdown = {}
    other_cells = [[]]
    old_install = {}
    opening_kind, opening_lines = sections[0]
    has_source_title = opening_kind == "markdown" and opening_lines[0].startswith("# ")
    for index, cell in enumerate(previous["cells"]):
        tags = cell["metadata"].get("tags", [])
        if cell["cell_type"] == "markdown":
            # The old converter emitted an untagged opening cell with two headings.
            legacy_intro = index == 0 and has_source_title and re.match(
                r"# [^\n]+\n## [^\n]+(?:\n|$)", "".join(cell["source"])
            )
            if SCRIPT_MARKDOWN_TAG in tags or legacy_intro:
                old_markdown[len(old_code)] = cell
            else:
                other_cells[-1].append(cell)
        elif cell["cell_type"] != "code":
            other_cells[-1].append(cell)
        elif INSTALL_TAG in tags:
            old_install = cell
        elif not old_code and "".join(cell["source"]).lstrip().startswith(("%pip install ", "!pip install ")):
            if not install:
                raise ValueError("move the notebook's package installs to '# Colab install:' comments in the script")
            old_install = cell
        else:
            old_code.append(cell)
            other_cells.append([])

    generated = []
    code_index = 0
    for kind, lines in sections:
        if kind == "markdown":
            prior = old_markdown.get(code_index, {})
            generated.append({
                **prior,
                "cell_type": "markdown",
                "metadata": with_tag(prior, SCRIPT_MARKDOWN_TAG),
                "source": source_lines("\n".join(lines)),
            })
            continue

        if code_index == 0 and install:
            cell = code_cell(install, old_install)
            cell["metadata"] = with_tag(cell, INSTALL_TAG)
            generated.append(cell)
        # Preserve notebook-authored cells beside their original numbered code.
        if code_index < len(old_code) or (code_index == 0 and not old_code):
            generated.extend(other_cells[code_index])
        prior = old_code[code_index] if code_index < len(old_code) else {}
        generated.append(code_cell(lines, prior))
        code_index += 1
    if old_code:
        for group in other_cells[min(code_index, len(old_code)):]:
            generated.extend(group)

    if previous["nbformat_minor"] >= 5:
        used_ids = {cell["id"] for cell in generated if "id" in cell}
        next_id = 1
        for cell in generated:
            if "id" not in cell:
                while f"generated-{next_id}" in used_ids:
                    next_id += 1
                cell["id"] = f"generated-{next_id}"
                next_id += 1
    return {**previous, "cells": generated}


def read_notebook(path):
    if path.is_file():
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if data.get("nbformat") != 4:
            raise ValueError("the existing notebook must use nbformat 4")
        return data
    return {
        "cells": [],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 0,
    }


def write_notebook(path, content):
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as stream:
            temp_path = Path(stream.name)
            stream.write(content)
        temp_path.replace(path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Python script with '#<Cell N>' sections and Markdown directives")
    parser.add_argument("--output", type=Path, help="Notebook path (default: beside Local/ or beside the script)")
    parser.add_argument("--check", action="store_true", help="Exit with status 1 if the notebook is missing or stale")
    args = parser.parse_args()

    source = args.source
    folder = source.parent.parent if source.parent.name == "Local" else source.parent
    output = args.output or folder / source.with_suffix(".ipynb").name
    if source.suffix != ".py" or output.suffix != ".ipynb" or source.resolve() == output.resolve():
        parser.error("use a .py source and a distinct .ipynb destination")

    try:
        notebook = build_notebook(*parse_script(source), read_notebook(output))
        content = (json.dumps(notebook, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
        if output.is_file() and output.read_bytes() == content:
            print(f"Up to date: {output}")
            return 0
        if args.check:
            parser.exit(1, f"Notebook missing or stale: {output}\n")
        write_notebook(output, content)
    except (OSError, SyntaxError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.exit(2, f"Conversion failed for {source}: {error}\n")
    print(f"Wrote: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

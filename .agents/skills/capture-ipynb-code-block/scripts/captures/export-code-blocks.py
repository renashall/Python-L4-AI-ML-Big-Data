"""Render notebook source cells as PNG images without running them."""

import argparse
import ast
from itertools import accumulate
import json
from math import ceil
import os
from pathlib import Path
import re
from shutil import rmtree
import tempfile
import unicodedata

from PIL import Image, ImageColor, ImageDraw, ImageFont, PngImagePlugin
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.lexers.python import PythonLexer
from pygments.style import Style
from pygments.styles.default import DefaultStyle
from pygments.styles.native import NativeStyle
from pygments.token import Token, string_to_tokentype
from pygments.util import ClassNotFound

from python_semantics import semantic_spans


REPO_ROOT = Path(__file__).resolve().parents[5]
EXPORT_DIRECTORY = Path(".exports", "code-block-captures")
SOURCE_KEY = "source-notebook"
CAPTURE_NAME = re.compile(r"code-block-[1-9][0-9]*\.png")
FONT_STYLES = ((False, False), (True, False), (False, True), (True, True))
DEFAULT_THEME = "dark"
PYTHON_PALETTE = Path(__file__).resolve().with_name("python-colors.json")
PYTHON_VARIABLE = Token.Name.Variable.PythonCapture
PYTHON_KEYWORD_ARGUMENT = Token.Name.Variable.PythonKeywordArgument
PYTHON_CLASS = Token.Name.Class.PythonCapture
SEMANTIC_STYLES = {
    "class": PYTHON_CLASS,
    "type": PYTHON_CLASS,
    "function": Token.Name.Function,
    "method": Token.Name.Function,
    "namespace": Token.Name.Function,
    "parameter": PYTHON_VARIABLE,
    "property": PYTHON_VARIABLE,
    "variable": PYTHON_VARIABLE,
}


class LightCaptureStyle(DefaultStyle):
    background_color = "#f6f8fa"
    styles = {
        **DefaultStyle.styles,
        Token: "#24292f",
    }


THEMES = {"dark": NativeStyle, "light": LightCaptureStyle}


def opaque_color(color, background):
    """Composite VS Code's #RRGGBBAA colors for the RGB captures."""
    red, green, blue, alpha = ImageColor.getcolor(color, "RGBA")
    channels = (red, green, blue)
    blended = [round((fg * alpha + bg * (255 - alpha)) / 255)
               for fg, bg in zip(channels, background)]
    return "#{:02x}{:02x}{:02x}".format(*blended)


def load_python_style(theme):
    try:
        palette = json.loads(PYTHON_PALETTE.read_text(encoding="utf-8"))[theme]
        background = ImageColor.getrgb(palette["background"])
        if len(background) != 3:
            raise ValueError("background must be opaque")
        styles = {}
        for name, spec in palette["tokens"].items():
            parts = [opaque_color(part, background) if part.startswith("#") else part
                     for part in spec.split()]
            styles[string_to_tokentype(name)] = " ".join(parts)
        if Token not in styles or not styles[Token].startswith("#"):
            raise ValueError("Token must define the default foreground color")
        return type("PythonCaptureStyle", (Style,), {
            "background_color": palette["background"],
            "styles": styles,
        })
    except (AttributeError, AssertionError, KeyError, TypeError, ValueError) as error:
        raise ValueError(f"Invalid {theme} palette in {PYTHON_PALETTE.name}: {error}") from error


def notebook_paths(root, inputs):
    """Collect unique notebooks from file and recursive directory arguments."""
    notebooks = {}
    for path in inputs:
        if path.is_file() and path.suffix.lower() == ".ipynb":
            matches = [path]
        elif path.is_dir():
            matches = []
            for folder, subdirs, names in os.walk(path):
                subdirs[:] = sorted(name for name in subdirs if not name.startswith("."))
                matches.extend(
                    Path(folder, name) for name in sorted(names)
                    if not name.startswith(".") and name.lower().endswith(".ipynb")
                )
        else:
            raise ValueError(f"Expected an .ipynb file or directory: {path}")

        for match in matches:
            notebook = match.resolve().relative_to(root)
            slug = re.sub(r"[\W_]+", "-", unicodedata.normalize("NFC", notebook.stem).lower())
            slug = slug.strip("-")
            if not slug or re.fullmatch(r"con|prn|aux|nul|com[0-9]|lpt[0-9]", slug):
                raise ValueError(f"Cannot use {notebook.name} as a capture folder name")
            previous = notebooks.setdefault(slug, notebook)
            if previous != notebook:
                raise ValueError(f"Both {previous} and {notebook} map to {slug}")

    if not notebooks:
        raise ValueError("No .ipynb files found in the specified paths")
    return notebooks


def read_notebook(notebook):
    data = json.loads(notebook.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("cells"), list):
        raise ValueError(f"Expected a notebook with a top-level cells list: {notebook}")

    sources = []
    for index, cell in enumerate(data["cells"], 1):
        if not isinstance(cell, dict):
            raise ValueError(f"Invalid cell {index} in {notebook}")
        if cell.get("cell_type") != "code":
            continue
        source = cell.get("source", "")
        if isinstance(source, list) and all(isinstance(line, str) for line in source):
            source = "".join(source)
        if not isinstance(source, str):
            raise ValueError(f"Invalid source for cell {index} in {notebook}")
        sources.append(source)
    metadata = data.get("metadata")
    language = "python"
    if isinstance(metadata, dict):
        for section, key in (("language_info", "name"), ("kernelspec", "language")):
            fields = metadata.get(section)
            if isinstance(fields, dict) and isinstance(fields.get(key), str) and fields[key]:
                language = fields[key]
                break
    try:
        lexer = get_lexer_by_name(language)
    except ClassNotFound:
        lexer = TextLexer()
    return sources, lexer


def load_fonts():
    # Face order is regular, bold, italic, and bold italic.
    families = (
        [(name, 0) for name in ("consola.ttf", "consolab.ttf", "consolai.ttf", "consolaz.ttf")],
        [(f"DejaVuSansMono{suffix}.ttf", 0) for suffix in ("", "-Bold", "-Oblique", "-BoldOblique")],
        [("/System/Library/Fonts/Menlo.ttc", index) for index in range(4)],
        [(f"LiberationMono-{face}.ttf", 0) for face in ("Regular", "Bold", "Italic", "BoldItalic")],
    )
    for family in families:
        try:
            return {
                style: ImageFont.truetype(name, size=24, index=index)
                for style, (name, index) in zip(FONT_STYLES, family)
            }
        except OSError:
            continue
    return dict.fromkeys(FONT_STYLES, ImageFont.load_default(size=24))


def keyword_argument_positions(source):
    """Return character offsets for the names in keyword arguments."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError, RecursionError):
        return set()

    lines = source.split("\n")
    line_starts = list(accumulate((len(line) + 1 for line in lines), initial=0))
    positions = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.keyword) and node.arg is not None:
            line = node.lineno - 1
            # Python reports byte columns while Pygments reports character offsets.
            prefix = lines[line].encode("utf-8")[:node.col_offset].decode("utf-8")
            positions.add(line_starts[line] + len(prefix))
    return positions


def cell_tokens(source, lexer, semantics):
    """Overlay semantic names on the syntax tokens used to render a cell."""
    tokens = lexer.get_tokens_unprocessed(source)
    if not isinstance(lexer, PythonLexer):
        yield from tokens
        return

    keyword_arguments = keyword_argument_positions(source)
    for position, token, value in tokens:
        if token in (Token.Operator, Token.Name.Namespace) and value == ".":
            token = Token.Punctuation
        elif token is Token.Punctuation and value in ("(", ")", "[", "]"):
            token = Token.Operator
        elif token in Token.Name and value.isidentifier():
            if position in keyword_arguments:
                token = PYTHON_KEYWORD_ARGUMENT
            else:
                spelling, kind = semantics.get(position, ("", ""))
                token = SEMANTIC_STYLES.get(kind, Token) if spelling == value else Token
        yield position, token, value


def render_cell(source, lexer, semantics, fonts, syntax_style, path, metadata):
    runs = []
    line_number = x = 0
    left = right = 0
    top, bottom = -24, 6

    # Lex the entire cell so multiline strings preserve their highlighting.
    for _, token, value in cell_tokens(source, lexer, semantics):
        while not syntax_style.styles_token(token):
            token = token.parent
        style = syntax_style.style_for_token(token)
        font = fonts[style["bold"], style["italic"]]
        color = f"#{style['color']}"
        for offset, text in enumerate(value.split("\n")):
            if offset:
                line_number += 1
                x = 0
            if text:
                x_min, y_min, x_max, y_max = font.getbbox(text, anchor="ls")
                left, right = min(left, x + x_min), max(right, x + x_max)
                top, bottom = min(top, y_min), max(bottom, y_max)
                runs.append((x, line_number, text, font, color))
                x += font.getlength(text)

    padding = 24
    width = max(280, ceil(right - left) + 2 * padding)
    line_height = max(34, bottom - top + 6)
    height = (line_number + 1) * line_height + 2 * padding

    with Image.new("RGB", (width, height), syntax_style.background_color) as image:
        draw = ImageDraw.Draw(image)
        for x, line, text, font, color in runs:
            position = padding + x - left, padding - top + line * line_height
            draw.text(position, text, font=font, fill=color, anchor="ls")
        image.save(path, pnginfo=metadata)


def check_destination(destination, notebook):
    """Allow refreshes of captures owned by the same source notebook."""
    if destination.resolve() != destination:
        raise ValueError(f"Capture directory redirects to another location: {destination}")
    if not destination.exists():
        return

    for path in destination.iterdir():
        if path.resolve() != path or not path.is_file() or not CAPTURE_NAME.fullmatch(path.name):
            raise ValueError(f"Capture directory contains an unrelated entry: {path}")
        with Image.open(path) as image:
            previous = image.info.get(SOURCE_KEY)
            if image.format != "PNG" or previous != notebook:
                raise ValueError(f"{destination.name} already contains captures from {previous or 'an unknown source'}")


def write_captures(destination, notebook, sources, lexer, spans, fonts, syntax_style, temporary_root):
    staging = Path(tempfile.mkdtemp(prefix="notebook-captures-", dir=temporary_root))
    new = staging / "new"
    previous = staging / "previous"
    try:
        new.mkdir()
        metadata = PngImagePlugin.PngInfo()
        metadata.add_itxt(SOURCE_KEY, notebook)
        for number, (source, semantics) in enumerate(zip(sources, spans, strict=True), 1):
            render_cell(source, lexer, semantics, fonts, syntax_style, new / f"code-block-{number}.png", metadata)

        if destination.exists():
            destination.rename(previous)
        try:
            new.rename(destination)
        except OSError:
            if previous.exists():
                previous.rename(destination)
            raise
        if previous.exists():
            rmtree(previous)
    finally:
        # Preserve the old captures if restoring them failed.
        if not previous.exists():
            rmtree(staging)


def export(root, inputs, theme=DEFAULT_THEME):
    notebooks = notebook_paths(root, inputs)
    contents = {slug: read_notebook(root / notebook) for slug, notebook in notebooks.items()}
    python_style = load_python_style(theme) if any(
        isinstance(lexer, PythonLexer) for _, lexer in contents.values()
    ) else None
    output = root / EXPORT_DIRECTORY
    temporary_root = root / ".temp"
    for directory in (output, temporary_root):
        if directory.resolve() != directory:
            raise ValueError(f"Directory redirects to another location: {directory}")

    # Keep concurrent runs from claiming or replacing the same capture folder.
    temporary_root.mkdir(exist_ok=True)
    lock = temporary_root / f"{EXPORT_DIRECTORY.name}.lock"
    lock.mkdir()
    try:
        for slug, notebook in notebooks.items():
            check_destination(output / slug, notebook.as_posix())
        output.mkdir(parents=True, exist_ok=True)
        fonts = load_fonts()
        for slug, notebook in notebooks.items():
            destination = output / slug
            sources, lexer = contents[slug]
            sources = [
                source.replace("\r\n", "\n").replace("\r", "\n").removesuffix("\n").expandtabs(4)
                for source in sources
            ]
            if isinstance(lexer, PythonLexer):
                syntax_style = python_style
                spans = semantic_spans(root, root / notebook, sources)
            else:
                syntax_style = THEMES[theme]
                spans = [{} for _ in sources]
            write_captures(
                destination, notebook.as_posix(), sources, lexer, spans, fonts, syntax_style, temporary_root
            )
            print(f"{len(sources)} PNG(s) -> {destination}")
    finally:
        lock.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path, help="Notebook files or directories to scan")
    parser.add_argument("--theme", choices=THEMES, default=DEFAULT_THEME,
                        help="Color theme for the captures (default: %(default)s)")
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT, help="Repository root for the export")
    args = parser.parse_args()
    try:
        export(args.repo_root.resolve(), args.paths, args.theme)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()

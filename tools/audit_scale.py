"""Reproducibly inventory first-party code/test/script files and effective lines."""

from __future__ import annotations

import argparse
import ast
import io
import tokenize
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MIN_EFFECTIVE_LINES = 101
MIN_FILES = 1001
SOURCE_SUFFIXES = {
    ".py", ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".css", ".html",
    ".sql", ".ps1", ".sh", ".java", ".cs", ".go", ".rs", ".php",
}
EXCLUDED_DIRECTORY_NAMES = {
    ".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", "dist", "build", "target", "coverage",
    "vendor", "generated", "gen", "site-packages",
}
GENERATED_MARKERS = (".min.", ".generated.", ".g.")


@dataclass(frozen=True)
class AuditRow:
    """One measured source file and its classification against the line limit."""

    path: str
    effective_lines: int
    classification: str


def python_effective_lines(source: str) -> int:
    """Count Python lines with executable tokens, excluding comments/docstrings."""
    syntax = ast.parse(source)
    docstrings: set[tuple[int, int]] = set()
    for node in ast.walk(syntax):
        body = getattr(node, "body", None)
        if not isinstance(body, list) or not body:
            continue
        first = body[0]
        if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
            docstrings.add((first.value.lineno, getattr(first.value, "end_lineno", first.value.lineno)))
    executable_lines: set[int] = set()
    ignored = {
        tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT,
        tokenize.DEDENT, tokenize.ENCODING, tokenize.ENDMARKER,
    }
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    for token in tokens:
        if token.type in ignored:
            continue
        start_line = token.start[0]
        end_line = token.end[0]
        if token.type == tokenize.STRING and any(start <= start_line and end_line <= end for start, end in docstrings):
            continue
        for line_number in range(start_line, end_line + 1):
            executable_lines.add(line_number)
    return len(executable_lines)


def strip_non_code(text: str, suffix: str) -> str:
    """Remove language comments while preserving strings and line boundaries."""
    output: list[str] = []
    index = 0
    quote: str | None = None
    escaped = False
    block_close: str | None = None
    line_comment = False
    html = suffix == ".html"
    hash_comments = suffix in {".ps1", ".sh"}
    sql_comments = suffix == ".sql"
    slash_comments = suffix in {".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".java", ".css", ".go", ".rs", ".php"}
    while index < len(text):
        character = text[index]
        following = text[index + 1] if index + 1 < len(text) else ""
        if line_comment:
            if character == "\n":
                output.append("\n")
                line_comment = False
            else:
                output.append(" " if character != "\r" else "\r")
            index += 1
            continue
        if block_close:
            if text.startswith(block_close, index):
                output.extend(" " * len(block_close))
                index += len(block_close)
                block_close = None
                continue
            output.append("\n" if character == "\n" else " ")
            index += 1
            continue
        if quote:
            output.append(character)
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == quote:
                quote = None
            index += 1
            continue
        if character in {"'", '"', "`"}:
            quote = character
            output.append(character)
            index += 1
            continue
        if html and text.startswith("<!--", index):
            block_close = "-->"
            output.extend(" " * 4)
            index += 4
            continue
        if character == "/" and following == "*":
            block_close = "*/"
            output.extend("  ")
            index += 2
            continue
        if slash_comments and character == "/" and following == "/":
            line_comment = True
            output.extend("  ")
            index += 2
            continue
        if hash_comments and character == "#":
            line_comment = True
            output.append(" ")
            index += 1
            continue
        if sql_comments and character == "-" and following == "-":
            line_comment = True
            output.extend("  ")
            index += 2
            continue
        output.append(character)
        index += 1
    return "".join(output)


def effective_line_count(path: Path) -> int:
    """Measure nonblank source lines after removing comment-only content."""
    source = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".py":
        return python_effective_lines(source)
    code = strip_non_code(source, path.suffix.lower())
    return sum(1 for line in code.splitlines() if line.strip())


def should_skip(path: Path) -> bool:
    """Exclude generated, minified, vendored, and cached paths by explicit rule."""
    if any(part.lower() in EXCLUDED_DIRECTORY_NAMES for part in path.parts):
        return True
    normalized = path.name.lower()
    return any(marker in normalized for marker in GENERATED_MARKERS) or normalized.endswith(".min.js")


def source_files(root: Path = PROJECT_ROOT) -> Iterable[Path]:
    """Yield only first-party code, tests, and scripts under this project root."""
    for candidate in sorted(root.rglob("*")):
        if not candidate.is_file() or candidate.suffix.lower() not in SOURCE_SUFFIXES:
            continue
        if should_skip(candidate.relative_to(root)):
            continue
        yield candidate


def audit(root: Path = PROJECT_ROOT) -> list[AuditRow]:
    """Classify every in-scope file by the effective-line and scale thresholds."""
    rows: list[AuditRow] = []
    for path in source_files(root):
        count = effective_line_count(path)
        classification = "COUNTED" if count >= MIN_EFFECTIVE_LINES else "BELOW_101"
        rows.append(AuditRow(path.relative_to(root).as_posix(), count, classification))
    return rows


def summary(rows: list[AuditRow]) -> tuple[int, int, int]:
    """Return total files, files meeting the line floor, and the shortfall count."""
    counted = sum(row.classification == "COUNTED" for row in rows)
    return len(rows), counted, len(rows) - counted


def effective_line_total(rows: list[AuditRow]) -> int:
    """Return the total measured effective lines across every in-scope file."""
    return sum(row.effective_lines for row in rows)


def render(rows: list[AuditRow]) -> str:
    """Render the exact per-file audit as a stable UTF-8 TSV document."""
    lines = ["path\teffective_code_lines\tclassification"]
    lines.extend(f"{row.path}\t{row.effective_lines}\t{row.classification}" for row in rows)
    total, counted, below = summary(rows)
    lines.append(f"TOTAL\t{total}\tIN_SCOPE")
    lines.append(f"TOTAL_EFFECTIVE_LINES\t{effective_line_total(rows)}\tALL_IN_SCOPE_FILES")
    lines.append(f"MEETS_101_LINES\t{counted}\tCOUNTED_TOWARD_1001")
    lines.append(f"BELOW_101_LINES\t{below}\tNOT_COUNTED")
    return "\n".join(lines) + "\n"


def write_audit(destination: Path, content: str) -> None:
    """Write the generated audit only to the caller-selected workspace path."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content, encoding="utf-8", newline="\n")


def parse_arguments() -> argparse.Namespace:
    """Keep CLI choices narrow and deterministic for repeatable audits."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=PROJECT_ROOT, help="Project root to inspect")
    parser.add_argument("--output", type=Path, help="Write the TSV inventory to this path")
    parser.add_argument("--strict", action="store_true", help="Exit nonzero unless both requested scale limits pass")
    return parser.parse_args()


def main() -> int:
    """Print exact counts and list both qualifying files and underfilled files."""
    arguments = parse_arguments()
    root = arguments.root.resolve()
    rows = audit(root)
    total, counted, below = summary(rows)
    effective_lines = effective_line_total(rows)
    content = render(rows)
    if arguments.output:
        output = arguments.output if arguments.output.is_absolute() else root / arguments.output
        write_audit(output, content)
    print(f"scope={root}")
    print(f"source_test_script_files={total}")
    print(f"effective_code_lines_total={effective_lines}")
    print(f"files_with_at_least_{MIN_EFFECTIVE_LINES}_effective_lines={counted}")
    print(f"files_below_{MIN_EFFECTIVE_LINES}_effective_lines={below}")
    print(f"file_target={MIN_FILES}; file_target_met={counted >= MIN_FILES}")
    print("path\teffective_code_lines\tclassification")
    for row in rows:
        print(f"{row.path}\t{row.effective_lines}\t{row.classification}")
    if arguments.output:
        print(f"audit_output={output}")
    if arguments.strict and (counted < MIN_FILES or below > 0):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

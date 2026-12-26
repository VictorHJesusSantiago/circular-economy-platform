"""Tests that the scale audit counts executable lines and excludes build artifacts."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.audit_scale import (
    AuditRow,
    audit,
    effective_line_count,
    effective_line_total,
    python_effective_lines,
    render,
    source_files,
    strip_non_code,
    summary,
)


class ScaleAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, relative, content):
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    def test_python_count_excludes_blank_comment_and_docstring_lines(self):
        source = '''"""Module documentation.\nSecond documentation line.\n"""\n# module note\n\ndef measured():\n    """Function documentation.\n    A second line.\n    """\n    value = 2  # inline note\n    return value\n'''
        self.assertEqual(python_effective_lines(source), 3)

    def test_python_multiline_expressions_count_each_code_line(self):
        source = """values = [\n    1,\n    2,\n]\nresult = sum(values)\n"""
        self.assertEqual(python_effective_lines(source), 5)

    def test_python_syntax_errors_are_not_silently_counted(self):
        with self.assertRaises(SyntaxError):
            python_effective_lines("def broken(:\n    pass\n")

    def test_javascript_comment_markers_inside_strings_are_preserved(self):
        source = """const source = "https://example.test/a"; // request URL\nconst pattern = /\\/\\*/;\n/* removed\ncomment */\nrun(source);\n"""
        stripped = strip_non_code(source, ".js")
        self.assertIn("https://example.test/a", stripped)
        self.assertIn("request URL", source)
        self.assertNotIn("removed", stripped)
        self.assertEqual(sum(bool(line.strip()) for line in stripped.splitlines()), 3)

    def test_html_comments_and_css_comments_are_excluded(self):
        html = """<main>\n<!-- private note\ncontinued -->\n<section>Text</section>\n</main>\n"""
        css = """.card {\n  display: grid; /* two columns */\n  gap: 1rem;\n}\n"""
        self.assertEqual(sum(bool(line.strip()) for line in strip_non_code(html, ".html").splitlines()), 3)
        self.assertEqual(sum(bool(line.strip()) for line in strip_non_code(css, ".css").splitlines()), 4)

    def test_shell_and_sql_comment_rules_are_language_specific(self):
        shell = """#!/bin/sh\nvalue='literal # stays' # explanation\nprintf '%s' "$value"\n"""
        sql = """SELECT '-- value'; -- comment\nSELECT 2;\n"""
        shell_lines = strip_non_code(shell, ".sh").splitlines()
        sql_lines = strip_non_code(sql, ".sql").splitlines()
        self.assertIn("literal # stays", shell_lines[1])
        self.assertNotIn("explanation", shell_lines[1])
        self.assertIn("'-- value'", sql_lines[0])
        self.assertNotIn("comment", sql_lines[0])

    def test_effective_line_count_reads_utf8_and_uses_extension_rules(self):
        file = self.write("nested/source.js", "const one = 1;\n// comment\nconst two = 2;\n")
        self.assertEqual(effective_line_count(file), 2)
        unicode_file = self.write("unicode.css", ".folha {\n  content: 'ação';\n}\n")
        self.assertEqual(effective_line_count(unicode_file), 3)

    def test_source_discovery_skips_vendor_cache_and_generated_paths(self):
        keep = self.write("src/feature.py", "value = 1\n")
        self.write("node_modules/package/index.js", "run();\n")
        self.write("__pycache__/feature.py", "run();\n")
        self.write("src/model.generated.js", "run();\n")
        self.write("src/bundle.min.js", "run();\n")
        files = list(source_files(self.root))
        self.assertEqual(files, [keep])

    def test_audit_labels_short_and_qualified_files_from_actual_counts(self):
        long_source = "\n".join(f"value_{index} = {index}" for index in range(105))
        self.write("src/long.py", long_source)
        short_source = "\n".join(f"item_{index} = {index}" for index in range(12))
        self.write("tests/short_test.py", short_source)
        rows = audit(self.root)
        self.assertEqual(len(rows), 2)
        mapping = {row.path: row for row in rows}
        self.assertEqual(mapping["src/long.py"].effective_lines, 105)
        self.assertEqual(mapping["src/long.py"].classification, "COUNTED")
        self.assertEqual(mapping["tests/short_test.py"].classification, "BELOW_101")
        self.assertEqual(summary(rows), (2, 1, 1))

    def test_rendered_inventory_is_stable_and_lists_both_classes(self):
        rows = [AuditRow("src/a.py", 101, "COUNTED"), AuditRow("tests/b.py", 100, "BELOW_101")]
        output = render(rows)
        self.assertIn("src/a.py\t101\tCOUNTED", output)
        self.assertIn("tests/b.py\t100\tBELOW_101", output)
        self.assertIn("MEETS_101_LINES\t1", output)
        self.assertIn("BELOW_101_LINES\t1", output)
        self.assertIn("TOTAL_EFFECTIVE_LINES\t201", output)
        self.assertTrue(output.endswith("\n"))

    def test_effective_line_total_sums_measured_rows_exactly(self):
        rows = [AuditRow("src/a.py", 101, "COUNTED"), AuditRow("tests/b.py", 100, "BELOW_101")]
        self.assertEqual(effective_line_total(rows), 201)

    def test_audit_is_repeatable_when_workspace_tree_is_unchanged(self):
        self.write("src/repro.py", "answer = 42\n")
        first = render(audit(self.root))
        second = render(audit(self.root))
        self.assertEqual(first, second)

    def test_tsv_and_database_files_are_not_mistaken_for_source(self):
        self.write("reports/prior.tsv", "path\tcount\n")
        self.write("data/sample.sqlite3", "not really a database")
        self.write("docs/overview.md", "# Architecture\n")
        self.assertEqual(list(source_files(self.root)), [])

    def test_javascript_template_and_quote_escapes_do_not_open_false_comments(self):
        source = """const one = `https://host.test/path`;\nconst two = 'escaped \\\' // still string';\nconsume(one, two);\n"""
        stripped = strip_non_code(source, ".js")
        self.assertIn("https://host.test/path", stripped)
        self.assertIn("// still string", stripped)
        self.assertEqual(sum(bool(line.strip()) for line in stripped.splitlines()), 3)

    def test_comment_only_files_have_zero_effective_lines(self):
        js_file = self.write("comments.js", "// one\n/* two\n three */\n\n")
        py_file = self.write("comments.py", "# one\n# two\n\n")
        self.assertEqual(effective_line_count(js_file), 0)
        self.assertEqual(effective_line_count(py_file), 0)


if __name__ == "__main__":
    unittest.main()

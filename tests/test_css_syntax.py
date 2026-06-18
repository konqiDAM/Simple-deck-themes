"""Tests for CSS syntax validation across all theme CSS files."""
import glob
import os
import re
import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEME_DIRS = ["SynthwaveTheme", "CustomKeyboard"]


def all_css_files():
    """Return list of pytest params for every CSS file."""
    params = []
    for theme_dir in THEME_DIRS:
        theme_path = os.path.join(REPO_ROOT, theme_dir)
        for full_path in sorted(
            glob.glob(os.path.join(theme_path, "**", "*.css"), recursive=True)
        ):
            rel = os.path.relpath(full_path, REPO_ROOT)
            params.append(pytest.param(full_path, id=rel))
    return params


class TestCssBracketBalance:
    """Verify that curly braces are balanced in every CSS file."""

    @pytest.mark.parametrize("css_path", all_css_files())
    def test_balanced_braces(self, css_path):
        with open(css_path) as f:
            content = f.read()
        # Strip CSS comments
        content_no_comments = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
        opens = content_no_comments.count("{")
        closes = content_no_comments.count("}")
        assert opens == closes, (
            f"Unbalanced braces: {opens} '{{' vs {closes} '}}'"
        )


class TestCssNoSyntaxErrors:
    """Basic CSS syntax checks."""

    @pytest.mark.parametrize("css_path", all_css_files())
    def test_no_unclosed_strings(self, css_path):
        with open(css_path) as f:
            content = f.read()
        content_no_comments = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
        single_quotes = content_no_comments.count("'")
        double_quotes = content_no_comments.count('"')
        assert single_quotes % 2 == 0, f"Odd number of single quotes ({single_quotes})"
        assert double_quotes % 2 == 0, f"Odd number of double quotes ({double_quotes})"

    @pytest.mark.parametrize("css_path", all_css_files())
    def test_no_unclosed_comments(self, css_path):
        with open(css_path) as f:
            content = f.read()
        opens = len(re.findall(r"/\*", content))
        closes = len(re.findall(r"\*/", content))
        assert opens == closes, (
            f"Unclosed comments: {opens} '/*' vs {closes} '*/'"
        )

    @pytest.mark.parametrize("css_path", all_css_files())
    def test_no_unclosed_url_parens(self, css_path):
        with open(css_path) as f:
            content = f.read()
        content_no_comments = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
        urls = re.findall(r"url\(", content_no_comments)
        for _ in urls:
            assert re.search(r"url\([^)]*\)", content_no_comments), (
                "Found url( without matching closing parenthesis"
            )


class TestCssEncoding:
    """Verify CSS files are valid UTF-8."""

    @pytest.mark.parametrize("css_path", all_css_files())
    def test_valid_utf8(self, css_path):
        with open(css_path, "rb") as f:
            raw = f.read()
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError as e:
            pytest.fail(f"Invalid UTF-8 encoding: {e}")

    @pytest.mark.parametrize("css_path", all_css_files())
    def test_no_bom(self, css_path):
        with open(css_path, "rb") as f:
            raw = f.read(3)
        assert raw[:3] != b"\xef\xbb\xbf", "File contains UTF-8 BOM"

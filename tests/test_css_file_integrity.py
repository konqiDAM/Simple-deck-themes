"""Tests for CSS file reference integrity between theme.json and the filesystem."""
import json
import os
import glob
import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEME_DIRS = ["SynthwaveTheme", "CustomKeyboard"]


def load_theme(theme_dir):
    path = os.path.join(REPO_ROOT, theme_dir, "theme.json")
    with open(path) as f:
        return json.load(f)


def collect_referenced_css(theme_dir):
    """Collect all CSS file paths referenced in a theme.json."""
    data = load_theme(theme_dir)
    referenced = set()

    if "inject" in data:
        for css_file in data["inject"]:
            referenced.add(css_file)

    for patch in data["patches"].values():
        for css_map in patch["values"].values():
            for css_file in css_map:
                referenced.add(css_file)

    return referenced


def collect_actual_css(theme_dir):
    """Collect all CSS files on disk relative to the theme directory."""
    theme_path = os.path.join(REPO_ROOT, theme_dir)
    css_files = set()
    for full_path in glob.glob(os.path.join(theme_path, "**", "*.css"), recursive=True):
        rel = os.path.relpath(full_path, theme_path)
        css_files.add(rel)
    return css_files


class TestReferencedCssFilesExist:
    """Every CSS file referenced in theme.json must exist on disk."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_all_referenced_css_exist(self, theme_dir):
        referenced = collect_referenced_css(theme_dir)
        missing = []
        for css_file in sorted(referenced):
            full_path = os.path.join(REPO_ROOT, theme_dir, css_file)
            if not os.path.isfile(full_path):
                missing.append(css_file)
        assert not missing, (
            f"{theme_dir}: Referenced CSS files not found on disk:\n"
            + "\n".join(f"  - {f}" for f in missing)
        )


class TestReferencedCssFilesPerPatch:
    """Per-patch verification that each CSS file reference is valid."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_patch_css_references(self, theme_dir):
        data = load_theme(theme_dir)
        errors = []
        for patch_name, patch in data["patches"].items():
            for value_name, css_map in patch["values"].items():
                for css_file in css_map:
                    full_path = os.path.join(REPO_ROOT, theme_dir, css_file)
                    if not os.path.isfile(full_path):
                        errors.append(
                            f"  Patch '{patch_name}', value '{value_name}': "
                            f"'{css_file}' not found"
                        )
        assert not errors, (
            f"{theme_dir}: Broken CSS references:\n" + "\n".join(errors)
        )


class TestOrphanCssDetection:
    """Detect CSS files on disk that are not referenced in theme.json."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_no_orphan_css_files(self, theme_dir):
        referenced = collect_referenced_css(theme_dir)
        actual = collect_actual_css(theme_dir)
        orphans = sorted(actual - referenced)
        assert not orphans, (
            f"{theme_dir}: CSS files on disk not referenced in theme.json:\n"
            + "\n".join(f"  - {f}" for f in orphans)
        )


class TestNoDuplicateCssReferences:
    """Check for duplicate CSS references within a single patch value."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_no_duplicate_references(self, theme_dir):
        data = load_theme(theme_dir)
        duplicates = []
        for patch_name, patch in data["patches"].items():
            for value_name, css_map in patch["values"].items():
                files = list(css_map.keys())
                if len(files) != len(set(files)):
                    duplicates.append(
                        f"  Patch '{patch_name}', value '{value_name}': "
                        f"duplicate CSS references"
                    )
        assert not duplicates, (
            f"{theme_dir}: Duplicate CSS references:\n" + "\n".join(duplicates)
        )


class TestCssFilesAreNotEmpty:
    """Verify referenced CSS files are not empty."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_referenced_css_not_empty(self, theme_dir):
        referenced = collect_referenced_css(theme_dir)
        empty_files = []
        for css_file in sorted(referenced):
            full_path = os.path.join(REPO_ROOT, theme_dir, css_file)
            if os.path.isfile(full_path):
                size = os.path.getsize(full_path)
                if size == 0:
                    empty_files.append(css_file)
        assert not empty_files, (
            f"{theme_dir}: Empty CSS files:\n"
            + "\n".join(f"  - {f}" for f in empty_files)
        )

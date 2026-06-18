"""Tests for transparency CSS files — validate values match filenames and follow consistent patterns."""
import json
import os
import re
import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SYNTHWAVE_TRANSPARENCY_DIRS = {
    "transparencyPrimary": "--amountTransparency",
    "transparencySecondary": "--amountTransparencyAux",
    "transparencyAbsolute": "--keyboard-absolute-transparency",
}

CUSTOM_KEYBOARD_TRANSPARENCY_DIRS = {
    "transparencyPrimary": "--amountTransparency",
    "transparencySecondary": "--amountTransparencyAux",
    "transparencyAbsolute": "--keyboard-absolute-transparency",
    "transparencyBackground": "--background-keyboard-transparency",
}

EXPECTED_TRANSPARENCY_VALUES = ["0", "15", "30", "45", "60", "75", "80", "85", "90", "95", "100"]


def transparency_cases():
    """Return list of test cases for every transparency CSS file."""
    params = []
    for dirname, var_name in SYNTHWAVE_TRANSPARENCY_DIRS.items():
        for val in EXPECTED_TRANSPARENCY_VALUES:
            path = os.path.join(REPO_ROOT, "SynthwaveTheme", dirname, f"{val}.css")
            params.append(pytest.param(
                path, var_name, int(val),
                id=f"SynthwaveTheme/{dirname}/{val}.css"
            ))
    for dirname, var_name in CUSTOM_KEYBOARD_TRANSPARENCY_DIRS.items():
        for val in EXPECTED_TRANSPARENCY_VALUES:
            path = os.path.join(REPO_ROOT, "CustomKeyboard", dirname, f"{val}.css")
            params.append(pytest.param(
                path, var_name, int(val),
                id=f"CustomKeyboard/{dirname}/{val}.css"
            ))
    return params


class TestTransparencyFileExistence:
    """Verify all expected transparency CSS files exist."""

    @pytest.mark.parametrize("css_path,var_name,value", transparency_cases())
    def test_file_exists(self, css_path, var_name, value):
        assert os.path.isfile(css_path), f"Missing: {css_path}"


class TestTransparencyValues:
    """Verify transparency CSS files set the correct CSS variable to the correct value."""

    @pytest.mark.parametrize("css_path,var_name,value", transparency_cases())
    def test_sets_correct_variable(self, css_path, var_name, value):
        if not os.path.isfile(css_path):
            pytest.skip(f"File does not exist: {css_path}")
        with open(css_path) as f:
            content = f.read()
        assert var_name in content, (
            f"Expected CSS variable '{var_name}' not found in {css_path}"
        )

    @pytest.mark.parametrize("css_path,var_name,value", transparency_cases())
    def test_value_matches_filename(self, css_path, var_name, value):
        if not os.path.isfile(css_path):
            pytest.skip(f"File does not exist: {css_path}")
        with open(css_path) as f:
            content = f.read()
        expected_decimal = value / 100 if value > 0 else 0
        # Match pattern: var_name: <value>;
        pattern = re.escape(var_name) + r"\s*:\s*([^;]+)"
        match = re.search(pattern, content)
        assert match, f"Could not find '{var_name}: ...' in {css_path}"
        raw_value = match.group(1).strip()
        parsed = float(raw_value)
        assert abs(parsed - expected_decimal) < 0.001, (
            f"Value mismatch in {css_path}: expected {expected_decimal}, got {parsed}"
        )


class TestTransparencyConsistency:
    """Verify all transparency directories have the same set of files."""

    @pytest.mark.parametrize("theme_dir,dirs", [
        ("SynthwaveTheme", SYNTHWAVE_TRANSPARENCY_DIRS),
        ("CustomKeyboard", CUSTOM_KEYBOARD_TRANSPARENCY_DIRS),
    ])
    def test_all_dirs_have_same_file_set(self, theme_dir, dirs):
        file_sets = {}
        for dirname in dirs:
            dir_path = os.path.join(REPO_ROOT, theme_dir, dirname)
            if os.path.isdir(dir_path):
                files = sorted(f for f in os.listdir(dir_path) if f.endswith(".css"))
                file_sets[dirname] = files
        all_sets = list(file_sets.values())
        for i in range(1, len(all_sets)):
            assert all_sets[0] == all_sets[i], (
                f"Inconsistent file sets in {theme_dir}: "
                f"{list(file_sets.keys())[0]} has {all_sets[0]} "
                f"but {list(file_sets.keys())[i]} has {all_sets[i]}"
            )


class TestTransparencyJsonAlignment:
    """Verify theme.json slider entries align with the actual transparency CSS files."""

    @pytest.mark.parametrize("theme_dir,dirs", [
        ("SynthwaveTheme", SYNTHWAVE_TRANSPARENCY_DIRS),
        ("CustomKeyboard", CUSTOM_KEYBOARD_TRANSPARENCY_DIRS),
    ])
    def test_json_slider_values_match_files(self, theme_dir, dirs):
        theme_path = os.path.join(REPO_ROOT, theme_dir, "theme.json")
        with open(theme_path) as f:
            data = json.load(f)
        for patch_name, patch in data["patches"].items():
            if patch["type"] != "slider":
                continue
            # Check referenced CSS files belong to a transparency dir
            for value_name, css_map in patch["values"].items():
                for css_file in css_map:
                    parts = css_file.split("/")
                    if len(parts) == 2 and parts[0] in dirs:
                        dirname = parts[0]
                        filename = parts[1]
                        expected_file = f"{value_name}.css"
                        assert filename == expected_file, (
                            f"Patch '{patch_name}' value '{value_name}' "
                            f"references '{css_file}' but expected "
                            f"'{dirname}/{expected_file}'"
                        )

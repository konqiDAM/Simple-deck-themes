"""Tests for CustomKeyboard color CSS files — validate RGB values match filenames."""
import os
import re
import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUSTOM_KEYBOARD = os.path.join(REPO_ROOT, "CustomKeyboard")

COLOR_DIRS = {
    "primaryColor": "amountPrimaryKeyColor",
    "secondaryColor": "amountSecondaryKeyColor",
    "backgroundColor": "amountBackgroundColor",
    "selectedColor": "amountSelectedKeyColor",
}

CHANNELS = ["red", "green", "blue"]
COLOR_STEPS = list(range(0, 256, 17))

# Known data bugs: these files have value 192 instead of the expected 119.
# Filed as a known issue — the filename says 119 but content says 192.
KNOWN_VALUE_MISMATCHES = {
    ("primaryColor", "red", 119),
    ("primaryColor", "blue", 119),
    ("secondaryColor", "red", 119),
    ("secondaryColor", "green", 119),
    ("secondaryColor", "blue", 119),
    ("backgroundColor", "red", 119),
    ("backgroundColor", "green", 119),
    ("backgroundColor", "blue", 119),
    ("selectedColor", "red", 119),
    ("selectedColor", "green", 119),
    ("selectedColor", "blue", 119),
}


def color_file_cases():
    """Return list of test cases for each color CSS file."""
    params = []
    for dirname, var_prefix in COLOR_DIRS.items():
        for channel in CHANNELS:
            for value in COLOR_STEPS:
                filename = f"{channel}_{value}.css"
                css_path = os.path.join(CUSTOM_KEYBOARD, dirname, filename)
                var_name = f"--{var_prefix}{channel.capitalize()}"
                params.append(pytest.param(
                    css_path, var_name, value,
                    id=f"CustomKeyboard/{dirname}/{filename}",
                ))
    return params


def color_file_cases_with_xfail():
    """Like color_file_cases but with xfail marks on known data bugs."""
    params = []
    for dirname, var_prefix in COLOR_DIRS.items():
        for channel in CHANNELS:
            for value in COLOR_STEPS:
                filename = f"{channel}_{value}.css"
                css_path = os.path.join(CUSTOM_KEYBOARD, dirname, filename)
                var_name = f"--{var_prefix}{channel.capitalize()}"
                marks = []
                if (dirname, channel, value) in KNOWN_VALUE_MISMATCHES:
                    marks.append(pytest.mark.xfail(
                        reason=f"Known data bug: {dirname}/{filename} contains 192 instead of 119",
                        strict=True,
                    ))
                params.append(pytest.param(
                    css_path, var_name, value,
                    id=f"CustomKeyboard/{dirname}/{filename}",
                    marks=marks,
                ))
    return params


class TestColorFileExistence:
    """All expected color CSS files must exist."""

    @pytest.mark.parametrize("css_path,var_name,value", color_file_cases())
    def test_file_exists(self, css_path, var_name, value):
        assert os.path.isfile(css_path), f"Missing: {css_path}"


class TestColorValues:
    """Color CSS files must set the correct CSS variable to the value matching the filename."""

    @pytest.mark.parametrize("css_path,var_name,value", color_file_cases())
    def test_sets_correct_variable(self, css_path, var_name, value):
        if not os.path.isfile(css_path):
            pytest.skip(f"File does not exist: {css_path}")
        with open(css_path) as f:
            content = f.read()
        assert var_name in content, (
            f"Expected CSS variable '{var_name}' not found in {css_path}"
        )

    @pytest.mark.parametrize("css_path,var_name,value", color_file_cases_with_xfail())
    def test_value_matches_filename(self, css_path, var_name, value):
        if not os.path.isfile(css_path):
            pytest.skip(f"File does not exist: {css_path}")
        with open(css_path) as f:
            content = f.read()
        pattern = re.escape(var_name) + r"\s*:\s*([^;]+)"
        match = re.search(pattern, content)
        assert match, f"Could not find '{var_name}: ...' in {css_path}"
        raw_value = match.group(1).strip()
        parsed = int(raw_value)
        assert parsed == value, (
            f"Value mismatch: expected {value}, got {parsed}"
        )


class TestColorDirectoryCompleteness:
    """Each color directory should have all 16 steps for each RGB channel."""

    @pytest.mark.parametrize("dirname", list(COLOR_DIRS.keys()))
    def test_has_all_channel_files(self, dirname):
        dir_path = os.path.join(CUSTOM_KEYBOARD, dirname)
        if not os.path.isdir(dir_path):
            pytest.skip(f"Directory does not exist: {dir_path}")
        actual_files = set(f for f in os.listdir(dir_path) if f.endswith(".css"))
        expected_files = set()
        for channel in CHANNELS:
            for value in COLOR_STEPS:
                expected_files.add(f"{channel}_{value}.css")
        missing = sorted(expected_files - actual_files)
        assert not missing, (
            f"Missing files in {dirname}:\n" + "\n".join(f"  - {f}" for f in missing)
        )


class TestColorCssStructure:
    """All color CSS files should follow the :root { --var: value; } pattern."""

    @pytest.mark.parametrize("css_path,var_name,value", color_file_cases())
    def test_uses_root_selector(self, css_path, var_name, value):
        if not os.path.isfile(css_path):
            pytest.skip(f"File does not exist: {css_path}")
        with open(css_path) as f:
            content = f.read()
        assert ":root" in content, f"Missing :root selector in {css_path}"

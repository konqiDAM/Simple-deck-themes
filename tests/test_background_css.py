"""Tests for background/animation CSS files in SynthwaveTheme."""
import json
import os
import re
import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYNTHWAVE = os.path.join(REPO_ROOT, "SynthwaveTheme")

BACKGROUND_DIRS = ["background", "backgroundLibrary", "keyboard"]


def background_css_cases():
    """Return list of test cases for each background CSS file."""
    params = []
    for dirname in BACKGROUND_DIRS:
        dir_path = os.path.join(SYNTHWAVE, dirname)
        if os.path.isdir(dir_path):
            for f in sorted(os.listdir(dir_path)):
                if f.endswith(".css"):
                    params.append(pytest.param(
                        os.path.join(dir_path, f),
                        id=f"SynthwaveTheme/{dirname}/{f}"
                    ))
    return params


class TestBackgroundCssExistence:
    """Verify background directories exist with CSS files."""

    @pytest.mark.parametrize("dirname", BACKGROUND_DIRS)
    def test_directory_exists(self, dirname):
        dir_path = os.path.join(SYNTHWAVE, dirname)
        assert os.path.isdir(dir_path), f"Missing directory: {dirname}"

    @pytest.mark.parametrize("dirname", BACKGROUND_DIRS)
    def test_directory_not_empty(self, dirname):
        dir_path = os.path.join(SYNTHWAVE, dirname)
        if not os.path.isdir(dir_path):
            pytest.skip(f"Directory does not exist: {dirname}")
        css_files = [f for f in os.listdir(dir_path) if f.endswith(".css")]
        assert len(css_files) > 0, f"No CSS files in {dirname}"


class TestBackgroundCssContent:
    """Background CSS files should set background-image or override existing backgrounds."""

    @pytest.mark.parametrize("css_path", background_css_cases())
    def test_has_background_image_or_selector(self, css_path):
        with open(css_path) as f:
            content = f.read()
        has_bg_image = "background-image" in content
        has_bg_color = "background-color" in content
        has_bg = "background:" in content or "background :" in content
        has_selector = bool(re.search(r"\.\w+", content))
        assert has_bg_image or has_bg_color or has_bg or has_selector, (
            f"Background CSS file has no background property or class selector"
        )

    @pytest.mark.parametrize("css_path", background_css_cases())
    def test_urls_use_https(self, css_path):
        with open(css_path) as f:
            content = f.read()
        urls = re.findall(r"url\(([^)]+)\)", content)
        for url in urls:
            url = url.strip().strip("'\"")
            if url.startswith("http"):
                assert url.startswith("https://"), (
                    f"Insecure URL in {css_path}: {url}"
                )


class TestBackgroundJsonAlignment:
    """Verify dropdown patch values in theme.json align with background CSS files."""

    def test_home_background_patch(self):
        theme_path = os.path.join(SYNTHWAVE, "theme.json")
        with open(theme_path) as f:
            data = json.load(f)
        patch = data["patches"].get("Home background animation")
        assert patch is not None, "Missing 'Home background animation' patch"
        assert patch["type"] == "dropdown"
        for value_name, css_map in patch["values"].items():
            for css_file in css_map:
                full_path = os.path.join(SYNTHWAVE, css_file)
                assert os.path.isfile(full_path), (
                    f"Home background value '{value_name}' references "
                    f"missing file: {css_file}"
                )

    def test_library_background_patch(self):
        theme_path = os.path.join(SYNTHWAVE, "theme.json")
        with open(theme_path) as f:
            data = json.load(f)
        patch = data["patches"].get("Library background animation")
        assert patch is not None, "Missing 'Library background animation' patch"
        assert patch["type"] == "dropdown"

    def test_keyboard_background_patch(self):
        theme_path = os.path.join(SYNTHWAVE, "theme.json")
        with open(theme_path) as f:
            data = json.load(f)
        patch = data["patches"].get("Keyboard background animation")
        assert patch is not None, "Missing 'Keyboard background animation' patch"
        assert patch["type"] == "dropdown"


class TestLettersColorAndPosition:
    """Verify special CSS files (letters color, position) exist and are valid."""

    @pytest.mark.parametrize("theme_dir", ["SynthwaveTheme", "CustomKeyboard"])
    def test_black_letters_css_exists(self, theme_dir):
        path = os.path.join(REPO_ROOT, theme_dir, "lettersColor", "black.css")
        assert os.path.isfile(path), f"Missing lettersColor/black.css in {theme_dir}"

    @pytest.mark.parametrize("theme_dir", ["SynthwaveTheme", "CustomKeyboard"])
    def test_position_bottom_css_exists(self, theme_dir):
        path = os.path.join(REPO_ROOT, theme_dir, "position", "bottom.css")
        assert os.path.isfile(path), f"Missing position/bottom.css in {theme_dir}"

    @pytest.mark.parametrize("theme_dir", ["SynthwaveTheme", "CustomKeyboard"])
    def test_black_letters_sets_color(self, theme_dir):
        path = os.path.join(REPO_ROOT, theme_dir, "lettersColor", "black.css")
        if not os.path.isfile(path):
            pytest.skip("black.css not found")
        with open(path) as f:
            content = f.read()
        assert "#000000" in content or "black" in content.lower(), (
            "black.css should set colors to black (#000000)"
        )

    @pytest.mark.parametrize("theme_dir", ["SynthwaveTheme", "CustomKeyboard"])
    def test_position_bottom_sets_bottom(self, theme_dir):
        path = os.path.join(REPO_ROOT, theme_dir, "position", "bottom.css")
        if not os.path.isfile(path):
            pytest.skip("bottom.css not found")
        with open(path) as f:
            content = f.read()
        assert "bottom" in content.lower(), (
            "bottom.css should contain 'bottom' positioning"
        )

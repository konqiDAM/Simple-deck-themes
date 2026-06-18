"""Tests for shared.css files — validate structure and required CSS variables/selectors."""
import os
import re
import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEME_DIRS = ["SynthwaveTheme", "CustomKeyboard"]


class TestSharedCssExists:
    """Each theme should have a shared.css file."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_shared_css_exists(self, theme_dir):
        path = os.path.join(REPO_ROOT, theme_dir, "shared.css")
        assert os.path.isfile(path), f"Missing shared.css in {theme_dir}"


class TestSharedCssHasRootVariables:
    """shared.css should define CSS custom properties in :root."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_has_root_selector(self, theme_dir):
        path = os.path.join(REPO_ROOT, theme_dir, "shared.css")
        if not os.path.isfile(path):
            pytest.skip("shared.css not found")
        with open(path) as f:
            content = f.read()
        assert ":root" in content, f"No :root selector in {theme_dir}/shared.css"

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_defines_transparency_variables(self, theme_dir):
        path = os.path.join(REPO_ROOT, theme_dir, "shared.css")
        if not os.path.isfile(path):
            pytest.skip("shared.css not found")
        with open(path) as f:
            content = f.read()
        required_vars = ["--amountTransparency", "--amountTransparencyAux"]
        for var in required_vars:
            assert var in content, (
                f"{theme_dir}/shared.css missing required variable '{var}'"
            )


class TestSharedCssHasKeyboardSelectors:
    """shared.css should define .DefaultTheme keyboard styles."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_has_default_theme_selector(self, theme_dir):
        path = os.path.join(REPO_ROOT, theme_dir, "shared.css")
        if not os.path.isfile(path):
            pytest.skip("shared.css not found")
        with open(path) as f:
            content = f.read()
        assert ".DefaultTheme" in content, (
            f"{theme_dir}/shared.css missing .DefaultTheme selector"
        )

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_sets_key_background_color(self, theme_dir):
        path = os.path.join(REPO_ROOT, theme_dir, "shared.css")
        if not os.path.isfile(path):
            pytest.skip("shared.css not found")
        with open(path) as f:
            content = f.read()
        assert "--key-background-color" in content, (
            f"{theme_dir}/shared.css missing --key-background-color"
        )

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_has_keyboard_container_styles(self, theme_dir):
        path = os.path.join(REPO_ROOT, theme_dir, "shared.css")
        if not os.path.isfile(path):
            pytest.skip("shared.css not found")
        with open(path) as f:
            content = f.read()
        assert "virtualkeyboard_VirtualKeyboardContainer" in content, (
            f"{theme_dir}/shared.css missing keyboard container styles"
        )


class TestSharedCssKeyProperties:
    """shared.css should define all key-related CSS custom properties."""

    EXPECTED_KEY_VARS = [
        "--key-background-color",
        "--key-focused-background-color",
        "--key-meta-background-color",
        "--key-shift-background-color",
        "--key-enter-background-color",
        "--key-backspace-background-color",
        "--key-spacebar-background-color",
    ]

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_defines_key_variables(self, theme_dir):
        path = os.path.join(REPO_ROOT, theme_dir, "shared.css")
        if not os.path.isfile(path):
            pytest.skip("shared.css not found")
        with open(path) as f:
            content = f.read()
        missing = [v for v in self.EXPECTED_KEY_VARS if v not in content]
        assert not missing, (
            f"{theme_dir}/shared.css missing key variables:\n"
            + "\n".join(f"  - {v}" for v in missing)
        )

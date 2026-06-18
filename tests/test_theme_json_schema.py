"""Tests for theme.json schema validation across all themes."""
import json
import os
import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEME_DIRS = ["SynthwaveTheme", "CustomKeyboard"]
VALID_TARGETS = ["SP", "MainMenu", "QuickAccess", "Steam-Big-Picture-Mode"]
VALID_PATCH_TYPES = ["slider", "dropdown", "checkbox"]
REQUIRED_TOP_LEVEL_KEYS = ["name", "version", "author", "target", "manifest_version", "patches"]


def load_theme(theme_dir):
    path = os.path.join(REPO_ROOT, theme_dir, "theme.json")
    with open(path) as f:
        return json.load(f)


@pytest.fixture(params=THEME_DIRS)
def theme_data(request):
    return request.param, load_theme(request.param)


class TestThemeJsonParseable:
    """Verify that all theme.json files are valid JSON."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_valid_json(self, theme_dir):
        path = os.path.join(REPO_ROOT, theme_dir, "theme.json")
        with open(path) as f:
            data = json.load(f)
        assert isinstance(data, dict)


class TestRequiredFields:
    """Verify all required top-level fields exist."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_has_required_keys(self, theme_dir):
        data = load_theme(theme_dir)
        for key in REQUIRED_TOP_LEVEL_KEYS:
            assert key in data, f"{theme_dir}/theme.json missing required key: {key}"

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_name_is_nonempty_string(self, theme_dir):
        data = load_theme(theme_dir)
        assert isinstance(data["name"], str) and len(data["name"]) > 0

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_version_is_string(self, theme_dir):
        data = load_theme(theme_dir)
        assert isinstance(data["version"], str) and len(data["version"]) > 0

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_author_is_string(self, theme_dir):
        data = load_theme(theme_dir)
        assert isinstance(data["author"], str) and len(data["author"]) > 0

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_manifest_version_is_int(self, theme_dir):
        data = load_theme(theme_dir)
        assert isinstance(data["manifest_version"], int)
        assert data["manifest_version"] >= 1


class TestPatchStructure:
    """Validate the structure of each patch entry."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_patches_is_dict(self, theme_dir):
        data = load_theme(theme_dir)
        assert isinstance(data["patches"], dict)
        assert len(data["patches"]) > 0

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_each_patch_has_type_and_default(self, theme_dir):
        data = load_theme(theme_dir)
        for patch_name, patch in data["patches"].items():
            assert "type" in patch, f"Patch '{patch_name}' missing 'type'"
            assert "default" in patch, f"Patch '{patch_name}' missing 'default'"
            assert "values" in patch, f"Patch '{patch_name}' missing 'values'"

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_patch_types_are_valid(self, theme_dir):
        data = load_theme(theme_dir)
        for patch_name, patch in data["patches"].items():
            assert patch["type"] in VALID_PATCH_TYPES, (
                f"Patch '{patch_name}' has invalid type '{patch['type']}'"
            )

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_default_value_exists_in_values(self, theme_dir):
        data = load_theme(theme_dir)
        for patch_name, patch in data["patches"].items():
            default = patch["default"]
            assert default in patch["values"], (
                f"Patch '{patch_name}' default '{default}' not in values"
            )

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_values_is_dict(self, theme_dir):
        data = load_theme(theme_dir)
        for patch_name, patch in data["patches"].items():
            assert isinstance(patch["values"], dict), (
                f"Patch '{patch_name}' values is not a dict"
            )

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_checkbox_has_exactly_two_values(self, theme_dir):
        data = load_theme(theme_dir)
        for patch_name, patch in data["patches"].items():
            if patch["type"] == "checkbox":
                assert len(patch["values"]) == 2, (
                    f"Checkbox patch '{patch_name}' should have exactly 2 values, "
                    f"got {len(patch['values'])}"
                )


class TestInjectSection:
    """Validate the inject section."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_inject_is_dict(self, theme_dir):
        data = load_theme(theme_dir)
        if "inject" in data:
            assert isinstance(data["inject"], dict)

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_inject_targets_are_valid(self, theme_dir):
        data = load_theme(theme_dir)
        if "inject" in data:
            for css_file, targets in data["inject"].items():
                assert isinstance(targets, list)
                for target in targets:
                    assert isinstance(target, str) and len(target) > 0

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_injected_css_files_exist(self, theme_dir):
        data = load_theme(theme_dir)
        if "inject" in data:
            for css_file in data["inject"]:
                full_path = os.path.join(REPO_ROOT, theme_dir, css_file)
                assert os.path.isfile(full_path), (
                    f"Injected CSS file '{css_file}' does not exist at {full_path}"
                )


class TestPatchTargets:
    """Validate that CSS injection targets are valid strings."""

    @pytest.mark.parametrize("theme_dir", THEME_DIRS)
    def test_patch_value_targets_are_lists_of_strings(self, theme_dir):
        data = load_theme(theme_dir)
        for patch_name, patch in data["patches"].items():
            for value_name, css_map in patch["values"].items():
                assert isinstance(css_map, dict), (
                    f"Patch '{patch_name}' value '{value_name}' is not a dict"
                )
                for css_file, targets in css_map.items():
                    assert isinstance(targets, list), (
                        f"Targets for '{css_file}' in patch '{patch_name}' "
                        f"value '{value_name}' is not a list"
                    )
                    for target in targets:
                        assert isinstance(target, str) and len(target) > 0

#!/usr/bin/env python3
"""Validate theme.json files for CssLoader themes.

Checks performed on each theme directory containing a theme.json:
  - JSON is well-formed
  - Required metadata fields are present (name, version, author, manifest_version)
  - Every CSS file referenced in "inject" and "patches" exists on disk
  - Inject/patch targets are arrays
  - Patch type is one of the recognized values (slider, dropdown, checkbox)
  - Each patch's default value exists in its values map
  - No orphan CSS files exist on disk without being referenced
"""

import json
import os
import sys


REQUIRED_FIELDS = ["name", "version", "author", "manifest_version"]
VALID_PATCH_TYPES = {"slider", "dropdown", "checkbox"}


def find_theme_dirs(repo_root):
    """Return directories under *repo_root* that contain a theme.json."""
    theme_dirs = []
    for entry in sorted(os.listdir(repo_root)):
        candidate = os.path.join(repo_root, entry)
        if os.path.isdir(candidate) and os.path.isfile(os.path.join(candidate, "theme.json")):
            theme_dirs.append(candidate)
    return theme_dirs


def collect_referenced_css(theme):
    """Return the set of CSS paths referenced by a parsed theme.json."""
    referenced = set()
    for css_file in theme.get("inject", {}):
        referenced.add(css_file)
    for patch in theme.get("patches", {}).values():
        for value_obj in patch.get("values", {}).values():
            if isinstance(value_obj, dict):
                for css_file in value_obj:
                    referenced.add(css_file)
    return referenced


def collect_actual_css(theme_dir):
    """Return the set of CSS file paths on disk relative to *theme_dir*."""
    actual = set()
    for root, _dirs, files in os.walk(theme_dir):
        for filename in files:
            if filename.endswith(".css"):
                actual.add(os.path.relpath(os.path.join(root, filename), theme_dir))
    return actual


def validate_theme(theme_dir):
    """Validate a single theme directory. Return a list of error strings."""
    errors = []
    theme_file = os.path.join(theme_dir, "theme.json")

    # --- Parse JSON ---
    try:
        with open(theme_file, encoding="utf-8") as fh:
            theme = json.load(fh)
    except json.JSONDecodeError as exc:
        return [f"Invalid JSON: {exc}"]

    # --- Required metadata ---
    for field in REQUIRED_FIELDS:
        if field not in theme:
            errors.append(f"Missing required field: {field}")

    # --- Inject section ---
    for css_file, targets in theme.get("inject", {}).items():
        if not os.path.isfile(os.path.join(theme_dir, css_file)):
            errors.append(f'inject: CSS file not found: {css_file}')
        if not isinstance(targets, list):
            errors.append(f'inject: targets for "{css_file}" must be an array')

    # --- Patches section ---
    for patch_name, patch in theme.get("patches", {}).items():
        patch_type = patch.get("type")
        if patch_type is not None and patch_type not in VALID_PATCH_TYPES:
            errors.append(
                f'patch "{patch_name}": unknown type "{patch_type}" '
                f"(expected one of {sorted(VALID_PATCH_TYPES)})"
            )

        values = patch.get("values", {})
        default = patch.get("default")
        if default is not None and default not in values:
            errors.append(
                f'patch "{patch_name}": default "{default}" is not a key in values'
            )

        for val_key, val_obj in values.items():
            if not isinstance(val_obj, dict):
                errors.append(
                    f'patch "{patch_name}" value "{val_key}": expected an object, '
                    f"got {type(val_obj).__name__}"
                )
                continue
            for css_file, targets in val_obj.items():
                if not os.path.isfile(os.path.join(theme_dir, css_file)):
                    errors.append(
                        f'patch "{patch_name}" value "{val_key}": '
                        f"CSS file not found: {css_file}"
                    )
                if not isinstance(targets, list):
                    errors.append(
                        f'patch "{patch_name}" value "{val_key}": '
                        f'targets for "{css_file}" must be an array'
                    )

    # --- Orphan CSS files ---
    referenced = collect_referenced_css(theme)
    actual = collect_actual_css(theme_dir)
    for orphan in sorted(actual - referenced):
        errors.append(f"orphan CSS file (not referenced in theme.json): {orphan}")

    return errors


def main():
    repo_root = os.path.dirname(os.path.abspath(__file__))
    theme_dirs = find_theme_dirs(repo_root)

    if not theme_dirs:
        print("No theme directories found.")
        sys.exit(1)

    total_errors = 0
    for theme_dir in theme_dirs:
        name = os.path.basename(theme_dir)
        errors = validate_theme(theme_dir)
        if errors:
            print(f"FAIL  {name}")
            for error in errors:
                print(f"  - {error}")
            total_errors += len(errors)
        else:
            print(f"OK    {name}")

    print()
    if total_errors:
        print(f"{total_errors} error(s) found.")
        sys.exit(1)
    else:
        print("All themes validated successfully.")
        sys.exit(0)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Generate repetitive CSS files for Steam Deck CssLoader themes.

This script generates the color channel and transparency CSS files that follow
a simple pattern of setting a single CSS custom property to a value. Instead of
maintaining hundreds of nearly-identical files by hand, run this script to
regenerate them from the configuration below.

Usage:
    python3 scripts/generate_css.py
"""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# RGB color values used across color channel selectors (0-255, step 17)
COLOR_VALUES = list(range(0, 256, 17))

# Transparency percentage steps
TRANSPARENCY_STEPS = [0, 15, 30, 45, 60, 75, 80, 85, 90, 95, 100]

# --- Color channel configurations ---
# Each entry: (output_dir, css_variable_template)
# The template uses {color} (Red/Green/Blue) and {value} (0-255)
COLOR_CONFIGS = [
    ("CustomKeyboard/backgroundColor", "--amountBackgroundColor{color}"),
    ("CustomKeyboard/primaryColor", "--amountPrimaryKeyColor{color}"),
    ("CustomKeyboard/secondaryColor", "--amountSecondaryKeyColor{color}"),
    ("CustomKeyboard/selectedColor", "--amountSelectedKeyColor{color}"),
]

# --- Transparency configurations ---
# Each entry: (output_dir, css_variable)
# Value written is pct/100 (e.g. 45 -> 0.45), except 0 -> 0, 100 -> 1
TRANSPARENCY_CONFIGS = [
    ("shared/transparencyAbsolute", "--keyboard-absolute-transparency"),
    ("shared/transparencyPrimary", "--amountTransparency"),
    ("shared/transparencySecondary", "--amountTransparencyAux"),
    ("CustomKeyboard/transparencyBackground", "--background-keyboard-transparency"),
]


def generate_color_file(variable: str, value: int) -> str:
    return f":root {{\n  {variable}: {value};\n}}"


def generate_transparency_file(variable: str, pct: int) -> str:
    if pct == 0:
        val_str = "0"
    elif pct == 100:
        val_str = "1"
    else:
        val_str = str(pct / 100)
    return f":root {{\n  {variable}: {val_str};\n}}"


def generate_color_files():
    """Generate all RGB color channel CSS files."""
    colors = ["red", "green", "blue"]
    for output_dir, var_template in COLOR_CONFIGS:
        dir_path = REPO_ROOT / output_dir
        dir_path.mkdir(parents=True, exist_ok=True)
        for color in colors:
            variable = var_template.format(color=color.capitalize())
            for value in COLOR_VALUES:
                filename = f"{color}_{value}.css"
                filepath = dir_path / filename
                content = generate_color_file(variable, value)
                filepath.write_text(content)
    print(f"Generated color CSS files in {len(COLOR_CONFIGS)} directories")


def generate_transparency_files():
    """Generate all transparency CSS files."""
    for output_dir, variable in TRANSPARENCY_CONFIGS:
        dir_path = REPO_ROOT / output_dir
        dir_path.mkdir(parents=True, exist_ok=True)
        for pct in TRANSPARENCY_STEPS:
            filename = f"{pct}.css"
            filepath = dir_path / filename
            content = generate_transparency_file(variable, pct)
            filepath.write_text(content)
    print(f"Generated transparency CSS files in {len(TRANSPARENCY_CONFIGS)} directories")


def main():
    print(f"Generating CSS files in: {REPO_ROOT}")
    generate_color_files()
    generate_transparency_files()

    total_color = len(COLOR_CONFIGS) * 3 * len(COLOR_VALUES)
    total_transparency = len(TRANSPARENCY_CONFIGS) * len(TRANSPARENCY_STEPS)
    print(f"\nTotal files generated: {total_color + total_transparency}")
    print(f"  Color files: {total_color}")
    print(f"  Transparency files: {total_transparency}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""WCAG 2.2 color contrast verification tool.

Calculates relative luminance and contrast ratio per WCAG 2.2 specifications.
Standard library only. No external dependencies.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List, Optional, Tuple


def hex_to_rgb(hex_code: str) -> Tuple[float, float, float]:
    """Convert hex color string to normalized RGB values in range 0.0 to 1.0."""
    cleaned = hex_code.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(char * 2 for char in cleaned)
    if len(cleaned) != 6:
        raise ValueError(f"Invalid hex color format: {hex_code}")
    return tuple(int(cleaned[i : i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]


def relative_luminance(r: float, g: float, b: float) -> float:
    """Compute relative luminance according to WCAG 2.2 definition."""

    def linearize(channel: float) -> float:
        if channel <= 0.04045:
            return channel / 12.92
        return ((channel + 0.055) / 1.055) ** 2.4

    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)


def contrast_ratio(foreground_hex: str, background_hex: str) -> float:
    """Compute contrast ratio between two hex colors (minimum 1.0, maximum 21.0)."""
    lum1 = relative_luminance(*hex_to_rgb(foreground_hex))
    lum2 = relative_luminance(*hex_to_rgb(background_hex))
    lighter = max(lum1, lum2)
    darker = min(lum1, lum2)
    return (lighter + 0.05) / (darker + 0.05)


def composite_rgba_on_bg(foreground_hex: str, alpha: float, background_hex: str) -> str:
    """Compute effective opaque color of semi-transparent foreground over solid background."""
    f_r, f_g, f_b = hex_to_rgb(foreground_hex)
    b_r, b_g, b_b = hex_to_rgb(background_hex)

    alpha_clamped = max(0.0, min(1.0, alpha))
    res_r = f_r * alpha_clamped + b_r * (1.0 - alpha_clamped)
    res_g = f_g * alpha_clamped + b_g * (1.0 - alpha_clamped)
    res_b = f_b * alpha_clamped + b_b * (1.0 - alpha_clamped)

    return "#{:02x}{:02x}{:02x}".format(
        int(round(res_r * 255)),
        int(round(res_g * 255)),
        int(round(res_b * 255)),
    )


def find_passing_color(
    base_hex: str,
    bg_hex: str,
    target_ratio: float = 4.5,
    direction: str = "darken",
    steps: int = 200,
) -> Optional[str]:
    """Find closest adjusted color that satisfies target contrast ratio."""
    r, g, b = hex_to_rgb(base_hex)

    for step in range(1, steps + 1):
        factor = step / steps
        if direction == "darken":
            candidate_r = r * (1.0 - factor)
            candidate_g = g * (1.0 - factor)
            candidate_b = b * (1.0 - factor)
        else:
            candidate_r = r + (1.0 - r) * factor
            candidate_g = g + (1.0 - g) * factor
            candidate_b = b + (1.0 - b) * factor

        candidate_hex = "#{:02x}{:02x}{:02x}".format(
            int(round(candidate_r * 255)),
            int(round(candidate_g * 255)),
            int(round(candidate_b * 255)),
        )

        if contrast_ratio(candidate_hex, bg_hex) >= target_ratio:
            return candidate_hex

    return None


def check_pair(
    label: str,
    fg_hex: str,
    bg_hex: str,
    required_ratio: float = 4.5,
) -> Dict[str, Any]:
    """Evaluate a single foreground and background pair against target ratio."""
    ratio = contrast_ratio(fg_hex, bg_hex)
    passes = ratio >= required_ratio
    result: Dict[str, Any] = {
        "label": label,
        "foreground": fg_hex,
        "background": bg_hex,
        "ratio": round(ratio, 2),
        "required": required_ratio,
        "passes": passes,
    }
    if not passes:
        suggested_dark = find_passing_color(fg_hex, bg_hex, required_ratio, "darken")
        suggested_light = find_passing_color(fg_hex, bg_hex, required_ratio, "lighten")
        result["suggested_fix"] = suggested_dark or suggested_light
    return result


def evaluate_pairs(pairs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Evaluate a collection of pairs and compile summary metrics."""
    results = []
    for item in pairs:
        label = item.get("label", "unnamed")
        fg = item["foreground"]
        bg = item["background"]
        required = float(item.get("required", 4.5))
        results.append(check_pair(label, fg, bg, required))

    total = len(results)
    passed = sum(1 for item in results if item["passes"])
    failed = total - passed

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "compliance_rate": round((passed / total * 100), 1) if total > 0 else 100.0,
        "all_pass": failed == 0,
        "pairs": results,
    }


def main() -> int:
    """CLI execution entry point."""
    parser = argparse.ArgumentParser(
        description="Verify WCAG 2.2 color contrast ratios.",
    )
    parser.add_argument(
        "--file",
        "-f",
        type=str,
        help="Path to JSON file containing color pairs list.",
    )
    parser.add_argument(
        "--fg",
        type=str,
        help="Foreground hex color (e.g. #333333).",
    )
    parser.add_argument(
        "--bg",
        type=str,
        help="Background hex color (e.g. #ffffff).",
    )
    parser.add_argument(
        "--ratio",
        type=float,
        default=4.5,
        help="Minimum contrast ratio threshold (default: 4.5).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output raw JSON results.",
    )

    args = parser.parse_args()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as handle:
            payload = json.load(handle)
        pairs_data = payload if isinstance(payload, list) else payload.get("pairs", [])
        summary = evaluate_pairs(pairs_data)
    elif args.fg and args.bg:
        result = check_pair("CLI check", args.fg, args.bg, args.ratio)
        summary = {
            "total": 1,
            "passed": 1 if result["passes"] else 0,
            "failed": 0 if result["passes"] else 1,
            "compliance_rate": 100.0 if result["passes"] else 0.0,
            "all_pass": result["passes"],
            "pairs": [result],
        }
    else:
        sample_pairs = [
            {"label": "Body text on white", "foreground": "#111827", "background": "#ffffff", "required": 4.5},
            {"label": "Muted text on white", "foreground": "#6b7280", "background": "#ffffff", "required": 4.5},
            {"label": "Primary button text", "foreground": "#ffffff", "background": "#2563eb", "required": 4.5},
            {"label": "Form border on white", "foreground": "#d1d5db", "background": "#ffffff", "required": 3.0},
        ]
        summary = evaluate_pairs(sample_pairs)

    if args.json:
        print(json.dumps(summary, indent=2))
        return 0 if summary["all_pass"] else 1

    print("=" * 64)
    print("WCAG 2.2 Contrast Verification Report")
    print("=" * 64)
    for pair in summary["pairs"]:
        status = "PASS [OK]" if pair["passes"] else "FAIL [X ]"
        print(
            f"{status} | {pair['label']:<28} | {pair['foreground']} on {pair['background']} "
            f"| Ratio: {pair['ratio']}:1 (min {pair['required']}:1)"
        )
        if not pair["passes"] and "suggested_fix" in pair:
            print(f"       -> Suggested fix: {pair['suggested_fix']}")
    print("-" * 64)
    print(
        f"Summary: {summary['passed']}/{summary['total']} passed "
        f"({summary['compliance_rate']}%). All pass: {summary['all_pass']}"
    )
    print("=" * 64)

    return 0 if summary["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

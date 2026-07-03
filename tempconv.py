"""Convert temperatures between Celsius, Fahrenheit and Kelvin.

Parsing, conversion and formatting live in plain functions so the command
line layer stays a thin wrapper and the behaviour is easy to test.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

UNIT_NAMES = {"C": "Celsius", "F": "Fahrenheit", "K": "Kelvin"}

ALIASES = {
    "c": "C",
    "celsius": "C",
    "f": "F",
    "fahrenheit": "F",
    "k": "K",
    "kelvin": "K",
}

ABSOLUTE_ZERO = {"C": -273.15, "F": -459.67, "K": 0.0}

_TOKEN = re.compile(
    r"^\s*(?P<value>[+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*(?P<unit>[A-Za-z]+)\s*$"
)


class ConversionError(ValueError):
    """Raised when input text cannot be parsed or a value is out of range."""


def normalise_unit(text: str) -> str:
    """Map a unit spelling such as ``f`` or ``kelvin`` to ``C``, ``F`` or ``K``."""
    key = text.strip().lower()
    if key in ALIASES:
        return ALIASES[key]
    raise ConversionError(f"unknown unit {text!r}; use C, F or K")


def parse_temperature(text: str) -> tuple[float, str]:
    """Split text like ``98.6 F`` into a float and a normalised unit."""
    match = _TOKEN.match(text)
    if match is None:
        raise ConversionError(f"cannot read temperature {text!r}; try 21C or 98.6F")
    return float(match.group("value")), normalise_unit(match.group("unit"))


def to_celsius(value: float, unit: str) -> float:
    if unit == "C":
        return value
    if unit == "F":
        return (value - 32.0) * 5.0 / 9.0
    return value - 273.15


def from_celsius(celsius: float, unit: str) -> float:
    if unit == "C":
        return celsius
    if unit == "F":
        return celsius * 9.0 / 5.0 + 32.0
    return celsius + 273.15


def convert(value: float, source: str, target: str) -> float:
    """Convert ``value`` from ``source`` to ``target``, rejecting impossible input."""
    celsius = to_celsius(value, source)
    if celsius < ABSOLUTE_ZERO["C"] - 1e-9:
        raise ConversionError(f"{value}{source} is below absolute zero")
    result = from_celsius(celsius, target)
    if result < ABSOLUTE_ZERO[target] - 1e-9:
        raise ConversionError(f"{value}{source} is below absolute zero")
    return result


def format_value(value: float, precision: int) -> str:
    """Format a number, trimming trailing zeros but keeping whole numbers whole."""
    if precision < 0:
        raise ConversionError("precision must be zero or greater")
    text = f"{value:.{precision}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tempconv",
        description="Convert temperatures between Celsius, Fahrenheit and Kelvin.",
    )
    parser.add_argument(
        "temperatures",
        nargs="+",
        metavar="TEMP",
        help="values such as 21C, 98.6F or 300K",
    )
    parser.add_argument(
        "--to",
        "-t",
        default="C",
        metavar="UNIT",
        help="target unit: C, F or K (default: C)",
    )
    parser.add_argument(
        "--precision",
        "-p",
        type=int,
        default=2,
        metavar="N",
        help="decimal places kept in the output (default: 2)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print one JSON object per input value",
    )
    return parser


def run(argv=None, stream=None) -> int:
    """Run the converter and return the process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    out = sys.stdout if stream is None else stream
    try:
        target = normalise_unit(args.to)
    except ConversionError as exc:
        parser.error(str(exc))

    status = 0
    for text in args.temperatures:
        try:
            value, unit = parse_temperature(text)
            result = convert(value, unit, target)
            formatted = format_value(result, args.precision)
        except ConversionError as exc:
            print(f"tempconv: {exc}", file=sys.stderr)
            status = 1
            continue
        if args.json:
            payload = {
                "input": text.strip(),
                "value": round(result, args.precision),
                "unit": target,
            }
            out.write(json.dumps(payload) + "\n")
        else:
            out.write(f"{formatted}{target}\n")
    return status


def main() -> None:
    raise SystemExit(run())


if __name__ == "__main__":
    main()

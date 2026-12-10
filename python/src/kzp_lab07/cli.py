"""Командний рядок: читає CSV, будує звіт і повертає код завершення."""

import argparse
import sys
from datetime import date
from pathlib import Path

from kzp_lab07.analysis import make_summary
from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_bookings
from kzp_lab07.reporting import format_report, write_report

DEFAULT_REFERENCE_DATE = "2026-12-10"


def _iso_date(text: str) -> date:
    """Розбирає дату ISO для аргумента --date."""
    try:
        return date.fromisoformat(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError("очікується дата у форматі YYYY-MM-DD") from error


def build_parser() -> argparse.ArgumentParser:
    """Створює розбірник аргументів командного рядка."""
    parser = argparse.ArgumentParser(
        prog="kzp-report",
        description="Будує текстовий звіт про бронювання готелю за CSV-файлом.",
    )
    parser.add_argument("input", type=Path, help="вхідний CSV-файл")
    parser.add_argument("output", type=Path, help="файл текстового звіту")
    parser.add_argument(
        "--date",
        type=_iso_date,
        default=date.fromisoformat(DEFAULT_REFERENCE_DATE),
        help=f"опорна дата YYYY-MM-DD (за замовчуванням {DEFAULT_REFERENCE_DATE})",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Виконує програму й повертає код завершення.

    0 означає успіх, 1 очікувану помилку даних або файла, 2 помилку аргументів.
    Неочікувані помилки не перехоплюються, щоб не маскувати їх під успіх.
    """
    args = build_parser().parse_args(argv)
    try:
        bookings = load_bookings(args.input)
        report = format_report(make_summary(bookings, args.date))
        write_report(args.output, report)
    except FileNotFoundError as error:
        print(f"Помилка: файл не знайдено: {error.filename}", file=sys.stderr)
        return 1
    except (DataError, OSError) as error:
        print(f"Помилка: {error}", file=sys.stderr)
        return 1
    print(f"Звіт записано: {args.output}")
    return 0


def run() -> None:
    """Точка входу консольної команди: задає UTF-8 для потоків і завершує процес."""
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())


if __name__ == "__main__":
    run()

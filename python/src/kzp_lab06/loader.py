"""Читання CSV-файла та перетворення рядків на типізовані записи."""

import csv
import math
from datetime import date
from pathlib import Path
from typing import Any

from kzp_lab06.errors import DataError

REQUIRED_FIELDS = {"room", "guest", "check_in", "check_out", "rate"}

Record = dict[str, Any]


def load_records(path: Path) -> list[Record]:
    """Читає CSV-файл і повертає типізовані записи.

    Файл без рядків даних (лише заголовок) дає порожній список. Файл без заголовка
    або з неправильним набором стовпців відхиляється через DataError.
    """
    # newline="" передає керування роздільниками рядків модулю csv.
    with path.open("r", encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None or set(reader.fieldnames) != REQUIRED_FIELDS:
            raise DataError(
                "Неправильний заголовок CSV: очікуються стовпці room, guest, "
                "check_in, check_out, rate"
            )
        # Рядок 1 займає заголовок, тому дані нумеруються з другого рядка.
        return [parse_row(row, number) for number, row in enumerate(reader, start=2)]


def parse_row(row: dict[str | Any, Any], row_number: int) -> Record:
    """Перетворює один рядок CSV на запис і перевіряє його правила."""
    if None in row:
        raise DataError(f"Рядок {row_number}: забагато значень у рядку")
    room = _to_int(row, "room", row_number)
    guest = _text(row, "guest", row_number)
    check_in = _to_date(row, "check_in", row_number)
    check_out = _to_date(row, "check_out", row_number)
    rate = _to_float(row, "rate", row_number)

    if room < 0:
        raise DataError(f"Рядок {row_number}: поле room не може бути від'ємним")
    if rate < 0:
        raise DataError(f"Рядок {row_number}: поле rate не може бути від'ємним")
    if check_out <= check_in:
        raise DataError(f"Рядок {row_number}: check_out має бути пізніше за check_in")

    return {
        "room": room,
        "guest": guest,
        "check_in": check_in,
        "check_out": check_out,
        "rate": rate,
        "nights": (check_out - check_in).days,
    }


def _text(row: dict[str | Any, Any], name: str, row_number: int) -> str:
    """Повертає непорожнє текстове поле без крайніх пробілів."""
    value = row.get(name)
    if value is None or not value.strip():
        raise DataError(f"Рядок {row_number}: поле {name} відсутнє або порожнє")
    return value.strip()


def _to_int(row: dict[str | Any, Any], name: str, row_number: int) -> int:
    """Перетворює поле на ціле число; помилка зберігає першопричину."""
    text = _text(row, name, row_number)
    try:
        return int(text)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {name} має бути цілим числом") from error


def _to_float(row: dict[str | Any, Any], name: str, row_number: int) -> float:
    """Перетворює поле на скінченне дробове число."""
    text = _text(row, name, row_number)
    try:
        number = float(text)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {name} має бути числом") from error
    if not math.isfinite(number):
        raise DataError(f"Рядок {row_number}: поле {name} має бути скінченним числом")
    return number


def _to_date(row: dict[str | Any, Any], name: str, row_number: int) -> date:
    """Перетворює поле на дату у форматі ISO YYYY-MM-DD."""
    text = _text(row, name, row_number)
    try:
        return date.fromisoformat(text)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {name} має бути датою YYYY-MM-DD") from error

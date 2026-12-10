"""Читання CSV-файла та створення об'єктів бронювань."""

import csv
import math
from datetime import date
from pathlib import Path
from typing import Any

from kzp_lab07.errors import DataError
from kzp_lab07.models import PREMIUM_RATE, Booking, PremiumBooking, StandardBooking

REQUIRED_FIELDS = {"room", "guest", "check_in", "check_out", "rate"}

Row = dict[str | Any, Any]


def load_bookings(path: Path) -> list[Booking]:
    """Читає CSV-файл і повертає список бронювань.

    Файл лише із заголовком дає порожній список; неправильний заголовок — DataError.
    """
    with path.open("r", encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None or set(reader.fieldnames) != REQUIRED_FIELDS:
            raise DataError(
                "Неправильний заголовок CSV: очікуються стовпці room, guest, "
                "check_in, check_out, rate"
            )
        # Рядок 1 займає заголовок, тому дані нумеруються з другого рядка.
        return [build_booking(row, number) for number, row in enumerate(reader, start=2)]


def build_booking(row: Row, row_number: int) -> Booking:
    """Перетворює рядок CSV на бронювання; помилки моделі стають DataError."""
    if None in row:
        raise DataError(f"Рядок {row_number}: забагато значень у рядку")
    room = _to_int(row, "room", row_number)
    guest = _text(row, "guest", row_number)
    check_in = _to_date(row, "check_in", row_number)
    check_out = _to_date(row, "check_out", row_number)
    rate = _to_float(row, "rate", row_number)
    kind = PremiumBooking if rate >= PREMIUM_RATE else StandardBooking
    try:
        return kind(room, guest, check_in, check_out, rate)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: {error}") from error


def _text(row: Row, name: str, row_number: int) -> str:
    value = row.get(name)
    if value is None or not value.strip():
        raise DataError(f"Рядок {row_number}: поле {name} відсутнє або порожнє")
    return value.strip()


def _to_int(row: Row, name: str, row_number: int) -> int:
    text = _text(row, name, row_number)
    try:
        return int(text)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {name} має бути цілим числом") from error


def _to_float(row: Row, name: str, row_number: int) -> float:
    text = _text(row, name, row_number)
    try:
        number = float(text)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {name} має бути числом") from error
    if not math.isfinite(number):
        raise DataError(f"Рядок {row_number}: поле {name} має бути скінченним числом")
    return number


def _to_date(row: Row, name: str, row_number: int) -> date:
    text = _text(row, name, row_number)
    try:
        return date.fromisoformat(text)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {name} має бути датою YYYY-MM-DD") from error

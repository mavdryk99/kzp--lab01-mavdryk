"""Спільні фікстури тестів."""

from pathlib import Path

import pytest


@pytest.fixture
def write_csv(tmp_path: Path):
    """Повертає функцію, що записує UTF-8 CSV у тимчасовий каталог."""

    def _write(text: str, name: str = "input.csv") -> Path:
        path = tmp_path / name
        path.write_text(text, encoding="utf-8", newline="")
        return path

    return _write


@pytest.fixture
def bookings():
    """Невеликий набір бронювань обох підтипів."""
    from datetime import date

    from kzp_lab07 import PremiumBooking, StandardBooking

    return [
        StandardBooking(101, "Іваненко Олег", date(2026, 12, 8), date(2026, 12, 12), 1200.0),
        PremiumBooking(205, "Петренко Марія", date(2026, 12, 5), date(2026, 12, 10), 2100.5),
        StandardBooking(310, "Коваль Ігор", date(2026, 12, 10), date(2026, 12, 11), 1500.0),
    ]

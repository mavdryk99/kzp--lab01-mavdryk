"""Тести форматування та запису звіту."""

from datetime import date

from kzp_lab06.analysis import make_summary
from kzp_lab06.reporting import format_report, write_report

REFERENCE = date(2026, 12, 10)


def _record(room: int, guest: str, check_in: str, check_out: str, rate: float) -> dict:
    start = date.fromisoformat(check_in)
    end = date.fromisoformat(check_out)
    return {
        "room": room,
        "guest": guest,
        "check_in": start,
        "check_out": end,
        "rate": rate,
        "nights": (end - start).days,
    }


def test_format_report_is_deterministic() -> None:
    """Порядок рядків звіту не залежить від порядку записів у вході."""
    records = [
        _record(310, "Коваль Ігор", "2026-12-10", "2026-12-11", 1500.0),
        _record(101, "Іваненко Олег", "2026-12-08", "2026-12-12", 1200.0),
    ]

    expected = (
        "Опорна дата: 2026-12-10\n"
        "Записів: 2\n"
        "Активних бронювань: 2\n"
        "Усього ночей: 5\n"
        "Завантаження номерів: 2 з 2 (100.00%)\n"
        "Найдовше проживання, ночей: 4 (кімната 101, Іваненко Олег)\n"
        "Кількість за тарифом:\n"
        "  1200.00: 1\n"
        "  1500.00: 1\n"
        "Унікальних гостей: 2\n"
        "Гості: Іваненко Олег; Коваль Ігор\n"
    )
    assert format_report(make_summary(records, REFERENCE)) == expected
    assert format_report(make_summary(records[::-1], REFERENCE)) == expected


def test_format_report_for_empty_input() -> None:
    """Порожній вхід дає зрозумілий звіт без помилок."""
    expected = (
        "Опорна дата: 2026-12-10\n"
        "Записів: 0\n"
        "Активних бронювань: 0\n"
        "Усього ночей: 0\n"
        "Завантаження номерів: 0 з 0 (0.00%)\n"
        "Найдовше проживання: немає\n"
        "Кількість за тарифом: немає\n"
        "Унікальних гостей: 0\n"
        "Гості: немає\n"
    )
    assert format_report(make_summary([], REFERENCE)) == expected


def test_write_report_uses_utf8_and_lf(tmp_path) -> None:
    """Файл звіту має UTF-8, перенесення LF і створює відсутній каталог."""
    output = tmp_path / "reports" / "summary.txt"

    write_report(output, "Готово\nДругий рядок\n")

    assert output.read_bytes() == "Готово\nДругий рядок\n".encode()
    assert output.read_text(encoding="utf-8") == "Готово\nДругий рядок\n"

"""Тести форматування та запису звіту."""

from datetime import date

from kzp_lab07 import StandardBooking, format_report, make_summary, write_report

REF = date(2026, 12, 10)


def test_format_report_deterministic() -> None:
    a = StandardBooking(310, "Коваль Ігор", date(2026, 12, 10), date(2026, 12, 11), 1500.0)
    b = StandardBooking(101, "Іваненко Олег", date(2026, 12, 8), date(2026, 12, 12), 1200.0)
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
        "Загальна вартість проживань: 6300.00\n"
    )
    assert format_report(make_summary([a, b], REF)) == expected
    assert format_report(make_summary([b, a], REF)) == expected


def test_format_report_empty() -> None:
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
        "Загальна вартість проживань: 0.00\n"
    )
    assert format_report(make_summary([], REF)) == expected


def test_write_report_utf8_lf(tmp_path) -> None:
    output = tmp_path / "reports" / "summary.txt"
    write_report(output, "Готово\nДругий\n")
    assert output.read_bytes() == "Готово\nДругий\n".encode()

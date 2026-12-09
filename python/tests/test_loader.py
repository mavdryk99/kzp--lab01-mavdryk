"""Тести читання та перетворення CSV."""

from datetime import date

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records

HEADER = "room,guest,check_in,check_out,rate\n"


def test_load_records_converts_types(write_csv) -> None:
    """Коректний рядок із комою в імені перетворюється на типізований запис."""
    path = write_csv(HEADER + '101,"Бойко, Андрій",2026-12-08,2026-12-12,1200.50\n')

    assert load_records(path) == [
        {
            "room": 101,
            "guest": "Бойко, Андрій",
            "check_in": date(2026, 12, 8),
            "check_out": date(2026, 12, 12),
            "rate": 1200.5,
            "nights": 4,
        }
    ]


def test_header_only_gives_empty_list(write_csv) -> None:
    """Файл із лише заголовком дає порожній набір записів."""
    assert load_records(write_csv(HEADER)) == []


def test_file_without_header_is_rejected(write_csv) -> None:
    """Порожній файл без заголовка відхиляється явною помилкою."""
    with pytest.raises(DataError, match="заголовок"):
        load_records(write_csv(""))


def test_missing_column_is_rejected(write_csv) -> None:
    """Заголовок без обов'язкового стовпця відхиляється."""
    with pytest.raises(DataError, match="заголовок"):
        load_records(write_csv("room,guest,check_in,check_out\n101,Гість,2026-12-08,2026-12-12\n"))


def test_invalid_number_names_row_and_field(write_csv) -> None:
    """Помилка числа містить номер рядка, назву поля та першопричину."""
    text = HEADER + "101,Гість,2026-12-08,2026-12-12,1200\n102,Гість,2026-12-08,2026-12-12,abc\n"

    with pytest.raises(DataError, match="Рядок 3: поле rate") as info:
        load_records(write_csv(text))

    assert isinstance(info.value.__cause__, ValueError)


def test_missing_value_in_short_row(write_csv) -> None:
    """Рядок із меншою кількістю значень відхиляється з назвою поля."""
    with pytest.raises(DataError, match="Рядок 2: поле rate"):
        load_records(write_csv(HEADER + "101,Гість,2026-12-08,2026-12-12\n"))


def test_extra_values_are_rejected(write_csv) -> None:
    """Рядок із зайвими значеннями відхиляється."""
    with pytest.raises(DataError, match="Рядок 2: забагато"):
        load_records(write_csv(HEADER + "101,Гість,2026-12-08,2026-12-12,100,зайве\n"))


def test_negative_rate_is_rejected(write_csv) -> None:
    """Від'ємний тариф заборонений."""
    with pytest.raises(DataError, match="rate не може бути від'ємним"):
        load_records(write_csv(HEADER + "101,Гість,2026-12-08,2026-12-12,-1\n"))


def test_zero_rate_is_accepted(write_csv) -> None:
    """Нульовий тариф є допустимим граничним значенням."""
    records = load_records(write_csv(HEADER + "101,Гість,2026-12-08,2026-12-12,0.00\n"))

    assert records[0]["rate"] == 0.0


def test_invalid_date_is_rejected(write_csv) -> None:
    """Дата не у форматі ISO відхиляється."""
    with pytest.raises(DataError, match="check_in має бути датою"):
        load_records(write_csv(HEADER + "101,Гість,08.12.2026,2026-12-12,100\n"))


def test_check_out_must_be_after_check_in(write_csv) -> None:
    """Виїзд не може бути раніше або в день заїзду."""
    with pytest.raises(DataError, match="check_out має бути пізніше"):
        load_records(write_csv(HEADER + "101,Гість,2026-12-12,2026-12-12,100\n"))


def test_empty_guest_is_rejected(write_csv) -> None:
    """Порожнє текстове поле відхиляється."""
    with pytest.raises(DataError, match="поле guest відсутнє або порожнє"):
        load_records(write_csv(HEADER + "101,,2026-12-08,2026-12-12,100\n"))

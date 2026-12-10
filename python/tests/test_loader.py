"""Тести читання CSV і вибору підтипу."""

import pytest

from kzp_lab07 import DataError, PremiumBooking, StandardBooking, load_bookings

HEADER = "room,guest,check_in,check_out,rate\n"


def test_loads_and_chooses_subtype(write_csv) -> None:
    path = write_csv(
        HEADER + "101,Олег,2026-12-08,2026-12-12,1200\n205,Марія,2026-12-05,2026-12-10,2000\n"
    )
    first, second = load_bookings(path)
    assert type(first) is StandardBooking
    assert type(second) is PremiumBooking
    assert first.nights == 4


def test_header_only_gives_empty_list(write_csv) -> None:
    assert load_bookings(write_csv(HEADER)) == []


def test_wrong_header(write_csv) -> None:
    with pytest.raises(DataError, match="заголовок"):
        load_bookings(write_csv("a,b\n1,2\n"))


@pytest.mark.parametrize(
    ("line", "message"),
    [
        ("x,Олег,2026-12-08,2026-12-12,1", "room має бути цілим"),
        ("1,Олег,2026-13-08,2026-12-12,1", "check_in має бути датою"),
        ("1,Олег,2026-12-08,2026-12-12,abc", "rate має бути числом"),
        ("1,Олег,2026-12-08,2026-12-12,nan", "скінченним"),
        ("1,Олег,2026-12-08,2026-12-12,-1", "rate не може бути від'ємним"),
        ("-1,Олег,2026-12-08,2026-12-12,1", "room не може бути від'ємним"),
        ("1,Олег,2026-12-12,2026-12-08,1", "check_out має бути пізніше"),
        ("1, ,2026-12-08,2026-12-12,1", "guest відсутнє"),
        ("1,Олег,2026-12-08,2026-12-12,1,зайве", "забагато"),
    ],
)
def test_bad_rows_report_row_number(write_csv, line, message) -> None:
    with pytest.raises(DataError, match=f"Рядок 2: .*{message}"):
        load_bookings(write_csv(HEADER + line + "\n"))


def test_model_error_is_chained(write_csv) -> None:
    with pytest.raises(DataError) as info:
        load_bookings(write_csv(HEADER + "-1,Олег,2026-12-08,2026-12-12,1\n"))
    assert isinstance(info.value.__cause__, ValueError)

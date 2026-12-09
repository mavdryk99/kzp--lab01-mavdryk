"""Тести функцій аналізу."""

from datetime import date

import pytest

from kzp_lab06.analysis import (
    longest_stay,
    make_summary,
    occupancy,
    occupancy_percent,
    rate_counts,
    select_active,
    summarize,
    unique_guests,
    is_active,
)

REFERENCE = date(2026, 12, 10)


def make_record(room: int, guest: str, check_in: str, check_out: str, rate: float) -> dict:
    """Створює запис так само, як це робить loader."""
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


@pytest.fixture
def records() -> list[dict]:
    """Контрольний набір із дублікатами, межами відбору та спільним тарифом."""
    return [
        make_record(101, "Іваненко Олег", "2026-12-08", "2026-12-12", 1200.0),
        make_record(205, "Петренко Марія", "2026-12-05", "2026-12-10", 2100.5),
        make_record(310, "Коваль Ігор", "2026-12-10", "2026-12-11", 1500.0),
        make_record(101, "Іваненко Олег", "2026-12-20", "2026-12-23", 1200.0),
    ]


def test_is_active_boundaries() -> None:
    """День заїзду активний, день виїзду вже вільний."""
    assert is_active(make_record(1, "A", "2026-12-10", "2026-12-12", 1), REFERENCE)
    assert not is_active(make_record(1, "A", "2026-12-05", "2026-12-10", 1), REFERENCE)
    assert not is_active(make_record(1, "A", "2026-12-11", "2026-12-12", 1), REFERENCE)


def test_select_active_keeps_order(records) -> None:
    """Відбір зберігає початковий порядок записів."""
    assert [record["room"] for record in select_active(records, REFERENCE)] == [101, 310]


def test_select_active_can_be_empty(records) -> None:
    """Опорна дата поза всіма проживаннями дає порожній відбір."""
    assert select_active(records, date(2027, 1, 1)) == []


def test_rate_counts_sorted_with_duplicates(records) -> None:
    """Однакові тарифи рахуються разом, ключі впорядковані."""
    assert rate_counts(records) == {1200.0: 2, 1500.0: 1, 2100.5: 1}
    assert list(rate_counts(records)) == [1200.0, 1500.0, 2100.5]


def test_rate_counts_empty() -> None:
    """Порожній вхід дає порожній словник."""
    assert rate_counts([]) == {}


def test_unique_guests_removes_duplicates(records) -> None:
    """Дубльований гість потрапляє до множини один раз."""
    assert unique_guests(records) == {"Іваненко Олег", "Петренко Марія", "Коваль Ігор"}


def test_occupancy_counts_distinct_rooms(records) -> None:
    """Номер 101 має два бронювання, але рахується один раз."""
    assert occupancy(records, REFERENCE) == (2, 3)


def test_occupancy_percent_handles_zero_rooms() -> None:
    """Для порожнього набору відсоток дорівнює нулю без ділення на нуль."""
    assert occupancy_percent(0, 0) == 0.0
    assert occupancy_percent(2, 3) == pytest.approx(66.6667, abs=0.001)


def test_longest_stay_prefers_smaller_room_on_tie() -> None:
    """За однакової тривалості обирається менший номер кімнати."""
    first = make_record(300, "A", "2026-12-01", "2026-12-04", 1)
    second = make_record(200, "B", "2026-12-01", "2026-12-04", 1)

    assert longest_stay([first, second]) == second


def test_longest_stay_empty() -> None:
    """Порожній вхід не має найдовшого проживання."""
    assert longest_stay([]) is None


def test_summarize_defaults(records) -> None:
    """Без метрик повертається лише кількість записів."""
    assert summarize(records) == {"count": 4}


def test_summarize_args_kwargs_and_default(records) -> None:
    """*args задають метрики, **kwargs підписи, а типове значення вимикається аргументом."""
    result = summarize(records, "nights", "rate", minimum_nights=3, nights="Ночі")

    assert result == {"count": 3, "Ночі": 12.0, "rate": 4500.5}


def test_summarize_filtered_out_gives_zero(records) -> None:
    """Якщо відбір порожній, відомі метрики дорівнюють 0.0."""
    assert summarize(records, "nights", minimum_nights=99) == {"count": 0, "nights": 0.0}


def test_summarize_unknown_metric_is_rejected(records) -> None:
    """Невідома метрика відхиляється навіть для порожнього входу."""
    with pytest.raises(ValueError, match="Невідома метрика: price"):
        summarize([], "price")
    with pytest.raises(ValueError, match="Невідома метрика"):
        summarize(records, "price")


def test_make_summary_for_empty_records() -> None:
    """Порожній вхід дає коректний нульовий підсумок."""
    summary = make_summary([], REFERENCE)

    assert summary["count"] == 0
    assert summary["occupancy_percent"] == 0.0
    assert summary["longest"] is None
    assert summary["rate_counts"] == {}
    assert summary["guests"] == []

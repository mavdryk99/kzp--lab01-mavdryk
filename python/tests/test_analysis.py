"""Тести аналізу."""

from datetime import date

import pytest

from kzp_lab07 import StandardBooking
from kzp_lab07.analysis import (
    longest_stay,
    make_summary,
    occupancy,
    occupancy_percent,
    rate_counts,
    select_active,
    summarize,
    unique_guests,
)

REF = date(2026, 12, 10)


def test_select_active(bookings) -> None:
    assert [b.room for b in select_active(bookings, REF)] == [101, 310]


def test_rate_counts_sorted(bookings) -> None:
    assert rate_counts(bookings) == ((1200.0, 1), (1500.0, 1), (2100.5, 1))


def test_unique_guests(bookings) -> None:
    assert len(unique_guests(bookings + bookings)) == 3


def test_occupancy(bookings) -> None:
    assert occupancy(bookings, REF) == (2, 3)
    assert occupancy_percent(2, 3) == pytest.approx(66.6667, rel=1e-4)
    assert occupancy_percent(0, 0) == 0.0


def test_longest_stay_and_tie(bookings) -> None:
    assert longest_stay(bookings).room == 205
    assert longest_stay([]) is None
    tie = [
        StandardBooking(7, "А", date(2026, 12, 1), date(2026, 12, 3), 1.0),
        StandardBooking(4, "Б", date(2026, 12, 5), date(2026, 12, 7), 1.0),
    ]
    assert longest_stay(tie).room == 4


def test_summarize_args_kwargs_and_default(bookings) -> None:
    result = summarize(bookings, "nights", "rate", minimum_nights=2, nights="Ночі")
    assert result == {"count": 2, "Ночі": 9.0, "rate": 3300.5}
    assert summarize(bookings) == {"count": 3}
    assert summarize([], "nights") == {"count": 0, "nights": 0.0}


def test_summarize_unknown_metric(bookings) -> None:
    with pytest.raises(ValueError, match="Невідома метрика"):
        summarize(bookings, "price")


def test_make_summary(bookings) -> None:
    summary = make_summary(bookings, REF)
    assert summary.count == 3
    assert summary.active_count == 2
    assert summary.total_nights == 10
    assert summary.total_revenue == pytest.approx(4800 + 5 * 2100.5 * 1.1 + 1500)
    assert summary.guests == tuple(sorted(summary.guests))

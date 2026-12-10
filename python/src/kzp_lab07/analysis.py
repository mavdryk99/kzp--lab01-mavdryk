"""Обчислення над бронюваннями: відбір, агрегування, множини та підсумок."""

from collections import Counter
from collections.abc import Iterable
from datetime import date
from typing import Any

from kzp_lab07.models import Booking, Priced, ReportSummary

# Числові метрики, дозволені в summarize; порожній набір дає для них 0.0.
METRICS = ("nights", "rate")


def select_active(bookings: list[Booking], reference_date: date) -> list[Booking]:
    """Відбирає активні бронювання, зберігаючи початковий порядок."""
    return [booking for booking in bookings if booking.is_active(reference_date)]


def rate_counts(bookings: list[Booking]) -> tuple[tuple[float, int], ...]:
    """Рахує бронювання за тарифом; пари впорядковані за зростанням тарифу."""
    counter = Counter(booking.rate for booking in bookings)
    return tuple(sorted(counter.items()))


def unique_guests(bookings: list[Booking]) -> set[str]:
    """Повертає множину унікальних гостей."""
    return {booking.guest for booking in bookings}


def occupancy(bookings: list[Booking], reference_date: date) -> tuple[int, int]:
    """Повертає кількість зайнятих номерів на опорну дату та кількість усіх номерів."""
    busy_rooms = {booking.room for booking in select_active(bookings, reference_date)}
    return len(busy_rooms), len({booking.room for booking in bookings})


def occupancy_percent(busy: int, total: int) -> float:
    """Відсоток зайнятих номерів; для порожнього набору 0.0."""
    return 0.0 if total == 0 else busy / total * 100


def longest_stay(bookings: list[Booking]) -> Booking | None:
    """Найдовше проживання; за однакової тривалості менший номер кімнати."""
    if not bookings:
        return None
    return max(bookings, key=lambda booking: (booking.nights, -booking.room))


def chronological(bookings: list[Booking]) -> list[Booking]:
    """Упорядковує бронювання за датою заїзду, а за рівності за номером кімнати."""
    return sorted(bookings, key=lambda booking: (booking.check_in, booking.room))


def total_revenue(items: Iterable[Priced]) -> float:
    """Сума повних вартостей. Працює з будь-яким об'єктом, що має total_price()."""
    return sum(item.total_price() for item in items)


def summarize(
    bookings: list[Booking],
    *metrics: str,
    minimum_nights: int = 0,
    **labels: str,
) -> dict[str, Any]:
    """Суми вибраних метрик для бронювань від minimum_nights ночей.

    metrics: назви з METRICS; labels: підписи ключів результату.
    """
    unknown = [metric for metric in metrics if metric not in METRICS]
    if unknown:
        raise ValueError(f"Невідома метрика: {unknown[0]}")
    selected = [booking for booking in bookings if booking.nights >= minimum_nights]
    result: dict[str, Any] = {"count": len(selected)}
    for metric in metrics:
        result[labels.get(metric, metric)] = sum(float(getattr(b, metric)) for b in selected)
    return result


def make_summary(bookings: list[Booking], reference_date: date) -> ReportSummary:
    """Збирає всі показники для звіту в незмінний об'єкт."""
    busy, total = occupancy(bookings, reference_date)
    totals = summarize(bookings, "nights", nights="total_nights")
    return ReportSummary(
        reference_date=reference_date,
        count=len(bookings),
        active_count=len(select_active(bookings, reference_date)),
        total_nights=int(totals["total_nights"]),
        busy_rooms=busy,
        total_rooms=total,
        occupancy_percent=occupancy_percent(busy, total),
        longest=longest_stay(bookings),
        rate_counts=rate_counts(bookings),
        guests=tuple(sorted(unique_guests(bookings))),
        total_revenue=total_revenue(bookings),
    )

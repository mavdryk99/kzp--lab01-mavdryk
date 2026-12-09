"""Обчислення над записами: відбір, агрегування, множини та підсумок."""

from datetime import date
from typing import Any

Record = dict[str, Any]

# Числові метрики, дозволені в summarize; порожній набір дає для них 0.0.
METRICS = ("nights", "rate")


def is_active(record: Record, reference_date: date) -> bool:
    """Повертає True, якщо ніч опорної дати входить у проживання.

    Заїзд вважається активним у день check_in, а день виїзду check_out вже вільний.
    """
    return record["check_in"] <= reference_date < record["check_out"]


def select_active(records: list[Record], reference_date: date) -> list[Record]:
    """Відбирає активні бронювання, зберігаючи початковий порядок."""
    return [record for record in records if is_active(record, reference_date)]


def rate_counts(records: list[Record]) -> dict[float, int]:
    """Рахує бронювання за тарифом; ключі впорядковані за зростанням."""
    rates = {record["rate"] for record in records}
    return {rate: sum(1 for record in records if record["rate"] == rate) for rate in sorted(rates)}


def unique_guests(records: list[Record]) -> set[str]:
    """Повертає множину унікальних гостей."""
    return {record["guest"] for record in records}


def occupancy(records: list[Record], reference_date: date) -> tuple[int, int]:
    """Повертає кількість зайнятих номерів на опорну дату та кількість усіх номерів."""
    busy_rooms = {record["room"] for record in select_active(records, reference_date)}
    all_rooms = {record["room"] for record in records}
    return len(busy_rooms), len(all_rooms)


def occupancy_percent(busy: int, total: int) -> float:
    """Обчислює відсоток зайнятих номерів; для порожнього набору дає 0.0."""
    return 0.0 if total == 0 else busy / total * 100


def longest_stay(records: list[Record]) -> Record | None:
    """Повертає найдовше проживання; за однакової тривалості менший номер кімнати."""
    if not records:
        return None
    return max(records, key=lambda record: (record["nights"], -record["room"]))


def summarize(
    records: list[Record],
    *metrics: str,
    minimum_nights: int = 0,
    **labels: str,
) -> dict[str, Any]:
    """Обчислює суми вибраних метрик для записів від minimum_nights ночей.

    metrics: назви числових метрик із METRICS; labels: підписи ключів результату.
    """
    unknown = [metric for metric in metrics if metric not in METRICS]
    if unknown:
        raise ValueError(f"Невідома метрика: {unknown[0]}")
    # Відбір виконується один раз, усі метрики використовують selected.
    selected = [record for record in records if record["nights"] >= minimum_nights]
    result: dict[str, Any] = {"count": len(selected)}
    for metric in metrics:
        result[labels.get(metric, metric)] = sum(float(record[metric]) for record in selected)
    return result


def make_summary(records: list[Record], reference_date: date) -> dict[str, Any]:
    """Збирає всі підсумкові показники для звіту."""
    busy, total = occupancy(records, reference_date)
    totals = summarize(records, "nights", nights="total_nights")
    return {
        "reference_date": reference_date,
        "count": len(records),
        "active_count": len(select_active(records, reference_date)),
        "total_nights": int(totals["total_nights"]),
        "busy_rooms": busy,
        "total_rooms": total,
        "occupancy_percent": occupancy_percent(busy, total),
        "longest": longest_stay(records),
        "rate_counts": rate_counts(records),
        "guests": sorted(unique_guests(records)),
    }

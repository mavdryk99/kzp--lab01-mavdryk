"""Форматування та запис текстового звіту."""

from pathlib import Path
from typing import Any


def format_report(summary: dict[str, Any]) -> str:
    """Форматує підсумок у детермінований текстовий звіт."""
    lines = [
        f"Опорна дата: {summary['reference_date'].isoformat()}",
        f"Записів: {summary['count']}",
        f"Активних бронювань: {summary['active_count']}",
        f"Усього ночей: {summary['total_nights']}",
        (
            f"Завантаження номерів: {summary['busy_rooms']} з {summary['total_rooms']} "
            f"({summary['occupancy_percent']:.2f}%)"
        ),
    ]

    longest = summary["longest"]
    if longest is None:
        lines.append("Найдовше проживання: немає")
    else:
        lines.append(
            f"Найдовше проживання, ночей: {longest['nights']} "
            f"(кімната {longest['room']}, {longest['guest']})"
        )

    rate_counts = summary["rate_counts"]
    if rate_counts:
        lines.append("Кількість за тарифом:")
        # Ключі вже відсортовані, тому порядок рядків не залежить від порядку у файлі.
        lines.extend(f"  {rate:.2f}: {amount}" for rate, amount in rate_counts.items())
    else:
        lines.append("Кількість за тарифом: немає")

    guests = summary["guests"]
    lines.append(f"Унікальних гостей: {len(guests)}")
    lines.append(f"Гості: {'; '.join(guests) if guests else 'немає'}")
    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Записує текстовий звіт у файл UTF-8 з переносом рядка LF."""
    path.parent.mkdir(parents=True, exist_ok=True)
    # with гарантує закриття файла навіть у разі помилки запису.
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)

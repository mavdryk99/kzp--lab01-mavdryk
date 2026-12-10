"""Форматування та запис текстового звіту."""

from pathlib import Path

from kzp_lab07.models import ReportSummary


def format_report(summary: ReportSummary) -> str:
    """Форматує підсумок у детермінований текстовий звіт."""
    lines = [
        f"Опорна дата: {summary.reference_date.isoformat()}",
        f"Записів: {summary.count}",
        f"Активних бронювань: {summary.active_count}",
        f"Усього ночей: {summary.total_nights}",
        (
            f"Завантаження номерів: {summary.busy_rooms} з {summary.total_rooms} "
            f"({summary.occupancy_percent:.2f}%)"
        ),
    ]

    longest = summary.longest
    if longest is None:
        lines.append("Найдовше проживання: немає")
    else:
        lines.append(
            f"Найдовше проживання, ночей: {longest.nights} "
            f"(кімната {longest.room}, {longest.guest})"
        )

    if summary.rate_counts:
        lines.append("Кількість за тарифом:")
        lines.extend(f"  {rate:.2f}: {amount}" for rate, amount in summary.rate_counts)
    else:
        lines.append("Кількість за тарифом: немає")

    lines.append(f"Унікальних гостей: {len(summary.guests)}")
    lines.append(f"Гості: {'; '.join(summary.guests) if summary.guests else 'немає'}")
    lines.append(f"Загальна вартість проживань: {summary.total_revenue:.2f}")
    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Записує текстовий звіт у файл UTF-8 з переносом рядка LF."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)

"""Тести командного рядка."""

from pathlib import Path

from kzp_lab07.cli import main

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "input.csv"
HEADER = "room,guest,check_in,check_out,rate\n"

EXPECTED_REPORT = (
    "Опорна дата: 2026-12-10\n"
    "Записів: 7\n"
    "Активних бронювань: 3\n"
    "Усього ночей: 28\n"
    "Завантаження номерів: 3 з 6 (50.00%)\n"
    "Найдовше проживання, ночей: 7 (кімната 150, Бойко, Андрій)\n"
    "Кількість за тарифом:\n"
    "  0.00: 1\n"
    "  1100.00: 1\n"
    "  1200.00: 2\n"
    "  1500.00: 1\n"
    "  2100.50: 1\n"
    "  2500.00: 1\n"
    "Унікальних гостей: 6\n"
    "Гості: Іваненко Олег; Бойко, Андрій; Гринюк Олена; Коваль Ігор; Мельник Ірина; "
    "Петренко Марія\n"
    "Загальна вартість проживань: 45652.75\n"
)


def test_main_success_on_project_data(tmp_path, capsys) -> None:
    """Успішний запуск на даних проєкту повертає 0 і записує очікуваний звіт."""
    output = tmp_path / "summary.txt"

    code = main([str(DATA_FILE), str(output)])

    assert code == 0
    assert output.read_text(encoding="utf-8") == EXPECTED_REPORT
    assert "Звіт записано" in capsys.readouterr().out


def test_main_with_empty_selection(tmp_path) -> None:
    """Опорна дата поза проживаннями дає порожній відбір, але успішний запуск."""
    output = tmp_path / "summary.txt"

    code = main([str(DATA_FILE), str(output), "--date", "2027-06-01"])

    assert code == 0
    assert "Активних бронювань: 0\n" in output.read_text(encoding="utf-8")


def test_main_header_only_input(write_csv, tmp_path) -> None:
    """Вхід без записів дає успішний нульовий звіт."""
    output = tmp_path / "summary.txt"

    assert main([str(write_csv(HEADER)), str(output)]) == 0
    assert "Записів: 0\n" in output.read_text(encoding="utf-8")


def test_main_returns_nonzero_for_corrupted_csv(write_csv, tmp_path, capsys) -> None:
    """Пошкоджений CSV дає код 1, зрозуміле повідомлення в stderr і не створює звіт."""
    output = tmp_path / "summary.txt"
    broken = write_csv(HEADER + "101,Гість,2026-12-08,2026-12-12,abc\n")

    code = main([str(broken), str(output)])

    assert code == 1
    assert "Рядок 2: поле rate має бути числом" in capsys.readouterr().err
    assert not output.exists()


def test_main_returns_nonzero_for_missing_file(tmp_path, capsys) -> None:
    """Відсутній вхідний файл дає код 1 і повідомлення без traceback."""
    code = main([str(tmp_path / "missing.csv"), str(tmp_path / "summary.txt")])

    assert code == 1
    assert "файл не знайдено" in capsys.readouterr().err

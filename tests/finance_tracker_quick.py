from datetime import date
from importlib.util import find_spec
from pathlib import Path
from shutil import which
import subprocess
import sys
from tempfile import gettempdir
from unittest.mock import Mock


def run_from_editor():
    test_file = Path(__file__).resolve()
    project = next(
        (folder for folder in test_file.parents if (folder / "finance_tracker").is_dir()),
        None,
    )
    if project is None:
        print("Положи этот файл в папку tests внутри проекта Finance Tracker.", file=sys.stderr)
        return 2

    args = ["-B", "-X", "utf8", "-m", "pytest", "-p", "no:cacheprovider",
            "-v", "--tb=short", str(test_file)]
    if find_spec("pytest") is not None:
        command = [sys.executable, *args]
    else:
        cached = Path(gettempdir()) / "finance-tracker-pytest" / "Scripts" / "python.exe"
        uv = which("uv")
        if cached.is_file():
            command = [str(cached), *args]
        elif uv:
            command = [uv, "run", "--no-project", "--with", "pytest", "python", *args]
        else:
            print("Установи pytest в выбранном интерпретаторе: python -m pip install pytest",
                  file=sys.stderr)
            return 2

    print("Проверки Finance Tracker", flush=True)
    return subprocess.call(command, cwd=project)


if __name__ == "__main__":
    raise SystemExit(run_from_editor())


import pytest

from finance_tracker.app import ExpenseTracker
from finance_tracker.storage import Storage
from finance_tracker.transactions import Transactions
from finance_tracker.validate_transaction import validate_transaction


@pytest.fixture
def entries():
    return [
        dict(id=1, date="2026-11-29", type="IN", amount=1000, category="Зарплата"),
        dict(id=2, date="2026-11-30", type="OUT", amount=80.5, category="Еда"),
        dict(id=3, date="2026-12-01", type="OUT", amount=20, category="Транспорт", note="Автобус"),
        dict(id=4, date="2026-12-07", type="OUT", amount=25, category="Еда"),
    ]


@pytest.fixture
def storage(tmp_path, entries):
    journal = Storage(tmp_path / "expenses.json", Mock())
    journal.save(entries)
    return journal


def test_amount_with_decimal_comma():
    result = validate_transaction("1 234,50", "OUT", " Еда ", "2026-12-03", "")
    assert result["amount"] == 1234.5
    assert result["category"] == "Еда"


def test_invalid_amounts_are_rejected():
    for amount in ("0", "-20", "abc", "nan", "inf"):
        with pytest.raises(ValueError, match="Введите сумму больше нуля"):
            validate_transaction(amount, "OUT", "Еда", "2026-12-03", "")


def test_impossible_date_is_rejected():
    with pytest.raises(ValueError, match="Дата должна быть"):
        validate_transaction("20", "OUT", "Еда", "2026-02-30", "")


def test_find_expense_by_comment(entries):
    rows = Transactions.filter(entries, "OUT", "автобус")
    assert [row["id"] for row in rows] == [3]


def test_period_includes_both_boundary_dates(entries):
    span = date(2026, 11, 30), date(2026, 12, 1)
    rows = Transactions.filter(entries, "ALL", "", date_range=span)
    assert [row["id"] for row in rows] == [3, 2]


def test_income_expense_and_counts(entries):
    assert Transactions.totals(entries) == (1000, 125.5, 1, 3)


def test_corrupt_journal_is_backed_up(tmp_path):
    path = tmp_path / "damaged.json"
    path.write_text("{broken", encoding="utf-8")
    notify = Mock()
    assert Storage(path, notify).load() == []
    assert path.with_suffix(".broken.json").read_text(encoding="utf-8") == "{broken"
    notify.assert_called_once()


def test_add_persists_operation_with_new_id(storage):
    transactions = Transactions(storage)
    values = validate_transaction("35", "OUT", "Еда", "2026-12-03", "")
    transactions.add(values)
    assert Storage(storage.path, Mock()).load()[-1] == {"id": 5, **values}


def test_edit_and_delete_change_only_selected_operation(storage, entries):
    transactions = Transactions(storage)
    assert transactions.edit(3, {"amount": 30})
    edited = list(entries)
    edited[2] = {**entries[2], "amount": 30}
    assert storage.load() == edited
    transactions.delete(3)
    assert storage.load() == [entries[0], entries[1], entries[3]]


def test_week_filter_keeps_overall_balance(storage, monkeypatch):
    import tkinter as tk

    class FixedDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 12, 3)

    monkeypatch.setattr("finance_tracker.app.date", FixedDate)
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk unavailable: {error}")
    try:
        view = ExpenseTracker(root, storage.path).view
        assert str(view.balance_card.value.cget("text")).startswith("874,50 ")
        view.period_menu.invoke(1)
        assert view.tree.get_children() == ("3", "2")
        assert str(view.balance_card.value.cget("text")).startswith("874,50 ")
    finally:
        root.destroy()

from datetime import date
import json
from pathlib import Path
import subprocess
import sys
import tkinter as tk
from unittest.mock import Mock

import pytest

from finance_tracker.animation import Animation
from finance_tracker.app import ExpenseTracker
from finance_tracker.blend_color import blend_color
from finance_tracker.is_in_month import is_in_month
from finance_tracker.is_in_period import is_in_period
from finance_tracker.money import money
from finance_tracker.pretty_date import pretty_date
from finance_tracker.storage import Storage
from finance_tracker.theme import THEMES, Theme
from finance_tracker.transactions import Transactions
from finance_tracker.validate_transaction import validate_transaction
from finance_tracker.widgets.rounded_points import rounded_points


@pytest.fixture
def entries():
    return [
        dict(id=1, date="2026-11-29", type="IN", amount=1000, category="Зарплата"),
        dict(id=2, date="2026-11-30", type="OUT", amount=80.5, category="Еда"),
        dict(id=3, date="2026-12-01", type="OUT", amount=20, category="Транспорт", note="Автобус"),
        dict(id=4, date="2026-12-03", type="IN", amount=500, category="Подработка"),
        dict(id=5, date="2026-12-07", type="OUT", amount=25, category="Еда"),
    ]


@pytest.fixture
def storage(tmp_path, entries):
    result = Storage(tmp_path / "expenses.json", Mock())
    result.save(entries)
    return result


@pytest.mark.parametrize(("raw", "expected"), [
    ("1 234,50", 1234.5), ("1\u00a0234,50", 1234.5), ("0,01", 0.01),
    ("42", 42), (" 12.50 ", 12.5), ("2e2", 200),
])
def test_amount_normalization(raw, expected):
    result = validate_transaction(raw, "OUT", " Еда ", " 2026-12-03 ", " Покупка ")
    assert result == dict(amount=expected, type="OUT", category="Еда",
                          date="2026-12-03", note="Покупка")


@pytest.mark.parametrize("raw", [
    "", " ", "abc", "0", "-1", "-0.01", "nan", "inf", "-inf", "1e999",
    "1,2,3", "₸120", "1.2,3",
])
def test_invalid_amount(raw):
    with pytest.raises(ValueError, match="Введите сумму больше нуля"):
        validate_transaction(raw, "OUT", "Еда", "2026-12-03", "")


@pytest.mark.parametrize(("category", "day"), [
    ("", "2026-12-03"), (" ", "2026-12-03"), ("Еда", ""), ("Еда", " "), ("", ""),
])
def test_required_category_and_date(category, day):
    with pytest.raises(ValueError, match="Заполните категорию и дату"):
        validate_transaction("100", "OUT", category, day, "")


@pytest.mark.parametrize("day", [
    "2026-02-29", "2026-02-30", "2026-04-31", "2026-13-01", "2026-00-01",
    "2026-12-00", "03.12.2026", "2026/12/03", "2026-12-03T14:00",
])
def test_invalid_calendar_date(day):
    with pytest.raises(ValueError, match="Дата должна быть"):
        validate_transaction("100", "OUT", "Еда", day, "")


@pytest.mark.parametrize("day", ["2024-02-29", "2026-01-01", "2026-12-31"])
def test_valid_calendar_date_and_optional_note(day):
    result = validate_transaction("100", "IN", "Зарплата", day, "")
    assert (result["date"], result["type"], result["note"]) == (day, "IN", "")


@pytest.mark.parametrize(("value", "expected"), [
    (0, "0,00"), (0.1, "0,10"), (1234.5, "1\u00a0234,50"),
    (-1234.5, "-1\u00a0234,50"), (1000000.01, "1\u00a0000\u00a0000,01"),
    (12.346, "12,35"),
])
def test_money_format(value, expected):
    assert money(value) == expected


@pytest.mark.parametrize(("value", "expected"), [
    ("2026-12-03", "03.12.2026"), ("2024-02-29", "29.02.2024"),
    ("2026-02-29", "2026-02-29"), ("", ""), ("не дата", "не дата"),
])
def test_date_display(value, expected):
    assert pretty_date(value) == expected


@pytest.mark.parametrize(("day", "expected"), [
    ("2026-12-01", True), ("2026-12-31", True), ("2026-11-30", False),
    ("2027-12-01", False), ("2026-12-32", False), ("bad", False),
])
def test_month_predicate(day, expected):
    assert is_in_month(day, date(2026, 12, 3)) is expected


@pytest.mark.parametrize(("day", "expected"), [
    ("2026-11-29", False), ("2026-11-30", True), ("2026-12-01", True),
    ("2026-12-03", True), ("2026-12-04", False), ("2026-02-29", False),
])
def test_period_predicate(day, expected):
    assert is_in_period(day, date(2026, 11, 30), date(2026, 12, 3)) is expected


@pytest.mark.parametrize(("mode", "query", "expected"), [
    ("ALL", "", [5, 4, 3, 2, 1]), ("IN", "", [4, 1]), ("OUT", "", [5, 3, 2]),
    ("OUT", "автобус", [3]), ("OUT", "еда", [5, 2]), ("IN", "автобус", []),
    ("ALL", "работ", [4]), ("ALL", "несуществующая категория", []),
])
def test_filter_by_type_and_search(entries, mode, query, expected):
    assert [row["id"] for row in Transactions.filter(entries, mode, query)] == expected


@pytest.mark.parametrize(("mode", "query", "month", "span", "expected"), [
    ("ALL", "", date(2026, 12, 3), None, [5, 4, 3]),
    ("ALL", "", date(2025, 12, 3), None, []),
    ("ALL", "", None, (date(2026, 11, 30), date(2026, 12, 3)), [4, 3, 2]),
    ("ALL", "", None, (date(2026, 12, 3), date(2026, 12, 3)), [4]),
    ("OUT", "еда", None, (date(2026, 11, 30), date(2026, 12, 3)), [2]),
    ("IN", "", date(2026, 12, 3), None, [4]),
])
def test_period_combines_with_filters(entries, mode, query, month, span, expected):
    rows = Transactions.filter(entries, mode, query, month=month, date_range=span)
    assert [row["id"] for row in rows] == expected


def test_equal_dates_sort_by_id_without_reordering_input(entries):
    rows = [entries[3], {**entries[3], "id": 7}, {**entries[3], "id": 6}]
    assert [row["id"] for row in Transactions.filter(rows, "ALL", "")] == [7, 6, 4]
    assert [row["id"] for row in rows] == [4, 7, 6]


@pytest.mark.parametrize(("mode", "expected"), [
    ("ALL", (1500, 125.5, 2, 3)), ("IN", (1500, 0, 2, 0)),
    ("OUT", (0, 125.5, 0, 3)), ("empty", (0, 0, 0, 0)),
])
def test_totals(entries, mode, expected):
    rows = [] if mode == "empty" else Transactions.filter(entries, mode, "")
    assert Transactions.totals(rows) == expected


def test_empty_journal_is_created(tmp_path):
    path = tmp_path / "new.json"
    report_error = Mock()
    assert Storage(path, report_error).load() == []
    assert json.loads(path.read_text(encoding="utf-8")) == {"transactions": []}
    report_error.assert_not_called()


def test_storage_reopens_existing_unicode_journal(storage, entries):
    reader = Storage(storage.path, Mock())
    assert reader.load() == entries
    assert "Транспорт" in storage.path.read_text(encoding="utf-8")


@pytest.mark.parametrize("bad_data", [
    "{oops", '{"transactions": {}}', "[]", "null", "{}", '{"transactions": null}', "",
])
def test_storage_recovers_from_invalid_json(tmp_path, bad_data):
    path = tmp_path / "damaged.json"
    path.write_text(bad_data, encoding="utf-8")
    report_error = Mock()
    storage = Storage(path, report_error)
    assert storage.load() == []
    assert path.with_suffix(".broken.json").read_bytes() == bad_data.encode("utf-8")
    assert json.loads(path.read_text(encoding="utf-8")) == {"transactions": []}
    report_error.assert_called_once()
    assert storage.load() == []
    report_error.assert_called_once()


@pytest.mark.parametrize(("existing_ids", "next_id"), [([], 1), ([8, 2, 5], 9)])
def test_new_identifier_uses_largest_existing_number(storage, entries, existing_ids, next_id):
    seeded = [{**row, "id": value} for row, value in zip(entries, existing_ids)]
    storage.save(seeded)
    fields = validate_transaction("250,75", "OUT", "Еда", "2026-12-03", "")
    Transactions(storage).add(fields)
    assert storage.load() == [*seeded, {"id": next_id, **fields}]


def test_edit_updates_only_matching_entry(storage, entries):
    assert Transactions(storage).edit(3, {"amount": 250.75, "note": "Билет"})
    expected = list(entries)
    expected[2] = {**entries[2], "amount": 250.75, "note": "Билет"}
    assert storage.load() == expected


def test_edit_unknown_id_does_not_save(storage):
    before = storage.path.read_bytes()
    assert not Transactions(storage).edit(99, {"amount": 0})
    assert storage.path.read_bytes() == before


@pytest.mark.parametrize("transaction_id", [1, 3, 5, 99])
def test_delete_removes_only_requested_entry(storage, entries, transaction_id):
    Transactions(storage).delete(transaction_id)
    assert storage.load() == [row for row in entries if row["id"] != transaction_id]


@pytest.fixture
def tracker(storage, monkeypatch):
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
        result = ExpenseTracker(root, storage.path)
        root.update_idletasks()
        yield result
    finally:
        root.destroy()


@pytest.mark.parametrize(("index", "period", "expected"), [
    (0, "ALL", ("5", "4", "3", "2", "1")),
    (1, "WEEK", ("4", "3", "2")),
    (2, "MONTH", ("5", "4", "3")),
    (3, "CUSTOM", ("4", "3")),
])
def test_period_menu_preserves_overall_balance(tracker, index, period, expected):
    view = tracker.view
    balance = str(view.balance_card.value.cget("text"))
    assert balance.startswith("1\u00a0374,50")
    view.period_menu.invoke(index)
    assert view.period_var.get() == period
    assert bool(view.period_fields.winfo_manager()) == (period == "CUSTOM")
    assert view.tree.get_children() == expected
    assert str(view.balance_card.value.cget("text")) == balance


@pytest.mark.parametrize(("start", "end", "expected"), [
    ("2026-11-30", "2026-12-03", ("4", "3", "2")),
    ("2026-12-03", "2026-12-03", ("4",)),
    (" 2026-12-01 ", " 2026-12-07 ", ("5", "4", "3")),
    ("2025-01-01", "2025-01-31", ()),
])
def test_custom_dates_are_inclusive_and_normalized(tracker, start, end, expected):
    view = tracker.view
    view.period_var.set("CUSTOM")
    view.period_start_var.set(start)
    view.period_end_var.set(end)
    view.apply_period_button.command()
    assert view.tree.get_children() == expected
    assert (view.period_start_var.get(), view.period_end_var.get()) == (start.strip(), end.strip())
    view.period_var.set("ALL")
    view.period_var.set("CUSTOM")
    assert view.tree.get_children() == expected


@pytest.mark.parametrize(("start", "end", "message"), [
    ("2026-12-06", "2026-12-05", "Дата начала должна быть не позже даты окончания"),
    ("2026-02-30", "2026-12-06", "Введите даты в формате ГГГГ-ММ-ДД"),
    ("2026-12-05", "", "Введите даты в формате ГГГГ-ММ-ДД"),
])
def test_invalid_custom_period_preserves_last_good_results(tracker, start, end, message):
    view = tracker.view
    view.period_var.set("CUSTOM")
    previous = tracker.date_range
    previous_rows = view.tree.get_children()
    view.period_start_var.set(start)
    view.period_end_var.set(end)
    view.apply_period_button.command()
    assert tracker.date_range == previous
    assert view.tree.get_children() == previous_rows
    assert str(view.toast.cget("text")) == message


@pytest.mark.parametrize(("mode", "query", "ids", "income", "expense"), [
    ("ALL", "  АВТОБУС  ", ("3",), 0, 20),
    ("IN", "  подработка ", ("4",), 500, 0),
    ("OUT", "еда", ("5", "2"), 0, 105.5),
    ("IN", "еда", (), 0, 0),
])
def test_visible_totals_follow_type_and_search(tracker, mode, query, ids, income, expense):
    view = tracker.view
    balance = str(view.balance_card.value.cget("text"))
    view.filter_var.set(mode)
    view.search_var.set(query)
    assert view.tree.get_children() == ids
    assert str(view.count_label.cget("text")) == f"Показано: {len(ids)} из 5"
    assert str(view.income_card.value.cget("text")).startswith(f"{money(income)} ")
    assert str(view.expense_card.value.cget("text")).startswith(f"{money(expense)} ")
    assert str(view.balance_card.value.cget("text")) == balance


def test_display_distinguishes_empty_journal_from_no_matches(tracker, storage):
    view = tracker.view
    view.search_var.set("несуществующая категория")
    assert str(view.empty_label.cget("text")) == "Ничего не найдено"
    storage.save([])
    tracker.refresh_data()
    assert str(view.empty_label.cget("text")).startswith("Операций пока нет")
    assert str(view.balance_card.value.cget("text")).startswith("0,00 ")


def test_select_populates_fields_and_filter_can_clear_selection(tracker):
    view = tracker.view
    view.tree.selection_set("3")
    tracker.on_select()
    assert tracker.selected_id == 3
    assert view.amount_var.get() == "20"
    assert view.category_var.get() == "Транспорт"
    assert view.note_var.get() == "Автобус"
    assert view.date_var.get() == "2026-12-01"
    view.search_var.set("автобус")
    assert view.tree.selection() == ("3",)
    view.filter_var.set("IN")
    assert tracker.selected_id is None
    assert view.amount_var.get() == ""


@pytest.mark.parametrize(("kind", "expected_balance"), [("IN", 1399.5), ("OUT", 1349.5)])
def test_submit_adds_record_and_updates_balance(tracker, storage, kind, expected_balance):
    view = tracker.view
    view.type_var.set(kind)
    view.amount_var.set("25")
    view.category_var.set("Проверка")
    view.submit_button.command()
    assert storage.load()[-1]["amount"] == 25
    assert storage.load()[-1]["type"] == kind
    assert view.tree.exists("6")
    assert view.amount_var.get() == ""
    assert str(view.balance_card.value.cget("text")).startswith(f"{money(expected_balance)} ")


def test_invalid_submit_preserves_journal(tracker, storage):
    view = tracker.view
    previous = storage.path.read_bytes()
    view.amount_var.set("nan")
    view.category_var.set("Еда")
    view.submit_button.command()
    assert storage.path.read_bytes() == previous
    assert view.amount_var.get() == "nan"
    assert str(view.toast.cget("text")) == "Введите сумму больше нуля"


def test_edit_preserves_identifier_and_changes_balance(tracker, storage):
    view = tracker.view
    view.tree.selection_set("3")
    tracker.on_select()
    view.amount_var.set("120")
    view.submit_button.command()
    assert len(storage.load()) == 5
    assert next(row for row in storage.load() if row["id"] == 3)["amount"] == 120
    assert str(view.balance_card.value.cget("text")).startswith(f"{money(1274.5)} ")
    assert tracker.selected_id is None


@pytest.mark.parametrize("confirm", [True, False])
def test_delete_respects_confirmation(tracker, storage, monkeypatch, confirm):
    view = tracker.view
    view.tree.selection_set("3")
    tracker.on_select()
    dialog = Mock(return_value=confirm)
    monkeypatch.setattr("finance_tracker.app.messagebox.askyesno", dialog)
    view.delete_button.command()
    dialog.assert_called_once()
    assert any(row["id"] == 3 for row in storage.load()) is not confirm
    assert view.tree.exists("3") is not confirm


def test_delete_without_selection_does_not_open_dialog(tracker, storage, monkeypatch):
    dialog = Mock()
    monkeypatch.setattr("finance_tracker.app.messagebox.askyesno", dialog)
    tracker.view.delete_button.command()
    assert len(storage.load()) == 5
    dialog.assert_not_called()


@pytest.mark.parametrize(("kind", "color"), [("success", "income"), ("error", "expense"), ("info", "accent")])
def test_toast_shows_text_and_theme_color(tracker, kind, color):
    view = tracker.view
    view.toast.show("Проверка", kind)
    assert str(view.toast.cget("text")) == "Проверка"
    assert str(view.toast.cget("bg")) == view.theme.color(color)
    view.theme_button.command()
    assert str(view.toast.cget("bg")) == THEMES["dark"][color]


def test_theme_switch_is_instant_and_keeps_rows(tracker):
    view = tracker.view
    rows = view.tree.get_children()
    for name in ("dark", "light"):
        view.theme_button.command()
        assert view.theme.name == name
        assert str(view.root.cget("bg")) == THEMES[name]["bg"]
        assert view.tree.get_children() == rows


def test_theme_removes_destroyed_listeners():
    theme = Theme()
    callback = Mock(side_effect=[None, tk.TclError("destroyed")])
    theme.listen(callback)
    theme.toggle()
    theme.toggle()
    assert callback.call_count == 2
    assert theme.color("#123456") == "#123456"


@pytest.mark.parametrize(("progress", "expected"), [(0, "#000000"), (0.5, "#808080"), (1, "#FFFFFF")])
def test_color_interpolation(progress, expected):
    assert blend_color("#000000", "#ffffff", progress) == expected


@pytest.mark.parametrize(("radius", "start_x"), [(-4, 0), (3, 3), (100, 4)])
def test_rounded_rectangle_clamps_radius(radius, start_x):
    points = rounded_points(0, 0, 20, 8, radius)
    assert points[0] == start_x
    assert all(0 <= x <= 20 for x in points[::2])
    assert all(0 <= y <= 8 for y in points[1::2])


def test_animation_ticks_to_completion(monkeypatch):
    now = 10.0
    monkeypatch.setattr("finance_tracker.animation.monotonic", lambda: now)
    widget = Mock()
    draw, done = Mock(), Mock()
    animation = Animation(widget)
    animation.start(200, draw, done)
    draw.assert_called_once_with(0.0)
    now = 10.1
    widget.after.call_args.args[1]()
    assert draw.call_args.args[0] == pytest.approx(0.5)
    now = 10.21
    widget.after.call_args.args[1]()
    draw.assert_called_with(1.0)
    done.assert_called_once()
    assert animation.job is None


def test_restart_animation_cancels_previous_job(monkeypatch):
    monkeypatch.setattr("finance_tracker.animation.monotonic", lambda: 10.0)
    widget = Mock()
    widget.after.side_effect = ["old-job", "new-job"]
    animation = Animation(widget)
    animation.start(150, Mock())
    animation.start(150, Mock())
    widget.after_cancel.assert_called_once_with("old-job")
    assert animation.job == "new-job"


@pytest.mark.parametrize("mode", ["script", "module"])
def test_launch_help_without_opening_window(mode, tmp_path):
    project = Path(__file__).resolve().parents[1]
    if mode == "module":
        args, cwd = ["-m", "finance_tracker.main"], project
    else:
        args, cwd = [str(project / "finance_tracker/main.py")], tmp_path
    result = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", *args, "--help"],
        cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=15,
    )
    assert result.returncode == 0, result.stderr
    assert "Finance Tracker" in result.stdout
    assert "--data" in result.stdout

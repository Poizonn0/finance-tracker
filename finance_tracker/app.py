from datetime import date, datetime, timedelta
from tkinter import messagebox

from .config import CURRENCY, FILE_NAME
from .money import money
from .pretty_date import pretty_date
from .storage import Storage
from .transactions import Transactions
from .validate_transaction import validate_transaction
from .view import TrackerView


class ExpenseTracker:
    def __init__(self, root, data_path=FILE_NAME):
        self.operations = Transactions(Storage(data_path, messagebox.showerror))
        self.transactions = []
        self.selected_id = None
        today = date.today()
        self.date_range = today.replace(day=1), today
        self.view = TrackerView(root, self)
        self.refresh_data()

    def refresh_data(self):
        self.transactions = self.operations.load()
        income, expense, _, _ = self.operations.totals(self.transactions)
        self.view.balance_card.update_values(
            f"{money(income - expense)} {CURRENCY}", "За всё время"
        )
        self.render_table()

    def update_totals(self, rows):
        income, expense, count_in, count_out = self.operations.totals(rows)
        share = f"{expense / income * 100:.0f}% от дохода" if income else f"Операций: {count_out}"
        self.view.income_card.update_values(f"{money(income)} {CURRENCY}", f"Операций: {count_in}")
        self.view.expense_card.update_values(f"{money(expense)} {CURRENCY}", share)

    def apply_date_range(self):
        try:
            start, end = (
                datetime.strptime(value.get().strip(), "%Y-%m-%d").date()
                for value in (self.view.period_start_var, self.view.period_end_var)
            )
        except ValueError:
            self.view.toast.show("Введите даты в формате ГГГГ-ММ-ДД", "error")
            return
        if start > end:
            self.view.toast.show("Дата начала должна быть не позже даты окончания", "error")
            return

        self.date_range = start, end
        self.view.period_start_var.set(start.isoformat())
        self.view.period_end_var.set(end.isoformat())
        self.render_table()

    def render_table(self):
        mode = self.view.filter_var.get()
        query = self.view.search_var.get().strip().lower()
        period = self.view.period_var.get()
        month = date.today() if period == "MONTH" else None
        date_range = self.date_range if period == "CUSTOM" else None
        if period == "WEEK":
            today = date.today()
            monday = today - timedelta(days=today.weekday())
            date_range = monday, monday + timedelta(days=6)
        rows = self.operations.filter(self.transactions, mode, query, month, date_range)

        tree = self.view.tree
        selected_item = str(self.selected_id) if self.selected_id is not None else None
        tree.delete(*tree.get_children())
        for tr in rows:
            note = tr.get("note", "")
            amount = float(tr["amount"])
            if tr["type"] == "IN":
                type_text, amount_text = "↓ Доход", f"+ {money(amount)} {CURRENCY}"
            else:
                type_text, amount_text = "↑ Расход", f"− {money(amount)} {CURRENCY}"
            self.view.tree.insert(
                "", "end", iid=str(tr["id"]),
                values=(tr["id"], pretty_date(tr["date"]), tr["category"],
                        note, type_text, amount_text),
                tags=(tr["type"],)
            )
        if selected_item is not None:
            if tree.exists(selected_item):
                tree.selection_set(selected_item)
            else:
                self.clear_form()

        self.update_totals(rows)
        shown = len(rows)

        self.view.count_label.configure(text=f"Показано: {shown} из {len(self.transactions)}")
        if period == "CUSTOM":
            start, end = self.date_range
            self.view.applied_period_label.configure(text=f"Период {start:%d.%m.%Y} – {end:%d.%m.%Y}")
        if shown:
            self.view.empty_label.place_forget()
        else:
            text = ("Операций пока нет — добавьте первую слева"
                    if not self.transactions else "Ничего не найдено")
            self.view.empty_label.configure(text=text)
            self.view.empty_label.place(relx=0.5, rely=0.45, anchor="center")

    def validate_form(self):
        try:
            return validate_transaction(
                self.view.amount_var.get(),
                self.view.type_var.get(),
                self.view.category_var.get(),
                self.view.date_var.get(),
                self.view.note_var.get(),
            )
        except ValueError as error:
            self.view.toast.show(str(error), "error")
            return None

    def submit(self):
        if self.selected_id is None:
            self.add_transaction()
        else:
            self.edit_transaction()

    def add_transaction(self):
        values = self.validate_form()
        if values is None:
            return
        self.operations.add(values)
        self.clear_form()
        self.refresh_data()
        self.view.toast.show("Операция добавлена")

    def on_select(self, event=None):
        selected = self.view.tree.selection()
        if not selected:
            return
        transaction_id = int(self.view.tree.item(selected[0], "values")[0])
        if transaction_id == self.selected_id:
            return
        self.selected_id = transaction_id
        for tr in self.operations.load():
            if tr["id"] == self.selected_id:
                self.view.type_var.set(tr["type"])
                self.view.amount_var.set(str(tr["amount"]))
                self.view.category_var.set(tr["category"])
                self.view.date_var.set(tr["date"])
                self.view.note_var.set(tr.get("note", ""))
                self.view.form_title.config(text=f"Редактирование №{self.selected_id}")
                self.view.submit_button.set_text("✓  Сохранить изменения")
                self.view.clear_button.set_text("Отмена")
                break

    def edit_transaction(self):
        values = self.validate_form()
        if values is None:
            return
        if not self.operations.edit(self.selected_id, values):
            self.view.toast.show("Запись не найдена", "error")
            return
        self.clear_form()
        self.refresh_data()
        self.view.toast.show("Изменения сохранены")

    def delete_transaction(self):
        if self.selected_id is None:
            self.view.toast.show("Выберите запись в таблице", "info")
            return
        if not messagebox.askyesno("Подтверждение", "Удалить выбранную операцию?"):
            return
        self.operations.delete(self.selected_id)
        self.clear_form()
        self.refresh_data()
        self.view.toast.show("Операция удалена")

    def clear_form(self):
        self.selected_id = None
        self.view.amount_var.set("")
        self.view.type_var.set("OUT")
        self.view.category_var.set("")
        self.view.date_var.set(date.today().isoformat())
        self.view.note_var.set("")
        self.view.form_title.config(text="Новая операция")
        self.view.submit_button.set_text("＋  Добавить операцию")
        self.view.clear_button.set_text("Очистить")
        for item in self.view.tree.selection():
            self.view.tree.selection_remove(item)

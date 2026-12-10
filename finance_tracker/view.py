from datetime import date
import tkinter as tk
from tkinter import ttk

from .config import CURRENCY, FONT, IN_CATEGORIES, OUT_CATEGORIES
from .theme import Theme
from .widgets.rounded_frame import RoundedFrame
from .widgets.rounded_button import RoundedButton
from .widgets.segmented_control import SegmentedControl
from .widgets.labeled_entry import LabeledEntry
from .widgets.stat_card import StatCard
from .widgets.toast import Toast


PERIOD_LABELS = {
    "ALL": "Всё время",
    "WEEK": "Эта неделя",
    "MONTH": "Этот месяц",
    "CUSTOM": "Свой период",
}


class TrackerView:
    def __init__(self, root, actions):
        self.actions = actions
        self.root = root
        self.root.title("Finance Tracker — Учёт расходов")
        height = min(860, self.root.winfo_screenheight() - 90)
        self.root.geometry(f"1240x{height}")
        self.root.minsize(1100, min(800, height))

        self.theme = Theme()
        self.theme.paint(self.root, bg="bg")

        self.amount_var = tk.StringVar()
        self.type_var = tk.StringVar(value="OUT")
        self.category_var = tk.StringVar()
        self.date_var = tk.StringVar(value=date.today().isoformat())
        self.note_var = tk.StringVar()
        self.filter_var = tk.StringVar(value="ALL")
        self.search_var = tk.StringVar()
        self.period_var = tk.StringVar(value="ALL")
        start, end = actions.date_range
        self.period_start_var = tk.StringVar(value=start.isoformat())
        self.period_end_var = tk.StringVar(value=end.isoformat())

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.setup_scrollbar_layout()

        self.build_interface()
        self.style.configure("Modern.Treeview", rowheight=44, borderwidth=0,
                             relief="flat", font=(FONT, 10))
        self.style.configure("Modern.Treeview.Heading", font=(FONT, 9, "bold"),
                             padding=(10, 10), relief="flat", borderwidth=0)
        self.style.configure("Modern.Vertical.TScrollbar", gripcount=0, width=8, relief="flat")
        self.theme.listen(self.apply_ttk_style)
        self.toast = Toast(self.root, self.theme)

        self.type_var.trace_add("write", lambda *_: self.build_chips())
        self.filter_var.trace_add("write", lambda *_: self.actions.render_table())
        self.period_var.trace_add("write", self.show_date_range)
        self.search_var.trace_add("write", lambda *_: self.actions.render_table())

        self.build_chips()

    def make_frame(self, parent, bg="bg", **kw):
        frame = tk.Frame(parent, **kw)
        self.theme.paint(frame, bg=bg)
        return frame

    def make_label(self, parent, text, size=10, bold=False, bg="bg", fg="text", **kw):
        font = (FONT, size, "bold") if bold else (FONT, size)
        label = tk.Label(parent, text=text, font=font, **kw)
        self.theme.paint(label, bg=bg, fg=fg)
        return label

    def build_interface(self):
        t = self.theme
        main = self.make_frame(self.root, padx=28, pady=22)
        main.pack(fill="both", expand=True)

        # Шапка
        header = self.make_frame(main)
        header.pack(fill="x")
        titles = self.make_frame(header)
        titles.pack(side="left")
        self.make_label(titles, "Finance Tracker", 24, True, anchor="w").pack(anchor="w")
        self.make_label(titles, "Управление личными доходами и расходами", 10,
                        fg="muted", anchor="w").pack(anchor="w", pady=(2, 0))
        self.theme_button = RoundedButton(header, t, "", self.toggle_theme,
                                          surface="bg", width=170, height=40)
        self.theme_button.pack(side="right")
        t.listen(self.update_theme_button)

        # Карточки статистики
        stats = self.make_frame(main)
        stats.pack(fill="x", pady=(18, 18))
        for i in range(3):
            stats.columnconfigure(i, weight=1, uniform="stats")
        self.income_card = StatCard(stats, t, "ДОХОДЫ", "↓", "income")
        self.expense_card = StatCard(stats, t, "РАСХОДЫ", "↑", "expense")
        self.balance_card = StatCard(stats, t, "БАЛАНС", CURRENCY, None, filled=True)
        for i, card in enumerate((self.income_card, self.expense_card, self.balance_card)):
            card.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 16, 0))

        body = self.make_frame(main)
        body.pack(fill="both", expand=True)

        # ----- Левая панель: форма -----
        self.sidebar = RoundedFrame(body, t, width=340, pad=20)
        self.sidebar.pack(side="left", fill="y", padx=(0, 18))
        form = self.sidebar.inner

        self.form_title = self.make_label(form, "Новая операция", 15, True,
                                          bg="card", anchor="w")
        self.form_title.pack(fill="x", pady=(0, 14))

        SegmentedControl(
            form, t,
            [("OUT", "Расход", "expense"), ("IN", "Доход", "income")],
            self.type_var
        ).pack(fill="x", pady=(0, 14))

        row = self.make_frame(form, bg="card")
        row.pack(fill="x")
        row.columnconfigure(0, weight=1, uniform="f")
        row.columnconfigure(1, weight=1, uniform="f")
        self.amount_field = LabeledEntry(row, t, "СУММА", self.amount_var, icon=CURRENCY)
        self.amount_field.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.date_field = LabeledEntry(row, t, "ДАТА", self.date_var)
        self.date_field.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        self.category_field = LabeledEntry(form, t, "КАТЕГОРИЯ", self.category_var)
        self.category_field.pack(fill="x", pady=(12, 0))

        self.chips = self.make_frame(form, bg="card")
        self.chips.pack(fill="x", pady=(8, 0))
        for i in range(3):
            self.chips.columnconfigure(i, weight=1, uniform="chips")

        self.note_field = LabeledEntry(form, t, "КОММЕНТАРИЙ", self.note_var)
        self.note_field.pack(fill="x", pady=(8, 0))

        self.submit_button = RoundedButton(form, t, "＋  Добавить операцию", self.actions.submit,
                                           variant="primary")
        self.submit_button.pack(fill="x", pady=(16, 0))

        buttons = self.make_frame(form, bg="card")
        buttons.pack(fill="x", pady=(8, 0))
        buttons.columnconfigure(0, weight=1, uniform="b")
        buttons.columnconfigure(1, weight=1, uniform="b")
        self.clear_button = RoundedButton(buttons, t, "Очистить", self.actions.clear_form, height=40)
        self.clear_button.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.delete_button = RoundedButton(buttons, t, "Удалить", self.actions.delete_transaction,
                                           variant="danger", height=40)
        self.delete_button.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        for field in (self.amount_field, self.date_field, self.category_field, self.note_field):
            field.entry.bind("<Return>", lambda e: self.actions.submit())
        self.root.bind("<Escape>", lambda e: self.actions.clear_form())

        # ----- Правая панель: таблица -----
        panel = RoundedFrame(body, t, pad=22)
        panel.pack(side="left", fill="both", expand=True)
        box = panel.inner

        top = self.make_frame(box, bg="card")
        top.pack(fill="x", pady=(0, 14))
        title_wrap = self.make_frame(top, bg="card")
        title_wrap.pack(side="left")
        self.make_label(title_wrap, "История операций", 15, True, bg="card",
                        anchor="w").pack(anchor="w")
        self.count_label = self.make_label(title_wrap, "", 9, bg="card", fg="muted", anchor="w")
        self.count_label.pack(anchor="w")

        self.build_period_menu(top)

        self.period_fields = self.make_frame(box, bg="card")
        self.build_date_range_fields()

        filters = self.make_frame(box, bg="card")
        self.history_filters = filters
        filters.pack(fill="x", pady=(0, 14))
        LabeledEntry(filters, t, None, self.search_var, icon="⌕", width=210).pack(side="right")
        SegmentedControl(
            filters, t,
            [("ALL", "Все", "accent"), ("IN", "Доходы", "income"), ("OUT", "Расходы", "expense")],
            self.filter_var, width=250
        ).pack(side="right", padx=(0, 12))

        wrap = self.make_frame(box, bg="card")
        wrap.pack(fill="both", expand=True)

        columns = ("id", "date", "category", "note", "type", "amount")
        self.tree = ttk.Treeview(wrap, columns=columns, show="headings",
                                 style="Modern.Treeview", selectmode="browse")
        spec = {
            "id": ("№", 50, "center", False),
            "date": ("Дата", 110, "center", False),
            "category": ("Категория", 150, "w", False),
            "note": ("Комментарий", 220, "w", True),
            "type": ("Тип", 100, "center", False),
            "amount": ("Сумма", 150, "e", False),
        }
        for key, (title, width, anchor, stretch) in spec.items():
            self.tree.heading(key, text=title, anchor=anchor)
            self.tree.column(key, width=width, anchor=anchor, stretch=stretch)

        scrollbar = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview,
                                  style="Modern.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y", padx=(8, 0))
        self.tree.bind("<<TreeviewSelect>>", self.actions.on_select)

        self.empty_label = tk.Label(self.tree, text="", font=(FONT, 11))
        t.paint(self.empty_label, bg="card", fg="muted")

    def build_period_menu(self, parent):
        self.period_button = RoundedButton(
            parent, self.theme, f"{PERIOD_LABELS['ALL']}   ☰",
            self.open_period_menu, width=152, takefocus=True
        )
        self.period_button.pack(side="right")
        for key in ("<Return>", "<space>", "<Down>"):
            self.period_button.bind(key, self.open_period_menu)

        self.period_menu = tk.Menu(self.period_button, tearoff=False, font=(FONT, 10))
        self.theme.paint(self.period_menu, bg="card", fg="text", activebackground="selected",
                         activeforeground="text", selectcolor="accent")
        for value, label in PERIOD_LABELS.items():
            self.period_menu.add_radiobutton(label=label, value=value, variable=self.period_var)

    def open_period_menu(self, event=None):
        button = self.period_button
        x = button.winfo_rootx() + max(0, button.winfo_width() - self.period_menu.winfo_reqwidth())
        y = button.winfo_rooty() + button.winfo_height()
        try:
            self.period_menu.tk_popup(x, y)
        finally:
            self.period_menu.grab_release()
        return "break"

    def build_date_range_fields(self):
        panel = self.period_fields
        panel.columnconfigure(0, weight=1, uniform="period")
        panel.columnconfigure(1, weight=1, uniform="period")
        start = LabeledEntry(panel, self.theme, "С · ГГГГ-ММ-ДД", self.period_start_var)
        end = LabeledEntry(panel, self.theme, "ПО · ГГГГ-ММ-ДД", self.period_end_var)
        start.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        end.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.apply_period_button = RoundedButton(
            panel, self.theme, "Применить", self.actions.apply_date_range,
            width=110, variant="primary"
        )
        self.apply_period_button.grid(row=0, column=2, sticky="s")
        self.applied_period_label = self.make_label(panel, "", 9, bg="card", fg="muted")
        self.applied_period_label.grid(row=1, column=0, columnspan=3, sticky="w", pady=(4, 0))
        for field in (start, end):
            field.entry.bind("<Return>", lambda event: self.actions.apply_date_range())

    def show_date_range(self, *_):
        period = self.period_var.get()
        self.period_button.set_text(f"{PERIOD_LABELS[period]}   ☰")
        if period == "CUSTOM":
            start, end = self.actions.date_range
            self.period_start_var.set(start.isoformat())
            self.period_end_var.set(end.isoformat())
            self.period_fields.pack(fill="x", before=self.history_filters, pady=(0, 14))
        else:
            self.period_fields.pack_forget()
        self.actions.render_table()

    def build_chips(self):
        """Быстрые категории под полем «Категория» (зависят от типа операции)."""
        for widget in self.chips.winfo_children():
            widget.destroy()
        names = IN_CATEGORIES if self.type_var.get() == "IN" else OUT_CATEGORIES
        for i, name in enumerate(names):
            chip = RoundedButton(
                self.chips, self.theme, name,
                lambda n=name: self.category_var.set(n),
                surface="card", height=30, radius=15, font_size=9
            )
            chip.grid(row=i // 3, column=i % 3, sticky="ew",
                      padx=(0 if i % 3 == 0 else 4, 0), pady=(0, 4))

    def setup_scrollbar_layout(self):
        self.style.layout("Modern.Vertical.TScrollbar", [
            ("Vertical.Scrollbar.trough", {
                "sticky": "ns",
                "children": [("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]
            })
        ])

    def apply_ttk_style(self):
        c = self.theme.c
        s = self.style
        s.configure(
            "Modern.Treeview", background=c["card"], fieldbackground=c["card"],
            foreground=c["text"],
            bordercolor=c["card"], lightcolor=c["card"], darkcolor=c["card"]
        )
        s.map("Modern.Treeview",
              background=[("selected", c["selected"])],
              foreground=[("selected", c["text"])])
        s.configure(
            "Modern.Treeview.Heading", background=c["card"], foreground=c["muted"],
            bordercolor=c["card"], lightcolor=c["card"], darkcolor=c["card"]
        )
        s.map("Modern.Treeview.Heading", background=[("active", c["card"])])
        s.configure(
            "Modern.Vertical.TScrollbar", troughcolor=c["card"], background=c["border"],
            bordercolor=c["card"], lightcolor=c["border"], darkcolor=c["border"]
        )
        s.map("Modern.Vertical.TScrollbar", background=[("active", c["muted"])])

        self.tree.tag_configure("IN", foreground=c["income"])
        self.tree.tag_configure("OUT", foreground=c["text"])

    def toggle_theme(self):
        self.theme.toggle()

    def update_theme_button(self):
        text = "☀  Светлая тема" if self.theme.name == "dark" else "☾  Тёмная тема"
        if self.theme_button.text != text:
            self.theme_button.set_text(text)

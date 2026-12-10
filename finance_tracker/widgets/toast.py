import tkinter as tk

from ..animation import Animation
from ..config import FONT


class Toast(tk.Label):
    """Всплывающее уведомление в правом нижнем углу (вместо окон messagebox)."""

    def __init__(self, root, theme):
        super().__init__(root, font=(FONT, 10, "bold"), padx=22, pady=13)
        self.theme = theme
        self._dismiss_job = None
        self._progress = 0.0
        self._kind = "success"
        self._transition = Animation(self)
        self.bind("<Destroy>", self._cancel_dismiss, add="+")
        theme.listen(self._apply_colors)

    def _cancel_dismiss(self, event=None):
        if self._dismiss_job is not None:
            self.after_cancel(self._dismiss_job)
            self._dismiss_job = None

    def _apply_colors(self):
        bg_key = {"success": "income", "error": "expense", "info": "accent"}[self._kind]
        fg = "#FFFFFF" if self._kind == "info" else self.theme.color("on_color")
        self.configure(bg=self.theme.color(bg_key), fg=fg)

    def show(self, text, kind="success"):
        self._cancel_dismiss()
        self._kind = kind
        self.configure(text=text)
        self._apply_colors()
        self._move_to(1, 200, self._schedule_dismiss)
        self.lift()

    def _schedule_dismiss(self):
        self._dismiss_job = self.after(2600, self._dismiss)

    def _dismiss(self):
        self._dismiss_job = None
        self._move_to(0, 180, self.place_forget)

    def _move_to(self, target, duration, done):
        start = self._progress
        hidden = self.winfo_reqheight()
        if start == target:
            self._transition.cancel()
            done()
            return

        def draw(progress):
            self._progress = start + (target - start) * progress
            y = round(hidden - (hidden + 30) * self._progress)
            self.place(relx=1.0, rely=1.0, x=-30, y=y, anchor="se")

        self._transition.start(duration, draw, done)

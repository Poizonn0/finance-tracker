import tkinter as tk

from ..config import FONT
from .rounded_points import rounded_points


class RoundedButton(tk.Canvas):
    """Кнопка со скруглением и hover. variant: primary / secondary / danger"""

    def __init__(self, parent, theme, text, command, variant="secondary",
                 surface="card", height=42, radius=12, font_size=10, **kw):
        kw.setdefault("width", 10)
        super().__init__(parent, height=height, highlightthickness=0, bd=0,
                         cursor="hand2", **kw)
        self.theme, self.text, self.command = theme, text, command
        self.variant, self.surface, self.radius = variant, surface, radius
        self.font = (FONT, font_size, "bold")
        self._hover = False
        self._background = self.create_polygon(0, 0, 0, 0, 0, 0, smooth=True)
        self._caption = self.create_text(0, 0, font=self.font)
        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Enter>", lambda e: self._set_hover(True))
        self.bind("<Leave>", lambda e: self._set_hover(False))
        self.bind("<Button-1>", self._click)
        theme.listen(self.draw)

    def set_text(self, text):
        self.text = text
        self.draw()

    def _set_hover(self, value):
        self._hover = value
        self.draw()

    def _click(self, event):
        if self.command:
            self.command()

    def _colors(self):
        t = self.theme.color
        if self.variant == "primary":
            return (t("accent_hover"), "#FFFFFF") if self._hover else (t("accent"), "#FFFFFF")
        if self.variant == "danger":
            return (t("expense"), t("on_color")) if self._hover else (t("expense_soft"), t("expense"))
        return (t("chip_hover"), t("text")) if self._hover else (t("chip"), t("text"))

    def draw(self):
        self.configure(bg=self.theme.color(self.surface))
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            return
        bg, fg = self._colors()
        self.coords(self._background, *rounded_points(1, 1, w - 1, h - 1, self.radius))
        self.itemconfigure(self._background, fill=bg, outline=bg)
        self.coords(self._caption, w / 2, h / 2)
        self.itemconfigure(self._caption, text=self.text, fill=fg)

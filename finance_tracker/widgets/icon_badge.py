import tkinter as tk

from ..config import FONT


class IconBadge(tk.Canvas):
    """Круглая иконка в углу карточки."""

    def __init__(self, parent, theme, icon, fill_key, fg_key, surface_key, size=46):
        super().__init__(parent, width=size, height=size, highlightthickness=0, bd=0)
        self.theme, self.icon, self.size = theme, icon, size
        self.fill_key, self.fg_key, self.surface_key = fill_key, fg_key, surface_key
        self._circle = self.create_oval(1, 1, size - 1, size - 1)
        self._glyph = self.create_text(size / 2, size / 2, text=icon, font=(FONT, 15, "bold"))
        theme.listen(self.draw)

    def draw(self):
        t = self.theme.color
        self.configure(bg=t(self.surface_key))
        fill = t(self.fill_key)
        self.itemconfigure(self._circle, fill=fill, outline=fill)
        self.itemconfigure(self._glyph, fill=t(self.fg_key))

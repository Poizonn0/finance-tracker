import tkinter as tk

from ..config import CURRENCY, FONT
from .icon_badge import IconBadge
from .rounded_frame import RoundedFrame


class StatCard(RoundedFrame):
    """Карточка статистики (доход / расход / баланс)."""

    def __init__(self, parent, theme, title, icon, tone, filled=False):
        fill = "hero" if filled else "card"
        super().__init__(parent, theme, fill=fill, border=not filled,
                         radius=18, pad=(22, 14), height=104)
        box = self.inner
        title_fg = "hero_muted" if filled else "muted"
        value_fg = "hero_text" if filled else "text"
        badge_bg = "hero_soft" if filled else f"{tone}_soft"
        badge_fg = "hero_text" if filled else tone
        box.columnconfigure(0, weight=1)

        self.title = tk.Label(box, text=title, font=(FONT, 9, "bold"), anchor="w")
        theme.paint(self.title, bg=fill, fg=title_fg)
        self.title.grid(row=0, column=0, sticky="w")

        self.value = tk.Label(box, text=f"0,00 {CURRENCY}", font=(FONT, 22, "bold"), anchor="w")
        theme.paint(self.value, bg=fill, fg=value_fg)
        self.value.grid(row=1, column=0, sticky="w")

        self.sub = tk.Label(box, text="", font=(FONT, 9), anchor="w")
        theme.paint(self.sub, bg=fill, fg=title_fg)
        self.sub.grid(row=2, column=0, sticky="w")

        IconBadge(box, theme, icon, badge_bg, badge_fg, fill).grid(
            row=0, column=1, rowspan=3, sticky="e")
        self.after_idle(self._fit_height)

    def _fit_height(self):
        content_height = self.inner.winfo_reqheight()
        self.configure(height=max(104, content_height + 2 * self.py))

    def update_values(self, value_text, sub_text):
        self.value.configure(text=value_text)
        self.sub.configure(text=sub_text)

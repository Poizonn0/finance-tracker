import tkinter as tk

from .rounded_points import rounded_points


class RoundedFrame(tk.Canvas):
    """Карточка со скруглёнными углами. Содержимое кладётся в .inner"""

    def __init__(self, parent, theme, fill="card", surface="bg", radius=18,
                 pad=18, border=True, **kw):
        kw.setdefault("width", 10)
        kw.setdefault("height", 10)
        super().__init__(parent, highlightthickness=0, bd=0, **kw)
        self.theme = theme
        self.fill_key, self.surface_key = fill, surface
        self.border_key = "border" if border else None
        self.radius = radius
        self.px, self.py = pad if isinstance(pad, tuple) else (pad, pad)

        self._background = self.create_polygon(0, 0, 0, 0, 0, 0, smooth=True)
        self.inner = tk.Frame(self)
        theme.paint(self.inner, bg=fill)
        self._window = self.create_window(self.px, self.py, window=self.inner, anchor="nw")
        self.bind("<Configure>", self._on_resize)
        theme.listen(self.redraw)

    def _on_resize(self, event):
        self.itemconfigure(
            self._window,
            width=max(event.width - 2 * self.px, 1),
            height=max(event.height - 2 * self.py, 1),
        )
        self.redraw()

    def redraw(self):
        self.configure(bg=self.theme.color(self.surface_key))
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            return
        fill = self.theme.color(self.fill_key)
        outline = self.theme.color(self.border_key) if self.border_key else fill
        self.coords(self._background, *rounded_points(1, 1, w - 1, h - 1, self.radius))
        self.itemconfigure(self._background, fill=fill, outline=outline)

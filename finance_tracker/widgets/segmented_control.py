import tkinter as tk

from ..animation import Animation
from ..blend_color import blend_color
from ..config import FONT
from .rounded_points import rounded_points


class SegmentedControl(tk.Canvas):
    """Переключатель-«таблетка». options: [(значение, подпись, ключ_цвета), ...]"""

    def __init__(self, parent, theme, options, variable, surface="card", height=42, **kw):
        kw.setdefault("width", 10)
        super().__init__(parent, height=height, highlightthickness=0, bd=0,
                         cursor="hand2", **kw)
        self.theme, self.options, self.variable, self.surface = theme, options, variable, surface
        self._track = self.create_polygon(0, 0, 0, 0, 0, 0, smooth=True)
        self._indicator = self.create_polygon(0, 0, 0, 0, 0, 0, smooth=True)
        self._labels = [
            self.create_text(0, 0, text=label, font=(FONT, 10, "bold"))
            for _, label, _ in options
        ]
        self._size = None
        self.bind("<Configure>", self._resize)
        self.bind("<Button-1>", self._click)
        self._position = self._selected_index()
        self._transition = Animation(self)
        self._trace = variable.trace_add("write", self._animate_selection)
        self.bind("<Destroy>", self._remove_trace, add="+")
        theme.listen(self.draw)

    def _selected_index(self):
        current = self.variable.get()
        return next((index for index, option in enumerate(self.options) if option[0] == current), None)

    def _animate_selection(self, *_):
        target = self._selected_index()
        start = self._position
        if start is None or target is None or start == target:
            self._transition.cancel()
            self._position = target
            self.draw()
            return

        def draw(progress):
            self._position = start + (target - start) * progress
            self.draw()

        self._transition.start(180, draw)

    def _remove_trace(self, event):
        self.variable.trace_remove("write", self._trace)

    def _click(self, event):
        seg = (self.winfo_width() - 8) / len(self.options)
        if seg <= 0:
            return
        index = max(0, min(len(self.options) - 1, int((event.x - 4) // seg)))
        self.variable.set(self.options[index][0])

    def _resize(self, event):
        width, height = event.width, event.height
        self._size = width, height
        self.coords(self._track, *rounded_points(1, 1, width - 1, height - 1, 12))
        segment = max(0, width - 8) / len(self.options)
        for index, label in enumerate(self._labels):
            self.coords(label, 4 + (index + 0.5) * segment, height / 2)
        self.draw()

    def draw(self):
        t = self.theme.color
        self.configure(bg=t(self.surface))
        if self._size is None:
            return
        w, h = self._size
        if w <= 8:
            return
        self.itemconfigure(self._track, fill=t("chip"), outline=t("chip"))
        seg = (w - 8) / len(self.options)
        if self._position is not None:
            left = 4 + self._position * seg
            first = int(self._position)
            last = min(first + 1, len(self.options) - 1)
            fill = blend_color(t(self.options[first][2]), t(self.options[last][2]),
                               self._position - first)
            self.coords(self._indicator, *rounded_points(left, 4, left + seg, h - 4, 9))
            self.itemconfigure(self._indicator, fill=fill, outline=fill, state="normal")
        else:
            self.itemconfigure(self._indicator, state="hidden")

        for i, (_, _, color_key) in enumerate(self.options):
            coverage = 0 if self._position is None else max(0, 1 - abs(self._position - i))
            active_text = "#FFFFFF" if color_key == "accent" else t("on_color")
            text_color = blend_color(t("muted"), active_text, coverage)
            self.itemconfigure(self._labels[i], fill=text_color)

import tkinter as tk

from ..config import FONT
from .rounded_frame import RoundedFrame


class LabeledEntry(tk.Frame):
    """Поле ввода с подписью, скруглением и подсветкой при фокусе."""

    def __init__(self, parent, theme, label, variable, surface="card", icon=None, **kw):
        super().__init__(parent)
        theme.paint(self, bg=surface)
        if label:
            caption = tk.Label(self, text=label, font=(FONT, 8, "bold"), anchor="w")
            theme.paint(caption, bg=surface, fg="muted")
            caption.pack(fill="x", pady=(0, 6))

        self.box = RoundedFrame(self, theme, fill="input", surface=surface,
                                radius=10, pad=(12, 6), height=42, **kw)
        self.box.pack(fill="x")

        if icon:
            icon_label = tk.Label(self.box.inner, text=icon, font=(FONT, 11, "bold"))
            theme.paint(icon_label, bg="input", fg="muted")
            icon_label.pack(side="left", padx=(0, 8))

        self.entry = tk.Entry(self.box.inner, textvariable=variable, relief="flat",
                              bd=0, highlightthickness=0, font=(FONT, 11))
        theme.paint(self.entry, bg="input", fg="text", insertbackground="text")
        self.entry.pack(side="left", fill="both", expand=True)
        self.entry.bind("<FocusIn>", lambda e: self._focus(True))
        self.entry.bind("<FocusOut>", lambda e: self._focus(False))

    def _focus(self, active):
        self.box.border_key = "accent" if active else "border"
        self.box.redraw()

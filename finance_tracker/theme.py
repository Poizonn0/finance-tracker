import tkinter as tk

THEMES = {
    "light": {
        "bg": "#F4F6FB", "card": "#FFFFFF", "text": "#1B2236", "muted": "#8590A6",
        "accent": "#5B6CFF", "accent_hover": "#4A5AE8", "border": "#E6EAF2",
        "input": "#F5F7FB", "chip": "#EEF1F8", "chip_hover": "#E2E7F3",
        "selected": "#E8ECFF", "income": "#12A57C", "income_soft": "#DDF5EC",
        "expense": "#E5484D", "expense_soft": "#FDE7E8", "on_color": "#FFFFFF",
        "hero": "#5B6CFF", "hero_soft": "#7D8BFF", "hero_text": "#FFFFFF",
        "hero_muted": "#D9DEFF",
    },
    "dark": {
        "bg": "#0F1320", "card": "#171C2C", "text": "#EEF1F8", "muted": "#8A94AD",
        "accent": "#6C7CFF", "accent_hover": "#5C6CF0", "border": "#252C40",
        "input": "#1E2437", "chip": "#1F2639", "chip_hover": "#2A3350",
        "selected": "#2B3560", "income": "#3DD6A3", "income_soft": "#17332E",
        "expense": "#FF6B73", "expense_soft": "#3A1F2A", "on_color": "#0F1320",
        "hero": "#4D5BE6", "hero_soft": "#6674F0", "hero_text": "#FFFFFF",
        "hero_muted": "#C9D0FF",
    },
}


class Theme:
    def __init__(self, name="light"):
        self.name = name
        self._items = []
        self._listeners = []

    @property
    def c(self):
        return THEMES[self.name]

    def color(self, key):
        return self.c.get(key, key)  # если ключа нет — считаем, что это готовый цвет "#RRGGBB"

    def paint(self, widget, **options):
        """theme.paint(label, bg="card", fg="text") — виджет будет перекрашиваться при смене темы."""
        self._items.append((widget, options))
        self._apply(widget, options)
        return widget

    def _apply(self, widget, options):
        try:
            widget.configure(**{k: self.color(v) for k, v in options.items()})
            return True
        except tk.TclError:  # виджет уже уничтожен
            return False

    def listen(self, callback):
        """Вызывает callback сейчас и после каждой смены темы."""
        self._listeners.append(callback)
        callback()

    def toggle(self):
        self.name = "dark" if self.name == "light" else "light"
        self._repaint()

    def _repaint(self):
        self._items = [(w, o) for w, o in self._items if self._apply(w, o)]
        for callback in list(self._listeners):
            try:
                callback()
            except tk.TclError:
                self._listeners.remove(callback)

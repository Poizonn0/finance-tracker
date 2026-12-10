from math import ceil
from time import monotonic


class Animation:
    """Запускает переход в цикле событий Tkinter."""

    def __init__(self, widget):
        self.widget = widget
        self.job = None
        widget.bind("<Destroy>", self._on_destroy, add="+")

    def _on_destroy(self, event):
        if event.widget is self.widget:
            self.cancel()

    def cancel(self):
        if self.job is not None:
            self.widget.after_cancel(self.job)
            self.job = None

    def start(self, duration_ms, draw, done=None):
        self.cancel()
        started = monotonic()
        frame_ms = 1000 / 60

        def tick():
            self.job = None
            elapsed_ms = (monotonic() - started) * 1000
            progress = min(elapsed_ms / duration_ms, 1.0)
            draw(progress * progress * (3 - 2 * progress))
            if progress < 1:
                next_frame = (int(elapsed_ms / frame_ms) + 1) * frame_ms
                delay = ceil(next_frame - (monotonic() - started) * 1000)
                self.job = self.widget.after(max(1, delay), tick)
            elif done is not None:
                done()

        tick()

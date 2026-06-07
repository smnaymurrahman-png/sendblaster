"""
A tiny background worker for server calls.

Running network calls directly on the screen would freeze the window while
it waits. ApiWorker runs any api_client function on a separate thread and
emits `done(ok, data)` when it finishes.
"""

from PySide6.QtCore import QThread, Signal


class ApiWorker(QThread):
    done = Signal(bool, dict)

    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self._fn = fn
        self._args = args
        self._kwargs = kwargs

    def run(self):
        ok, data = self._fn(*self._args, **self._kwargs)
        self.done.emit(ok, data)

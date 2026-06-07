"""
A tiny background worker for server calls.

Running network calls directly on the screen would freeze the window while
it waits. ApiWorker runs any api_client function on a separate thread and
emits `done(ok, data)` when it finishes.

It also keeps a reference to itself in a module-level set until the thread
finishes, so a worker is never garbage-collected mid-run (which would crash
the app with "QThread: Destroyed while still running").
"""

from PySide6.QtCore import QThread, Signal

# Holds running workers so they aren't collected before they finish.
_active_workers = set()


class ApiWorker(QThread):
    done = Signal(bool, dict)

    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self._fn = fn
        self._args = args
        self._kwargs = kwargs

    def start(self, *args, **kwargs):
        _active_workers.add(self)
        self.finished.connect(lambda: _active_workers.discard(self))
        super().start(*args, **kwargs)

    def run(self):
        ok, data = self._fn(*self._args, **self._kwargs)
        self.done.emit(ok, data)

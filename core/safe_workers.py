from PyQt5.QtCore import QObject, QThread, pyqtSignal, QTimer, QMutex, QMutexLocker
import traceback
import gc
import weakref
from typing import Callable, Any, Optional
import time


class SafeWorkerSignals(QObject):
    result = pyqtSignal(object)
    progress = pyqtSignal(float, str)
    error = pyqtSignal(str)
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._is_connected = True

    def safe_disconnect_all(self):
        if self._is_connected:
            try:
                self.result.disconnect()
                self.progress.disconnect()
                self.error.disconnect()
                self.finished.disconnect()
                self._is_connected = False
            except:
                pass


class SafeWorker(QThread):
    def __init__(self, fn: Callable, *args, **kwargs):
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = SafeWorkerSignals()
        self._stopped = False
        self._mutex = QMutex()

        # Add progress callback
        if 'progress_callback' not in self.kwargs:
            self.kwargs['progress_callback'] = self.emit_progress

        self.setPriority(QThread.NormalPriority)

    def emit_progress(self, progress: float, message: str = ""):
        with QMutexLocker(self._mutex):
            if not self._stopped and self.isRunning():
                try:
                    self.signals.progress.emit(float(progress), str(message))
                except:
                    pass

    def stop(self):
        with QMutexLocker(self._mutex):
            self._stopped = True

        if self.isRunning():
            self.quit()
            if not self.wait(3000):
                self.terminate()
                self.wait(1000)

    def is_stopped(self):
        with QMutexLocker(self._mutex):
            return self._stopped

    def run(self):
        try:
            if self.is_stopped():
                return

            result = self.fn(*self.args, **self.kwargs)

            if not self.is_stopped():
                self.signals.result.emit(result)

        except Exception as e:
            if not self.is_stopped():
                error_msg = f"Worker Error: {str(e)}"
                self.signals.error.emit(error_msg)
        finally:
            try:
                self.signals.finished.emit()
            except:
                pass
            self._cleanup()

    def _cleanup(self):
        try:
            self.fn = None
            self.args = None
            self.kwargs = None
            gc.collect()
        except:
            pass


class SafeThreadManager:
    def __init__(self):
        self.active_workers = []
        self._cleanup_timer = QTimer()
        self._cleanup_timer.timeout.connect(self._cleanup_finished)
        self._cleanup_timer.start(30000)  # Every 30 seconds

    def run_async(self, fn: Callable, *args, **kwargs) -> SafeWorker:
        self._cleanup_finished()

        worker = SafeWorker(fn, *args, **kwargs)
        self.active_workers.append(weakref.ref(worker))

        worker.signals.finished.connect(lambda: self._schedule_cleanup(worker))
        worker.start()

        return worker

    def _schedule_cleanup(self, worker):
        QTimer.singleShot(2000, lambda: self._cleanup_worker(worker))

    def _cleanup_worker(self, worker):
        try:
            if worker and hasattr(worker, 'signals'):
                worker.signals.safe_disconnect_all()

            if worker:
                worker.deleteLater()

            gc.collect()
        except:
            pass

    def _cleanup_finished(self):
        try:
            # Remove dead references
            self.active_workers = [ref for ref in self.active_workers if ref() is not None]

            # Clean finished workers
            for ref in self.active_workers[:]:
                worker = ref()
                if worker and not worker.isRunning():
                    self._cleanup_worker(worker)
                    self.active_workers.remove(ref)
        except:
            pass

    def stop_all(self):
        try:
            for ref in self.active_workers:
                worker = ref()
                if worker:
                    worker.stop()

            self.active_workers.clear()

            if hasattr(self, '_cleanup_timer'):
                self._cleanup_timer.stop()

            gc.collect()
        except:
            pass
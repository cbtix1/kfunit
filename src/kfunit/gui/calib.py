import sys
from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QApplication,
    QGridLayout,
    QMainWindow,
    QScrollArea,
    QWidget,
)
from kfunit.core.kf_board_context import KFBoardContext
from kfunit.core.unit_control import UnitControl
from kfunit.gui.unit_card import UnitCard

class UnitPollThread(QThread):
    """Background thread that polls controller data without blocking the GUI."""

    dataReady = Signal(object)

    def __init__(self, context: KFBoardContext | None, poll_interval_ms: int = 500):
        super().__init__()
        self.context = context
        self.poll_interval_ms = poll_interval_ms
        self._stop_requested = False

    def stop(self) -> None:
        self._stop_requested = True
        self.quit()
        self.wait()

    def run(self) -> None:
        while not self._stop_requested:
            if self.context is None or self.context.sock is None or not self.context.validate_socket():
                self.dataReady.emit(None)
            else:
                try:
                    with self.context._lock:
                        units = UnitControl.get_cylinder_read_data(self.context.sock, self.context.transaction_id)
                        self.context.transaction_id = self.context.transaction_id + 1
                    self.dataReady.emit(units)
                except Exception:
                    self.dataReady.emit(None)
            self.msleep(self.poll_interval_ms)


class CalibrationWindow(QMainWindow):
    """Main window with exactly three unit cards."""

    def __init__(self, context, unit_count: int = 3, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("KFUnit Calibration")
        self.resize(1200, 500)

        container = QWidget()
        grid_layout = QGridLayout(container)
        grid_layout.setContentsMargins(16, 16, 16, 16)
        grid_layout.setHorizontalSpacing(18)
        grid_layout.setVerticalSpacing(18)

        self.unit_cards = []
        for index in range(unit_count):
            card = UnitCard(index + 1, context=context)
            self.unit_cards.append(card)
            grid_layout.addWidget(card, 0, index)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(container)
        self.setCentralWidget(scroll)

        self.poll_thread = UnitPollThread(context)
        self.poll_thread.dataReady.connect(self.refresh_units)
        self.poll_thread.start()

    def refresh_units(self, units) -> None:
        if units is None:
            for card in self.unit_cards:
                card.set_status(None)
            return

        for index, card in enumerate(self.unit_cards):
            if index < len(units):
                card.set_status(units[index])
            else:
                card.set_status(None)

    def closeEvent(self, event) -> None:
        if hasattr(self, "poll_thread"):
            self.poll_thread.stop()
        super().closeEvent(event)

def main(context : KFBoardContext) -> int:
    app = QApplication(sys.argv)
    window = CalibrationWindow(context)
    window.show()
    return app.exec()

if __name__ == "__main__":
    from kfunit.core.kf_board_context import KFBoardContext
    with KFBoardContext() as kf:
        raise SystemExit(main(kf))

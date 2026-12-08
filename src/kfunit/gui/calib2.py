import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QDoubleSpinBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from kfunit.core.kf_board_context import KFBoardContext
from kfunit.gui.calib import UnitPollThread
from kfunit.gui.unit_card import UnitCard

class CalibrationWindow(QMainWindow):
    """Display-only window with exactly two unit cards."""

    def __init__(self, context, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("KFUnit Calibration")
        self.resize(900, 540)
        self.kf = context
        
        container = QWidget()
        controls_panel = QWidget()
        controls_panel.setStyleSheet(
            """
            QGroupBox {
                border: 1px solid #d1d5db;
                border-radius: 8px;
                margin-top: 10px;
                padding: 12px 8px 8px;
                font-weight: 600;
                color: #374151;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 10px;
                padding: 0 5px;
            }
            QPushButton {
                min-width: 132px;
                min-height: 34px;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                background: #ffffff;
                color: #1f2937;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #f1f5f9;
            }
            QPushButton#up_button {
                background: #dbeafe;
                border-color: #93c5fd;
            }
            QPushButton#down_button {
                background: #dbeafe;
                border-color: #93c5fd;
            }
            QPushButton#shake_button {
                background: #fef3c7;
                border-color: #fcd34d;
            }
            QPushButton#home_button {
                background: #dcfce7;
                border-color: #86efac;
            }
            QPushButton#range_get_button {
                background: #f3f4f6;
            }
            QPushButton#range_set_button {
                background: #e0e7ff;
                border-color: #a5b4fc;
            }
            """
        )
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(12, 12, 12, 12)
        container_layout.setSpacing(10)
        controls_layout = QHBoxLayout(controls_panel)
        controls_layout.setSpacing(12)

        motion_group = QGroupBox("Motion")
        motion_layout = QGridLayout(motion_group)
        motion_layout.setContentsMargins(8, 8, 8, 4)
        motion_layout.setHorizontalSpacing(8)
        motion_layout.setVerticalSpacing(6)
        motion_layout.addWidget(QLabel("Preset:"), 0, 0)
        self.preset_input = QSpinBox()
        self.preset_input.setRange(0, 14)
        self.preset_input.setValue(1)
        self.preset_input.setFixedWidth(80)
        motion_layout.addWidget(self.preset_input, 0, 1)

        motion_layout.addWidget(QLabel("Turns:"), 1, 0)
        self.turns_input = QDoubleSpinBox()
        self.turns_input.setRange(0, 110)
        self.turns_input.setSingleStep(0.5)
        self.turns_input.setValue(90.0)
        self.turns_input.setFixedWidth(90)
        motion_layout.addWidget(self.turns_input, 1, 1)

        shake_group = QGroupBox("Z Shake")
        shake_layout = QGridLayout(shake_group)
        shake_layout.setContentsMargins(8, 8, 8, 4)
        shake_layout.setHorizontalSpacing(8)
        shake_layout.setVerticalSpacing(6)
        shake_layout.addWidget(QLabel("Count:"), 0, 0)
        self.shake_count_input = QSpinBox()
        self.shake_count_input.setRange(0, 110)
        self.shake_count_input.setValue(5)
        self.shake_count_input.setFixedWidth(70)
        shake_layout.addWidget(self.shake_count_input, 0, 1)

        shake_layout.addWidget(QLabel("Shake Set:"), 1, 0)
        self.shake_set_input = QSpinBox()
        self.shake_set_input.setRange(0, 110)
        self.shake_set_input.setValue(1)
        self.shake_set_input.setFixedWidth(70)
        shake_layout.addWidget(self.shake_set_input, 1, 1)

        shake_layout.addWidget(QLabel("Range:"), 2, 0)
        self.zshake_range_input = QSpinBox()
        self.zshake_range_input.setRange(0, 110)
        self.zshake_range_input.setValue(90)
        self.zshake_range_input.setFixedWidth(70)
        shake_layout.addWidget(self.zshake_range_input, 2, 1)

        range_buttons_layout = QHBoxLayout()
        get_range_button = QPushButton("Get")
        get_range_button.setObjectName("range_get_button")
        get_range_button.clicked.connect(self.get_zshake_range)
        set_range_button = QPushButton("Set")
        set_range_button.setObjectName("range_set_button")
        set_range_button.clicked.connect(self.set_zshake_range)
        range_buttons_layout.addWidget(get_range_button)
        range_buttons_layout.addWidget(set_range_button)
        shake_layout.addLayout(range_buttons_layout, 3, 0, 1, 2)
        self.get_zshake_range()
        controls_layout.addWidget(motion_group)
        controls_layout.addWidget(shake_group)

        controls_layout_buttons = []
        command_group = QGroupBox("Commands")
        button_layout = QGridLayout(command_group)
        button_layout.setContentsMargins(8, 8, 8, 4)
        button_layout.setHorizontalSpacing(8)
        button_layout.setVerticalSpacing(6)
        for title, command in (
            ("↑ Up", "UP"),
            ("↓ Down", "DOWN"),
            ("↕ Z Shake", "ZSHAKE"),
            ("⌂ Home", "HOME"),
        ):
            button = QPushButton(title)
            button.setObjectName({
                "UP": "up_button",
                "DOWN": "down_button",
                "ZSHAKE": "shake_button",
                "HOME": "home_button",
            }[command])
            button.clicked.connect(lambda checked=False, value=command: self.send_command(value))
            controls_layout_buttons.append(button)
        for index, button in enumerate(controls_layout_buttons):
            button_layout.addWidget(button, index // 2, index % 2)
        controls_layout.addWidget(command_group, 1)
        container_layout.addWidget(controls_panel)

        cards_container = QWidget()
        grid_layout = QGridLayout(cards_container)
        grid_layout.setContentsMargins(8, 8, 8, 8)
        grid_layout.setHorizontalSpacing(18)
        grid_layout.setVerticalSpacing(18)
        grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.unit_cards = []
        for index in range(2):
            card = UnitCard(index + 1, context=context, show_controls=False)
            self.unit_cards.append(card)
            grid_layout.addWidget(card, 0, index)
        container_layout.addWidget(cards_container)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(container)
        self.setCentralWidget(scroll)

        self.poll_thread = UnitPollThread(context)
        self.poll_thread.dataReady.connect(self.refresh_units)
        self.poll_thread.start()

    def get_zshake_range(self) -> None:
        self.zshake_range_input.setValue(self.kf.get_zshake_rotation())

    def set_zshake_range(self) -> None:
        self.kf.set_zshake_rotation(turns=int(self.zshake_range_input.value()))

    def send_command(self, command: str) -> None:
        preset = int(self.preset_input.value())
        turns = int(round(self.turns_input.value()))
        count = int(self.shake_count_input.value())
        shake_set = int(self.shake_set_input.value())

        if command == "UP":
            self.kf.up(device=1, unit=2, preset=preset, turns=turns)
            self.kf.up(device=1, unit=3, preset=preset, turns=turns)
        elif command == "DOWN":
            self.kf.down(device=1, unit=2, preset=preset, turns=turns)
            self.kf.down(device=1, unit=3, preset=preset, turns=turns)
        elif command == "ZSHAKE":
            self.kf.zshake(device=1, unit=2, preset=preset, count=count, set=shake_set)
            self.kf.zshake(device=1, unit=3, preset=preset, count=count, set=shake_set)
        elif command == "HOME":
            self.kf.home(device=1, unit=2)
            self.kf.home(device=1, unit=3)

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


def main(context: KFBoardContext) -> int:
    app = QApplication(sys.argv)
    window = CalibrationWindow(context)
    window.show()
    return app.exec()

if __name__ == "__main__":
    with KFBoardContext() as kf:
        raise SystemExit(main(kf))

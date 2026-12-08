from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QDoubleSpinBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from kfunit.core.kf_board_context import KFBoardContext
from kfunit.core.unit_control import PresetValue, UnitReadData


class UnitCard(QWidget):
    """A single calibration card for one unit."""

    def __init__(
        self,
        unit_id: int,
        context: KFBoardContext | None = None,
        parent: QWidget | None = None,
        show_controls: bool = True,
        show_inputs: bool = True,
    ) -> None:
        super().__init__(parent)
        self.unit_id = unit_id
        self.context = context
        self.show_controls = show_controls
        self.show_inputs = show_inputs

        self.current_position = 0
        self.command = "IDLE"
        self.sequence = 0
        self.remaining_time = 0.0
        self.total_time = 0.0
        self.error_status = "OK"

        self.setMinimumHeight(220 if not self.show_controls else 260)
        self.setStyleSheet(
            """
            QWidget {
                background: #f5f7fb;
                border-radius: 10px;
            }
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                border: 1px solid #d1d5db;
                border-radius: 10px;
                margin-top: 18px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 12px;
                padding: 0 6px;
            }
            QLabel {
                color: #1f2937;
                font-size: 13px;
            }
            QPushButton {
                min-height: 36px;
                min-width: 64px;
                border-radius: 8px;
                background: #dbeafe;
                color: #0f172a;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #bfdbfe;
            }
            QPushButton#home_button {
                background: #e0f2fe;
            }
            QPushButton#home_button:hover {
                background: #bae6fd;
            }
            """
        )

        self.group = QGroupBox(f"Unit {unit_id}")
        main_layout = QVBoxLayout(self.group)
        if self.show_controls:
            main_layout.setContentsMargins(12, 20, 12, 12)
            main_layout.setSpacing(10)
        else:
            main_layout.setContentsMargins(12, 16, 12, 8)
            main_layout.setSpacing(4)

        controls_layout = QVBoxLayout()
        controls_row1 = QHBoxLayout()
        controls_row2 = QHBoxLayout()
        self.up_button = QPushButton("↑ Up")
        self.down_button = QPushButton("↓ Down")
        self.home_button = QPushButton("⌂ Home")
        self.home_button.setObjectName("home_button")
        self.shake_button = QPushButton("↕ Shake")
        self.shake_off_button = QPushButton("Shake Off")
        self.yshake_button = QPushButton("↔ Y Shake")

        self.up_button.clicked.connect(lambda: self.set_command("UP"))
        self.down_button.clicked.connect(lambda: self.set_command("DOWN"))
        self.home_button.clicked.connect(lambda: self.set_command("HOME"))
        self.shake_button.clicked.connect(lambda: self.set_command("ZSHAKE"))
        self.shake_off_button.clicked.connect(lambda: self.set_command("ZSHAKE_OFF"))
        self.yshake_button.clicked.connect(lambda: self.set_command("YSHAKE"))

        controls_row1.addWidget(self.up_button)
        controls_row1.addWidget(self.down_button)
        controls_row1.addWidget(self.home_button)
        controls_row1.setSpacing(10)
        controls_row2.addWidget(self.shake_button)
        controls_row2.addWidget(self.shake_off_button)
        controls_row2.addWidget(self.yshake_button)
        controls_row2.setSpacing(10)
        controls_layout.addLayout(controls_row1)
        controls_layout.addLayout(controls_row2)
        controls_layout.setSpacing(6)
        if self.show_controls:
            main_layout.addLayout(controls_layout)

        presets_layout = QHBoxLayout()
        presets_layout.setSpacing(8)
        presets_layout.addWidget(QLabel("Preset:"))
        self.preset_input = QSpinBox()
        self.preset_input.setRange(0, 14)
        self.preset_input.setValue(1)
        self.preset_input.setFixedWidth(80)
        self.preset_input.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.preset_input.setButtonSymbols(QAbstractSpinBox.NoButtons)
        preset_control = self._make_spinbox_control(self.preset_input)
        presets_layout.addWidget(preset_control)

        presets_layout.addWidget(QLabel("Turns:"))
        self.turns_input = QDoubleSpinBox()
        self.turns_input.setRange(0, 110)
        self.turns_input.setSingleStep(0.5)
        self.turns_input.setValue(90.0)
        self.turns_input.setFixedWidth(90)
        self.turns_input.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.turns_input.setButtonSymbols(QAbstractSpinBox.NoButtons)
        turns_control = self._make_spinbox_control(self.turns_input)
        presets_layout.addWidget(turns_control)
        presets_layout.addStretch(1)
        if self.show_controls and self.show_inputs:
            main_layout.addLayout(presets_layout)

        preset_values_layout = QGridLayout()
        preset_values_layout.setHorizontalSpacing(12)
        preset_values_layout.setVerticalSpacing(2 if not self.show_controls else 4)
        preset_values_layout.setColumnStretch(0, 1)
        preset_values_layout.setColumnStretch(1, 1)
        preset_fields = {
            "vel": "Vel",
            "vel_max": "Vel Max",
            "acc": "Acc",
            "acc_max": "Acc Max",
            "dec": "Dec",
            "dec_max": "Dec Max",
        }
        self.preset_value_labels = {}
        for row, (key, title) in enumerate(preset_fields.items()):
            name_label = QLabel(f"{title}:")
            value_label = QLabel("--")
            value_label.setAlignment(__import__('PySide6.QtCore', fromlist=['Qt']).Qt.AlignRight)
            self.preset_value_labels[key] = value_label
            preset_values_layout.addWidget(name_label, row, 0)
            preset_values_layout.addWidget(value_label, row, 1)
        self.preset_input.valueChanged.connect(self.refresh_preset_values)
        self.refresh_preset_values()

        status_layout = QGridLayout()
        status_layout.setHorizontalSpacing(12)
        status_layout.setVerticalSpacing(2 if not self.show_controls else 4)
        status_layout.setColumnStretch(0, 1)
        status_layout.setColumnStretch(1, 1)
        labels = {
            "position": "Position",
            "command": "Command",
            "sequence": "Sequence",
            "remaining": "Remaining",
            "total": "Total",
            "error": "Error",
        }

        self.status_labels = {}
        for row, (key, title) in enumerate(labels.items()):
            name_label = QLabel(f"{title}:")
            value_label = QLabel("--")
            value_label.setAlignment(__import__('PySide6.QtCore', fromlist=['Qt']).Qt.AlignRight)
            self.status_labels[key] = value_label
            status_layout.addWidget(name_label, row, 0)
            status_layout.addWidget(value_label, row, 1)

        if self.show_controls:
            main_layout.addLayout(preset_values_layout)
            main_layout.addLayout(status_layout)
        else:
            display_layout = QHBoxLayout()
            display_layout.setSpacing(16)
            display_layout.addLayout(preset_values_layout)
            display_layout.addLayout(status_layout)
            main_layout.addLayout(display_layout)
        self.update_display()

        wrapper_layout = QVBoxLayout(self)
        wrapper_layout.addWidget(self.group)

    def _make_spinbox_control(self, spinbox: QAbstractSpinBox) -> QWidget:
        control = QWidget()
        layout = QHBoxLayout(control)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        layout.addWidget(spinbox)

        buttons = QVBoxLayout()
        buttons.setContentsMargins(0, 0, 0, 0)
        buttons.setSpacing(0)
        increment = QToolButton()
        increment.setText("+")
        decrement = QToolButton()
        decrement.setText("-")
        for button in (increment, decrement):
            button.setFixedSize(22, 17)
            button.setFocusPolicy(__import__('PySide6.QtCore', fromlist=['Qt']).Qt.NoFocus)
        increment.clicked.connect(spinbox.stepUp)
        decrement.clicked.connect(spinbox.stepDown)
        buttons.addWidget(increment)
        buttons.addWidget(decrement)
        layout.addLayout(buttons)
        return control

    def set_command(self, command: str) -> None:
        if self.context is None:
            return

        device = 1
        unit = self.unit_id
        preset = int(self.preset_input.value())
        turns = int(round(self.turns_input.value()))

        if command == "UP":
            self.context.up(preset=preset, turns=turns, device=device, unit=unit)
        elif command == "DOWN":
            self.context.down(preset=preset, turns=turns, device=device, unit=unit)
        elif command == "ZSHAKE":
            self.context.zshake(preset=preset, count=2, set=2, device=device, unit=unit)
        elif command == "ZSHAKE_OFF":
            self.context.zshake_off(preset=preset, count=2, set=2, device=device, unit=unit)
        elif command == "YSHAKE":
            self.context.yshake(preset=preset, count=2, set=2, device=device, unit=unit)
        elif command == "HOME":
            self.context.home(device=device, unit=unit)

    def set_status(self, data: UnitReadData | None) -> None:
        if data is None:
            self.current_position = 0
            self.command = "N/A"
            self.sequence = 0
            self.remaining_time = 0.0
            self.total_time = 0.0
            self.error_status = "N/A"
            self.update_display()
            return

        self.current_position = data.current_z_position
        self.command = str(data.cmd_number)
        self.sequence = data.motion_sequence
        self.remaining_time = data.remaining_time
        self.total_time = data.total_time
        self.error_status = f"Z:{data.z_error}, Y:{data.y_error}"
        self.update_display()

    def update_display(self) -> None:
        self.status_labels["position"].setText(str(self.current_position))
        self.status_labels["command"].setText(self.command)
        self.status_labels["sequence"].setText(str(self.sequence))
        self.status_labels["remaining"].setText(f"{self.remaining_time:.1f}s")
        self.status_labels["total"].setText(f"{self.total_time:.1f}s")
        self.status_labels["error"].setText(self.error_status)

    def refresh_preset_values(self) -> None:
        if self.context is None or self.context.sock is None or not self.context.validate_socket():
            for value_label in self.preset_value_labels.values():
                value_label.setText("N/A")
            return

        preset_index = int(self.preset_input.value())
        try:
            preset_value: PresetValue = self.context.get_preset(preset_index)
        except Exception:
            for value_label in self.preset_value_labels.values():
                value_label.setText("ERR")
            return

        self.preset_value_labels["vel"].setText(str(preset_value.vel))
        self.preset_value_labels["vel_max"].setText(str(preset_value.vel_max))
        self.preset_value_labels["acc"].setText(str(preset_value.acc))
        self.preset_value_labels["acc_max"].setText(str(preset_value.acc_max))
        self.preset_value_labels["dec"].setText(str(preset_value.dec))
        self.preset_value_labels["dec_max"].setText(str(preset_value.dec_max))

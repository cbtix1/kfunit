from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QLCDNumber,
    QDial,
)

_stylesheet_button = """
QPushButton {
    background-color: #4CAF50;
}
"""

class KFUnitWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("KF Unit")
        self.resize(400, 300)

        layout = QVBoxLayout(self)

        label = QLabel("KF Unit", self)
        layout.addWidget(label)
        label.setStyleSheet("width:100px; font-size: 24px;")

        button = QPushButton("▶", self)
        button.setFixedWidth(64)
        button.setFixedHeight(64)
        layout.addWidget(button)
        button.setStyleSheet(_stylesheet_button)

        lcd = QLCDNumber(self)
        layout.addWidget(lcd)
        lcd.setFixedHeight(100)
        lcd.setFixedWidth(100)

        dial = QDial(self)
        layout.addWidget(dial)
        dial.setFixedWidth(100)
        dial.setFixedHeight(100)
        dial.setRange(0,100)
        dial.setValue(50)
        dial.valueChanged.connect(lambda value: lcd.display(value))
        
        self.setLayout(layout)

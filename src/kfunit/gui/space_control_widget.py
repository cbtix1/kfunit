from PySide6.QtWidgets import QLabel

class SpaceControlWidget(QLabel):
    """Content widget for the 공간제어 tab."""

    def __init__(self, parent=None):
        super().__init__("This is Tab 2", parent)

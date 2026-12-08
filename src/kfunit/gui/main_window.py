import sys
from PySide6.QtWidgets import (
    QApplication, 
    QMainWindow, 
    QTabWidget, 
    QWidget,
)
from kfunit.gui.cooking_control_widget import CookingControlWidget
from kfunit.gui.cooking_control2_widget import CookingControl2Widget
from kfunit.gui.recipe_widget import RecipeWidget
from kfunit.gui.space_control_widget import SpaceControlWidget

class MainWindow(QMainWindow):
    """
    This is the Main Window class for the application.
    """

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("MainWindow")
        self.resize(800, 600)
        self.setCentralWidget(self.make_central_widget())

    def make_central_widget(self) -> QWidget:
        """
        This method creates the main widget for the application.
        PySide6 widget always needs to be created in the main thread, so this method should be called from the main thread.
        """
        tab_widget = QTabWidget(self)

        # set tab TarBar height to 64px
        tab_widget.setStyleSheet("QTabBar::tab { height: 64px; }")

        # Tab #1
        tab_widget.addTab(CookingControlWidget(self), "조리제어")

        # Tab #2
        tab_widget.addTab(SpaceControlWidget(self), "공간제어")

        # Tab #3
        tab_widget.addTab(CookingControl2Widget(self), "조리제어2")

        # Tab #4
        tab_widget.addTab(RecipeWidget(self), "레시피")
        
        return tab_widget

def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()

if __name__ == "__main__":
    raise SystemExit(main())

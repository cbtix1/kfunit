import json
from pathlib import Path

from PySide6.QtWidgets import (
    QComboBox,
    QGroupBox,
    QListWidget,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class CookingControl2Widget(QWidget):
    """Content widget for the 조리제어2 tab."""

    def __init__(self, parent=None, recipe_path: str | Path | None = None):
        super().__init__(parent)
        self.recipe_path = Path(recipe_path) if recipe_path else self._default_recipe_path()
        layout = QVBoxLayout(self)
        self.recipes = []
        self.selected_recipe = None
        self.is_playing = False

        recipe_group = QGroupBox("레시피 실행")
        recipe_layout = QVBoxLayout(recipe_group)

        self.recipe_selector = QComboBox()
        self.recipe_selector.currentIndexChanged.connect(self._select_recipe)
        recipe_layout.addWidget(self.recipe_selector)

        self.step_list = QListWidget()
        recipe_layout.addWidget(self.step_list)

        self.start_button = QPushButton("시작")
        self.start_button.clicked.connect(self.start_recipe)
        recipe_layout.addWidget(self.start_button)

        self.stop_button = QPushButton("정지")
        self.stop_button.clicked.connect(self.stop_recipe)
        self.stop_button.setVisible(False)
        recipe_layout.addWidget(self.stop_button)

        layout.addWidget(recipe_group)
        self._load_recipes()

    @staticmethod
    def _default_recipe_path() -> Path:
        return Path(__file__).resolve().parents[3] / "json" / "recipe.json"

    def _load_recipes(self) -> None:
        try:
            with self.recipe_path.open(encoding="utf-8") as recipe_file:
                self.recipes = json.load(recipe_file).get("recipes", [])
        except (OSError, json.JSONDecodeError) as error:
            self.recipe_selector.addItem("레시피를 불러올 수 없습니다")
            self.step_list.addItem(str(error))
            self.start_button.setEnabled(False)
            return

        for recipe in self.recipes:
            self.recipe_selector.addItem(str(recipe.get("name", "이름 없는 레시피")))

        if self.recipes:
            self._select_recipe(0)
        else:
            self.recipe_selector.addItem("등록된 레시피가 없습니다")
            self.start_button.setEnabled(False)

    def _select_recipe(self, index: int) -> None:
        if not 0 <= index < len(self.recipes) or self.is_playing:
            return

        self.selected_recipe = self.recipes[index]
        self.step_list.clear()
        for step_index, step in enumerate(self.selected_recipe.get("steps", []), start=1):
            details = [f"{step_index}. {self._step_name(step.get('type'))}"]
            if step.get("comment"):
                details.append(str(step["comment"]))
            if "duration" in step:
                details.append(f"{step['duration']}초")
            self.step_list.addItem(" - ".join(details))

    def start_recipe(self) -> None:
        if self.selected_recipe is None:
            return

        self.is_playing = True
        self.recipe_selector.setEnabled(False)
        self.start_button.setVisible(False)
        self.stop_button.setVisible(True)

    def stop_recipe(self) -> None:
        self.is_playing = False
        self.recipe_selector.setEnabled(True)
        self.start_button.setVisible(True)
        self.stop_button.setVisible(False)

    @staticmethod
    def _step_name(step_type: object) -> str:
        return {
            "home": "홈",
            "fry": "튀김",
            "z_shake": "Z 흔들기",
            "y_shake": "Y 흔들기",
        }.get(str(step_type), str(step_type))

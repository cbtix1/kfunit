import json
from pathlib import Path

from PySide6.QtWidgets import (
    QLabel,
    QFormLayout,
    QGroupBox,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class RecipeWidget(QWidget):
    """Display recipes loaded from the project's recipe.json file."""

    def __init__(self, parent=None, recipe_path: str | Path | None = None):
        super().__init__(parent)
        self.recipe_path = Path(recipe_path) if recipe_path else self._default_recipe_path()

        content = QWidget()
        self.content_layout = QVBoxLayout(content)
        self.content_layout.setContentsMargins(16, 16, 16, 16)
        self.content_layout.setSpacing(12)

        scroll_area = QScrollArea(self)
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(content)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(scroll_area)

        self.load_recipes()

    @staticmethod
    def _default_recipe_path() -> Path:
        return Path(__file__).resolve().parents[3] / "json" / "recipe.json"

    def load_recipes(self) -> None:
        try:
            with self.recipe_path.open(encoding="utf-8") as recipe_file:
                recipe_data = json.load(recipe_file)
        except (OSError, json.JSONDecodeError) as error:
            self._add_message(f"레시피를 불러올 수 없습니다: {error}")
            return

        recipes = recipe_data.get("recipes", [])
        if not recipes:
            self._add_message("등록된 레시피가 없습니다.")
            return

        for recipe in recipes:
            self._add_recipe(recipe)
        self.content_layout.addStretch(1)

    def _add_recipe(self, recipe: dict) -> None:
        recipe_group = QGroupBox(str(recipe.get("name", "이름 없는 레시피")))
        recipe_layout = QVBoxLayout(recipe_group)
        steps = recipe.get("steps", [])

        if not steps:
            recipe_layout.addWidget(QLabel("단계가 없습니다."))
        else:
            for index, step in enumerate(steps, start=1):
                step_group = QGroupBox(f"단계 {index}")
                step_layout = QFormLayout(step_group)
                step_layout.addRow("동작", QLabel(self._step_name(step.get("type"))))

                comment = step.get("comment")
                if comment:
                    step_layout.addRow("설명", QLabel(str(comment)))

                if "duration" in step:
                    step_layout.addRow("시간", QLabel(f"{step['duration']}초"))

                recipe_layout.addWidget(step_group)

        self.content_layout.addWidget(recipe_group)

    def _add_message(self, message: str) -> None:
        self.content_layout.addWidget(QLabel(message))

    @staticmethod
    def _step_name(step_type: object) -> str:
        names = {
            "home": "홈",
            "fry": "튀김",
            "z_shake": "Z 흔들기",
            "y_shake": "Y 흔들기",
        }
        return names.get(str(step_type), str(step_type))
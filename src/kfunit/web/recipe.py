class Recipe:
    def __init__(self):
        self.name = "[UNINITIALIZED]"
        self.steps = None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "steps": self.steps,
        }

class RecipeFactory:
    @staticmethod
    def dummy(name:str):
        recipe = Recipe()
        recipe.name = name
        recipe.steps = [
            {
                "do": "home"
            },
        ]
        return recipe

    @staticmethod
    def dummy_random_name() -> Recipe:
        import random
        import string
        name = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
        return RecipeFactory.dummy(name)

    @staticmethod
    def simple() -> Recipe:
        recipe = Recipe()
        recipe.name = "도넛"
        recipe.steps = [
            {
                "do": "home"
            },
            {
                "do": "down",
                "preset": 1,
                "turns": 85
            },
            {
                "do": "zshake",
                "preset": 3,
                "count": 6,
                "set": 1,
            },
            {
                "do": "wait",
                "fs": 3,
            },
            {
                "do": "up",
                "preset": 1,
                "turns": 85
            },
            {
                "do": "zshake",
                "preset": 3,
                "count": 6,
                "set": 1
            },
        ]
        return recipe
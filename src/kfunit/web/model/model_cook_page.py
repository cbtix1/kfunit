class ModelCookPage:
    def __init__(self):
        self.progress: float = 0.0
        self.remaining_time: float = 0.0
        self.accumulated_time: float = 0.0
        self.recipe = None
        self.recipe_list = []
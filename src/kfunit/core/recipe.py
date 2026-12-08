class Step:
    pass

class Home(Step):
    def __init__(self):
        super().__init__()

class FryTime(Step):
    def __init__(self):
        super().__init__()
        self.fry_time = 60

class ZShake(Step):
    def __init__(self):
        super().__init__()

class YShake(Step):
    def __init__(self):
        super().__init__()

class Recipe:
    def __init__(self):
        self.steps : list[Step] = []
        self.step_index : int = 0

    def add_step(self, step : Step):
        self.steps.append(step)


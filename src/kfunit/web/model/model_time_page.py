class ModelTimePage:
    def __init__(self):
        self.total_seconds: int = 0
        self.display_time: str = "00:00"
        self.is_running: bool = False
        self.loop_count = 0
        self.trigger: str = ""
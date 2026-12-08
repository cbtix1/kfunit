class LogicTimePage:
    def __init__(self):
        self.total_seconds: int = 0
        self.display_time: str = "00:00"
        self.is_running: bool = False

    def add_time(self, seconds: int):
        self.total_seconds += seconds
        self.display_time = f"{self.total_seconds // 60:02}:{self.total_seconds % 60:02}"
        return self.total_seconds

    def play(self):
        self.is_running = True

    def stop(self):
        self.is_running = False
    
import subprocess
import sys
import threading
import time

from kfunit.core.kf_board_context import KFBoardContext
from kfunit.web.model import (
    ModelCookPage, 
    ModelSpacePage,
    ModelTimePage,
)
from kfunit.web.logic.LogicTimePage import (
    LogicTimePage
)
from kfunit.web.recipe import RecipeFactory, Recipe

class App:
    def __init__(self):
        self.model_cook_page: ModelCookPage = ModelCookPage()
        self.model_space_page: ModelSpacePage = ModelSpacePage()
        self.model_time_page: ModelTimePage = ModelTimePage()
        self.logic_time_page: LogicTimePage = LogicTimePage()
        # act_request will transfer to act unless act already has a value
        self.act: str = None
        # act_request will be set from client requests
        self.act_request: str = None
        self.recipe_list : list[Recipe] = [
            RecipeFactory.simple(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
            RecipeFactory.dummy_random_name(),
        ]
        self.recipe : Recipe = self.recipe_list[0]
        self._lock = threading.Lock()
        self.beg_time = 0
        self.curr_step : int = 0
        self.step_progress : float = 0.0
        self.current_position : int = 0

        self.update_cook_page()
        self.update_space_page()

    def run(self):
        while True:
            # accespt act_request
            with self._lock:
                if self.act_request is not None and self.act is None:
                    print(f"Current act_request: {self.act_request}, Current act: {self.act}")
                    self.act = self.act_request
                    self.act_request = None

            # execute act
            if self.act == "recipe":
                self.execute_recipe()
                with self._lock:
                    self.act = None
            else:
                self.act = None
            # update time-page-main.html after each act execution
            with self._lock:
                if self.model_time_page.is_running:
                    if self.model_time_page.loop_count == 0:
                        self.beg_time = time.time()
                    passed_time = int(time.time() - self.beg_time)
                    display_seconds = self.model_time_page.total_seconds - passed_time
                    minutes, seconds = divmod(display_seconds, 60)
                    self.model_time_page.display_time = f"{minutes:02}:{seconds:02}"
                    self.model_time_page.loop_count += 1
                    print(
                        f"Display time: {self.model_time_page.display_time}, Total seconds: {self.model_time_page.total_seconds}, Loop count: {self.model_time_page.loop_count}"
                    )
            time.sleep(0.02)

    def general_get(self, path: str):
        keys = path.split(".")
        value = self
        with self._lock:
            for key in keys:
                if hasattr(value, key):
                    value = getattr(value, key)
                else:
                    return None
            if hasattr(value, "to_dict"):
                value = value.to_dict()
            return value
        return None

    def general_set(self, path: str, value):
        keys = path.split(".")
        target = self
        with self._lock:
            for key in keys[:-1]:
                if hasattr(target, key):
                    target = getattr(target, key)
                else:
                    return (False, None, None)
            if hasattr(target, keys[-1]):
                old_value = getattr(target, keys[-1])
                setattr(target, keys[-1], value)
                return (True, old_value, value)
            return (False, None, None)

    def invoke_cli(self, arguments: list[str | int]) -> dict:
        try:
            result = subprocess.run(
                [sys.executable, "-m", "kfunit.cli.cmd", *(str(argument) for argument in arguments)],
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return {"status": "error", "message": "KFUnit CLI timed out after 30 seconds.", "http_status": 504}

        return {
            "status": "success" if result.returncode == 0 else "error",
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "http_status": 200 if result.returncode == 0 else 500,
        }

    def mola_down(self, preset: int = 1, turn: int = 85):
        self.model_space_page.is_moving = True
        try:
            with KFBoardContext() as kf:
                kf.down(device=1, unit=2, preset=preset, turns=turn)
                kf.down(device=1, unit=3, preset=preset, turns=turn)
                kf.block_until_done(device=1, unit=2)
                kf.block_until_done(device=1, unit=3)
        finally:
            self.model_space_page.is_moving = False

    def mola_up(self, preset: int = 1, turn: int = 85):
        self.model_space_page.is_moving = True
        try:
            with KFBoardContext() as kf:
                kf.up(device=1, unit=2, preset=preset, turns=turn)
                kf.up(device=1, unit=3, preset=preset, turns=turn)
                kf.block_until_done(device=1, unit=2)
                kf.block_until_done(device=1, unit=3)
        finally:
            self.model_space_page.is_moving = False

    def mola_wait(self, fs : int):
        with KFBoardContext() as kf:
            kf.wait(device=1, unit=2, five_seconds=fs)
            kf.wait(device=1, unit=3, five_seconds=fs)
            kf.block_until_done(device=1, unit=2)
            kf.block_until_done(device=1, unit=3)

    def mola_home(self):
        self.model_space_page.is_moving = True
        try:
            with KFBoardContext() as kf:
                kf.home(device=1, unit=2)
                kf.home(device=1, unit=3)
                kf.block_until_done(device=1, unit=2)
                kf.block_until_done(device=1, unit=3)
        finally:
            self.model_space_page.is_moving = False

    def mola_zshake(self, preset, count, set):
        self.model_space_page.is_moving = True
        try:
            self._mola_zshake(preset, count, set)
        finally:
            self.model_space_page.is_moving = False

    def _mola_zshake(self, preset, count, set):
        with KFBoardContext() as kf:
            read_data = kf.get_cylinder_read_data(device=1, unit=2)
            if read_data.current_z_position < 50:
                mode = "low"
            else:
                mode = "high"

            if mode == "low":
                # 조금만 띄우기
                kf.up(device=1, unit=2, preset=1, turns=15)
                kf.up(device=1, unit=3, preset=1, turns=15)
                read_data = kf.get_cylinder_read_data(device=1, unit=2)
                while read_data.cmd_number != 0:
                    time.sleep(0.1)
                    self.model_cook_page.accumulated_time = read_data.accumulated_time
                kf.block_until_done(device=1, unit=2)
                kf.block_until_done(device=1, unit=3)
                # Z축 흔들기
                kf.zshake(device=1, unit=2, preset=preset, count=count, set=set)
                kf.zshake(device=1, unit=3, preset=preset, count=count, set=set)
                kf.block_until_done(device=1, unit=2)
                kf.block_until_done(device=1, unit=3)
                # 원래 위치로 내리기
                kf.down(device=1, unit=2, preset=1, turns=15)
                kf.down(device=1, unit=3, preset=1, turns=15)
                kf.block_until_done(device=1, unit=2)
                kf.block_until_done(device=1, unit=3)
            elif mode == "high":
                # Z축 흔들기 높은 위치에서
                kf.zshake(device=1, unit=2, preset=preset, count=count, set=set)
                kf.zshake(device=1, unit=3, preset=preset, count=count, set=set)
                kf.block_until_done(device=1, unit=2)
                kf.block_until_done(device=1, unit=3)

    def mola_zshake_off(self, preset):
        with KFBoardContext() as kf:
            kf.zshake_off(device=1, unit=2, preset=preset, count=3, set=2)
            kf.zshake_off(device=1, unit=3, preset=preset, count=3, set=2)
            kf.block_until_done(device=1, unit=2)
            kf.block_until_done(device=1, unit=3)

    def execute_recipe(self):
        with KFBoardContext() as kf:
            self.beg_time = time.time()
            recipe = self.recipe
            for i in range(len(recipe.steps)):
                step = recipe.steps[i]
                self.curr_step = i
                print(f"Executing step: {step}")
                do = step["do"]
                print(f"Action to perform: {do}")
                if do == "up":
                    kf.up(device=1, unit=2, preset=1, turns=85)
                    kf.up(device=1, unit=3, preset=1, turns=85)
                    self.block_until_done(kf)
                elif do == "home":
                    kf.home(device=1, unit=2)
                    kf.home(device=1, unit=3)
                    self.block_until_done(kf)
                elif do == "wait":
                    fs = step["fs"]
                    kf.wait(device=1, unit=2, five_seconds=fs)
                    kf.wait(device=1, unit=3, five_seconds=fs)
                    self.block_until_done(kf)
                elif do == "zshake":
                    kf.zshake(device=1, unit=2, preset=3, count=3, set=2)
                    kf.zshake(device=1, unit=3, preset=3, count=3, set=2)
                    self.block_until_done(kf)
                elif do == "down":
                    kf.down(device=1, unit=2, preset=1, turns=85)
                    kf.down(device=1, unit=3, preset=1, turns=85)
                    self.block_until_done(kf)
                else:
                    print(f"Unknown step: {step}")
            end_time = time.time()
            self.curr_step = len(self.recipe.steps)
            self.update_cook_page()
        print(f"Total execution time: {end_time - self.beg_time} seconds")

    def update_cook_page(self):
        if self.beg_time != 0.0:
            self.model_cook_page.accumulated_time = time.time() - self.beg_time
        else:
            self.model_cook_page.accumulated_time = 0.0
        if self.curr_step == len(self.recipe.steps):
            self.step_progress = 1.0
        else:
            self.model_cook_page.progress = round(((self.curr_step + self.step_progress) / len(self.recipe.steps))*100)
        self.model_cook_page.recipe = self.recipe
        self.model_cook_page.recipe_list = self.recipe_list

    def block_until_done(self, kf : KFBoardContext, poll_interval = 0.1):
        time.sleep(0.1)
        self.model_space_page.update_interval = f"every 250ms"
        try:
            read_data = kf.get_cylinder_read_data(device=1, unit=2)
            self.model_space_page.current_position = read_data.current_z_position
            while read_data.cmd_number != 0:
                time.sleep(poll_interval)
                read_data = kf.get_cylinder_read_data(device=1, unit=2)
                self.model_space_page.current_position = read_data.current_z_position
                if read_data.total_time > 0:
                    self.step_progress = (read_data.total_time - read_data.remaining_time) / read_data.total_time
                self.update_cook_page()
            kf.block_until_done(device=1, unit=2)
            kf.block_until_done(device=1, unit=3)
            self.model_space_page.current_position = kf.get_cylinder_read_data(device=1, unit=2).current_z_position
        finally:
            self.model_space_page.update_interval = f"every 1s"

    def select_recipe(self, recipe_name: str) -> bool:
        with self._lock:
            for recipe in self.recipe_list:
                if recipe.name == recipe_name:
                    self.recipe = recipe
                    self.curr_step = 0
                    self.step_progress = 0.0
                    self.update_cook_page()
                    return True
        return False

    def update_space_page(self):
        self.model_space_page.last_update_time = time.strftime("%Y-%m-%d %H:%M:%S")
        try:
            with KFBoardContext() as kf:
                self.model_space_page.origin_offset = kf.get_origin_offset()
                self.model_space_page.device_status = "good"
                self.model_space_page.connection_status = "connected"
                self.model_space_page.current_position = kf.get_cylinder_read_data(device=1, unit=2).current_z_position
        except Exception as e:
            self.model_space_page.device_status = "error"
            self.model_space_page.connection_status = "disconnected"
            print(e)

    def movel(self, position: int):
        self.model_space_page.is_moving = True
        try:
            with KFBoardContext() as kf:
                r2 = kf.get_cylinder_read_data(device=1, unit=2)
                # print(f"given : {position} curr : {r2.current_z_position}")
                if r2.current_z_position < position:
                    move_by = position - r2.current_z_position
                    # print("up", move_by)
                    kf.up(device=1, unit=2, preset=0, turns=move_by)
                    kf.up(device=1, unit=3, preset=0, turns=move_by)
                    self.block_until_done(kf)
                elif r2.current_z_position > position:
                    move_by = r2.current_z_position - position
                    # print("down", move_by)
                    kf.down(device=1, unit=2, preset=0, turns=move_by)
                    kf.down(device=1, unit=3, preset=0, turns=move_by)
                    self.block_until_done(kf)

                self.block_until_done(kf)
        finally:
            self.model_space_page.is_moving = False

    def get_model_time_page(self) -> ModelTimePage:
        return self.model_time_page

    def time_add(self, seconds: int):
        with self._lock:
            self.model_time_page.total_seconds += seconds
            self.model_time_page.display_time = f"{self.model_time_page.total_seconds // 60:02}:{self.model_time_page.total_seconds % 60:02}"
            return self.model_time_page.total_seconds

    def time_play(self):
        with self._lock:
            self.model_time_page.is_running = True
            self.model_time_page.trigger = "every 1s"

    def time_stop(self):
        with self._lock:
            self.model_time_page.is_running = False
            self.model_time_page.total_seconds = 0
            self.model_time_page.trigger = ""

# singleton
app = App()

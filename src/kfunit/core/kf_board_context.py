# pcb ip 수정용
import socks

import socket
import sys
import threading
import time
from kfunit.core.board_control import BoardControl
from kfunit.core.unit_control import PresetValue, UnitControl, UnitReadData

DEFAULT_CONTROLLER_IP = "192.168.1.202"
DEFAULT_MODBUS_PORT = 502

class KFBoardContext:
    def __init__(
            self,
            modbus_ip: str = DEFAULT_CONTROLLER_IP, 
            modbus_port: int = DEFAULT_MODBUS_PORT,
            *,
            proxy_ip: str | None = None,
            proxy_port: int = 1080
        ):

        self.sock : socket = None
        self.transaction_id : int = 1
        
        self.modbus_ip : str = modbus_ip
        self.modbus_port : int = modbus_port

        self.proxy_ip: str | None = proxy_ip
        self.proxy_port: int = proxy_port
        
        self._lock = threading.Lock()

    def __enter__(self):
        self.open_connection()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        with self._lock:
            self.close_connection()

        if exc_type is not None:
            # return True # Suppress Exception
            return False # Propgate Exception

    def open_connection(self):
        with self._lock:
            if not self.validate_socket():
                self.close_connection()

                if self.proxy_ip is None:
                    self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                else:
                    self.sock = socks.socksocket(socket.AF_INET, socket.SOCK_STREAM)
                    self.sock.set_proxy(
                        socks.SOCKS5,
                        self.proxy_ip,
                        self.proxy_port
                    )

                self.sock.settimeout(5)

                try:
                    self.sock.connect((self.modbus_ip, self.modbus_port))
                except OSError:
                    self.close_connection()
                    raise

                # 기존
                # self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                # self.sock.settimeout(5)
                # try:
                #     self.sock.connect((self.modbus_ip, self.modbus_port))
                # except OSError:
                #     self.close_connection()
                #     raise

    def close_connection(self):
        if self.sock:
            # ubuntu needs to shutdown socket
            if sys.platform == "linux" or sys.platform == "linux2":
                try:
                    self.sock.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
            self.sock.close()
            self.sock = None

    def validate_socket(self) -> bool:
        if self.sock is None:
            return False
        if self.sock.fileno() == -1:
            return False
        try:
            self.sock.getpeername()
        except OSError:
            return False
        return True

    def home(self, device: int, unit: int):
        with self._lock:
            UnitControl.home(self.sock, self.transaction_id, device, unit)
            self.transaction_id = self.transaction_id + 1

    def up(self, device: int, unit: int, preset: int, turns: int):
        with self._lock:
            UnitControl.up(self.sock, self.transaction_id, device, unit, preset, turns)
            self.transaction_id = self.transaction_id + 1

    def down(self, device: int, unit: int, preset: int, turns: int):
        with self._lock:
            UnitControl.down(self.sock, self.transaction_id, device, unit, preset, turns)
            self.transaction_id = self.transaction_id + 1

    def yshake(self, device: int, unit: int, preset: int, count: int, set: int):
        with self._lock:
            UnitControl.yshake(self.sock, self.transaction_id, device, unit, preset, count, set)
            self.transaction_id = self.transaction_id + 1

    def zshake(self, device: int, unit: int, preset: int, count: int, set: int):
        with self._lock:
            UnitControl.zshake(self.sock, self.transaction_id, device, unit, preset, count, set)
            self.transaction_id = self.transaction_id + 1

    def zshake_off(self, device: int, unit: int, preset: int, count: int, set: int):
        with self._lock:
            UnitControl.zshake_off(self.sock, self.transaction_id, device, unit, preset, count, set)
            self.transaction_id = self.transaction_id + 1

    def set_maximum_range(self, turns: int):
        with self._lock:
            UnitControl.set_maximum_range(self.sock, self.transaction_id, turns)
            self.transaction_id = self.transaction_id + 1

    def get_maximum_range(self):
        with self._lock:
            val = UnitControl.get_maximum_range(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def get_cylinder_read_data(self, unit: int) -> UnitReadData:
        with self._lock:
            units = UnitControl.get_cylinder_read_data(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return units[unit - 1]

    def get_all_cylinder_read_data(self) -> list[UnitReadData]:
        with self._lock:
            units = UnitControl.get_cylinder_read_data(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
        return units

    def block_until_done(self, device, unit, poll_interval: float = 0.5):
        while True:
            with self._lock:
                units = UnitControl.get_cylinder_read_data(self.sock, self.transaction_id)
                self.transaction_id = self.transaction_id + 1
            unit_data : UnitReadData = units[unit - 1]
            if unit_data.remaining_time == 0.0 and unit_data.cmd_number == 0:
                break
            time.sleep(poll_interval)

    def wait(self, device: int, unit: int, five_seconds: int):
        with self._lock:
            UnitControl.wait(self.sock, self.transaction_id, device, unit, five_seconds)
            self.transaction_id = self.transaction_id + 1

    def get_preset(self, preset: int) -> PresetValue:
        with self._lock:
            val = UnitControl.get_preset(self.sock, self.transaction_id, preset)
            self.transaction_id = self.transaction_id + 1
            return val

    def set_preset(self, preset: int, value: PresetValue):
        with self._lock:
            response = UnitControl.set_preset(
                self.sock, self.transaction_id, preset, value
            )

            self.transaction_id = self.transaction_id + 1
            return response

    def send_command(self, command: bytes):
        with self._lock:
            UnitControl.send_command(self.sock, self.transaction_id, command)
            self.transaction_id = self.transaction_id + 1

    def send_multiple_command(self, device: int, unit: int, steps: list[dict]):
        with self._lock:
            UnitControl.send_multiple_command(self.sock, self.transaction_id, device, unit, steps)
            self.transaction_id = self.transaction_id + 1

    def set_amp_config(self, amp: int):
        with self._lock:
            BoardControl.set_amp_config(self.sock, self.transaction_id, amp)
            self.transaction_id = self.transaction_id + 1

    def get_amp_config(self):
        with self._lock:
            val = BoardControl.get_amp_config(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def set_amp_stop_config(self, amp_stop: int):
        with self._lock:
            BoardControl.set_amp_stop_config(self.sock, self.transaction_id, amp_stop)
            self.transaction_id = self.transaction_id + 1

    def get_amp_stop_config(self):
        with self._lock:
            val = BoardControl.get_amp_stop_config(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def set_microstep(self, microstep: int):
        with self._lock:
            BoardControl.set_microstep(self.sock, self.transaction_id, microstep)
            self.transaction_id = self.transaction_id + 1

    def get_microstep(self):
        with self._lock:
            val = BoardControl.get_microstep(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def set_max_range(self, range: int):
        with self._lock:
            BoardControl.set_max_range(self.sock, self.transaction_id, range)
            self.transaction_id = self.transaction_id + 1

    def get_max_range(self):
        with self._lock:
            val = BoardControl.get_max_range(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def set_zshakeoff_range(self, range: int):
        with self._lock:
            BoardControl.set_zshakeoff_range(self.sock, self.transaction_id, range)
            self.transaction_id = self.transaction_id + 1

    def get_zshakeoff_range(self):
        with self._lock:
            val = BoardControl.get_zshakeoff_range(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def set_zshake_range(self, range: int):
        with self._lock:
            BoardControl.set_zshake_range(self.sock, self.transaction_id, range)
            self.transaction_id = self.transaction_id + 1

    def get_zshake_range(self):
        with self._lock:
            val = BoardControl.get_zshake_range(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def set_origin_offset(self, offset: int):
        with self._lock:
            BoardControl.set_origin_offset(self.sock, self.transaction_id, offset)
            self.transaction_id = self.transaction_id + 1

    def get_origin_offset(self):
        with self._lock:
            val = BoardControl.get_origin_offset(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def set_zshake_rotation(self, turns: int):
        self.set_zshake_range(turns)

    def get_zshake_rotation(self):
        return self.get_zshake_range()

    def set_temperature_sensor_compensation(self, compensation: int):
        with self._lock:
            BoardControl.set_temperature_sensor_compensation(self.sock, self.transaction_id, compensation)
            self.transaction_id = self.transaction_id + 1

    def get_temperature_sensor_compensation(self):
        with self._lock:
            val = BoardControl.get_temperature_sensor_compensation(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def set_boot_homing(self, homing: int):
        with self._lock:
            BoardControl.set_boot_homing(self.sock, self.transaction_id, homing)
            self.transaction_id = self.transaction_id + 1

    def get_boot_homing(self):
        with self._lock:
            val = BoardControl.get_boot_homing(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def set_board_ip(self, third: int, fourth: int):
        with self._lock:
            BoardControl.set_device_ip(self.sock, self.transaction_id, third, fourth)
            self.transaction_id = self.transaction_id + 1

    def set_device_number(self, num:int):
        with self._lock:
            BoardControl.set_device_number(self.sock, self.transaction_id, num)
            self.transaction_id = self.transaction_id + 1

    def set_device_reset(self):
        with self._lock:
            try:
                BoardControl.set_device_reset(self.sock, self.transaction_id)
            except TimeoutError:
                print("Device reset response timed out")
            finally:
                self.transaction_id = self.transaction_id + 1
                self.close_connection()

    def get_device_type(self):
        with self._lock:
            val = BoardControl.get_device_type(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def get_device_number(self):
        with self._lock:
            val = BoardControl.get_device_number(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def get_device_ip(self):
        with self._lock:
            val = BoardControl.get_device_ip(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    def get_firmware_version(self):
        with self._lock:
            val = BoardControl.get_firmware_version(self.sock, self.transaction_id)
            self.transaction_id = self.transaction_id + 1
            return val

    
from kfunit.core.input_register import get_input_register
from kfunit.core.modbus_tool import (
    send_read_input_registers_request, 
    send_write_multiple_registers_request, 
    send_write_single_register_request
)
from kfunit.core.value_factory import ValueFactory
from socket import socket

class UnitReadData:
    __slots__ = ["current_z_position", "cmd_number", "motion_sequence", "remaining_time", "total_time", "z_brake", "y_brake", "z_error", "y_error"]

    def __init__(self, 
                 current_z_position, 
                 cmd_number, 
                 motion_sequence, 
                 remaining_time, 
                 total_time, 
                 z_brake, 
                 y_brake, 
                 z_error, 
                 y_error):
        self.current_z_position = current_z_position
        self.cmd_number = cmd_number
        self.motion_sequence = motion_sequence
        self.remaining_time = remaining_time
        self.total_time = total_time
        self.z_brake = z_brake
        self.y_brake = y_brake
        self.z_error = z_error
        self.y_error = y_error

    def print(self):
        # Current Z Position
        print(f"Current Z Position: {self.current_z_position}")
        # Current Motion
        print(f"CMD 번호 : {self.cmd_number}, 동작 순번 : {self.motion_sequence}")
        # Remaining Time
        print(f"Remaining Time: {self.remaining_time}")
        # Total Time
        print(f"Total Time: {self.total_time}")
        # Brake Status
        print(f"Z Brake : {self.z_brake}, Y Brake : {self.y_brake}")
        # Error Code	
        print(f"Z Error : {self.z_error}, Y Error : {self.y_error}")

class PresetValue:
    __slots__ = ["vel", "vel_max", "acc", "acc_max", "dec", "dec_max"]

    def __init__(self, vel, vel_max, acc, acc_max, dec, dec_max):
        self.vel = vel
        self.vel_max = vel_max
        self.acc = acc
        self.acc_max = acc_max
        self.dec = dec
        self.dec_max = dec_max

class UnitControl:
    @staticmethod
    def up(sock : socket, transaction_id, device : int, unit : int, preset : int, turns : int):
        """
        Send the up command to the specified device and unit with the given preset and turns.

        Args:
            sock: The socket connection to the controller.
            device: The device number.
            unit: The unit number.
            preset: The preset value.
            turns: The number of turns.

        Returns:
            None
        """
        send_write_multiple_registers_request(
            sock,
            transaction_id=transaction_id,
            start_address=0x0100,
            data=ValueFactory.create_up_command(device, unit, preset, turns)
        )

    @staticmethod
    def down(sock : socket, transaction_id, device : int, unit : int, preset : int, turns : int):
        """
        Send the down command to the specified device and unit with the given preset and turns.

        Args:
            sock: The socket connection to the controller.
            device: The device number.
            unit: The unit number.
            preset: The preset value.
            turns: The number of turns.

        Returns:
            None
        """
        send_write_multiple_registers_request(
            sock,
            transaction_id=transaction_id,
            start_address=0x0100,
            data=ValueFactory.create_down_command(device, unit, preset, turns),
        )

    @staticmethod
    def yshake(sock : socket, transaction_id, device: int, unit : int, preset : int, count: int, set: int):
        """
        Send the yshake command to the specified device and unit with the given preset, count, and set.

        Args:
            sock: The socket connection to the controller.
            device: The device number.
            unit: The unit number.
            preset: The preset value.
            count: The count value.
            set: The set value.

        Returns:
            None
        """
        send_write_multiple_registers_request(
            sock,
            transaction_id=transaction_id,
            start_address=0x0100,
            data=ValueFactory.create_yshake_command(device, unit, preset, count, set)
        )

    @staticmethod
    def zshake(sock : socket, transaction_id, device : int, unit : int, preset : int, count: int, set: int):
        """
        Send the zshake command to the specified device and unit with the given preset, count, and set.

        Args:
            sock: The socket connection to the controller.
            device: The device number.
            unit: The unit number.
            preset: The preset value.
            count: The count value.
            set: The set value.

        Returns:
            None
        """
        send_write_multiple_registers_request(
            sock,
            transaction_id=transaction_id,
            start_address=0x0100,
            data=ValueFactory.create_zshake_command(device, unit, preset, count, set)
        )

    @staticmethod
    def zshake_off(sock : socket, transaction_id, device : int, unit : int, preset : int, count: int, set: int):
        """
        Send the zshake_off command to the specified device and unit with the given preset, count, and set.

        Args:
            sock: The socket connection to the controller.
            device: The device number.
            unit: The unit number.
            preset: The preset value.
            count: The count value.
            set: The set value.

        Returns:
            None
        """
        send_write_multiple_registers_request(
            sock,
            transaction_id=transaction_id,
            start_address=0x0100,
            data=ValueFactory.create_zshake_off_command(device, unit, preset, count, set)
        )

    @staticmethod
    def set_maximum_range(sock : socket, transaction_id, turns : int):
        """
        Set the maximum range for the device. 
        
        Note:
            for `turns`, 10 means 1 full turn, ktichlink fry has about 9 full turns, so value should typically be around 90.

        Args:
            sock: The socket connection to the controller.
            turns: The maximum range value to set.

        Returns:
            None
        """
        send_write_single_register_request(
            sock,
            transaction_id=transaction_id,
            start_address=0x0083,
            value=turns
        )

    @staticmethod
    def get_maximum_range(sock : socket, transaction_id):
        """
        Get the maximum range for the device.

        Args:
            sock: The socket connection to the controller.

        Returns:
            float: The maximum range value.
        """
        b : bytes = send_read_input_registers_request(
            sock,
            transaction_id=transaction_id,
            start_address=0x0083,
            register_count=1,
        )
        rot10 = int.from_bytes(b[9:], byteorder='big')
        return rot10 / 10

    @staticmethod
    def home(sock : socket, transaction_id, device : int = 1, unit : int = 1):
        """
        Send the home command to the specified device and unit.

        Args:
            sock: The socket connection to the controller.
            device: The device number (default is 1).
            unit: The unit number (default is 1).

        Returns:
            None
        """
        send_write_multiple_registers_request(
            sock,
            transaction_id=transaction_id,
            start_address=0x0100,
            data=ValueFactory.create_home_command(device, unit)
        )

    @staticmethod
    def get_cylinder_read_data(sock : socket, transaction_id):
        """
        Get the cylinder read data for 3 units in sequence

        Args:
            sock: The socket connection to the controller.
            transaction_id: The transaction ID for the Modbus request.

        Returns:
            list[UnitReadData]: The list of unit read data objects containing the cylinder read data values.
        """
        values = get_input_register(
            sock, 
            transaction_id=transaction_id, 
            label="1-2-1", 
            verbose=False
        )
        unit_read_data_list = []
        for i in range(0, 3):
            unit_value = values[i]
            unit_read_data = UnitReadData(
                unit_value[0],
                unit_value[1],
                unit_value[2],
                unit_value[3] / 10.0,
                unit_value[4] / 10.0,
                unit_value[5],
                unit_value[6],
                unit_value[7],
                unit_value[8]
            )
            unit_read_data_list.append(unit_read_data)
        return unit_read_data_list

    @staticmethod
    def get_preset(sock : socket, transaction_id : int, preset : int):
        """
        Get the preset value for the specified preset number.

        Args:
            sock: The socket connection to the controller.
            transaction_id: The transaction ID for the Modbus request.
            preset: The preset number to retrieve.

        Returns:
            int: The preset value.
        """
        register_count = 6
        # default preset
        if preset == 0: 
            # 0x8A~0x8F
            start_address = 0x008A
        # 1~14 preset
        else:
            # 0x92~
            start_address = 0x0092 + (preset-1) * register_count
        
        b : bytes = send_read_input_registers_request(
            sock,
            transaction_id=transaction_id,
            start_address=start_address,
            register_count=register_count,
        )
        vel = int.from_bytes(b[9:11], byteorder='big')
        vel_max = int.from_bytes(b[11:13], byteorder='big')
        acc = int.from_bytes(b[13:15], byteorder='big')
        acc_max = int.from_bytes(b[15:17], byteorder='big')
        dec = int.from_bytes(b[17:19], byteorder='big')
        dec_max = int.from_bytes(b[19:21], byteorder='big')
        return PresetValue(vel, vel_max, acc, acc_max, dec, dec_max)

    @staticmethod
    def set_preset(
        sock: socket,
        transaction_id: int,
        preset: int,
        value: PresetValue
    ):
        if type(preset) is not int or preset not in range(1,15):
            raise ValueError("Invalid preset number")

        values = (value.vel, value.vel_max, value.acc, value.acc_max, value.dec, value.dec_max)

        for v in values:
            if type(v) is not int or not 0 <= v <= 65535:
                raise ValueError("Invalid preset value")
        
        register_count = 6

        # default preset
        if preset == 0:
            start_address = 0x008A
        # 1~14 preset
        else:
            start_address = 0x0092 + (preset - 1) * register_count

        response = send_write_multiple_registers_request(
            sock,
            transaction_id=transaction_id,
            start_address=start_address,
            data= ValueFactory.set_preset(value.vel, value.vel_max, value.acc, value.acc_max, value.dec, value.dec_max)
        )

        if len(response) != 12:
            raise RuntimeError("Invaild preset response length")

        response_address = int.from_bytes(
            response[8:10], byteorder="big"
        )

        response_count = int.from_bytes(
            response[10:12], byteorder="big"
        )

        if response_address != start_address:
            raise RuntimeError("Preset address mismatch")
        if response_count != register_count:
            raise RuntimeError("Preset register count mismatch")

        return response

    def send_command(sock : socket, transaction_id : int, command : bytes):
        """
        Send a command to the controller.

        Args:
            sock: The socket connection to the controller.
            transaction_id: The transaction ID for the Modbus request.
            command: The command bytes to send.
        """
        send_write_multiple_registers_request(
            sock,
            transaction_id=transaction_id,
            start_address=0x0100,
            data=command,
        )

    @staticmethod
    def wait(sock : socket, transaction_id : int, device: int, unit: int, five_seconds: int):
        """
        Send a wait command to the controller.

        Args:
            sock: The socket connection to the controller.
            transaction_id: The transaction ID for the Modbus request.
            device: The device number.
            unit: The unit number.
            five_seconds: The number of five-second intervals to wait.
        """
        send_write_multiple_registers_request(
            sock,
            transaction_id=transaction_id,
            start_address=0x0100,
            data=ValueFactory.create_wait_command(device, unit, five_seconds)
        )
    

    @staticmethod
    def send_multiple_command(
        sock: socket,
        transaction_id: int, 
        device: int,
        unit: int,
        steps: list[dict]
    ):
        """ Send multiple motion steps as a single command"""

        command = ValueFactory.create_multiple_command(device=device, unit=unit, steps=steps)

        UnitControl.send_command(sock, transaction_id, command)
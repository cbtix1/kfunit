from kfunit.core.modbus_tool import (
    send_read_input_registers_request,
    send_write_single_register_request
)
from kfunit.core.byte_packer import BytePacker
from socket import socket

class BoardControl:
    # IR (INPUT REGISTER)
    ADDR_IR_DEVICE_NUMBER = 0x00
    ADDR_IR_DEVICE_TYPE = 0x01
    ADDR_IR_DEVICE_STATIC_IP = 0x02
    ADDR_IR_FIRMWARE_VERSION = 0x03
    ADDR_IR_AMP_CONFIG = 0x80
    ADDR_IR_AMP_STOP_CONFIG = 0x81
    ADDR_IR_MICROSTEP = 0x82
    ADDR_IR_MAX_RANGE = 0x83
    ADDR_IR_ZSHAKEOFF_RANGE = 0x84
    ADDR_IR_ZSHAKE_RANGE = 0x85
    ADDR_IR_ORIGIN_OFFSET = 0x86
    ADDR_IR_TEMP_SENSOR_COMPENSATION = 0x87
    ADDR_IR_BOOT_HOMING = 0x88
    # HR (HOLDING REGISTER)
    ADDR_HR_DEVICE_NUMBER = 0x00
    ADDR_HR_DEVICE_TYPE = 0x01
    ADDR_HR_DEVICE_STATIC_IP = 0x02
    ADDR_HR_DEVICE_RESET = 0x03
    
    ADDR_HR_AMP_CONFIG = 0x80
    ADDR_HR_AMP_STOP_CONFIG = 0x81
    ADDR_HR_MICROSTEP = 0x82
    ADDR_HR_MAX_RANGE = 0x83
    ADDR_HR_ZSHAKEOFF_RANGE = 0x84
    ADDR_HR_ZSHAKE_RANGE = 0x85
    ADDR_HR_ORIGIN_OFFSET = 0x86
    ADDR_HR_TEMP_SENSOR_COMPENSATION = 0x87
    ADDR_HR_BOOT_HOMING = 0x88
    
    # -- amp config
    @staticmethod
    def set_amp_config(sock: socket, transaction_id: int, amp: int):
        """
        Set the amp configuration for the board. Unit is mA (0-4500)
        """
        if amp < 0:
            raise ValueError("Amp configuration must be non-negative")
        if amp > 4500:
            raise ValueError("Amp configuration must not exceed 4500")
        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_AMP_CONFIG, amp)

    @staticmethod
    def get_amp_config(sock: socket, transaction_id: int):
        """
        Get the amp configuration for the board. Unit is mA (0-4500)
        """
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_AMP_CONFIG, 1)
        return int.from_bytes(bytes[9:11], byteorder="big")

    # -- amp stop config
    @staticmethod
    def set_amp_stop_config(sock: socket, transaction_id: int, amp_stop: int):
        """
        Set the amp stop configuration for the board. Unit is mA (0-4500)
        """
        if amp_stop < 0:
            raise ValueError("Amp stop configuration must be non-negative")
        if amp_stop > 4500:
            raise ValueError("Amp stop configuration must not exceed 4500")
        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_AMP_STOP_CONFIG, amp_stop)

    @staticmethod
    def get_amp_stop_config(sock: socket, transaction_id: int):
        """
        Get the amp stop configuration for the board. Unit is mA (0-4500)
        """
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_AMP_STOP_CONFIG, 1)
        return int.from_bytes(bytes[9:11], byteorder="big")

    # -- microstep
    @staticmethod
    def set_microstep(sock: socket, transaction_id: int, microstep: int):
        """
        Set the microstep configuration for the board. microstep is one of [1, 2, 4, 8, 16].
        """
        if not microstep in [1, 2, 4, 8, 16]:
            raise ValueError("Microstep configuration must be one of [1, 2, 4, 8, 16]")
        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_MICROSTEP, microstep)

    @staticmethod
    def get_microstep(sock: socket, transaction_id: int):
        """
        Get the microstep configuration for the board. microstep is one of [1, 2, 4, 8, 16].
        """
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_MICROSTEP, 1)
        return int.from_bytes(bytes[9:11], byteorder="big")

    # -- max range
    @staticmethod
    def set_max_range(sock: socket, transaction_id: int, range: int):
        """
        Set the max range configuration for the board. 
        range is in unit of 10 per revolution.
        Physical limit for range is approximately 95.
        """
        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_MAX_RANGE, range)

    @staticmethod
    def get_max_range(sock: socket, transaction_id: int):
        """
        Get the max range configuration for the board. 
        Range is in unit of 10 per revolution.
        Physical limit for range is approximately 95.
        """
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_MAX_RANGE, 1)
        return int.from_bytes(bytes[9:11], byteorder="big")

    # -- zshake off range
    @staticmethod
    def set_zshakeoff_range(sock: socket, transaction_id: int, range: int):
        """
        Set the zshake off range configuration for the board.
        Range is in unit of 10 per revolution.
        Physical limit for range is approximately 90.
        default value is 30
        """
        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_ZSHAKEOFF_RANGE, range)

    @staticmethod
    def get_zshakeoff_range(sock: socket, transaction_id: int):
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_ZSHAKEOFF_RANGE, 1)
        return int.from_bytes(bytes[9:11], byteorder="big")

    # -- zshake range
    @staticmethod
    def set_zshake_range(sock: socket, transaction_id: int, range: int):
        """
        Set the zshake range configuration for the board.
        Range is in unit of 10 per revolution.
        Physical limit for range is approximately 90.
        default value is 15
        """
        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_ZSHAKE_RANGE, range)

    @staticmethod
    def get_zshake_range(sock: socket, transaction_id: int):
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_ZSHAKE_RANGE, 1)
        return int.from_bytes(bytes[9:11], byteorder="big")
    
    # -- origin offset
    @staticmethod
    def set_origin_offset(sock: socket, transaction_id: int, offset: int):
        """
        Set the origin offset for the board.
        Offset is in unit of 1/10 turns.
        """
        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_ORIGIN_OFFSET, offset)

    @staticmethod
    def get_origin_offset(sock: socket, transaction_id: int):
        """
        Get the origin offset for the board.
        Offset is in unit of 1/10 turns.
        """
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_ORIGIN_OFFSET, 1)
        return int.from_bytes(bytes[9:11], byteorder="big")

    # -- temperature sensor compensation
    @staticmethod
    def set_temperature_sensor_compensation(sock: socket, transaction_id: int, compensation: int):
        """
        Set the temperature sensor compensation configuration for the board.
        Unit is in 1/100 of Celcius.
        """
        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_TEMP_SENSOR_COMPENSATION, compensation)

    @staticmethod
    def get_temperature_sensor_compensation(sock: socket, transaction_id: int):
        """
        Get the temperature sensor compensation configuration for the board.
        Unit is in 1/100 of Celcius.
        """
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_TEMP_SENSOR_COMPENSATION, 1)
        return int.from_bytes(bytes[9:11], byteorder="big")
    
    # -- boot homing
    @staticmethod
    def set_boot_homing(sock: socket, transaction_id: int, homing: int):
        """
        Set the boot homing configuration for the board.
        Homing is typically a boolean value (0 or 1).
        """
        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_BOOT_HOMING, homing)

    @staticmethod
    def get_boot_homing(sock: socket, transaction_id: int):
        """
        Get the boot homing configuration for the board.
        Homing is typically a boolean value (0 or 1).
        """
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_BOOT_HOMING, 1)
        return int.from_bytes(bytes[9:11], byteorder="big")

    # -- device number
    @staticmethod
    def set_device_number(sock: socket, transaction_id, num: int):
        """ 
        Set the device number
        The device number is either 1 or 2.
        """
        if not num in [1,2]:
            raise ValueError("The device number is either 1 or 2")

        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_DEVICE_NUMBER, num)

    @staticmethod
    def get_device_number(sock: socket, transaction_id: int):
        """
        Get the device type
        """
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_DEVICE_NUMBER, 1)
        return int.from_bytes(bytes[9:11], byteorder="big")

    # -- device type
    @staticmethod
    def set_device_type(sock: socket, transaction_id: int, num: int):
        """
        Set the device type
        The device type is either 1 or 2
        """
        if not num in [1,2]:
            raise ValueError("The device type is either 1 or 2")
        
        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_DEVICE_TYPE, num)
        
    @staticmethod
    def get_device_type(sock: socket, transaction_id: int):
        """
        Get the device type
        """
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_DEVICE_TYPE, 1)
        return int.from_bytes(bytes[9:11], byteorder="big")

    # -- device ip
    @staticmethod
    def set_device_ip(sock: socket, transaction_id: int, third: int, fourth: int):
        """
        Set the board static IP address.
        192.168.third.fourth
        """

        if third < 1 or fourth < 1:
            raise ValueError("The IP address must be greater than or equal to 1.")
        if third > 255 or fourth > 255:
            raise ValueError("The IP address must be less than or equal to 255.")
        
        ary = BytePacker.pack_ip(third, fourth)
        value = int.from_bytes(ary)
        print(ary)
        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_DEVICE_STATIC_IP, value)

    @staticmethod
    def get_device_ip(sock: socket, transaction_id: int):
        """
        Get the device ip
        """
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_DEVICE_STATIC_IP, 1)
        return f"192.168.{bytes[9]}.{bytes[10]}"

    # -- device reset
    @staticmethod
    def set_device_reset(sock: socket, transaction_id: int):
        """
        Set the device reset
        """
        send_write_single_register_request(sock, transaction_id, BoardControl.ADDR_HR_DEVICE_RESET, 1)

    # -- firmware version
    @staticmethod
    def get_firmware_version(sock: socket, transaction_id: int):
        """ 
        Get the firmware version
        """
        bytes = send_read_input_registers_request(sock, transaction_id, BoardControl.ADDR_IR_FIRMWARE_VERSION, 1)
        return int.from_bytes(bytes[9:11], byteorder="big") / 100
    
        
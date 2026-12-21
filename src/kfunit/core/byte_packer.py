import struct

class BytePacker:
    CMD_END_PACKET = b'\x00\x01'
    
    @staticmethod
    def pack_target(device_id = 1, unit = 2) -> bytes:
        return struct.pack(">BB", device_id, unit)

    @staticmethod
    def pack_down_command(preset = 1, turns = 20) -> bytes:
        byte3 = 0x20 | (preset & 0x0F)
        return struct.pack(">BB", byte3, turns)

    @staticmethod
    def pack_up_command(preset = 1, turns = 20) -> bytes:
        byte3 = 0x10 | (preset & 0x0F)
        return struct.pack(">BB", byte3, turns)

    @staticmethod
    def pack_yshake_command(preset = 1, count = 1, set = 1) -> bytes:
        byte3 = 0x40 | (preset & 0x0F)
        byte2 = (count << 4) | (set & 0x0F)
        return struct.pack(">BB", byte3, byte2)

    @staticmethod
    def pack_zshake_command(preset = 1, count = 1, set = 1) -> bytes:
        byte3 = 0x30 | (preset & 0x0F)
        byte2 = (count << 4) | (set & 0x0F)
        return struct.pack(">BB", byte3, byte2)

    @staticmethod
    def pack_zshake_off_command(preset = 1, count = 1, set = 1) -> bytes:
        byte3 = 0x50 | (preset & 0x0F)
        byte2 = (count << 4) | (set & 0x0F)
        return struct.pack(">BB", byte3, byte2)

    @staticmethod
    def pack_wait_command(five_secs : int) -> bytes:
        """
        Pack a wait command.

        Args:
            five_secs (int): The wait time in units of 5 seconds. e.g. five_secs = 12 means 60 seconds.

        Returns:
            bytes: The packed wait command.
        """
        return struct.pack(">BB", 0xC0, five_secs)

    @staticmethod
    def pack_home_command() -> bytes:
        return struct.pack(">BB", 0xE0, 0x00)

    @staticmethod
    def pack_stop_command() -> bytes:
        return struct.pack(">BB", 0xF0, 0x00)

    @staticmethod
    def pack_preset(vel: int, vel_max: int, acc: int, acc_max: int, dec: int, dec_max: int) -> bytes:
        return struct.pack(">6H", vel, vel_max, acc, acc_max, dec, dec_max)

    @staticmethod
    def pack_ip(third:int, fourth:int) -> bytes:
        return struct.pack(">BB", third, fourth)
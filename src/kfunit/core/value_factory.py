from kfunit.core.byte_packer import (
    BytePacker as bp
)

CMD_END_PACKET = b'\x00\x01'

class ValueFactory:
    @staticmethod
    def create_z_command(device = 1, unit = 1, preset = 1, turns = 1, sets = 1) -> bytes:
        return bp.pack_target(device, unit) + bp.pack_z_command(preset, turns, sets) + CMD_END_PACKET

    @staticmethod
    def create_z_then_home_command(device = 1, unit = 1, preset = 1, turns = 1, sets = 1) -> bytes:
        return bp.pack_target(device, unit) + bp.pack_z_command(preset, turns, sets) + bp.pack_home_command() + CMD_END_PACKET

    @staticmethod
    def create_home_command(device = 1, unit = 1) -> bytes:
        return bp.pack_target(device, unit) + bp.pack_home_command() + CMD_END_PACKET

    @staticmethod
    def create_down_command(device = 1, unit = 1, preset = 1, turns = 10) -> bytes:
        return bp.pack_target(device, unit) + bp.pack_down_command(preset, turns) + CMD_END_PACKET

    @staticmethod
    def create_up_command(device = 1, unit = 1, preset = 1, turns = 10) -> bytes:
        return bp.pack_target(device, unit) + bp.pack_up_command(preset, turns) + CMD_END_PACKET

    @staticmethod
    def create_wait_command(device = 1, unit = 1, five_seconds = 1) -> bytes:
        return bp.pack_target(device, unit) + bp.pack_wait_command(five_seconds) + CMD_END_PACKET

    @staticmethod
    def create_stop_command(device = 1, unit = 1) -> bytes:
        return bp.pack_target(device, unit) + bp.pack_stop_command() + CMD_END_PACKET

    @staticmethod
    def create_yshake_command(device = 1, unit = 1, preset = 1, count = 2, set = 2) -> bytes:
        return bp.pack_target(device, unit) + bp.pack_yshake_command(preset, count, set) + CMD_END_PACKET

    @staticmethod
    def create_zshake_command(device = 1, unit = 1, preset = 1, count = 2, set = 2) -> bytes:
        return bp.pack_target(device, unit) + bp.pack_zshake_command(preset, count, set) + CMD_END_PACKET

    @staticmethod
    def create_zshake_off_command(device = 1, unit = 1, preset = 1, count = 2, set = 2) -> bytes:
        return bp.pack_target(device, unit) + bp.pack_zshake_off_command(preset, count, set) + CMD_END_PACKET

    @staticmethod
    def set_preset(vel: int, vel_max: int, acc: int, acc_max: int, dec: int, dec_max: int) -> bytes:
        return bp.pack_preset(vel, vel_max, acc, acc_max, dec, dec_max)
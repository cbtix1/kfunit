import argparse
from kfunit.core.kf_board_context import DEFAULT_CONTROLLER_IP, DEFAULT_MODBUS_PORT, KFBoardContext
from kfunit.core.unit_control import PresetValue

def main():
    parser = argparse.ArgumentParser(description="Send commands to the controller.")
    parser.add_argument("--dry", action="store_true", help="Dry run, do not send command.")
    parser.add_argument("--controller-ip", type=str, default=DEFAULT_CONTROLLER_IP, help="IP address of the controller.")
    parser.add_argument("--modbus-port", type=int, default=DEFAULT_MODBUS_PORT, help="Modbus port of the controller.")
    parser.add_argument(
        "--proxy-ip",
        type=str,
        default=None,
        help="SOCKS5 proxy IP address"
    )
    parser.add_argument(
        "--proxy-port",
        type=int,
        default=1080,
        help="SOCKS5 proxy port"
    )
    
    subparsers = parser.add_subparsers(dest="command", required=True, help="Command to send to the controller.")

    # home
    home_parser = subparsers.add_parser("home", help="Send home command.")
    home_parser.add_argument("device", type=int, help="Device number.")
    home_parser.add_argument("unit", type=int, help="Unit number.")

    # up
    up_parser = subparsers.add_parser("up", help="Send up command.")
    up_parser.add_argument("device", type=int, help="Device number.")
    up_parser.add_argument("unit", type=int, help="Unit number.")
    up_parser.add_argument("preset", type=int, help="Preset value.")
    up_parser.add_argument("turns", type=int, help="Number of turns.")

    # down
    down_parser = subparsers.add_parser("down", help="Send down command.")
    down_parser.add_argument("device", type=int, help="Device number.")
    down_parser.add_argument("unit", type=int, help="Unit number.")
    down_parser.add_argument("preset", type=int, help="Preset value.")
    down_parser.add_argument("turns", type=int, help="Number of turns.")

    # set maximum range
    range_parser = subparsers.add_parser("set_maximum_range", help="Set the maximum range for the device.")
    range_parser.add_argument("turns", type=int, help="Maximum range value (10 means 1 full turn).")

    # dump
    dump_parser = subparsers.add_parser("dump", help="Dump the current state of the device.")
    dump_parser.add_argument("device", type=int, help="Device number.")

    # yshake
    yshake_parser = subparsers.add_parser("yshake", help="Send yshake command.")
    yshake_parser.add_argument("device", type=int, help="Device number.")
    yshake_parser.add_argument("unit", type=int, help="Unit number.")
    yshake_parser.add_argument("preset", type=int, help="Preset value.")
    yshake_parser.add_argument("count", type=int, help="Count value.")
    yshake_parser.add_argument("set", type=int, help="Set value.")

    # zshake
    zshake_parser = subparsers.add_parser("zshake", help="Send zshake command.")
    zshake_parser.add_argument("device", type=int, help="Device number.")
    zshake_parser.add_argument("unit", type=int, help="Unit number.")
    zshake_parser.add_argument("preset", type=int, help="Preset value.")
    zshake_parser.add_argument("count", type=int, help="Count value.")
    zshake_parser.add_argument("set", type=int, help="Set value.")

    # zshake off
    zshake_off_parser = subparsers.add_parser("zshake_off", help="Send zshake_off command.")
    zshake_off_parser.add_argument("device", type=int, help="Device number.")
    zshake_off_parser.add_argument("unit", type=int, help="Unit number.")
    zshake_off_parser.add_argument("preset", type=int, help="Preset value.")
    zshake_off_parser.add_argument("count", type=int, help="Count value.")
    zshake_off_parser.add_argument("set", type=int, help="Set value.")

    # get preset
    get_preset_parser = subparsers.add_parser("get_preset")
    get_preset_parser.add_argument("preset", type=int)

    # gui
    gui_parser = subparsers.add_parser("gui", help="Launch the GUI.")
    calib_parser = subparsers.add_parser("calib", help="Launch the calibration GUI.")
    calib2_parser = subparsers.add_parser("calib2", help="Launch the second calibration GUI.")

    # get
    get_parser = subparsers.add_parser("get", help="Get a board property.")
    get_subparsers = get_parser.add_subparsers(dest="target", required=True, help="target to get value.")
    get_subparsers.add_parser("amp_config", help="Get amplifier current; unit: mA; valid: 0-4500; default: 3000.")
    get_subparsers.add_parser("amp_stop_config", help="Get amplifier stop current; unit: mA; valid: 0-4500; default: 500.")
    get_subparsers.add_parser("microstep", help="Get microstep configuration; valid: 1, 2, 4, 8, or 16; default: 16.")
    get_subparsers.add_parser("max_range", help="Get maximum range; unit: 0.1 turn; valid: 0-100; default: 95.")
    get_subparsers.add_parser("zshakeoff_range", help="Get Z Shake off range; unit: 0.1 turn; valid: 0-100; default: 30.")
    get_subparsers.add_parser("zshake_range", help="Get Z Shake range; unit: 0.1 turn; valid: 0-100; default: 15.")
    get_subparsers.add_parser("origin_offset", help="Get origin offset; unit: 0.1 turn; valid: controller-defined integer; default: 0.")
    get_subparsers.add_parser("temperature_sensor_compensation", help="Get temperature compensation; unit: 0.01 C; valid: non-negative integer; default: 0.")
    get_subparsers.add_parser("boot_homing", help="Get boot homing; valid: 0 or 1; default: 1.")
    get_subparsers.add_parser("device_number")
    get_subparsers.add_parser("device_type")
    get_subparsers.add_parser("ip")
    get_subparsers.add_parser("firmware")
    unit_data_parser = get_subparsers.add_parser("unit_data")
    unit_data_parser.add_argument("unit", type=int)
    get_subparsers.add_parser("all_unit_data")
    

    # set
    set_parser = subparsers.add_parser("set", help="Set a board property.")
    set_subparsers = set_parser.add_subparsers(dest="target", required=True, help="target to set value.")
    amp_config_set_parser = set_subparsers.add_parser("amp_config", help="Set amplifier current; unit: mA; valid: 0-4500; default: 3000.")
    amp_config_set_parser.add_argument("value", type=int, help="Current in mA; valid range: 0-4500; default: 3000.")
    amp_stop_config_set_parser = set_subparsers.add_parser("amp_stop_config", help="Set amplifier stop current; unit: mA; valid: 0-4500; default: 500.")
    amp_stop_config_set_parser.add_argument("value", type=int, help="Current in mA; valid range: 0-4500; default: 500.")
    microstep_set_parser = set_subparsers.add_parser("microstep", help="Set microstep configuration; valid: 1, 2, 4, 8, or 16; default: 16.")
    microstep_set_parser.add_argument("value", type=int, help="Microstep value; valid values: 1, 2, 4, 8, 16; default: 16.")
    max_range_set_parser = set_subparsers.add_parser("max_range", help="Set maximum range; unit: 0.1 turn; valid: 0-100; default: 95.")
    max_range_set_parser.add_argument("value", type=int, help="Range in 0.1 turns; valid range: 0-100; default: 95.")
    zshakeoff_range_set_parser = set_subparsers.add_parser("zshakeoff_range", help="Set Z Shake off range; unit: 0.1 turn; valid: 0-100; default: 30.")
    zshakeoff_range_set_parser.add_argument("value", type=int, help="Range in 0.1 turns; valid range: 0-100; default: 30.")
    zshake_range_set_parser = set_subparsers.add_parser("zshake_range", help="Set Z Shake range; unit: 0.1 turn; valid: 0-100; default: 15.")
    zshake_range_set_parser.add_argument("value", type=int, help="Range in 0.1 turns; valid range: 0-100; default: 15.")
    origin_offset_set_parser = set_subparsers.add_parser("origin_offset", help="Set origin offset; unit: 0.1 turn; valid: controller-defined integer; default: 0.")
    origin_offset_set_parser.add_argument("value", type=int, help="Offset in 0.1 turns; valid: controller-defined integer; default: 0.")
    temperature_sensor_compensation_set_parser = set_subparsers.add_parser(
        "temperature_sensor_compensation",
        help="Set temperature compensation; unit: 0.01 C; valid: non-negative integer; default: 0.",
    )
    temperature_sensor_compensation_set_parser.add_argument("value", type=int, help="Compensation in 0.01 C; valid: non-negative integer; default: 0.")
    boot_homing_set_parser = set_subparsers.add_parser("boot_homing", help="Set boot homing; valid: 0 or 1; default: 1.")
    boot_homing_set_parser.add_argument("value", type=int, help="Use 0 to disable or 1 to enable; default: 1.")
    ip_parser = set_subparsers.add_parser("ip")
    ip_parser.add_argument("third", type=int)
    ip_parser.add_argument("fourth", type=int)
    device_number_set_parser = set_subparsers.add_parser("device_number")
    device_number_set_parser.add_argument("num", type=int)
    device_reset_parser = set_subparsers.add_parser("device_reset")
    preset_set_parser = set_subparsers.add_parser("preset")
    preset_set_parser.add_argument("preset", type=int)
    preset_set_parser.add_argument("vel", type=int)
    preset_set_parser.add_argument("vel_max", type=int)
    preset_set_parser.add_argument("acc", type=int)
    preset_set_parser.add_argument("acc_max", type=int)
    preset_set_parser.add_argument("dec", type=int)
    preset_set_parser.add_argument("dec_max", type=int)

    # demo_parser = set_subparsers.add_parser("demo", help="Run the donut fryer demo.")
    
    ns : argparse.Namespace = parser.parse_args()
    with KFBoardContext(modbus_ip=ns.controller_ip, modbus_port=ns.modbus_port, proxy_ip=ns.proxy_ip, proxy_port=ns.proxy_port) as kf:
        if ns.command == "home":
            kf.home(device=ns.device, unit=ns.unit)
        elif ns.command == "up":
            kf.up(device=ns.device, unit=ns.unit, preset=ns.preset, turns=ns.turns)
        elif ns.command == "down":
            kf.down(device=ns.device, unit=ns.unit, preset=ns.preset, turns=ns.turns)
        elif ns.command == "yshake":
            kf.yshake(device=ns.device, unit=ns.unit, preset=ns.preset, count=ns.count, set=ns.set)
        elif ns.command == "zshake":
            kf.zshake(device=ns.device, unit=ns.unit, preset=ns.preset, count=ns.count, set=ns.set)
        elif ns.command == "zshake_off":
            kf.zshake_off(device=ns.device, unit=ns.unit, preset=ns.preset, count=ns.count, set=ns.set)
        elif ns.command == "set_maximum_range":
            kf.set_maximum_range(turns=ns.turns)
        elif ns.command == "get_preset":
            preset = kf.get_preset(preset=ns.preset)
            print({key: getattr(preset, key) for key in preset.__slots__})
        elif ns.command == "get":
            if ns.target == "amp_config":
                print(kf.get_amp_config())
            elif ns.target == "amp_stop_config":
                print(kf.get_amp_stop_config())
            elif ns.target == "microstep":
                print(kf.get_microstep())
            elif ns.target == "max_range":
                print(kf.get_max_range())
            elif ns.target == "zshakeoff_range":
                print(kf.get_zshakeoff_range())
            elif ns.target == "zshake_range":
                print(kf.get_zshake_range())
            elif ns.target == "origin_offset":
                print(kf.get_origin_offset())
            elif ns.target == "temperature_sensor_compensation":
                print(kf.get_temperature_sensor_compensation())
            elif ns.target == "boot_homing":
                print(kf.get_boot_homing())
            elif ns.target == "device_number":
                print(kf.get_device_number())
            elif ns.target == "device_type":
                print(kf.get_device_type())
            elif ns.target == "ip":
                print(kf.get_device_ip())
            elif ns.target == "firmware":
                print(kf.get_firmware_version())
            elif ns.target == "unit_data":
                unit_read_data = kf.get_cylinder_read_data(ns.unit)
                print({key: getattr(unit_read_data, key) for key in unit_read_data.__slots__})
            elif ns.target == "all_unit_data":
                unit_read_data_list = kf.get_all_cylinder_read_data()
                for unit, unit_read_data in enumerate(unit_read_data_list, start=1):
                    print(f"Unit {unit} : ")
                    print({key: getattr(unit_read_data, key) for key in unit_read_data.__slots__})
                
            

        elif ns.command == "set":
            if ns.target == "amp_config":
                if ns.value < 0:
                    raise ValueError("amp_config value must be non-negative")
                if ns.value > 4500:
                    raise ValueError("amp_config value must be less than or equal to 4500, default value is 3000")
                kf.set_amp_config(ns.value)
            elif ns.target == "amp_stop_config":
                if ns.value < 0:
                    raise ValueError("amp_stop_config value must be non-negative")
                if ns.value > 4500:
                    raise ValueError("amp_stop_config value must be less than or equal to 4500. default value is 500")
                kf.set_amp_stop_config(ns.value)
            elif ns.target == "microstep":
                if not ns.value in [1, 2, 4, 8, 16]:
                    raise ValueError("microstep value must be one of [1, 2, 4, 8, 16]")
                kf.set_microstep(ns.value)
            elif ns.target == "max_range":
                if ns.value < 0:
                    raise ValueError("max_range value must be non-negative")
                if ns.value > 100:
                    raise ValueError("max_range value bigger than 100 goes over physcial limit, default value is 95")
                kf.set_max_range(ns.value)
            elif ns.target == "zshakeoff_range":
                if ns.value < 0:
                    raise ValueError("zshakeoff_range value must be non-negative")
                if ns.value > 100:
                    raise ValueError("zshakeoff_range value bigger than 100 goes over physcial limit, default value is 30")
                kf.set_zshakeoff_range(ns.value)
            elif ns.target == "zshake_range":
                if ns.value < 0:
                    raise ValueError("zshake_range value must be non-negative")
                if ns.value > 100:
                    raise ValueError("zshake_range value bigger than 100 goes over physcial limit, default value is 15")
                kf.set_zshake_range(ns.value)
            elif ns.target == "origin_offset":
                if ns.value < 0:
                    raise ValueError("origin_offset value must be non-negative")
                kf.set_origin_offset(ns.value)
            elif ns.target == "temperature_sensor_compensation":
                if ns.value < 0:
                    raise ValueError("temperature_sensor_compensation value must be non-negative")
                kf.set_temperature_sensor_compensation(ns.value)
            elif ns.target == "boot_homing":
                if not ns.value in [0, 1]:
                    raise ValueError("boot_homing value must be 0 or 1. 1 enables boot homing")
                kf.set_boot_homing(ns.value)
            elif ns.target == "ip":
                kf.set_board_ip(ns.third, ns.fourth)
            elif ns.target == "device_number":
                kf.set_device_number(ns.num)
            elif ns.target == "device_reset":
                kf.set_device_reset()
            elif ns.target == "preset":
                value = PresetValue(
                    vel=ns.vel,
                    vel_max=ns.vel_max,
                    acc=ns.acc,
                    acc_max=ns.acc_max,
                    dec=ns.dec,
                    dec_max=ns.dec_max
                )
                kf.set_preset(ns.preset, value)
        elif ns.command == "gui":
            from kfunit.gui.main_window import main as gui_main
            gui_main()
        elif ns.command == "calib":
            from kfunit.gui.calib import main as calib_main
            calib_main(kf)
        elif ns.command == "calib2":
            from kfunit.gui.calib2 import main as calib2_main
            calib2_main(kf)
        elif ns.command == "dump":
            from kfunit.cli.dump import main as dump_main
            dump_main(kf, ns.device)
        elif ns.command == "demo":
            from kfunit.core.demo import donut_fryer_demo_play
            donut_fryer_demo_play()

if __name__ == "__main__":
    main()

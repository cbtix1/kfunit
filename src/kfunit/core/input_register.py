import json
import struct
from pathlib import Path

from kfunit.core.modbus_tool import send_read_input_registers_request

JSONDOC_PATH = Path(__file__).resolve().parents[3] / "json" / "registers.json"


def get_input_register(sock, transaction_id, label, verbose=False):
    try:
        with open(JSONDOC_PATH, "r", encoding="utf-8") as f:
            registers = json.load(f)
            input_registers = registers["input_registers"]
            reg = next((r for r in input_registers if r["label"] == label), None)
            if reg is None:
                print(f"Label '{label}' not found in input registers.")
                return None
            
        start_address = reg["start_address"]
        if isinstance(start_address, str):
            start_address = int(start_address, base=16)
        register_count = reg["register_count"]
        endian = reg.get("endian", "big")
        unit = reg.get("unit", "")
        rate = reg.get("rate", 1)
        repeat = reg.get("repeat", 1)
        decoder = reg.get("decoder", None)

        res = send_read_input_registers_request(
            sock,
            transaction_id=transaction_id,
            start_address=start_address,
            register_count=register_count * repeat,
            verbose=verbose,
            measure_time=False,
            print_response=True,
        )

        ret = []

        for i in range(repeat):
            if decoder == "generic_uint16":
                value_size = 2
                index_beg = 9 + i * value_size
                index_end = index_beg + value_size
                value = int.from_bytes(
                    res[index_beg: index_end],
                    byteorder=endian,
                    signed=False,
                )                    
                value = value * rate
                if verbose:
                    print(f"Value {i + 1}: {value} {unit}")
                ret.append(value)
            elif decoder == "generic_int16":
                # decode as signed 16-bit integer
                value_size = 2
                index_beg = 9 + i * value_size
                index_end = index_beg + value_size
                value = int.from_bytes(
                    res[index_beg: index_end],
                    byteorder=endian,
                    signed=True,
                )
                value = value * rate
                ret.append(value)
                if verbose:
                    print(f"Value {i + 1}: {value} {unit}")
            elif decoder == "motion_preset":
                fmt = ">HHHHHH"
                value_size = struct.calcsize(fmt)
                index_beg = 9 + i * value_size
                index_end = index_beg + value_size
                values = struct.unpack(fmt, res[index_beg: index_end])
                ret.append(values)
                if verbose:
                    print(f"# Preset : {i+1}")
                    print(f"lo rpm: {values[0]}")
                    print(f"lo tar: {values[1]}")
                    print(f"lo acc: {values[2]}")
                    print(f"hi rpm: {values[3]}")
                    print(f"hi tar: {values[4]}")
                    print(f"hi acc: {values[5]}")
            elif decoder == "unit_status":
                fmt = ">HBBHHBBBB"
                value_size = struct.calcsize(fmt)
                index_beg = 9 + i * value_size
                index_end = index_beg + value_size
                values = struct.unpack(fmt, res[index_beg: index_end])
                ret.append(values)
                if verbose:
                    print(values)
            elif decoder == "board_status":
                fmt = ">HH"
                value_size = struct.calcsize(fmt)
                index_beg = 9 + i * value_size
                index_end = index_beg + value_size
                values = struct.unpack(fmt, res[index_beg: index_end])
                ret.append(values)
                if verbose:
                    print(values)
            elif decoder == "relay_triplet":
                fmt = ">HHH"
                value_size = struct.calcsize(fmt)
                index_beg = 9 + i * value_size
                index_end = index_beg + value_size
                values = struct.unpack(fmt, res[index_beg: index_end])
                ret.append(values)
                if verbose:
                    print(values)
        return ret
    except Exception as e:
        print("Error:", e)
        raise

    return None

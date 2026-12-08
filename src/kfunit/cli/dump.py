import json

from kfunit.core.input_register import JSONDOC_PATH, get_input_register

def main(kf, device):
    transaction_id = 0
    with open(JSONDOC_PATH, "r", encoding="utf-8") as f:
        registers = json.load(f)
        input_registers = registers["input_registers"]
        for reg in input_registers:
            label = reg["label"]
            desc = reg["desc"]
            start_address = reg["start_address"]
            if isinstance(start_address, str):
                start_address = int(start_address, base=16)
            register_count = reg["register_count"]
            endian = reg.get("endian", "big")
            unit = reg.get("unit", "")
            rate = reg.get("rate", 1)
            repeat = reg.get("repeat", 1)
            decoder = reg.get("decoder", None)

            # print value, type of each element
            print(f"name            type            value")
            print(f"------------------------------------------------")
            print(f"{'label':<15} {type(label).__name__:<15} {label}")
            print(f"{'desc':<15} {type(desc).__name__:<15} {desc}")
            print(f"{'start_address':<15} {type(start_address).__name__:<15} {start_address}")
            print(f"{'register_count':<15} {type(register_count).__name__:<15} {register_count}")
            print(f"{'endian':<15} {type(endian).__name__:<15} {endian}")
            print(f"{'unit':<15} {type(unit).__name__:<15} {unit}")
            print(f"{'rate':<15} {type(rate).__name__:<15} {rate}")
            print(f"{'repeat':<15} {type(repeat).__name__:<15} {repeat}")
            print(f"{'decoder':<15} {type(decoder).__name__:<15} {decoder}")
            print(f"------------------------------------------------")

            values = get_input_register(kf.sock, transaction_id, label)
            transaction_id += 1
            print(values)
            
            print(f"^^^^")
            print(f"||||")
            print(f"vvvv")

if __name__ == "__main__":
    from kfunit.core.kf_board_context import KFBoardContext
    with KFBoardContext(modbus_ip="192.168.1.201", modbus_port=502) as kf:
        main(kf, 1)  # Example device number, replace with actual device number if needed

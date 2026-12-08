import argparse
import socket
from kfunit.core.modbus_tool import pack_write_multiple_registers_request
from kfunit.core.byte_packer import BytePacker

CONTROLLER_IP = "192.168.1.202"
MODBUS_PORT = 502

def main():
    parser = argparse.ArgumentParser(description="Send down command to controller.")
    parser.add_argument("--dry", action="store_true", help="Dry run, do not send command.")
    ns : argparse.Namespace = parser.parse_args()
    try:
        packet1 = pack_write_multiple_registers_request(
            transaction_id=1,
            unit_id=1,
            start_address=0x0100,
            data=BytePacker.pack_target(2, 3) + BytePacker.pack_home_command() + b'\x00\x01'
        )
        packet2 = pack_write_multiple_registers_request(
            transaction_id=2,
            unit_id=1,
            start_address=0x0100,
            data=BytePacker.pack_target(2, 2) + BytePacker.pack_home_command() + b'\x00\x01'
        )
        msg = packet1 + packet2
        print(msg.hex(" "))
        
        if not ns.dry:
            with socket.create_connection(
                (CONTROLLER_IP, MODBUS_PORT),   
                timeout=3,
            ) as sock:
                sock.sendall(packet1 + packet2)
                print(sock.recv(1024))

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

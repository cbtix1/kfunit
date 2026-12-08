import socket
from kfunit.core.unit_control import UnitControl

CONTROLLER_IP = "192.168.1.201"
MODBUS_PORT = 502

with socket.create_connection(
        (CONTROLLER_IP, MODBUS_PORT),
        timeout=3,
    ) as sock:
    unit_read_data_list = UnitControl.get_cylinder_read_data(sock, transaction_id=0)
    for unit_read_data in unit_read_data_list:
        print("====")
        unit_read_data.print()
        print("====")
        
        print("^^^")
        print("|||")
        print("vvv")
        
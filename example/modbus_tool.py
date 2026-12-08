from kfunit.core.modbus_tool import send_read_input_registers_request, send_read_holding_registers_request
import socket

CONTROLLER_IP = "192.168.1.201"
MODBUS_PORT = 502

def test1():
    print("--- Test 1 ---")
    print(" Test if the response time changes with the number of registers requested.")
    try:
        with socket.create_connection(
                (CONTROLLER_IP, MODBUS_PORT),
                timeout=3,
            ) as sock:
            res1 = send_read_input_registers_request(
                sock, 
                transaction_id = 1, 
                start_address = 0x00, 
                register_count=10, 
                verbose=True, 
                measure_time=True, 
                print_response=True
            )
            res2 = send_read_input_registers_request(
                sock, 
                transaction_id = 2, 
                start_address = 0x80, 
                register_count=101, 
                verbose=True, 
                measure_time=True, 
                print_response=True
            )
            res3 = send_read_input_registers_request(
                sock, 
                transaction_id = 3, 
                start_address = 0x0100, 
                register_count=36,
                verbose=True, 
                measure_time=True, 
                print_response=True
            )
            res4 = send_read_holding_registers_request(
                sock,
                transaction_id = 4,
                start_address = 0x00,
                register_count=10,
                verbose=True,
                measure_time=True,
                print_response=True
            )
            res5 = send_read_holding_registers_request(
                sock,
                transaction_id = 5,
                start_address = 0x80,
                register_count=101,
                verbose=True,
                measure_time=True,
                print_response=True
            )
            res6 = send_read_holding_registers_request(
                sock,
                transaction_id = 6,
                start_address = 0x0100,
                register_count=36,
                verbose=True,
                measure_time=True,
                print_response=True
            )


    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    try:
        test1()
    except Exception as e:
        print("Error:", e)

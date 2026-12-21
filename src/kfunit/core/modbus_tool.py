import argparse
import socket
import struct
import time

FID_READ_COILS = 0x01
FID_READ_DISCRETE_INPUTS = 0x02
FID_READ_HOLDING_REGISTERS = 0x03
FID_READ_INPUT_REGISTERS = 0x04
FID_WRITE_SINGLE_COIL = 0x05
FID_WRITE_SINGLE_REGISTER = 0x06
FID_WRITE_MULTIPLE_COILS = 0x0F
FID_WRITE_MULTIPLE_REGISTERS = 0x10
FID_MASK_WRITE_REGISTER = 0x16
FID_READ_WRITE_MULTIPLE_REGISTERS = 0x17

def pack_read_input_registers_request(transaction_id, unit_id, start_address, register_count):
    return struct.pack(
        ">HHHBBHH",
        transaction_id,
        0x0000,
        0x0006,
        unit_id,
        FID_READ_INPUT_REGISTERS,
        start_address,
        register_count,
    )

def pack_read_holding_registers_request(transaction_id, unit_id, start_address, register_count):
    return struct.pack(
        ">HHHBBHH",
        transaction_id,
        0x0000,
        0x0006,
        unit_id,
        FID_READ_HOLDING_REGISTERS,
        start_address,
        register_count,
    )

def pack_write_single_register_request(transaction_id, unit_id, register_address, value):
    return struct.pack(
        ">HHHBBHH",
        transaction_id,
        0x0000,
        0x0006,
        unit_id,
        FID_WRITE_SINGLE_REGISTER,
        register_address,
        value,
    )

def validate_write_multiple_register_data(data: bytes) -> int:
    if not data:
            raise ValueError("Register data cannot be empty")
    
    if len(data) % 2 != 0:
        raise ValueError(
            f"Register data must have an even length, got {len(data)} bytes"
        )
    
    register_count = len(data) // 2

    # Function 0x10 allows at most 123 registers in one request.
    if register_count > 123:
        raise ValueError(
            f"Too many registers: {register_count}; maximum is 123"
        )

    return register_count


def pack_write_multiple_registers_request(transaction_id, unit_id, start_address, data):

    register_count = validate_write_multiple_register_data(data)

    byte_count = len(data)
    header = struct.pack(
        ">HHHBBHHB",
        transaction_id,
        0x0000,
        0x0007 + byte_count,
        unit_id,
        FID_WRITE_MULTIPLE_REGISTERS,
        start_address,
        register_count,
        byte_count,
    )
    return header + data

def recv_exact(sock: socket.socket, size: int) -> bytes:
    chunks = bytearray()

    while len(chunks) < size:
        chunk = sock.recv(size - len(chunks))

        if not chunk:
            raise ConnectionError(
                f"Connection closed after {len(chunks)} of {size} bytes"
            )

        chunks.extend(chunk)

    return bytes(chunks)

def recv_modbus_response(sock: socket.socket) -> bytes:
    # Transaction ID, protocol ID, and length.
    prefix = recv_exact(sock, 6)

    _, _, length = struct.unpack(">HHH", prefix)

    # The length includes the unit identifier and the complete PDU.
    if length < 2:
        raise RuntimeError(f"Invalid Modbus length field: {length}")

    remainder = recv_exact(sock, length)

    return prefix + remainder

def send_modbus_request(sock, request, verbose=False, measure_time=False, print_response=False):
    request_unit_id = request[6]
    function_code_request = request[7]
    transaction_id = struct.unpack(">H", request[:2])[0]

    if verbose:
        # print request in hexadecimal format
        print("Request:", request.hex(" "))

    if measure_time:
        t0 = time.perf_counter()

    sock.sendall(request)

    response : bytes = recv_modbus_response(sock)

    if measure_time:
        t1 = time.perf_counter()
        print(f"Time taken: {t1 - t0:.6f} seconds")

    if verbose and print_response:
        print("Response:", response.hex(" "))

    if len(response) < 8:
        raise RuntimeError(f"Incomplete response: {response.hex(' ')}")

    response_transaction_id, protocol_id, length = struct.unpack(
        ">HHH", response[:6]
    )

    response_unit_id = response[6]
    response_function_code = response[7]

    if response_unit_id != request_unit_id:
        raise RuntimeError(
            f"Unit ID mismatch: expected {request_unit_id}, "
            f"got {response_unit_id}"
        )

    # Check for Modbus exception. If the function code has the highest bit set (0x80), it indicates an exception response.
    if response_function_code & 0x80:
        exception_code = response[8]
        raise RuntimeError(
            f"Modbus exception 0x{exception_code:02X}"
        )

    # Check that the transaction ID in the response matches the one sent in the request. This ensures that the response corresponds to the correct request.
    if response_transaction_id != transaction_id:
        raise RuntimeError("Transaction ID mismatch")

    if response_function_code != function_code_request:
        raise RuntimeError(
            f"Unexpected function code: 0x{response_function_code:02X}"
        )

    return response

def send_read_input_registers_request(sock, transaction_id, start_address, register_count, verbose=False, measure_time=False, print_response=False):
    """
    Send a Modbus request to read input registers.

    Args:
        sock: The socket connected to the Modbus server.
        transaction_id: The transaction ID for the Modbus request.
        start_address: The starting address of the input registers to read.
        register_count: The number of input registers to read.
        verbose: If True, print the request and response in hexadecimal format.
        measure_time: If True, measure and print the time taken for the request.
        print_response: If True, print the response in hexadecimal format.

    Returns:
        The response bytes from the Modbus server.
    """
    unit_id = 1

    request = pack_read_input_registers_request(
        transaction_id,
        unit_id,
        start_address,
        register_count,
    )

    response = send_modbus_request(
        sock,
        request,
        verbose=verbose,
        measure_time=measure_time,
        print_response=print_response,
    )

    function_code = response[7]
    if function_code != FID_READ_INPUT_REGISTERS:
        raise RuntimeError(
            f"Unexpected function code: 0x{function_code:02X}"
        )

    return response

def send_read_holding_registers_request(sock, transaction_id, start_address, register_count, verbose=False, measure_time=False, print_response=False):
    unit_id = 1

    request = pack_read_holding_registers_request(
        transaction_id,
        unit_id,
        start_address,
        register_count,
    )

    response = send_modbus_request(
        sock,
        request,
        verbose=verbose,
        measure_time=measure_time,
        print_response=print_response,
    )

    function_code = response[7]
    if function_code != FID_READ_HOLDING_REGISTERS:
        raise RuntimeError(
            f"Unexpected function code: 0x{function_code:02X}"
        )

    return response

def send_write_single_register_request(sock, 
                                       transaction_id, 
                                       start_address, 
                                       value, 
                                       verbose=False, 
                                       measure_time=False, 
                                       print_response=False):
    unit_id = 1

    request = pack_write_single_register_request(
        transaction_id,
        unit_id,
        start_address,
        value,
    )

    response = send_modbus_request(
        sock,
        request,
        verbose=verbose,
        measure_time=measure_time,
        print_response=print_response,
    )

    function_code = response[7]
    if function_code != FID_WRITE_SINGLE_REGISTER:
        raise RuntimeError(
            f"Unexpected function code: 0x{function_code:02X}"
        )

    return response

def send_write_multiple_registers_request(
        sock: socket.socket, 
        transaction_id: int,
        start_address: int,
        data: bytes,
        verbose: bool=False, 
        measure_time: bool=False, 
        print_response: bool=False):

    unit_id = 1

    request = pack_write_multiple_registers_request(
        transaction_id,
        unit_id,
        start_address,
        data,
    )

    response = send_modbus_request(
        sock,
        request,
        verbose=verbose,
        measure_time=measure_time,
        print_response=print_response,
    )

    function_code = response[7]
    if function_code != FID_WRITE_MULTIPLE_REGISTERS:
        raise RuntimeError(
            f"Unexpected function code: 0x{function_code:02X}"
        )

    return response

def compare_bytes(
    b1: bytes,
    b2: bytes,
) -> None:
    print("Address  b1      b2       Match")
    print("--------------------------------")

    for offset, (input_value, holding_value) in enumerate(
        zip(b1, b2)
    ):
        address = offset
        matches = "yes" if input_value == holding_value else "NO"

        print(
            f"0x{address:04X}  "
            f"{input_value:5d}   "
            f"{holding_value:7d}  "
            f"{matches}"
        )

def usage():
    parser = argparse.ArgumentParser(
        description="Compare Modbus input and holding registers."
    )
    parser.add_argument("host", nargs="?", default="192.168.1.201")
    parser.add_argument("--port", type=int, default=502)
    parser.add_argument("--start-address", type=lambda value: int(value, 0), default=0)
    parser.add_argument("--register-count", type=int, default=125)
    parser.add_argument("--timeout", type=float, default=3.0)
    args = parser.parse_args()

    if not 1 <= args.register_count <= 125:
        parser.error("--register-count must be between 1 and 125")
    if not 0 <= args.start_address <= 0xFFFF:
        parser.error("--start-address must be between 0 and 0xffff")

    with socket.create_connection(
        (args.host, args.port), timeout=args.timeout
    ) as sock:
        input_response = send_read_input_registers_request(
            sock, 1, args.start_address, args.register_count
        )
        holding_response = send_read_holding_registers_request(
            sock, 2, args.start_address, args.register_count
        )

    input_byte_count = input_response[8]
    holding_byte_count = holding_response[8]
    compare_bytes(
        input_response[9:9 + input_byte_count],
        holding_response[9:9 + holding_byte_count],
    )

if __name__ == "__main__":
    usage()

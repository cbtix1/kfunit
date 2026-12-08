class ModelSpacePage:
    def __init__(self):
        self.slider_min: int = 10
        self.slider_max: int = 100
        self.is_moving: bool = False
        self.available_units: int = 2
        self.parallel_shake: bool = False
        self.device_status: str = ""
        self.connection_status: str = ""
        self.last_update_time: str = ""
        self.current_position: str = ""
        self.device_id: str = "1"
        self.device_ip: str = "192.168.0.201"
        self.protocol: str = "Modbus TCP"
        self.origin_offset: int = 0
        self.update_interval: str = f"every 1s"

class Device:
    def __init__(self):
        self.id: str = "[UNINITIALIZED]"
        self.name: str = "[UNINITIALIZED]"

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name}


class DeviceFactory:
    @staticmethod
    def create_device(id: str, name: str) -> Device:
        device = Device()
        device.id = id
        device.name = name
        return device
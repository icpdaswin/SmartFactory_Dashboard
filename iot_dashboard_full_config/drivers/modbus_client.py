# Modbus-TCP connector stub using pymodbus
from pymodbus.client import ModbusTcpClient

class ModbusConnector:
    def __init__(self, host='127.0.0.1', port=502):
        self.client = ModbusTcpClient(host=host, port=port)

    def read_holding(self, addr=0, count=10, unit=1):
        if not self.client.connect():
            return None
        rr = self.client.read_holding_registers(addr, count, unit=unit)
        self.client.close()
        if hasattr(rr, 'registers'):
            return rr.registers
        return None

# OPC UA connector stub using opcua
from opcua import Client

class OPCUAConnector:
    def __init__(self, endpoint='opc.tcp://localhost:4840/freeopcua/server/'):
        self.endpoint = endpoint

    def read_node(self, node_id='ns=2;i=2'):
        client = Client(self.endpoint)
        try:
            client.connect()
            node = client.get_node(node_id)
            return node.get_value()
        finally:
            try:
                client.disconnect()
            except Exception:
                pass

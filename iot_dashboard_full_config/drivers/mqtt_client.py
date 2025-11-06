# MQTT connector stub using paho-mqtt
import json, threading, time
import paho.mqtt.client as mqtt

class MQTTConnector:
    def __init__(self, host='broker.hivemq.com', port=1883, topic='factory/data'):
        self.host, self.port, self.topic = host, port, topic
        self.client = mqtt.Client()
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self._latest = {}

    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        client.subscribe(self.topic)

    def _on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
        except Exception:
            payload = {'raw': msg.payload.decode(errors='ignore')}
        self._latest = payload

    def start(self):
        self.client.connect(self.host, self.port, 60)
        threading.Thread(target=self.client.loop_forever, daemon=True).start()

    def latest(self):
        return self._latest

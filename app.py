from flask import Flask, render_template, jsonify
import random
import time

app = Flask(__name__)

# 模擬 Wi-Fi Dashboard 資料
def generate_device_data(n=10):
    devices = []
    wifi_types = ["Guest User", "Business", "Corporate", "Super Admin"]
    connections = ["Public", "Private", "Business", "Guest"]
    for i in range(n):
        device = {
            "no": 600000 + i + 1,
            "device_name": random.choice(["Fathomed", "Alexa", "Volcano", "Velocity", "Gaganyaan", "Royal Blue", "Contus"]),
            "ip": f"192.168.0.{random.randint(2, 250)}",
            "wifi": random.choice(wifi_types),
            "connection": random.choice(connections),
            "signal": random.randint(40, 100),
            "activity_up": f"{random.uniform(0.1, 99.9):.2f} GB",
            "activity_down": f"{random.uniform(0.1, 99.9):.2f} GB",
            "uptime": f"{random.randint(1, 24)}h {random.randint(0, 59)}m {random.randint(0, 59)}s"
        }
        devices.append(device)
    return devices

@app.route('/')
def index():
    devices = generate_device_data(10)
    return render_template('index.html', devices=devices)

@app.route('/api/device/<int:no>')
def device_detail(no):
    # 隨機模擬一台裝置的詳細資訊
    detail = {
        "device_no": no,
        "ip": f"192.168.0.{random.randint(2, 250)}",
        "wifi_quality": f"{random.randint(60, 100)}%",
        "signal_dbm": f"-{random.randint(40, 70)} dBm",
        "upload_speed": f"{random.uniform(0.5, 25.0):.2f} Mbps",
        "download_speed": f"{random.uniform(0.5, 25.0):.2f} Mbps",
        "traffic_usage": f"{random.uniform(20, 300):.1f} GB",
        "uptime": f"{random.randint(90, 100)}%"
    }
    return jsonify(detail)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)


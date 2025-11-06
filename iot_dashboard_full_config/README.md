# Smart Factory PdM Dashboard (Raspberry Pi CM4/CM5)

A production-ready skeleton for an IoT + PdM monitoring dashboard with:
- 🌍 i18n (zh_TW/zh_CN/en/ja/es)
- 🌙 Dark Mode
- 🪪 Login/Role (Admin/Operator)
- 🧠 AI diagnosis placeholder
- 📡 MQTT / Modbus / OPC UA connectors (stubs)
- 🗃️ History query + CSV/XLSX export
- 🔌 Socket.IO realtime dashboard

## Quick start
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py
# open: http://<pi-ip>:8080
```

### Default accounts
- **admin / admin123**
- **operator / operator123**

> Change passwords in `app.py` (USER_DB) before going live.

## Structure
```
iot_dashboard_full/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── factory.sqlite
├── drivers/
│   ├── mqtt_client.py
│   ├── modbus_client.py
│   └── opcua_client.py
├── model_pdm.py
├── static/
│   ├── script.js
│   └── lang/ (five JSON files)
└── templates/
    ├── index.html
    └── login.html
```

## Notes
- Charts use CDN (Chart.js); Socket.IO uses eventlet.
- Exports are generated via Pandas (CSV/XLSX).
- Protocol drivers are written as pluggable stubs; wire them to real endpoints in `drivers/*` and call them from `app.py` background tasks.

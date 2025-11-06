import os, random, threading, time, sqlite3, io, csv
from datetime import datetime, timedelta
from flask import Flask, render_template, jsonify, send_from_directory, request, redirect, url_for, session, send_file, abort
from flask_socketio import SocketIO
from config.config_loader import load_io_map, load_model_schema
import pandas as pd

# ---------- Flask basics ----------
app = Flask(__name__)
app.secret_key = os.environ.get("APP_SECRET", "dev-secret-change-me")
socketio = SocketIO(app, cors_allowed_origins="*")

IO_MAP = load_io_map()
MODEL_SCHEMA = load_model_schema()
print("[CONFIG] Loaded I/O map with", len(IO_MAP.get("devices",[])), "devices.")
print("[CONFIG] Loaded model schema:", MODEL_SCHEMA.get("model_name"))


DB_PATH = os.path.join(os.path.dirname(__file__), "data", "factory.sqlite")

# ---------- Simple Auth (session) ----------
USER_DB = {
    "admin":    {"password": "admin123",    "role": "admin"},
    "operator": {"password": "operator123", "role": "operator"}
}

def require_login(role=None):
    def decorator(fn):
        def wrapper(*args, **kwargs):
            if "user" not in session:
                return redirect(url_for("login"))
            if role and session.get("role") != role:
                abort(403)
            return fn(*args, **kwargs)
        wrapper.__name__ = fn.__name__
        return wrapper
    return decorator

# ---------- Pages ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form.get("username", "")
        p = request.form.get("password", "")
        user = USER_DB.get(u)
        if user and user["password"] == p:
            session["user"] = u
            session["role"] = user["role"]
            return redirect(url_for("index"))
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
@require_login()
def index():
    return render_template("index.html", role=session.get("role","operator"))

# ---------- i18n ----------
@app.route("/api/lang/<lang>")
def get_lang(lang):
    return send_from_directory("static/lang", f"{lang}.json")

# ---------- Devices ----------
def random_devices():
    devs = []
    for i in range(600001, 600011):
        devs.append({
            "no": i,
            "name": random.choice(["Motor-A","Compressor","Pump-1","Fan-X","Line-IEPE","Press-01"]),
            "ip": f"192.168.0.{random.randint(2, 250)}",
            "wifi": random.choice(["Line1","Line2","AdminNet"]),
            "signal": random.randint(50, 100),
            "up": round(random.uniform(0.2, 9.9), 2),
            "down": round(random.uniform(0.2, 15.0), 2)
        })
    return devs

@app.route("/api/devices")
@require_login()
def api_devices():
    return jsonify(random_devices())

@app.route("/api/device/<int:no>")
@require_login()
def api_device(no):
    return jsonify({
        "no": no,
        "ip": f"192.168.0.{random.randint(2,250)}",
        "signal": random.randint(-70,-40),
        "wifi_quality": random.randint(70,100),
        "traffic_up": [round(random.uniform(0.5,15),2) for _ in range(12)],
        "traffic_down": [round(random.uniform(0.5,20),2) for _ in range(12)],
        "sources": [
            {"label":"Netflix","value":random.randint(10,40)},
            {"label":"YouTube","value":random.randint(10,40)},
            {"label":"Google","value":random.randint(10,40)},
            {"label":"Facebook","value":random.randint(10,40)},
            {"label":"Other","value":random.randint(10,40)}
        ]
    })

# ---------- Alerts ----------
@app.route("/api/alerts")
@require_login()
def api_alerts():
    return jsonify([
        {"time": time.strftime("%H:%M:%S"), "level": random.choice(["High","Medium","Low"]), "msg": random.choice([
            "Motor-A Signal Below 50%", "Pump-1 Wi-Fi Intermittent", "Fan-X Vibration Increased"
        ])}
    ])

# ---------- PdM (AI) ----------
@app.route("/api/pdm")
@require_login()
def api_pdm():
    from model_pdm import predict_fault, demo_fft
    freq, amp = demo_fft()
    status, confidence = predict_fault(amp)
    return jsonify({"freq": freq, "amp": amp, "status": status, "confidence": confidence})

# ---------- History & Export ----------
def query_history(device:str, start:str, end:str, limit:int=500):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    sql = "SELECT ts, device, metric, value FROM samples WHERE device=? AND ts BETWEEN ? AND ? ORDER BY ts LIMIT ?"
    cur.execute(sql, (device, start, end, limit))
    rows = cur.fetchall()
    con.close()
    return rows

@app.route("/api/history")
@require_login()
def api_history():
    device = request.args.get("device", "Motor-A")
    start = request.args.get("start", (datetime.utcnow()-timedelta(days=1)).strftime("%Y-%m-%d 00:00:00"))
    end   = request.args.get("end", datetime.utcnow().strftime("%Y-%m-%d 23:59:59"))
    rows = query_history(device, start, end, 1000)
    return jsonify([{"ts":r[0],"device":r[1],"metric":r[2],"value":r[3]} for r in rows])

@app.route("/api/export")
@require_login()
def api_export():
    device = request.args.get("device","Motor-A")
    start = request.args.get("start",(datetime.utcnow()-timedelta(days=1)).strftime("%Y-%m-%d 00:00:00"))
    end   = request.args.get("end", datetime.utcnow().strftime("%Y-%m-%d 23:59:59"))
    fmt = request.args.get("format","csv")
    rows = query_history(device, start, end, 50000)
    df = pd.DataFrame(rows, columns=["timestamp","device","metric","value"])
    if fmt == "xlsx":
        bio = io.BytesIO()
        with pd.ExcelWriter(bio, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="history")
        bio.seek(0)
        return send_file(bio, mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                         as_attachment=True, download_name=f"history_{device}.xlsx")
    # default CSV
    bio = io.StringIO()
    df.to_csv(bio, index=False)
    bio.seek(0)
    return send_file(io.BytesIO(bio.read().encode("utf-8")), mimetype="text/csv",
                     as_attachment=True, download_name=f"history_{device}.csv")

# ---------- SocketIO dashboard push ----------
def dashboard_thread():
    while True:
        data = {
            "time": time.strftime("%H:%M:%S"),
            "avg_signal": random.randint(60,100),
            "avg_quality": random.randint(70,100),
            "online": random.randint(5,10),
            "up": round(random.uniform(50,300),1),
            "down": round(random.uniform(50,300),1)
        }
        socketio.emit("dashboard_update", data)
        time.sleep(3)

threading.Thread(target=dashboard_thread, daemon=True).start()

# ---------- Static file helpers ----------
@app.route("/favicon.ico")
def favicon():
    return ("", 204)

# ---------- Run ----------
if __name__ == "__main__":
    # Ensure DB exists
    if not os.path.exists(DB_PATH):
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        cur.execute("CREATE TABLE samples (ts TEXT, device TEXT, metric TEXT, value REAL)")
        # seed data
        base_ts = datetime.utcnow() - timedelta(hours=24)
        devices = ["Motor-A","Compressor","Pump-1","Fan-X"]
        metrics = ["vibration","temperature","current"]
        for h in range(24*12):  # every 5 minutes
            ts = (base_ts + timedelta(minutes=5*h)).strftime("%Y-%m-%d %H:%M:%S")
            for d in devices:
                for m in metrics:
                    val = round(random.uniform(0.0, 100.0), 2)
                    cur.execute("INSERT INTO samples VALUES (?,?,?,?)", (ts,d,m,val))
        con.commit(); con.close()
        print("[DB] Seeded SQLite with sample data.")
    socketio.run(app, host="0.0.0.0", port=8080, debug=True)

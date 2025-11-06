import random, math, json, os

def load_schema():
    path = os.path.join(os.path.dirname(__file__), "config", "model_schema.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

SCHEMA = load_schema()

def predict_fault(vibration_amp):
    # demo energy-based fake model
    energy = sum(float(x)**2 for x in vibration_amp) / max(1, len(vibration_amp))
    status = "Normal"
    if energy > 40: status = "Fault"
    elif energy > 20: status = "Warning"

    outputs = {
        "Health_Status": status,
        "Confidence": random.randint(80,99),
        "RUL_Days": random.randint(10,90)
    }
    return outputs["Health_Status"], outputs["Confidence"]

def demo_fft(n=256):
    freq = [round(1000*i/n,1) for i in range(n)]
    amp = [(8*math.sin(2*math.pi*f/250.0))**2 + (5*math.sin(2*math.pi*f/120.0))**2 + random.random()*2 for f in freq]
    return freq, [round(a,2) for a in amp]

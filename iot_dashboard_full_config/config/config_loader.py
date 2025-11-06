import json, os

BASE_DIR = os.path.dirname(__file__)

def load_io_map():
    path = os.path.join(BASE_DIR, "io_map.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_model_schema():
    path = os.path.join(BASE_DIR, "model_schema.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

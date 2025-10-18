from fastapi import FastAPI
from pydantic import BaseModel
from sklearn.ensemble import IsolationForest
import numpy as np
import joblib
import os
import json
from dotenv import load_dotenv
import os
load_dotenv()

MODEL_FILE = os.getenv("MODEL_PATH", "model.pkl")
LOG_FILE = os.getenv("LOG_FILE", "logs.json")

app = FastAPI()

# --- MODELİ YÜKLE / OLUŞTUR ---
if os.path.exists("model.pkl"):
    print("🔁 Trained model yüklendi.")
    model = joblib.load("model.pkl")
else:
    print("⚠️ model.pkl bulunamadı, yeni model oluşturuluyor...")
    X = np.random.rand(200, 3)
    model = IsolationForest(contamination=0.1, random_state=42)
    model.fit(X)

# --- Request Modeli ---
class RequestData(BaseModel):
    ip: str
    path: str
    user_agent: str
    request_count: int

# --- Feature Extraction ---
def extract_features(data: RequestData):
    ip_value = sum([int(x) for x in data.ip.split(".") if x.isdigit()]) % 255 / 255
    path_value = len(data.path) % 10 / 10
    agent_value = len(data.user_agent) % 10 / 10
    req_value = data.request_count / 100
    return np.array([[ip_value, path_value, req_value]])

# --- Ana Endpoint ---
@app.post("/analyze")
async def analyze(data: RequestData):
    features = extract_features(data)
    prediction = model.predict(features)[0]  # -1 = anormal, 1 = normal
    risk_score = 0.9 if prediction == -1 else 0.1
    decision = "block" if prediction == -1 else "allow"

    # --- Log Kaydı ---
    log_entry = {
        "ip": data.ip,
        "path": data.path,
        "user_agent": data.user_agent,
        "request_count": data.request_count,
        "risk_score": risk_score,
        "decision": decision
    }

    with open("logs.json", "a") as f:
        f.write(json.dumps(log_entry) + "\n")

    return {"risk_score": risk_score, "decision": decision}

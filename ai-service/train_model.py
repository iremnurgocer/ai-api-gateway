import json
import pandas as pd
from sklearn.ensemble import IsolationForest
import numpy as np
import joblib
import os

LOG_FILE = "logs.json"
MODEL_FILE = "model.pkl"

if not os.path.exists(LOG_FILE):
    print("❌ logs.json bulunamadı. Eğitilecek veri yok.")
    exit()

# 1. Log verilerini oku
with open(LOG_FILE, "r") as f:
    logs = [json.loads(line) for line in f.readlines()]

if len(logs) < 10:
    print("⚠️ Yeterli kayıt yok. En az 10 kayıt gerek.")
    exit()

df = pd.DataFrame(logs)

# 2. Feature engineering
def ip_to_value(ip):
    try:
        return sum([int(x) for x in ip.split(".") if x.isdigit()]) % 255 / 255
    except:
        return 0

df["ip_value"] = df["ip"].apply(ip_to_value)
df["path_len"] = df["path"].apply(lambda x: len(x) % 10 / 10)
df["req_norm"] = df["request_count"] / 100

X = df[["ip_value", "path_len", "req_norm"]].values

# 3. Model eğit
model = IsolationForest(random_state=42, contamination=0.1)
model.fit(X)

# 4. Modeli kaydet
joblib.dump(model, MODEL_FILE)
print(f"✅ Model güncellendi ve kaydedildi: {MODEL_FILE}")

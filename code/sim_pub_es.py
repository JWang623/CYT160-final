import json, time, random, requests
from datetime import datetime, timezone
ES = "http://127.0.0.1:9200"
AUTH = ("elastic", "Wjl623623")
while True:
    payload = {
        "device": "sim-direct",
        "sensor_type": "soil_moisture",
        "raw_voltage_v": round(random.uniform(1.2, 3.0), 3),
        "moisture_percent": round(random.uniform(20, 80), 1),
        "unit": "percent",
        "channel": 0,
        "@timestamp": datetime.now(timezone.utc).isoformat()
    }
    idx = f"moisture-{datetime.now().strftime('%Y.%m.%d')}"
    r = requests.post(f"{ES}/{idx}/_doc", auth=AUTH, json=payload, timeout=5)
    print(payload, r.status_code); time.sleep(5)

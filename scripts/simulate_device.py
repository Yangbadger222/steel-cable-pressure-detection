from __future__ import annotations

import json
import os
import random
import time
from datetime import datetime, timezone
from urllib import request


API_URL = os.environ.get("API_URL", "http://127.0.0.1:5000/api/ingest")
DEVICE_ID = "basket-esp32-01"
DEVICE_NAME = "吊篮监测终端 01"


def build_payload(index: int) -> dict:
    payload = {
        "device_id": DEVICE_ID,
        "device_name": DEVICE_NAME,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tension": round(random.uniform(18.0, 28.0), 2),
        "vibration_rms": round(random.uniform(0.2, 0.7), 2),
        "tilt_angle": round(random.uniform(0.5, 2.5), 2),
        "temperature": round(random.uniform(20.0, 32.0), 1),
        "humidity": round(random.uniform(55.0, 78.0), 1),
        "motor_current": round(random.uniform(2.5, 4.5), 2),
    }

    anomaly_mode = index % 15
    if anomaly_mode == 5:
        payload["tilt_angle"] = 5.8
    elif anomaly_mode == 8:
        payload["vibration_rms"] = 1.35
    elif anomaly_mode == 11:
        payload["motor_current"] = 7.8
    elif anomaly_mode == 13:
        payload["tension"] = 46.5
        payload["vibration_rms"] = 1.95
        payload["tilt_angle"] = 7.5

    return payload


def post_payload(payload: dict) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = request.Request(
        API_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with request.urlopen(req, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> None:
    print("开始模拟设备上报，按 Ctrl+C 停止。")
    index = 0
    while True:
        payload = build_payload(index)
        result = post_payload(payload)
        data = result["data"]
        print(
            f"[{data['timestamp']}] "
            f"level={data['health_level']:<9} "
            f"tension={data['tension']:<5} "
            f"tilt={data['tilt_angle']:<4} "
            f"vibration={data['vibration_rms']:<4} "
            f"alerts={'; '.join(data['alerts'])}"
        )
        time.sleep(2)
        index += 1


if __name__ == "__main__":
    main()

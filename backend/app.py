from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from rules import evaluate_payload
from storage import (
    fetch_alerts,
    fetch_devices,
    fetch_history,
    fetch_latest_reading,
    init_db,
    insert_alerts,
    insert_reading,
    upsert_device,
)


BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, template_folder=str(BASE_DIR / "templates"), static_folder=str(BASE_DIR / "static"))


def _normalize_payload(payload: dict) -> dict:
    timestamp = payload.get("timestamp") or datetime.now(timezone.utc).isoformat()
    device_id = payload.get("device_id", "basket-esp32-01")
    device_name = payload.get("device_name", "吊篮监测终端 01")

    normalized = {
        "device_id": device_id,
        "device_name": device_name,
        "timestamp": timestamp,
        "tension": float(payload.get("tension", 0.0)),
        "vibration_rms": float(payload.get("vibration_rms", 0.0)),
        "tilt_angle": float(payload.get("tilt_angle", 0.0)),
        "temperature": float(payload.get("temperature", 0.0)),
        "humidity": float(payload.get("humidity", 0.0)),
        "motor_current": float(payload.get("motor_current", 0.0)),
    }
    normalized.update(evaluate_payload(normalized))
    return normalized


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/api/ingest", methods=["POST"])
def ingest():
    payload = request.get_json(silent=True) or {}
    normalized = _normalize_payload(payload)

    upsert_device(
        normalized["device_id"],
        normalized["device_name"],
        normalized["timestamp"],
        normalized["health_level"],
    )
    insert_reading(normalized)
    insert_alerts(
        normalized["device_id"],
        normalized["timestamp"],
        normalized["health_level"],
        normalized["alerts"],
    )

    return jsonify({"ok": True, "data": normalized})


@app.route("/api/devices")
def devices():
    return jsonify(fetch_devices())


@app.route("/api/devices/<device_id>/latest")
def device_latest(device_id: str):
    latest = fetch_latest_reading(device_id)
    if latest is None:
        return jsonify({"error": "device not found"}), 404
    return jsonify(latest)


@app.route("/api/devices/<device_id>/history")
def device_history(device_id: str):
    metric = request.args.get("metric", "tension")
    limit = int(request.args.get("limit", 30))
    try:
        history = fetch_history(device_id, metric, limit)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify(history)


@app.route("/api/alerts")
def alerts():
    limit = int(request.args.get("limit", 20))
    return jsonify(fetch_alerts(limit))


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)

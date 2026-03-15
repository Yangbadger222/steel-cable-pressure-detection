from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "monitoring.db"


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS devices (
                device_id TEXT PRIMARY KEY,
                device_name TEXT NOT NULL,
                last_seen TEXT NOT NULL,
                health_level TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                tension REAL NOT NULL,
                vibration_rms REAL NOT NULL,
                tilt_angle REAL NOT NULL,
                temperature REAL NOT NULL,
                humidity REAL NOT NULL,
                motor_current REAL NOT NULL,
                health_level TEXT NOT NULL,
                health_score REAL NOT NULL,
                alerts_json TEXT NOT NULL,
                FOREIGN KEY (device_id) REFERENCES devices(device_id)
            );

            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                level TEXT NOT NULL,
                message TEXT NOT NULL,
                FOREIGN KEY (device_id) REFERENCES devices(device_id)
            );
            """
        )


def upsert_device(device_id: str, device_name: str, timestamp: str, health_level: str) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO devices (device_id, device_name, last_seen, health_level)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(device_id) DO UPDATE SET
                device_name = excluded.device_name,
                last_seen = excluded.last_seen,
                health_level = excluded.health_level
            """,
            (device_id, device_name, timestamp, health_level),
        )


def insert_reading(payload: Dict) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO sensor_readings (
                device_id, timestamp, tension, vibration_rms, tilt_angle,
                temperature, humidity, motor_current, health_level, health_score, alerts_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["device_id"],
                payload["timestamp"],
                payload["tension"],
                payload["vibration_rms"],
                payload["tilt_angle"],
                payload["temperature"],
                payload["humidity"],
                payload["motor_current"],
                payload["health_level"],
                payload["health_score"],
                json.dumps(payload["alerts"], ensure_ascii=False),
            ),
        )


def insert_alerts(device_id: str, timestamp: str, level: str, messages: List[str]) -> None:
    if level == "GOOD":
        return
    with get_connection() as connection:
        connection.executemany(
            """
            INSERT INTO alerts (device_id, timestamp, level, message)
            VALUES (?, ?, ?, ?)
            """,
            [(device_id, timestamp, level, message) for message in messages],
        )


def fetch_devices() -> List[Dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT device_id, device_name, last_seen, health_level
            FROM devices
            ORDER BY last_seen DESC
            """
        ).fetchall()
    return [dict(row) for row in rows]


def fetch_latest_reading(device_id: str) -> Optional[Dict]:
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM sensor_readings
            WHERE device_id = ?
            ORDER BY timestamp DESC, id DESC
            LIMIT 1
            """,
            (device_id,),
        ).fetchone()
    if row is None:
        return None
    data = dict(row)
    data["alerts"] = json.loads(data.pop("alerts_json"))
    return data


def fetch_history(device_id: str, metric: str, limit: int) -> List[Dict]:
    allowed_metrics = {
        "tension",
        "vibration_rms",
        "tilt_angle",
        "temperature",
        "humidity",
        "motor_current",
        "health_score",
    }
    if metric not in allowed_metrics:
        raise ValueError(f"Unsupported metric: {metric}")

    with get_connection() as connection:
        rows = connection.execute(
            f"""
            SELECT timestamp, {metric} AS value
            FROM sensor_readings
            WHERE device_id = ?
            ORDER BY timestamp DESC, id DESC
            LIMIT ?
            """,
            (device_id, limit),
        ).fetchall()
    return [dict(row) for row in reversed(rows)]


def fetch_alerts(limit: int) -> List[Dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, device_id, timestamp, level, message
            FROM alerts
            ORDER BY timestamp DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


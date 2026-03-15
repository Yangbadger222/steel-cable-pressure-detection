from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class Thresholds:
    tension_attention: float = 30.0
    tension_warning: float = 40.0
    tension_danger: float = 45.0
    vibration_attention: float = 0.80
    vibration_warning: float = 1.20
    vibration_danger: float = 1.80
    tilt_attention: float = 3.0
    tilt_warning: float = 5.0
    tilt_danger: float = 7.0
    humidity_attention: float = 75.0
    humidity_warning: float = 85.0
    current_attention: float = 5.0
    current_warning: float = 7.0
    current_danger: float = 9.0


LEVEL_ORDER = {"GOOD": 0, "ATTENTION": 1, "WARNING": 2, "DANGER": 3}


def _max_level(current: str, candidate: str) -> str:
    if LEVEL_ORDER[candidate] > LEVEL_ORDER[current]:
        return candidate
    return current


def evaluate_payload(payload: Dict, thresholds: Thresholds | None = None) -> Dict:
    thresholds = thresholds or Thresholds()
    level = "GOOD"
    alerts: List[str] = []
    score = 100

    tension = float(payload.get("tension", 0.0))
    vibration = float(payload.get("vibration_rms", 0.0))
    tilt_angle = float(payload.get("tilt_angle", 0.0))
    humidity = float(payload.get("humidity", 0.0))
    motor_current = float(payload.get("motor_current", 0.0))

    if tension >= thresholds.tension_danger:
        level = _max_level(level, "DANGER")
        alerts.append("张力过高，超过危险阈值")
        score -= 45
    elif tension >= thresholds.tension_warning:
        level = _max_level(level, "WARNING")
        alerts.append("张力偏高，建议立即检查载荷")
        score -= 30
    elif tension >= thresholds.tension_attention:
        level = _max_level(level, "ATTENTION")
        alerts.append("张力开始升高，建议持续观察")
        score -= 15

    if vibration >= thresholds.vibration_danger:
        level = _max_level(level, "DANGER")
        alerts.append("振动异常强烈，疑似存在机械或钢缆问题")
        score -= 30
    elif vibration >= thresholds.vibration_warning:
        level = _max_level(level, "WARNING")
        alerts.append("振动异常，建议检查提升机与导向结构")
        score -= 20
    elif vibration >= thresholds.vibration_attention:
        level = _max_level(level, "ATTENTION")
        alerts.append("振动高于正常值，需要关注")
        score -= 10

    if tilt_angle >= thresholds.tilt_danger:
        level = _max_level(level, "DANGER")
        alerts.append("倾角过大，吊篮姿态危险")
        score -= 35
    elif tilt_angle >= thresholds.tilt_warning:
        level = _max_level(level, "WARNING")
        alerts.append("倾角偏大，可能存在偏载")
        score -= 20
    elif tilt_angle >= thresholds.tilt_attention:
        level = _max_level(level, "ATTENTION")
        alerts.append("倾角高于建议值")
        score -= 10

    if humidity >= thresholds.humidity_warning:
        level = _max_level(level, "ATTENTION")
        alerts.append("环境湿度较高，存在锈蚀风险")
        score -= 8
    elif humidity >= thresholds.humidity_attention:
        alerts.append("环境湿度偏高，建议关注防锈")
        score -= 4

    if motor_current >= thresholds.current_danger:
        level = _max_level(level, "DANGER")
        alerts.append("电流过高，电机或载荷可能异常")
        score -= 25
    elif motor_current >= thresholds.current_warning:
        level = _max_level(level, "WARNING")
        alerts.append("电流偏高，建议检查电机负载")
        score -= 15
    elif motor_current >= thresholds.current_attention:
        level = _max_level(level, "ATTENTION")
        alerts.append("电流波动偏大，建议持续观察")
        score -= 8

    if not alerts:
        alerts.append("设备运行正常")

    return {
        "health_level": level,
        "health_score": max(score, 0),
        "alerts": alerts,
    }


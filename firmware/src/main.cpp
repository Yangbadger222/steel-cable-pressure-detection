#include <Arduino.h>
#include <HTTPClient.h>
#include <WiFi.h>

#include "config.h"

namespace {
const int BUZZER_PIN = 18;
unsigned long lastPostMs = 0;

struct SensorData {
  float tension;
  float vibrationRms;
  float tiltAngle;
  float temperature;
  float humidity;
  float motorCurrent;
};

SensorData readSensors() {
  // 这里先用模拟数据占位，方便你先跑通整套系统。
  // 当你买到真实模块后，再把这里替换成真实传感器读取逻辑。
  const unsigned long seconds = millis() / 1000;

  SensorData data{};
  data.tension = 20.0f + (seconds % 6);
  data.vibrationRms = 0.35f + (seconds % 3) * 0.2f;
  data.tiltAngle = 1.5f + (seconds % 4) * 0.6f;
  data.temperature = 26.0f + (seconds % 5) * 0.4f;
  data.humidity = 62.0f + (seconds % 7) * 2.0f;
  data.motorCurrent = 3.0f + (seconds % 5) * 0.5f;

  if (seconds % 30 > 22) {
    data.vibrationRms = 1.4f;
    data.tiltAngle = 5.8f;
  }

  if (seconds % 45 > 36) {
    data.tension = 46.0f;
    data.motorCurrent = 8.0f;
  }

  return data;
}

String buildJson(const SensorData &data) {
  String body = "{";
  body += "\"device_id\":\"" + String(DEVICE_ID) + "\",";
  body += "\"device_name\":\"" + String(DEVICE_NAME) + "\",";
  body += "\"tension\":" + String(data.tension, 2) + ",";
  body += "\"vibration_rms\":" + String(data.vibrationRms, 2) + ",";
  body += "\"tilt_angle\":" + String(data.tiltAngle, 2) + ",";
  body += "\"temperature\":" + String(data.temperature, 2) + ",";
  body += "\"humidity\":" + String(data.humidity, 2) + ",";
  body += "\"motor_current\":" + String(data.motorCurrent, 2);
  body += "}";
  return body;
}

void connectWifi() {
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  Serial.println("Wi-Fi connected.");
  Serial.println(WiFi.localIP());
}

void updateAlarmByLocalRule(const SensorData &data) {
  bool danger = data.tension >= 45.0f || data.vibrationRms >= 1.8f || data.tiltAngle >= 7.0f;
  bool warning = data.tension >= 40.0f || data.vibrationRms >= 1.2f || data.tiltAngle >= 5.0f;

  // 这里按有源蜂鸣器来写，兼容性比 tone() 更稳。
  if (danger || warning) {
    digitalWrite(BUZZER_PIN, HIGH);
  } else {
    digitalWrite(BUZZER_PIN, LOW);
  }
}

void postReading(const SensorData &data) {
  if (WiFi.status() != WL_CONNECTED) {
    connectWifi();
  }

  HTTPClient http;
  http.begin(API_URL);
  http.addHeader("Content-Type", "application/json");

  String body = buildJson(data);
  int statusCode = http.POST(body);
  Serial.printf("POST %d -> %s\n", statusCode, body.c_str());
  http.end();
}
}  // namespace

void setup() {
  Serial.begin(115200);
  pinMode(BUZZER_PIN, OUTPUT);
  connectWifi();
}

void loop() {
  if (millis() - lastPostMs >= 2000) {
    lastPostMs = millis();
    SensorData data = readSensors();
    updateAlarmByLocalRule(data);
    postReading(data);
  }
}

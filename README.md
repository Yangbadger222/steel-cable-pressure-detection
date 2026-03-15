# 电动吊篮钢缆智能检测与预防性维护系统原型

这是一个面向初学者的项目骨架，目标不是一步做到工业量产，而是先做出一套可演示、可测试、可安装验证的真实原型。

项目分成 4 个部分：

- `docs/`：给小白看的执行文档、采购清单、接线说明、测试模板
- `backend/`：Flask 后端，负责接收设备数据、生成报警、提供网页接口
- `firmware/`：ESP32-S3 固件示例，负责采集数据、上传数据、本地报警
- `scripts/`：设备模拟脚本，没买齐硬件前也能先跑通整套系统

## 你应该按什么顺序做

1. 先读 [docs/01-小白启动指南.md](/Users/badger/Desktop/vscode/file/docs/01-小白启动指南.md)
2. 再看 [docs/02-16周执行计划.md](/Users/badger/Desktop/vscode/file/docs/02-16周执行计划.md)
3. 照着 [docs/03-硬件采购清单.md](/Users/badger/Desktop/vscode/file/docs/03-硬件采购清单.md) 买器件
4. 用 [scripts/simulate_device.py](/Users/badger/Desktop/vscode/file/scripts/simulate_device.py) 先跑通后端和网页
5. 最后再把 [firmware/src/main.cpp](/Users/badger/Desktop/vscode/file/firmware/src/main.cpp) 烧进 ESP32 做真实采集

## 当前实现了什么

- 一个能接收传感器数据的后端 API
- 一套简单的规则预警逻辑
- 一个可直接打开的网页看板
- 一个设备模拟器，方便你在没有硬件时先演示
- 一套项目执行文档和测试模板

## 快速开始

### 1. 安装 Python 依赖

```bash
cd /Users/badger/Desktop/vscode/file/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 启动后端

```bash
cd /Users/badger/Desktop/vscode/file/backend
python3 app.py
```

启动后访问：

- 后台首页：[http://127.0.0.1:5000](http://127.0.0.1:5000)
- 健康检查：[http://127.0.0.1:5000/api/health](http://127.0.0.1:5000/api/health)

如果 `5000` 端口被占用，可以换一个端口：

```bash
cd /Users/badger/Desktop/vscode/file/backend
PORT=5050 python3 app.py
```

### 3. 启动模拟设备

另开一个终端：

```bash
cd /Users/badger/Desktop/vscode/file
python3 scripts/simulate_device.py
```

你会看到网页开始出现设备数据和报警记录。

如果你前面改成了 `5050` 端口，要这样启动模拟器：

```bash
cd /Users/badger/Desktop/vscode/file
API_URL=http://127.0.0.1:5050/api/ingest python3 scripts/simulate_device.py
```

## 推荐阶段目标

- 第 1 周：跑通后端、网页、模拟设备
- 第 2 周：买齐 ESP32、MPU6050、SHT30、ACS712、蜂鸣器
- 第 3 周：先点亮温湿度和振动/倾角
- 第 4 周：把数据换成真实硬件输入
- 第 5 周：补齐报警和测试记录

## 注意

- 当前版本是“原型级项目骨架”，适合答辩、课程设计、大创推进
- 自动制动只保留接口，不要直接接入真实吊篮做危险动作
- 如果你以后要上真实工地，需要补充电气安全、结构强度、防水和可靠性验证

# Eli Homekit

家庭設備控制平台，支援小米 miio/MIoT 協議設備（燈泡、電扇），並可透過 ESP32 感測器（MQTT）觸發自動化規則。

## 架構

```
ESP32 → MQTT Broker → Backend (FastAPI) → 小米設備 (UDP)
                             ↑
                       Frontend (Vue 3)
```

- **Backend** — FastAPI + python-miio，透過區域網路 UDP 直連設備，無需小米雲端
- **Frontend** — Vue 3 + TypeScript + Tailwind CSS，10 秒輪詢設備狀態
- **MQTT** — aiomqtt 訂閱感測器 topic，符合規則時自動執行設備動作

## 快速開始

### 1. 啟動 MQTT Broker

```bash
cd backend
docker run -d -p 1883:1883 eclipse-mosquitto
```

### 2. 啟動 Backend

> Windows 需先安裝 [C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)，否則 pip 安裝會失敗。

```bash
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1

# netifaces 沒有 Python 3.12 wheel，需先建 stub
echo "" > .venv\Lib\site-packages\netifaces.py
pip install python-miio --no-deps
pip install -r requirements.txt

# 設定環境變數
cp .env.example .env
# 編輯 .env 填入 MQTT_HOST 等設定

uvicorn main:app --reload
```
http://localhost:8000


### 3. 啟動 Frontend

```bash
cd frontend
npm install
npm run dev 
```
http://localhost:5173

## 設備設定

每個設備需要 **IP 位址**與 **32 位元 hex token**（可用 [python-miio](https://python-miio.readthedocs.io/) 或 [MiHome app](https://github.com/Maxmudjon/com.xiaomi-miio/blob/master/docs/obtain_token.md) 取得）。

### 支援設備類型

| 類型 | `type` 值 | 協議 | 支援指令 |
|------|-----------|------|----------|
| 燈泡（Yeelight） | `light` | 舊版 miio | power、brightness (1–100) |
| 電扇（dmaker.fan.p30） | `fan` | MIoT | power、speed (1–4)、oscillate |

## 自動化規則（ESP32 / MQTT）

### 感測器 Topic 格式

```
homekit/sensors/{sensor_type}/{sensor_id}
payload: {"value": <number>}
```

範例：

```
homekit/sensors/sound/living_room  →  {"value": 1}
homekit/sensors/temp/bedroom       →  {"value": 26.5}
```

### 規則結構

```json
{
  "name": "聲音開燈",
  "sensor_type": "sound",
  "sensor_id": "living_room",
  "trigger": { "condition": "eq", "value": 1 },
  "action": {
    "device_id": "<device-uuid>",
    "command": "power",
    "params": { "on": true }
  },
  "cooldown_seconds": 30
}
```

`condition` 支援：`eq` / `gt` / `lt` / `gte` / `lte`

## 環境變數

| 變數 | 預設值 | 說明 |
|------|--------|------|
| `CORS_ORIGINS` | `http://localhost:5173` | 允許的 CORS 來源（逗號分隔） |
| `MQTT_HOST` | `localhost` | MQTT broker 位址 |
| `MQTT_PORT` | `1883` | MQTT broker 埠號 |
| `MQTT_USERNAME` | — | MQTT 帳號（選填） |
| `MQTT_PASSWORD` | — | MQTT 密碼（選填） |

## 開發指令

```bash
# Backend
cd backend
npm run type-check          # 無，用 uvicorn main:app --reload

# Frontend
cd frontend
npm run type-check
npm run build
```

## API

| 方法 | 路徑 | 說明 |
|------|------|------|
| `GET` | `/api/devices` | 取得所有設備狀態 |
| `POST` | `/api/devices` | 新增設備 |
| `POST` | `/api/devices/{id}/command` | 發送指令（power / brightness / speed / oscillate） |
| `DELETE` | `/api/devices/{id}` | 刪除設備 |
| `GET` | `/api/automations` | 取得所有自動化規則 |
| `POST` | `/api/automations` | 新增規則 |
| `PATCH` | `/api/automations/{id}` | 更新規則（含 enabled 開關） |
| `DELETE` | `/api/automations/{id}` | 刪除規則 |
| `GET` | `/api/sensors` | 取得已知感測器清單 |
| `GET` | `/health` | 健康檢查 |

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`eli-homekit` 是一個家庭設備控制平台，支援小米 miio/MIoT 協議設備（燈泡、電扇），並可透過 ESP32 感測器（MQTT）觸發自動化規則。前後端分離，後端透過區域網路 UDP 直連設備。

## Development Commands

### Backend
```bash
cd backend
.venv\Scripts\Activate.ps1       # Windows PowerShell
# source .venv/Scripts/activate  # Windows bash
uvicorn main:app --reload         # http://localhost:8000
```
Windows 請先安裝 C++ Build Tools 否則 `pip install -r requirements.txt` 會失敗。安裝順序：先建 netifaces stub → `pip install python-miio --no-deps` → `pip install -r requirements.txt`（詳見 `requirements.txt` 開頭說明）。

### Frontend
```bash
cd frontend
npm run dev        # http://localhost:5173
npm run type-check
npm run build
```

### MQTT Broker（ESP32 整合所需）
本地開發可用 Docker 快速啟動：
```bash
docker run -d -p 1883:1883 eclipse-mosquitto
```
或安裝 Mosquitto Windows 服務。設定方式見 `backend/.env.example`（`MQTT_HOST` / `MQTT_PORT`）。

## Architecture

### Backend (`backend/`)

- **`main.py`** — FastAPI 入口。使用 `lifespan` async context manager 在啟動時建立 MQTT 訂閱 task，關閉時 cancel。CORS 可透過 `CORS_ORIGINS` env 覆蓋。
- **`models.py`** — 所有 Pydantic schemas，含設備（`DeviceConfig` / `DeviceStatus`）與自動化（`AutomationRule` / `AutomationTrigger` / `AutomationAction` / `SensorInfo`）。
- **`routers/devices.py`** — `/api/devices` 路由，依 `device.type` 分派至對應 service。
- **`routers/automations.py`** — `/api/automations` 與 `/api/sensors` 路由，自動化規則 CRUD + 已知感測器清單。
- **`services/yeelight_service.py`** — 燈泡控制，使用舊版 miio 指令。
- **`services/fan_service.py`** — 電扇控制，使用 MIoT `get_properties` / `set_properties`（siid/piid 格式）。
- **`services/mqtt_service.py`** — 以 `aiomqtt` 訂閱 `homekit/sensors/#`；收到訊息後比對 `automations.json` 規則，符合條件且過冷卻期則 dispatch 至對應 service。module-level `known_sensors` dict 供 `/api/sensors` 讀取。
- **`utils/persistence.py`** — 共用 JSON 讀寫（`devices.json` / `automations.json`），兩個 router 與 mqtt_service 都使用此模組，避免重複程式碼。以 module-level `threading.RLock` 保護、寫入採暫存檔 + `os.replace` 原子置換（同步 router 與 mqtt 的 `to_thread` 非同執行緒，需加鎖）。
- **`devices.json`** / **`automations.json`** — runtime 直接讀寫的 JSON 存檔（無資料庫）。

### Frontend (`frontend/`)

- **Vue 3 + TypeScript + Vite**，Tailwind CSS v4（`@tailwindcss/vite` plugin）
- **`src/api/devices.ts`** / **`src/api/automations.ts`** — axios client，baseURL `/api`，由 Vite proxy 轉發至 :8000。
- **`src/stores/devices.ts`** — Pinia store，10 秒輪詢 + 樂觀更新。
- **`src/stores/automations.ts`** — Pinia store，無輪詢（使用者主動操作才變）。
- **`src/views/HomeView.vue`** — 設備控制儀表板，依 `device.type` 渲染 `LightCard` / `FanCard`。
- **`src/views/AutomationsView.vue`** — 自動化規則頁面，含規則清單卡片與新增 Modal（感測器選擇、觸發條件、目標設備、動作、cooldown）。
- **`src/App.vue`** — 底部導覽列（控制面板 `/` / 自動化 `/automations`）。

## ESP32 / MQTT 整合

### Topic 格式
```
homekit/sensors/{sensor_type}/{sensor_id}
payload: {"value": <number>}
```
範例：`homekit/sensors/sound/living_room` → `{"value": 1}`（1 = 偵測到聲音）

### 自動化規則觸發流程
1. ESP32 publish MQTT → broker → `mqtt_service.run()` 收到
2. 解析 topic → 更新 `known_sensors`（供 UI 感測器下拉使用）
3. 比對 `automations.json` 所有 enabled 規則
4. 規則匹配（sensor_type + sensor_id + trigger condition）且不在 cooldown 內 → `_dispatch_action()`
5. 依 `action.command`（power / brightness / speed / oscillate）呼叫對應 service

### Automation Rule Schema
```json
{
  "id": "uuid",
  "name": "聲音開燈",
  "enabled": true,
  "sensor_id": "living_room",
  "sensor_type": "sound",
  "trigger": { "condition": "eq", "value": 1 },
  "action": { "device_id": "...", "command": "power", "params": { "on": true } },
  "cooldown_seconds": 30
}
```
`condition` 支援 `eq / gt / lt / gte / lte`，適用二值與類比感測器。

## Device Protocol

每個設備需要 **IP** 與 **32 位 hex token**。

### 燈泡（`type: "light"`）— 舊版 miio 指令
```
get_prop ["power", "bright"]
set_power ["on"/"off"]
set_bright [1-100]
```

### 電扇（`type: "fan"`）— MIoT 指令（dmaker.fan.p30）
```
get_properties [{"siid": 2, "piid": 1}, ...]   # power(bool), fan_level(1-4), swing(bool)
set_properties [{"siid": 2, "piid": N, "value": V}]
```
piid 對應：1 = power、2 = fan_level（1–4 段）、4 = swing（擺頭）

**判斷要用哪種協議**：`Device.info()` 能成功但 `get_prop` 回傳 `-9999 user ack timeout` → 該設備是 MIoT 協議，需改用 `get_properties` + siid/piid。

## Known Constraints

- 新增設備類型：backend 新增 service、在 `routers/devices.py` 的 `_get_status()` 加分派、frontend 新增 Card 元件。
- 新增感測器類型：無需任何程式碼變更，只需 ESP32 改 topic 的 `sensor_type` 段，UI 新增規則時手動輸入即可。
- 刪除設備（`DELETE /api/devices/{id}`）會連動刪除 `automations.json` 中 `action.device_id` 指向該設備的規則，避免留下找不到目標的孤兒規則。
- `mqtt_service.known_sensors` 是 in-memory dict，重啟後清空（感測器需重新推送一次才會出現在下拉）。
- `automations.json` / `devices.json` 的讀寫透過 `utils/persistence.py` 集中處理：同步 router 跑在 FastAPI threadpool、mqtt_service 透過 `asyncio.to_thread` 存取，兩者非同一執行緒，故由該模組的 `threading.RLock` + 原子寫入（暫存檔 `os.replace`）保證一致性。新增讀寫路徑請一律走此模組，勿自行操作檔案或假設「同一 event loop」。
- mqtt_service 觸發設備動作（`_dispatch_action`）與 `list_devices` 的狀態查詢都是阻塞式 miio UDP 呼叫，必須用 `asyncio.to_thread` 包裝，避免凍結 event loop；`list_devices` 另以 `asyncio.gather` 並行各設備查詢。

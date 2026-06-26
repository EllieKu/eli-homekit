# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

```bash
# 啟動開發伺服器（需先啟動 venv）
.venv\Scripts\Activate.ps1        # Windows PowerShell
uvicorn main:app --reload          # http://localhost:8000

# 互動式 API 文件
# http://localhost:8000/docs
```

無測試框架，目前以手動 curl / Swagger UI 驗證。

## Windows 安裝注意事項

netifaces 沒有 Python 3.12 wheel，安裝順序固定：

```bash
echo "" > .venv\Lib\site-packages\netifaces.py   # 建 stub
pip install python-miio --no-deps
pip install -r requirements.txt
```

Docker 中以 `python -c "import site; open(...+'/netifaces.py','w').close()"` 達成同樣效果（見 Dockerfile）。

## 架構

### 請求流程

```
HTTP 請求 → routers/devices.py 或 routers/automations.py
              → services/yeelight_service.py（type=light，舊版 miio）
              → services/fan_service.py（type=fan，MIoT get/set_properties）
              → python-miio Device.send() → 區域網路 UDP
```

MQTT 走獨立路徑：`mqtt_service.run()` 在 lifespan 啟動為 asyncio task，訂閱 `homekit/sensors/#`，收到訊息後呼叫 service 函式，不經過 HTTP router。service 為阻塞式 UDP 呼叫，`_dispatch_action` 一律以 `asyncio.to_thread` 包裝避免凍結 event loop；單一格式不符的規則只跳過（per-rule try/except），不影響其餘規則評估。

### 持久化

`devices.json` / `automations.json` 直接讀寫，無資料庫。`utils/persistence.py` 是唯一的讀寫入口，routers 與 mqtt_service 都透過它存取，**不要** 在其他地方直接操作這兩個檔案。檔案不存在時 `load_*` 回傳 `[]`（乾淨部署不會 500）。

同步 router 跑在 FastAPI threadpool、mqtt_service 透過 `asyncio.to_thread` 讀寫，兩者非同一執行緒，故 `persistence.py` 以 module-level `threading.RLock` 保護讀寫，並用暫存檔 + `os.replace` 原子置換，避免讀到截斷內容或並發寫入互相覆蓋。

`mqtt_service.known_sensors` 是 module-level dict，重啟後清空。

### 設備協議差異

| `type` | 服務 | miio 指令 |
|--------|------|-----------|
| `light` | `yeelight_service` | `get_prop` / `set_power` / `set_bright` |
| `fan` | `fan_service` | MIoT `get_properties` / `set_properties`（siid=2，piid 1/2/4）|

判斷依據：`Device.info()` 成功但 `get_prop` 回傳 `-9999 user ack timeout` → 該設備需 MIoT 協議。

### 新增設備類型

1. `services/` 下新增 service 模組
2. `routers/devices.py` 的 `_get_status()` 加 `elif device_type == "xxx"` 分派
3. `set_power` / 其他指令路由也要加對應分支
4. `models.py` 若有特殊欄位則擴充 `DeviceStatus`

### 自動化冷卻機制

`_cooldown_tracker` 是 module-level dict（`rule_id → last_fired timestamp`），與 `known_sensors` 同樣在重啟後重置。冷卻期間收到觸發只記 debug log，不執行動作。

## 環境變數（`.env`）

| 變數 | 預設 |
|------|------|
| `CORS_ORIGINS` | `http://localhost:5173` |
| `MQTT_HOST` | `localhost` |
| `MQTT_PORT` | `1883` |
| `MQTT_USERNAME` | — |
| `MQTT_PASSWORD` | — |

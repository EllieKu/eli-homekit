import json
import os
import threading
from pathlib import Path

DEVICES_FILE = Path(__file__).parent.parent / "devices.json"
AUTOMATIONS_FILE = Path(__file__).parent.parent / "automations.json"

# 同步路由跑在 FastAPI threadpool、mqtt_service 透過 asyncio.to_thread 讀寫，
# 兩者並非同一執行緒，需用鎖避免讀到寫一半的檔案或互相覆蓋造成丟失更新。
_lock = threading.RLock()


def _read(path: Path) -> list[dict]:
    with _lock:
        if not path.exists():
            return []
        return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, data: list[dict]) -> None:
    with _lock:
        # 先寫暫存檔再 os.replace，確保讀取端不會看到截斷的內容（原子置換）
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)


def load_devices() -> list[dict]:
    return _read(DEVICES_FILE)


def save_devices(devices: list[dict]) -> None:
    _write(DEVICES_FILE, devices)


def load_automations() -> list[dict]:
    return _read(AUTOMATIONS_FILE)


def save_automations(rules: list[dict]) -> None:
    _write(AUTOMATIONS_FILE, rules)

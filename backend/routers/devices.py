import asyncio
import uuid

from fastapi import APIRouter, HTTPException

from models import (
    AddDeviceRequest,
    BrightnessCommand,
    DeviceConfig,
    DeviceStatus,
    OscillateCommand,
    PowerCommand,
    SpeedCommand,
)
from services import fan_service, yeelight_service
from utils.persistence import (
    load_automations,
    load_devices,
    save_automations,
    save_devices,
)

router = APIRouter(prefix="/api/devices", tags=["devices"])


def _find_device(device_id: str) -> dict:
    for d in load_devices():
        if d["id"] == device_id:
            return d
    raise HTTPException(status_code=404, detail="Device not found")


def _get_status(d: dict) -> dict:
    device_type = d.get("type", "light")
    if device_type == "fan":
        return fan_service.get_status(d["ip"], d["token"])
    return yeelight_service.get_status(d["ip"], d["token"])


@router.get("", response_model=list[DeviceStatus])
async def list_devices():
    devices = await asyncio.to_thread(load_devices)
    # 各設備狀態查詢彼此獨立，並行避免單一離線設備（miio 逾時重試）拖垮整個輪詢
    statuses = await asyncio.gather(*(asyncio.to_thread(_get_status, d) for d in devices))
    return [
        DeviceStatus(id=d["id"], name=d["name"], ip=d["ip"], type=d.get("type", "light"), **status)
        for d, status in zip(devices, statuses)
    ]


@router.post("", response_model=DeviceConfig, status_code=201)
def add_device(body: AddDeviceRequest):
    devices = load_devices()
    new_device = {
        "id": str(uuid.uuid4()),
        "name": body.name,
        "ip": body.ip,
        "token": body.token,
        "type": body.type,
    }
    devices.append(new_device)
    save_devices(devices)
    return DeviceConfig(**new_device)


@router.delete("/{device_id}", status_code=204)
def remove_device(device_id: str):
    devices = load_devices()
    updated = [d for d in devices if d["id"] != device_id]
    if len(updated) == len(devices):
        raise HTTPException(status_code=404, detail="Device not found")
    save_devices(updated)

    # 連動清除引用此設備的自動化規則，避免留下永遠找不到目標的孤兒規則
    rules = load_automations()
    remaining = [r for r in rules if r.get("action", {}).get("device_id") != device_id]
    if len(remaining) != len(rules):
        save_automations(remaining)


@router.get("/{device_id}/status", response_model=DeviceStatus)
def get_device_status(device_id: str):
    d = _find_device(device_id)
    status = _get_status(d)
    return DeviceStatus(id=d["id"], name=d["name"], ip=d["ip"], type=d.get("type", "light"), **status)


@router.post("/{device_id}/power")
def set_power(device_id: str, body: PowerCommand):
    d = _find_device(device_id)
    try:
        if d.get("type") == "fan":
            fan_service.set_power(d["ip"], d["token"], body.on)
        else:
            yeelight_service.set_power(d["ip"], d["token"], body.on)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
    return {"ok": True}


@router.post("/{device_id}/brightness")
def set_brightness(device_id: str, body: BrightnessCommand):
    d = _find_device(device_id)
    if d.get("type") == "fan":
        raise HTTPException(status_code=400, detail="Not a light device")
    try:
        yeelight_service.set_brightness(d["ip"], d["token"], body.value)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
    return {"ok": True}


@router.post("/{device_id}/speed")
def set_speed(device_id: str, body: SpeedCommand):
    d = _find_device(device_id)
    if d.get("type") != "fan":
        raise HTTPException(status_code=400, detail="Not a fan device")
    try:
        fan_service.set_speed(d["ip"], d["token"], body.value)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
    return {"ok": True}


@router.post("/{device_id}/oscillate")
def set_oscillate(device_id: str, body: OscillateCommand):
    d = _find_device(device_id)
    if d.get("type") != "fan":
        raise HTTPException(status_code=400, detail="Not a fan device")
    try:
        fan_service.set_oscillate(d["ip"], d["token"], body.on)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
    return {"ok": True}

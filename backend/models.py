from typing import Literal

from pydantic import BaseModel, Field


class DeviceConfig(BaseModel):
    id: str
    name: str
    ip: str
    token: str
    type: str = "light"


class DeviceStatus(BaseModel):
    id: str
    name: str
    ip: str
    type: str = "light"
    power: str = "unknown"
    online: bool = False
    # light fields
    brightness: int = 0
    # fan fields
    speed: int = 0
    oscillate: bool = False


class PowerCommand(BaseModel):
    on: bool


class BrightnessCommand(BaseModel):
    value: int = Field(..., ge=1, le=100)


class SpeedCommand(BaseModel):
    value: int = Field(..., ge=1, le=4)


class OscillateCommand(BaseModel):
    on: bool


class AddDeviceRequest(BaseModel):
    name: str
    ip: str
    token: str
    type: str = "light"


class AutomationTrigger(BaseModel):
    condition: Literal["eq", "gt", "lt", "gte", "lte"]
    value: float


class AutomationAction(BaseModel):
    device_id: str
    command: Literal["power", "brightness", "speed", "oscillate"]
    params: dict


class AutomationRule(BaseModel):
    id: str
    name: str
    enabled: bool = True
    sensor_id: str
    sensor_type: str
    trigger: AutomationTrigger
    action: AutomationAction
    cooldown_seconds: int = 30


class CreateAutomationRequest(BaseModel):
    name: str
    sensor_id: str
    sensor_type: str
    trigger: AutomationTrigger
    action: AutomationAction
    cooldown_seconds: int = 30


class SensorInfo(BaseModel):
    sensor_id: str
    sensor_type: str
    last_value: float
    last_seen: str

import uuid

from fastapi import APIRouter, HTTPException

from models import AutomationRule, CreateAutomationRequest, SensorInfo
from services import mqtt_service
from utils.persistence import load_automations, save_automations

router = APIRouter(tags=["automations"])


@router.get("/api/automations", response_model=list[AutomationRule])
def list_automations():
    return load_automations()


@router.post("/api/automations", response_model=AutomationRule, status_code=201)
def create_automation(body: CreateAutomationRequest):
    rules = load_automations()
    new_rule = {
        "id": str(uuid.uuid4()),
        "name": body.name,
        "enabled": True,
        "sensor_id": body.sensor_id,
        "sensor_type": body.sensor_type,
        "trigger": body.trigger.model_dump(),
        "action": body.action.model_dump(),
        "cooldown_seconds": body.cooldown_seconds,
    }
    rules.append(new_rule)
    save_automations(rules)
    return AutomationRule(**new_rule)


@router.put("/api/automations/{rule_id}", response_model=AutomationRule)
def update_automation(rule_id: str, body: CreateAutomationRequest):
    rules = load_automations()
    idx = next((i for i, r in enumerate(rules) if r["id"] == rule_id), None)
    if idx is None:
        raise HTTPException(status_code=404, detail="Automation not found")

    updated = {
        "id": rule_id,
        "name": body.name,
        "enabled": rules[idx].get("enabled", True),
        "sensor_id": body.sensor_id,
        "sensor_type": body.sensor_type,
        "trigger": body.trigger.model_dump(),
        "action": body.action.model_dump(),
        "cooldown_seconds": body.cooldown_seconds,
    }
    rules[idx] = updated
    save_automations(rules)
    return AutomationRule(**updated)


@router.delete("/api/automations/{rule_id}", status_code=204)
def delete_automation(rule_id: str):
    rules = load_automations()
    updated = [r for r in rules if r["id"] != rule_id]
    if len(updated) == len(rules):
        raise HTTPException(status_code=404, detail="Automation not found")
    save_automations(updated)


@router.patch("/api/automations/{rule_id}/toggle", response_model=AutomationRule)
def toggle_automation(rule_id: str):
    rules = load_automations()
    idx = next((i for i, r in enumerate(rules) if r["id"] == rule_id), None)
    if idx is None:
        raise HTTPException(status_code=404, detail="Automation not found")

    rules[idx]["enabled"] = not rules[idx].get("enabled", True)
    save_automations(rules)
    return AutomationRule(**rules[idx])


@router.get("/api/sensors", response_model=list[SensorInfo])
def list_sensors():
    return list(mqtt_service.known_sensors.values())

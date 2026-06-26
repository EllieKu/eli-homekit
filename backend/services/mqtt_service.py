import asyncio
import json
import logging
import os
import time
from datetime import datetime, timezone

import aiomqtt

from models import AutomationRule, SensorInfo
from services import fan_service, yeelight_service
from utils.persistence import load_automations, load_devices

logger = logging.getLogger(__name__)

known_sensors: dict[str, SensorInfo] = {}
_cooldown_tracker: dict[str, float] = {}

MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME") or None
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD") or None


async def run() -> None:
    while True:
        try:
            kwargs: dict = {"hostname": MQTT_HOST, "port": MQTT_PORT}
            if MQTT_USERNAME:
                kwargs["username"] = MQTT_USERNAME
            if MQTT_PASSWORD:
                kwargs["password"] = MQTT_PASSWORD

            async with aiomqtt.Client(**kwargs) as client:
                logger.info("MQTT connected to %s:%d", MQTT_HOST, MQTT_PORT)
                print(f"[MQTT] connected to {MQTT_HOST}:{MQTT_PORT}", flush=True)
                await client.subscribe("homekit/sensors/#")
                print("[MQTT] subscribed to homekit/sensors/#", flush=True)
                async for message in client.messages:
                    topic = str(message.topic)
                    print(f"[MQTT] received: {topic} → {message.payload}", flush=True)
                    try:
                        payload = json.loads(message.payload)
                        await _handle_message(topic, payload)
                    except Exception:
                        logger.exception("Error handling MQTT message: %s", topic)

        except aiomqtt.MqttError as e:
            logger.warning("MQTT disconnected (%s), reconnecting in 5s…", e)
            await asyncio.sleep(5)
        except asyncio.CancelledError:
            logger.info("MQTT service stopped")
            raise


async def _handle_message(topic: str, payload: dict) -> None:
    # topic format: homekit/sensors/{sensor_type}/{sensor_id}
    parts = topic.split("/")
    if len(parts) < 4:
        return

    sensor_type = parts[2]
    sensor_id = parts[3]
    value = float(payload.get("value", 0))
    key = f"{sensor_type}/{sensor_id}"

    known_sensors[key] = SensorInfo(
        sensor_id=sensor_id,
        sensor_type=sensor_type,
        last_value=value,
        last_seen=datetime.now(timezone.utc).isoformat(),
    )

    rules_raw = await asyncio.to_thread(load_automations)
    for rule_raw in rules_raw:
        # 單一格式不符的規則不應中斷其餘規則的評估
        try:
            rule = AutomationRule(**rule_raw)
        except Exception:
            logger.exception("Skipping invalid automation rule: %s", rule_raw.get("id"))
            continue
        if not rule.enabled:
            continue
        if rule.sensor_id != sensor_id or rule.sensor_type != sensor_type:
            continue
        if not _check_trigger(rule.trigger.condition, value, rule.trigger.value):
            continue

        now = time.time()
        last_fired = _cooldown_tracker.get(rule.id, 0)
        if now - last_fired < rule.cooldown_seconds:
            logger.debug("Rule %s in cooldown, skipping", rule.id)
            continue

        _cooldown_tracker[rule.id] = now
        logger.info("Rule '%s' triggered by %s (value=%s)", rule.name, key, value)
        await _dispatch_action(rule.action.device_id, rule.action.command, rule.action.params)


def _check_trigger(condition: str, actual: float, expected: float) -> bool:
    if condition == "eq":
        return actual == expected
    if condition == "gt":
        return actual > expected
    if condition == "lt":
        return actual < expected
    if condition == "gte":
        return actual >= expected
    if condition == "lte":
        return actual <= expected
    return False


async def _dispatch_action(device_id: str, command: str, params: dict) -> None:
    devices = await asyncio.to_thread(load_devices)
    device = next((d for d in devices if d["id"] == device_id), None)
    if device is None:
        logger.error("Device %s not found for automation action", device_id)
        return

    ip, token, dtype = device["ip"], device["token"], device.get("type", "light")

    try:
        if command == "power":
            on = params.get("on", True)
            if dtype == "fan":
                await asyncio.to_thread(fan_service.set_power, ip, token, on)
            else:
                await asyncio.to_thread(yeelight_service.set_power, ip, token, on)
        elif command == "brightness":
            if dtype == "fan":
                logger.error("Cannot set brightness on fan device %s", device_id)
                return
            await asyncio.to_thread(yeelight_service.set_brightness, ip, token, int(params["value"]))
        elif command == "speed":
            if dtype != "fan":
                logger.error("Cannot set speed on non-fan device %s", device_id)
                return
            await asyncio.to_thread(fan_service.set_speed, ip, token, int(params["value"]))
        elif command == "oscillate":
            if dtype != "fan":
                logger.error("Cannot set oscillate on non-fan device %s", device_id)
                return
            await asyncio.to_thread(fan_service.set_oscillate, ip, token, params.get("on", False))
    except Exception:
        logger.exception("Error dispatching action %s to device %s", command, device_id)

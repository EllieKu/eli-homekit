from miio import Device

# dmaker.fan.p30 MIoT spec (siid 2)
_SIID = 2
_POWER = 1   # bool
_LEVEL = 2   # int 1-4
_SWING = 4   # bool


def _send_get(ip: str, token: str, props: list[dict]) -> dict:
    results = Device(ip, token).send("get_properties", props)
    return {r["did"]: r.get("value") for r in results if r.get("code") == 0}


def _send_set(ip: str, token: str, piid: int, value) -> None:
    Device(ip, token).send("set_properties", [{"did": "set", "siid": _SIID, "piid": piid, "value": value}])


def get_status(ip: str, token: str) -> dict:
    try:
        vals = _send_get(ip, token, [
            {"did": "power", "siid": _SIID, "piid": _POWER},
            {"did": "level", "siid": _SIID, "piid": _LEVEL},
            {"did": "swing", "siid": _SIID, "piid": _SWING},
        ])
        return {
            "online": True,
            "power": "on" if vals.get("power") else "off",
            "speed": int(vals.get("level") or 1),
            "oscillate": bool(vals.get("swing", False)),
        }
    except Exception:
        return {"online": False, "power": "off", "speed": 1, "oscillate": False}


def set_power(ip: str, token: str, on: bool) -> None:
    _send_set(ip, token, _POWER, on)


def set_speed(ip: str, token: str, level: int) -> None:
    """level 1-4"""
    _send_set(ip, token, _LEVEL, max(1, min(4, level)))


def set_oscillate(ip: str, token: str, on: bool) -> None:
    _send_set(ip, token, _SWING, on)

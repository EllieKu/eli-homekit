from miio import Device


def get_status(ip: str, token: str) -> dict:
    try:
        device = Device(ip, token)
        props = device.send("get_prop", ["power", "bright"])
        return {
            "online": True,
            "power": props[0] if props else "off",
            "brightness": int(props[1]) if len(props) > 1 and props[1] is not None else 0,
        }
    except Exception:
        return {"online": False, "power": "off", "brightness": 0}


def set_power(ip: str, token: str, on: bool) -> None:
    device = Device(ip, token)
    device.send("set_power", ["on" if on else "off"])


def set_brightness(ip: str, token: str, value: int) -> None:
    device = Device(ip, token)
    props = device.send("get_prop", ["power"])
    if props and props[0] != "on":
        device.send("set_power", ["on"])
    device.send("set_bright", [value])

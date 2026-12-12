#!/usr/bin/env python3
"""Run the original Garbage-Collection sensor classes on JSON-lines cases.

Home Assistant itself is not installed: the few framework names the sensor module imports are
replaced by inert stand-ins. The sensor classes are the unmodified upstream code.
"""
from datetime import date, datetime, time
import importlib.util
import json
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / ".scratch/upstream/custom_components/garbage_collection"


def stub(name, **attrs):
    module = types.ModuleType(name)
    module.__dict__.update(attrs)
    sys.modules[name] = module
    return module


class Anything:
    def __init__(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return Anything()

    def __call__(self, *args, **kwargs):
        return Anything()


class Entity:
    pass


stub("homeassistant")
stub("homeassistant.config_entries", ConfigEntry=Anything)
stub("homeassistant.const", ATTR_DEVICE_CLASS="device_class", ATTR_HIDDEN="hidden",
     CONF_ENTITIES="entities", CONF_NAME="name",
     WEEKDAYS=["mon", "tue", "wed", "thu", "fri", "sat", "sun"])
stub("homeassistant.core", HomeAssistant=Anything, callback=lambda f: f)
stub("homeassistant.helpers")
stub("homeassistant.helpers.device_registry")
stub("homeassistant.helpers.entity", DeviceInfo=dict)
stub("homeassistant.helpers.entity_platform", AddEntitiesCallback=Anything)
stub("homeassistant.helpers.restore_state", RestoreEntity=Entity)
stub("homeassistant.helpers.selector", SelectOptionDict=dict)
stub("homeassistant.util")
stub("homeassistant.util.dt", now=datetime.now)
stub("voluptuous", Invalid=Exception)
package = stub("garbage_collection")
package.__path__ = [str(PKG)]


def load(name):
    spec = importlib.util.spec_from_file_location(f"garbage_collection.{name}", PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[f"garbage_collection.{name}"] = module
    setattr(package, name, module)
    spec.loader.exec_module(module)
    return module


stub("garbage_collection.calendar", EntitiesCalendarData=Anything)
const = load("const")
helpers = load("helpers")
sensor = load("sensor")

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
CLASSES = {"weekly": sensor.WeeklyCollection, "even-weeks": sensor.WeeklyCollection,
           "odd-weeks": sensor.WeeklyCollection, "every-n-weeks": sensor.WeeklyCollection,
           "every-n-days": sensor.DailyCollection, "monthly": sensor.MonthlyCollection,
           "annual": sensor.AnnualCollection}


def entity(case):
    options = {const.CONF_FREQUENCY: case["frequency"]}
    for key, source in ((const.CONF_COLLECTION_DAYS, "days"), (const.CONF_PERIOD, "period"),
                        (const.CONF_FIRST_WEEK, "firstWeek"), (const.CONF_FIRST_DATE, "firstDate"),
                        (const.CONF_WEEKDAY_ORDER_NUMBER, "orders"), (const.CONF_FORCE_WEEK_NUMBERS, "forceWeek"),
                        (const.CONF_FIRST_MONTH, "firstMonth"), (const.CONF_LAST_MONTH, "lastMonth"),
                        (const.CONF_DATE, "date"), (const.CONF_EXPIRE_AFTER, "expireAfter")):
        if case.get(source) is not None:
            options[key] = [str(n) for n in case[source]] if source == "orders" else case[source]
    entry = types.SimpleNamespace(title="t", options=options, data={})
    return CLASSES[case["frequency"]](entry)


def schedule(case):
    sensor_ = entity(case)
    found = list(sensor_.collection_schedule(date.fromisoformat(case["from"]), date.fromisoformat(case["to"])))
    return {"dates": [d.isoformat() for d in found]}


def clock(seconds):
    return datetime.combine(date.today(), time(seconds // 3600, seconds // 60 % 60, seconds % 60))


def following(case):
    sensor_ = entity(case)
    today = date.fromisoformat(case["today"])
    now = datetime.combine(today, clock(case["nowSec"]).time())
    helpers.now = lambda: now
    sensor_._collection_dates = [date.fromisoformat(d) for d in case["dates"]]
    last = case.get("lastCollection")
    if last:
        sensor_.last_collection = datetime.combine(date.fromisoformat(last["date"]), clock(last["sec"]).time())
    sensor_.update_state()
    return {"next": sensor_._next_date.isoformat() if sensor_._next_date else None, "days": sensor_._days}


if __name__ == "__main__":
    for line in sys.stdin:
        case = json.loads(line)
        print(json.dumps((schedule if case["unit"] == "schedule" else following)(case)))

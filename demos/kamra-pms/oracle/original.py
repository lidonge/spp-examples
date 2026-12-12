"""Run unmodified Kamra definitions with in-memory Frappe storage fixtures."""

import argparse
import ast
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
import importlib
import json
from pathlib import Path
import sys
from types import ModuleType

from cases import STATUS, UNITS
from inventory_store import Document, InventoryStore

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / ".scratch/upstream"
PROPERTY = "Demo hotel"
ROOM_TYPE = "Standard"
PLAN = "Selected plan"
BASIS = {"NONE": "None", "FIRST_NIGHT": "First Night", "FULL_STAY": "Full Stay"}
ORIGINAL_STATUS = {value: key for key, value in STATUS.items()}

# These modules import migrations, hooks or infrastructure irrelevant to the
# selected entry points. Execute their original AST nodes at their source paths.
EXTRACT = {
    "kamra.api": {"_cancellation_terms", "cancellation_tier_for", "available_rooms", "_available_rooms_raw", "_block_hold"},
    "kamra.ledger": {"_money", "rounding_on", "rounding_for"},
}

# Business definitions counted for each unit. Quote and folio also execute
# their normal helpers in the fully imported original pricing and folio modules.
SELECTED = {
    "inventory": {
        "kamra/siu/availability.py": ("unsold_by_night", "cap_to_unsold", "free_to_sell", "has_active_sius", "_nights", "_covers"),
        "kamra/api.py": ("available_rooms", "_available_rooms_raw", "_block_hold"),
        "kamra/booking_requests.py": ("accept_booking_request", "_load_request"),
        "kamra/kamra/doctype/reservation/reservation.py": (
            "lock_property_for_inventory", "countable_rooms", "overbooking_allowance", "uses_member_rooms",
            "is_entire_place", "villa_lockout_bookings", "villa_lockout_conflict",
            "Reservation.validate", "Reservation.validate_room_belongs_to_type", "Reservation.validate_no_overlap",
            "Reservation.validate_villa_lockout",
            "Reservation.validate_type_capacity", "Reservation._takes_new_inventory", "Reservation._nights_held_before"),
        "kamra/reservation_state.py": ("lock_sius_for_booking", "holds_inventory"),
    },
    "pricing": {
        "kamra/pricing.py": ("quote", "active_season", "seasoned_rate", "apply_season", "apply_rate_plan"),
    },
    "cancellation": {
        "kamra/api.py": ("_cancellation_terms", "cancellation_tier_for"),
        "kamra/pricing.py": ("stay_season_rules",),
        "kamra/folio.py": ("percent_fee", "policy_fee", "_nightly_room_rate", "locked_night"),
    },
    "folio": {
        "kamra/folio.py": ("_recalculate",),
        "kamra/ledger.py": ("rounding_for", "rounding_on", "_money"),
    },
}


class Row(dict):
    def __getattr__(self, name):
        return self.get(name)


def getdate(value):
    return value if type(value) is date else date.fromisoformat(str(value))


def add_days(value, days):
    return getdate(value) + timedelta(days=days)


def date_diff(end, start):
    return (getdate(end) - getdate(start)).days


def module(name, **attributes):
    package = ModuleType(name)
    package.__dict__.update(attributes)
    sys.modules[name] = package
    return package


def extract(name, **globals_):
    path = UPSTREAM / (name.replace(".", "/") + ".py")
    source = ast.parse(path.read_text(), filename=str(path))
    nodes = [node for node in source.body if isinstance(node, ast.FunctionDef) and node.name in EXTRACT[name]]
    assert {node.name for node in nodes} == EXTRACT[name], path
    result = module(name, **globals_)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), result.__dict__)
    return result


def has_doctype(table, key):
    assert (table, key) == ("DocType", "Sellable Unit")
    return False


class FrappeFixture:
    """Serve scoped table reads and primitive dates. All business code is upstream."""

    def __init__(self):
        self.tables = {"Season": []}
        self.room_type = Row(name=ROOM_TYPE)
        self.property = Row(name=PROPERTY, currency="USD")
        self.plan = None
        self.today = "2027-01-13"
        self.capacity = 0
        self.out_of_sale = {}
        self.held = {}
        self.inventory = InventoryStore()

    def setup(self):
        def decorator(*args, **kwargs):
            return lambda fn: fn

        def throw(message, *, title=None, exc=ValueError):
            raise exc(message)

        db = Row(get_value=self.get_value, count=self.count, sql=self.inventory.sql, exists=has_doctype)
        frappe = module("frappe", get_all=self.get_all, get_doc=self.get_doc,
                        get_cached_doc=self.get_doc, get_cached_value=self.get_value,
                        throw=throw, _=str, _dict=Row, whitelist=decorator, ValidationError=ValueError,
                        flags=Row(), session=Row(user="Desk"), db=db)
        frappe.__path__ = []
        frappe.utils = module(
            "frappe.utils", getdate=getdate, add_days=add_days, date_diff=date_diff,
            cint=lambda x: int(x or 0), flt=lambda x: float(x or 0),
            nowdate=lambda: self.today, today=lambda: self.today, formatdate=str,
            now_datetime=lambda: datetime.combine(getdate(self.today), datetime.min.time()),
        )

        # The fixture property uses a zero-tax localization, USD precision, no
        # overbooking allowance and ordinary rooms. These are input data seams.
        locale = Row(calculate_room_tax=lambda *args: Decimal(0), fnb_tax_rate=lambda prop: Decimal(0))
        module("kamra.localization", pack_for=lambda prop: locale, default_currency=lambda pack: "USD")
        module("kamra.settings", get_setting=lambda prop, key: self.property[key])
        module("kamra.group_blocks", block_hold_by_night=lambda *args, **kw: self.held,
               block_hold=lambda *args, **kw: max(self.held.values(), default=0))
        module("kamra.authz", require_perm=decorator)
        module("kamra.whatsapp", has_connection=lambda prop: False)
        module("kamra.deposit", ensure_deposit_for_reservation=lambda res: None)
        module("kamra.savings", log_action=lambda *args, **kwargs: None)
        module("frappe.model.document", Document=Document)
        sys.path.insert(0, str(UPSTREAM))
        reservation = importlib.import_module("kamra.kamra.doctype.reservation.reservation")
        reservation.rooms_out_of_sale = lambda room_type, nights: self.out_of_sale
        self.inventory.reservation_type = reservation.Reservation
        self.inventory_refused = reservation.InventoryRefused
        return frappe

    def get_doc(self, table, key):
        if table == "Reservation":
            return self.inventory.load(key)
        if table == "Room":
            row = self.inventory.db.execute("SELECT * FROM tabRoom WHERE name=?", (key,)).fetchone()
            return Row(row)
        slots = {"Room Type": self.room_type, "Property": self.property, "Rate Plan": self.plan}
        assert (table, key) in {("Room Type", ROOM_TYPE), ("Property", PROPERTY), ("Rate Plan", PLAN)}
        return slots[table]

    def get_value(self, table, key, fields, *, as_dict=False, for_update=False):
        row = self.get_doc(table, key)
        return Row({field: row.get(field) for field in fields}) if as_dict else row.get(fields)

    def count(self, table, filters):
        if table == "Room" and filters == {"room_type": ROOM_TYPE}:
            return self.capacity
        assert table == "Room" and filters == {"property": PROPERTY}
        return 0

    def get_all(self, table, filters, fields, order_by=None):
        if table in ("Holiday Package", "Hurdle Rate", "Long Stay Discount", "Rate Restriction"):
            return []
        source = (self.inventory.sql("SELECT * FROM tabReservation", {}, as_dict=True)
                  if table == "Reservation" else self.tables[table])
        rows = [row for row in source if all(
            self.matches(row.get(key), answer) for key, answer in filters.items()
        )]
        if order_by:
            sort_field, direction = order_by.split()
            rows.sort(key=lambda row: row[sort_field], reverse=direction == "desc")
        return [Row({key: row.get(key) for key in fields}) for row in rows]

    @staticmethod
    def matches(value, answer):
        if not isinstance(answer, tuple):
            return value == answer
        op, limit = answer
        if op == "in":
            return value in limit
        if op == "<=":
            return str(value) <= str(limit)
        if op == ">=":
            return str(value) >= str(limit)
        raise AssertionError(op)

    @staticmethod
    def season(night, modifier="Absolute", value="0.00", *, nonrefundable=False):
        return Row(property=PROPERTY, disabled=0, room_type=ROOM_TYPE,
                   name=night, season_name="Season for " + night, priority=1,
                   start_date=night, end_date=night, adjustment_type=modifier,
                   adjustment_value=value, non_refundable=nonrefundable, minimum_nights=1)


class Original:
    def __init__(self):
        self.storage = FrappeFixture()
        self.frappe = self.storage.setup()
        self.pricing = importlib.import_module("kamra.pricing")
        self.folios = importlib.import_module("kamra.folio")
        self.inventory_rules = importlib.import_module("kamra.siu.availability")
        self.api = extract("kamra.api", frappe=self.frappe, nowdate=self.frappe.utils.nowdate,
                           require_perm=sys.modules["kamra.authz"].require_perm, getdate=getdate,
                           agent_channel=lambda: None)
        self.requests = importlib.import_module("kamra.booking_requests")
        extract("kamra.ledger", Decimal=Decimal, ROUND_HALF_UP=ROUND_HALF_UP,
                home_digits=lambda prop: 2, home_currency=lambda prop: "USD", currency_digits=lambda code: 2)

    def inventory(self, case):
        store, positions = self.storage, case["roomNights"]
        store.capacity = case["roomCount"]
        store.out_of_sale = {p["night"]: store.capacity - p["capacity"] for p in positions}
        store.held = {p["night"]: p["groupHeld"] for p in positions}
        arrival, departure = case["arrival"], case["departure"]
        store.today = arrival
        store.tables["Season"] = []
        requests = store.inventory.seed(case, PROPERTY, ROOM_TYPE, ORIGINAL_STATUS)
        nights = self.inventory_rules._nights(arrival, departure)

        def remaining():
            return self.inventory_rules.unsold_by_night(PROPERTY, ROOM_TYPE, nights, allowance=False)

        left = remaining()
        sellable = self.inventory_rules.free_to_sell(PROPERTY, ROOM_TYPE, arrival, departure)
        try:
            with store.inventory.db:
                for name in requests:
                    result = self.requests.accept_booking_request(name)
                    assert result["reservation"] == name and result["status"] == "Confirmed", result
            accepted = True
        except store.inventory_refused:
            accepted = False
        return dict(sellable=sellable, accepted=accepted,
                    nights=[dict(night=night, left=before, free=after, committed=p["capacity"] - after)
                            for night, before, after, p in zip(nights, left, remaining(), positions, strict=True)])

    def pricing_case(self, case):
        store = self.storage
        store.property["round_bill_total"] = 0
        store.room_type = Row(base_occupancy=2, base_price=case["baseRate"])
        store.plan = Row(modifier_type=case["plan"].title(), modifier_value=case["planValue"])
        arrival = case["arrival"]
        store.tables["Season"] = [
            store.season(str(add_days(arrival, offset)), night["season"].title(), night["seasonValue"])
            for offset, night in enumerate(case["nights"]) if night["season"] != "NONE"
        ]
        quote = self.pricing.quote(
            PROPERTY, ROOM_TYPE, arrival, str(add_days(arrival, len(case["nights"]))),
            rate_plan=None if case["plan"] == "NONE" else PLAN,
            agreed_rate=Decimal(case["agreedRate"]),
        )
        return dict(nightCount=quote["nights"], roomTotal=quote["room_total"],
                    nights=[dict(night=row["date"], rate=row["rate"]) for row in quote["nightly"]])

    def cancellation(self, case):
        store = self.storage
        store.today = case["today"]
        store.property.update(free_cancel_days=case["freeDays"], cancellation_fee=BASIS[case["basis"]])
        arrival = case["arrival"]
        store.tables["Season"] = [store.season(arrival, nonrefundable=True)] if case["nonRefundable"] else []
        store.tables["Cancellation Tier"] = [
            Row(parent=PROPERTY, parenttype="Property", parentfield="cancellation_tiers",
                days_before=t["threshold"], charge_pct=t["percent"], label=str(t["threshold"]))
            for t in case["tiers"]
        ]
        terms = self.api._cancellation_terms(Row(
            property=PROPERTY, room_type=ROOM_TYPE, check_in_date=arrival,
            check_out_date=str(add_days(arrival, 2)), amount_before_tax=case["subtotal"],
            night_rates=[Row(stay_date=arrival, rate=case["firstNight"])],
        ))
        tier = terms["tier"]
        # Kamra computes a tier fee as round(float(amount) * float(pct) / 100.0, 2); a half-cent product such as
        # 1.13 * 50 / 100 = 0.565 is stored a hair below the tie in binary64, so it rounds down. exactFee is the
        # value of the same formula in exact decimal arithmetic, half-up to cents (the departure reference).
        exact = terms["estimated_fee"]
        if tier and tier["charge_pct"]:
            product = Decimal(str(case["subtotal"])) * Decimal(str(tier["charge_pct"])) / 100
            exact = product.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return dict(exactFee=str(exact), daysBefore=terms["days_before_arrival"], insideWindow=terms["inside_window"],
                    appliedBasis="PERCENT" if tier else case["basis"], hasTier=bool(tier),
                    tierDays=tier["days_before"] if tier else 0, chargePercent=tier["charge_pct"] if tier else 0,
                    fee=terms["estimated_fee"])

    def folio(self, case):
        self.storage.property["round_bill_total"] = int(case["roundTotal"])
        folio = Row(
            property=PROPERTY, status="Closed" if case["closed"] else "Open",
            rounding_adjustment=case["savedAdjustment"],
        )
        # Frappe documents expose stored scalar fields as attributes and update
        # their own fields when the original writes calculated totals.
        folio.charges = [Row(amount=c["amount"], gst_rate=c["taxRate"]) for c in case["charges"]]
        folio.payments = [Row(p) for p in case["payments"]]
        self.folios._recalculate(folio)
        return dict(
            chargesTotal=folio.charges_total, taxTotal=folio.tax_total,
            adjustment=folio.rounding_adjustment, grandTotal=folio.grand_total,
            paymentsTotal=folio.payments_total, balance=folio.balance,
            charges=[dict(tax=c.gst_amount, total=c.total) for c in folio.charges],
        )

    def run(self, unit, case):
        fn = self.pricing_case if unit == "pricing" else getattr(self, unit)
        return fn(case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit", choices=UNITS)
    args = parser.parse_args()
    oracle = Original()
    for line in sys.stdin:
        print(json.dumps(oracle.run(args.unit, json.loads(line)), separators=(",", ":")))

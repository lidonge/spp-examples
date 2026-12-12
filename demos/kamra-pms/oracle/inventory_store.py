"""Single-connection Frappe storage for the pinned request-to-book transaction."""

import re
import sqlite3


class Document(dict):
    """Persist the inventory fields between the original validate and on_update hooks."""

    def __getattr__(self, field):
        return self.get(field)

    __setattr__ = dict.__setitem__

    def is_new(self):
        return False

    def get_doc_before_save(self):
        return self.before_save

    def save(self, *, ignore_permissions):
        self.validate()
        self.store.db.execute(
            "UPDATE tabReservation SET status=:status, room=:room WHERE name=:name", self)
        self.on_update()


class InventoryStore:
    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE tabReservation(name PRIMARY KEY, property, room_type, room,
                                        check_in_date, check_out_date, status);
            CREATE TABLE tabRoom(name PRIMARY KEY, property, room_type, room_number, housekeeping_status);
            CREATE TABLE `tabRoom Type`(name PRIMARY KEY, room_category);
            CREATE TABLE `tabRoom Block`(room, block_status, from_date, to_date);
        """)

    def sql(self, query, params, *, as_dict=False):
        # Only dialect changes: SQLite holds the write transaction on this connection.
        query = re.sub(r"%\((\w+)\)s", r":\1", query)
        query = re.sub(r"DATE_ADD\(([^,]+), INTERVAL 1 DAY\)", r"date(\1, '+1 day')", query)
        query = query.replace("GREATEST(", "max(").replace("FOR UPDATE", "")
        rows = self.db.execute(query, params)
        return [dict(row) if as_dict else tuple(row) for row in rows]

    def load(self, name):
        row = self.db.execute("SELECT * FROM tabReservation WHERE name=?", (name,)).fetchone()
        fields = dict(row)
        fields.update(source="OTA", adults=1, night_rates=[], flags={},
                      is_day_use=row["check_in_date"] == row["check_out_date"])
        return self.reservation_type(fields, store=self, before_save=Document(fields))

    def seed(self, case, prop, room_type, statuses):
        stay, positions = case["stay"], case["roomNights"]
        # physicalFree is the physical room-list count already net of group holds.
        hold = max(p["groupHeld"] for p in positions)
        candidates = min(case["roomCount"], stay["physicalFree"] + hold)
        self.db.execute("DELETE FROM tabRoom")
        self.db.execute("DELETE FROM tabReservation")
        self.db.execute("INSERT OR IGNORE INTO `tabRoom Type` VALUES (?, 'Room')", (room_type,))
        self.db.executemany("INSERT INTO tabRoom VALUES (?, ?, ?, ?, 'Clean')",
                            [(f"Room-{i}", prop, room_type, i) for i in range(candidates)])
        requests = [f"Request-{i}" for i in range(stay["requested"])]
        rows = [(f"Existing-{i}", prop, room_type, None, b["arrival"], b["departure"], statuses[b["status"]])
                for i, b in enumerate(stay["existing"])]
        rows.extend((name, prop, room_type, None, case["arrival"], case["departure"], "Requested")
                    for name in requests)
        self.db.executemany("INSERT INTO tabReservation VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
        self.db.commit()
        return requests

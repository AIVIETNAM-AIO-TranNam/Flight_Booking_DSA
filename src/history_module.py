import csv
import os
import json
from src.models import SinglyLinkedList, HashTable

FIELDS = ["username", "flight_id", "ticket_code", "class"]

class HistoryAndManagementModule:
    def __init__(self, filepath="data/bookings.csv"):
        self.filepath = filepath
        self.history_list = SinglyLinkedList()
        self.tickets_map = HashTable()   
        self._load_from_file()

    def _load_from_file(self):
        if not os.path.exists(self.filepath):
            return

        with open(self.filepath, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row:
                    continue
                try:
                    ticket_codes = json.loads(row["ticket_code"])
                except (json.JSONDecodeError, KeyError) as error:
                    raise ValueError(
                        f"Invalid ticket code data in {self.filepath}: {error}"
                    ) from error

                self._add_record({
                    "username": row["username"],
                    "flight_id": row["flight_id"],
                    "ticket_code": ticket_codes,
                    "class": row["class"],
                })

    def _add_record(self, record):
        self.history_list.append(record)

        ticket_codes = record["ticket_code"]
        if not isinstance(ticket_codes, dict) or len(ticket_codes) != 1:
            raise ValueError("Each booking must contain exactly one ticket code.")

        code = next(iter(ticket_codes.values()))
        self.tickets_map.insert(code, record)

    def add_booking_to_history(
        self, username, flight_id, ticket_code, ticket_class
    ):
        self._add_record({
            "username": username,
            "flight_id": flight_id,
            "ticket_code": ticket_code,
            "class": ticket_class,
        })
        self._save_to_file()

    def view_user_bookings(self, username):
        bookings = []
        curr = self.history_list.head
        while curr:
            record = curr.data
            if record["username"] == username:
                code = next(iter(record["ticket_code"].values()))
                bookings.append(
                    f"{code} | {record['flight_id']} | {record['class']}"
                )
            curr = curr.next
        return bookings

    def _save_to_file(self):
        with open(self.filepath, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            curr = self.history_list.head
            while curr:
                record = curr.data
                writer.writerow({
                    **record,
                    "ticket_code": json.dumps(
                        record["ticket_code"], separators=(",", ":")
                    ),
                })
                curr = curr.next

    def cancel_ticket(self, username, ticket_code):
        target = self.tickets_map.get(ticket_code)
        if target is None or target["username"] != username:
            return False, "Ticket not found.", None

        self.tickets_map.delete(ticket_code)

        kept = []
        curr = self.history_list.head
        while curr:
            if curr.data is not target:
                kept.append(curr.data)
            curr = curr.next

        self.history_list = SinglyLinkedList()
        for record in kept:
            self.history_list.append(record)

        self._save_to_file()
        return True, f"Ticket cancelled {ticket_code}.", (
            target["flight_id"], target["class"]
        )
    
    def count_tickets_by_class(self, flight_id):
        counts = {
            "promotional": 0,
            "economy": 0,
            "flexible": 0,
            "business": 0,
        }

        curr = self.history_list.head
        while curr:
            record = curr.data
            if record["flight_id"] == flight_id:
                ticket_class = record["class"]
                if ticket_class not in counts:
                    raise ValueError(f"Unknown ticket class: {ticket_class}")
                counts[ticket_class] += 1
            curr = curr.next

        return counts


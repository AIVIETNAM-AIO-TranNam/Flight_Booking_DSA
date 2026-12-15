import csv
import os
from src.models import SinglyLinkedList, HashTable


class HistoryAndManagementModule:
    def __init__(self, filepath="data/bookings.csv"):
        self.filepath = filepath
        self.history_list = SinglyLinkedList()
        self.tickets_map = HashTable()   
        self._load_from_file()

    def _add_record(self, record):
        self.history_list.append(record)
        code = record["ticket"].split(" | ")[0].strip()
        self.tickets_map.insert(code, record)

    def _load_from_file(self):
        try:
            with open(self.filepath, "r", encoding="utf-8", newline="") as f:
                for row in csv.reader(f):
                    if len(row) == 2 and row != ["username", "ticket"]:
                        self._add_record({"username": row[0], "ticket": row[1]})
        except FileNotFoundError:
            pass

    def add_booking_to_history(self, username, ticket_info):
        self._add_record({"username": username, "ticket": ticket_info})

        file_exists = os.path.exists(self.filepath) and os.path.getsize(self.filepath) > 0
        with open(self.filepath, "a", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["username", "ticket"])
            writer.writerow([username, ticket_info])

    def view_user_bookings(self, username):
        user_bookings = []
        curr = self.history_list.head
        while curr:
            if curr.data["username"] == username:
                user_bookings.append(curr.data["ticket"])
            curr = curr.next
        return user_bookings

    def _save_to_file(self):
        with open(self.filepath, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["username", "ticket"])
            curr = self.history_list.head
            while curr:
                writer.writerow([curr.data["username"], curr.data["ticket"]])
                curr = curr.next

    def cancel_ticket(self, username, ticket_code):
        
        target = self.tickets_map.get(ticket_code)
        if target is None or target["username"] != username:
            return False, "Ticket not found.", None

        self.tickets_map.delete(ticket_code)

        kept, curr = [], self.history_list.head
        while curr:
            if curr.data is not target:
                kept.append(curr.data)
            curr = curr.next
        self.history_list = SinglyLinkedList()
        for rec in kept:
            self.history_list.append(rec)
        self._save_to_file()

        p = [x.strip() for x in target["ticket"].split(" | ")]
        return True, f"Ticket cancelled {ticket_code}.", (p[1], p[2])

    def is_seat_taken(self, flight_id, seat):
        curr = self.history_list.head
        while curr:
            p = [x.strip() for x in curr.data["ticket"].split(" | ")]
            if len(p) == 6 and p[1] == flight_id and p[3].lower() == f"seat {seat}".lower():
                return True
            curr = curr.next
        return False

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

    def _add_record(self, record):
        self.history_list.append(record)

        ticket_codes = record["ticket_code"]
        if not isinstance(ticket_codes, dict) or len(ticket_codes) != 1:
            raise ValueError("Each booking must contain exactly one ticket code.")

        code = next(iter(ticket_codes.values()))
        self.tickets_map.insert(code, record)

    def load_flights_from_file(self, filepath=None, history_mgr=None):
        target_path = filepath or self.filepath

        with open(target_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)

            for row in reader:
                if not row or row[0] == "flight_id":
                    continue
                if len(row) != 7:
                    raise ValueError(
                        f"Unexpected flight row with {len(row)} columns: {row}"
                    )

                flight_id = row[0]
                base_price = float(row[4])
                total_seats = int(row[6])

                # Tạo sức chứa gốc của từng hạng từ tổng số ghế.
                seat_classes = self._build_seat_classes(total_seats, base_price)

                if history_mgr is not None:
                    sold_by_class = history_mgr.count_tickets_by_class(flight_id)

                    for ticket_class, sold in sold_by_class.items():
                        remaining = seat_classes[ticket_class]["seats"] - sold
                        if remaining < 0:
                            raise ValueError(
                                f"Booking history exceeds {ticket_class} capacity "
                                f"for flight {flight_id}."
                            )
                        seat_classes[ticket_class]["seats"] = remaining

                    available_seats = sum(
                        details["seats"] for details in seat_classes.values()
                    )
                else:
                    # Giữ cách tải hiện có cho nơi gọi không truyền lịch sử.
                    available_seats = int(row[5])
                    seat_classes = self._build_seat_classes(
                        available_seats, base_price
                    )

                flight = {
                    "flight_id": flight_id,
                    "origin_id": int(row[1]),
                    "destination_id": int(row[2]),
                    "flight_time": int(row[3]),
                    "price": base_price,
                    "total_seats": total_seats,
                    "available_seats": available_seats,
                    "seat_classes": seat_classes,
                }
                self.flights_list.append(flight)
                self.flights_map.insert(flight_id, flight)
                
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


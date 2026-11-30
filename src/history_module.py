import csv
from src.models import SinglyLinkedList

class HistoryAndManagementModule:
    def __init__(self):
        self.history_list = SinglyLinkedList()
        self._load_from_file()

    def _load_from_file(self):
        try:
            with open("data/bookings.csv", "r", encoding="utf-8", newline="") as f:
                for row in csv.reader(f):
                    if len(row) == 2 and row != ["username", "ticket"]:
                        self.history_list.append({"username": row[0], "ticket": row[1]})
        except FileNotFoundError:
            pass

    def add_booking_to_history(self, username, ticket_info):
        record = {"username": username, "ticket": ticket_info}
        self.history_list.append(record)
        try:
            with open("data/bookings.csv", "r", encoding="utf-8", newline="") as f:
                reader = csv.reader(f)
                for row in reader:
                    if not row:
                        continue
                    if row == ["username", "ticket"]:
                        continue
                    if len(row) == 2:
                        booking = {
                            "username": row[0],
                            "ticket": row[1]
                        }
                        self.history_list.append(booking)
        except FileNotFoundError:
            pass

    def view_user_bookings(self, username):
    
        user_bookings = []
        curr = self.history_list.head
        while curr:
            if curr.data["username"] == username:
                user_bookings.append(curr.data["ticket"])
            curr = curr.next
        return user_bookings

    def _save_to_file(self):
        with open("data/bookings.csv", "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["username", "ticket"])
            curr = self.history_list.head
            while curr:
                writer.writerow([curr.data["username"], curr.data["ticket"]])
                curr = curr.next
    
    def cancel_ticket(self, username, ticket_code):
        """Hủy vé. Trả về (thành công, thông báo, (flight_id, hạng) hoặc None)."""
        kept, target, curr = [], None, self.history_list.head
        while curr:
            rec = curr.data
            if (target is None and rec["username"] == username
                    and rec["ticket"].split(" | ")[0].strip() == ticket_code):
                target = rec
            else:
                kept.append(rec)
            curr = curr.next

        if target is None:
            return False, "Ticket not found.", None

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
            
            if p[1] == flight_id and p[3].lower() == f"seat {seat}".lower():
                return True
            curr = curr.next
        return False



    
from src.models import Queue, PriorityQueue


class BookingEngineModule:
    PRIORITY_MAP = {
        "promotional": 10,
        "economy": 20,
        "flexible": 30,
        "business": 40
    }

    def __init__(self):
        self.booking_queue = Queue()
        self.waitlist_pq = PriorityQueue()
        self._waitlist_seq = 0

    def find_shortages(self, flight, request):
        seat_classes = flight["seat_classes"]
        return {
            cls: seat_classes[cls]["seats"]
            for cls, qty in request.items()
            if qty > seat_classes[cls]["seats"]
        }

    def change_class(self, request, old_cls, new_cls, amount):
        new_request = dict(request)
        new_request[old_cls] -= amount
        if new_request[old_cls] == 0:
            del new_request[old_cls]
        new_request[new_cls] = new_request.get(new_cls, 0) + amount
        return new_request

    def confirm_booking(self, flight_manager, flight_id, request):
        flight = flight_manager.get_flight_by_id(flight_id)
        if not flight or self.find_shortages(flight, request):
            return None
        total = 0
        for cls, qty in request.items():
            for _ in range(qty):
                total += flight_manager.book_seat_by_class(flight_id, cls)[1]
        return total

    def select_seat(self, flight_id, seat_number, username, ticket_class="economy", trip_type="one-way"):
        booking_request = {
            "flight_id": flight_id,
            "seat_number": seat_number,
            "username": username,
            "ticket_class": ticket_class.lower(),
            "trip_type": trip_type,
            "status": "Pending"
        }
        self.booking_queue.enqueue(booking_request)
        return booking_request

    def select_round_trip(self, out_flight_id, out_seat, in_flight_id, in_seat, username, ticket_class="economy"):
        req_out = self.select_seat(out_flight_id, out_seat, username, ticket_class, trip_type="round-trip-outbound")
        req_in = self.select_seat(in_flight_id, in_seat, username, ticket_class, trip_type="round-trip-inbound")
        return req_out, req_in

    def add_to_waitlist(self, username, flight_id, ticket_class, quantity):
        t_class = ticket_class.strip().lower()
        base_score = self.PRIORITY_MAP.get(t_class, 10)
        self._waitlist_seq += 1
        priority_key = (base_score, -self._waitlist_seq)
        self.waitlist_pq.enqueue_with_priority(
            {
                "username": username,
                "flight_id": flight_id,
                "ticket_class": t_class,
                "quantity": quantity,
                "priority_score": base_score
            },
            priority_key
        )

    def promote_from_waitlist(self, flight_id):
        temp = []
        promoted = None
        while self.waitlist_pq.heap:
            prio, item = self.waitlist_pq.heap[0]
            self.waitlist_pq.dequeue_highest_priority()
            if promoted is None and item["flight_id"] == flight_id:
                promoted = item
            else:
                temp.append((prio, item))
        for prio, item in temp:
            self.waitlist_pq.enqueue_with_priority(item, prio)
        return promoted

    def process_booking_queue(self):
        processed = []
        while not self.booking_queue.is_empty():
            req = self.booking_queue.dequeue()
            req["status"] = "Confirmed"
            processed.append(req)
        return processed
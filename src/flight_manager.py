import csv
from src.models import SinglyLinkedList, HashTable, Trie

class FlightManagementModule:
    TICKET_MULTIPLIERS = {
        "promotional": 0.8,     #weight of each ticket type in comparision with base price
        "economy": 1.0,
        "flexible": 1.3,
        "business": 2.0
    }

    def __init__(self, filepath="data/flights.csv", airports_filepath="data/airports.csv"):
        self.flights_list = SinglyLinkedList()
        self.airport_ids = HashTable()
        self.airports_map = HashTable()
        self.flights_map = HashTable()   
        self.airport_trie = Trie()
        self.filepath = filepath
        self.airports_filepath = airports_filepath

    def load_airports_from_file(self, filepath=None):
        target_path = filepath or self.airports_filepath
        try:
            with open(target_path, "r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    code = row["airport_code"].strip().upper()
                    airport_id = int(row["airport_id"])

                    self.airports_map.insert(code, row["airport_name"].strip())
                    self.airport_ids.insert(code, airport_id)
                    self.airport_trie.insert(code)
        except FileNotFoundError:
            pass

    def suggest_airports(self, prefix):
            return self.airport_trie.suggest(prefix)

    def get_airport_name(self, code):
        full_name = self.airports_map.get(code.upper())
        return f"{code} ({full_name})" if full_name else code

    def _build_seat_classes(self, total_avail, base_price):
        promo = int(total_avail * 0.2)
        econ = int(total_avail * 0.4)
        flex = int(total_avail * 0.25)
        biz = total_avail - (promo + econ + flex)
        return {
            "promotional": {"seats": promo, "price": round(base_price * 0.8, 2)},
            "economy": {"seats": econ, "price": round(base_price * 1.0, 2)},
            "flexible": {"seats": flex, "price": round(base_price * 1.3, 2)},
            "business": {"seats": biz, "price": round(base_price * 2.0, 2)},
        }

    def load_flights_from_file(self, filepath=None, history_mgr=None):
        target_path = filepath or self.filepath
        with open(target_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            for row in reader:
                if not row or row[0] == "flight_id":
                    continue
                if not len(row) == 7:
                    raise ValueError(
                        f"Unexpected flight row with {len(row)} columns: {row}"
                    )

                base_price = float(row[4])
                avail_seats = int(row[5])
                total_seats = int(row[6])
                seat_classes = self._build_seat_classes(total_seats, base_price)

                if history_mgr is not None:
                    sold_by_class = history_mgr.count_tickets_by_class(row[0])
                    for ticket_class, sold in sold_by_class.items():
                        remaining = seat_classes[ticket_class]["seats"] - sold
                        if remaining < 0:
                            raise ValueError(
                                f"Booking history exceeds {ticket_class} capacity "
                                f"for flight {row[0]}."
                            )
                        seat_classes[ticket_class]["seats"] = remaining
                    avail_seats = sum(
                        details["seats"] for details in seat_classes.values()
                    )

                flight = {
                    "flight_id": row[0],
                    "origin_id": int(row[1]),
                    "destination_id": int(row[2]),
                    "flight_time": int(row[3]),
                    "price": base_price,
                    "total_seats": total_seats,
                    "available_seats": avail_seats,
                    "seat_classes": seat_classes
                }
                self.flights_list.append(flight)
                self.flights_map.insert(flight["flight_id"], flight)

    def search_flights(self, origin_code, destination_code):
        origin_id = self.airport_ids.get(origin_code.strip().upper())
        destination_id = self.airport_ids.get(destination_code.strip().upper())

        if origin_id is None or destination_id is None:
            raise ValueError(f"Unknown airport: {origin_code} or {destination_code}")

        results = []
        curr = self.flights_list.head
        while curr:
            flight= curr.data
            if (flight["origin_id"] == origin_id and flight["destination_id"] == destination_id):
                results.append(flight)
            curr = curr.next
        return results

    def search_round_trip(self, origin_code, destination_code, network):
        origin_id = self.airport_ids.get(origin_code.strip().upper())
        destination_id = self.airport_ids.get(destination_code.strip().upper())

        if origin_id is None or destination_id is None:
            raise ValueError(
                f"Unknown airport: {origin_code} or {destination_code}"
            )

        results = {}

        for criterion in ("cost", "duration", "segments"):
            results[criterion] = {
                "outbound": network.find_route(
                    origin_id, destination_id, criterion
                ),
                "inbound": network.find_route(
                    destination_id, origin_id, criterion
                ),
            }

        return results

    def get_flight_by_id(self, flight_id):
        return self.flights_map.get(flight_id)

    def book_seat_by_class(self, flight_id, ticket_class):
        flight = self.get_flight_by_id(flight_id)
        t_class = ticket_class.lower()
        if not flight or t_class not in flight["seat_classes"]:
            return False, 0.0
        if flight["seat_classes"][t_class]["seats"] <= 0:
            return False, flight["seat_classes"][t_class]["price"]

        flight["seat_classes"][t_class]["seats"] -= 1
        flight["available_seats"] -= 1
        return True, flight["seat_classes"][t_class]["price"]

    def sort_flights_by_price(self, flights):
        if len(flights) <= 1:
            return flights
        mid = len(flights) // 2
        left = self.sort_flights_by_price(flights[:mid])
        right = self.sort_flights_by_price(flights[mid:])
        return self._merge_price(left, right)

    def _merge_price(self, left, right):
        sorted_list = []
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i]["price"] <= right[j]["price"]:
                sorted_list.append(left[i])
                i += 1
            else:
                sorted_list.append(right[j])
                j += 1
        sorted_list.extend(left[i:])
        sorted_list.extend(right[j:])
        return sorted_list

    def release_seat_by_class(self, flight_id, ticket_class):
            flight = self.get_flight_by_id(flight_id)
            if flight and ticket_class in flight["seat_classes"]:
                flight["seat_classes"][ticket_class]["seats"] += 1
                flight["available_seats"] += 1
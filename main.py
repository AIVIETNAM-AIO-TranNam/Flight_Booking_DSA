import sys

from src.user_manager import UserManagerModule
from src.flight_manager import FlightManagementModule
from src.booking_engine import BookingEngineModule
from src.payment_module import PaymentAndTicketModule
from src.history_module import HistoryAndManagementModule
from src.airport_network import AirportNetworkModule

CLASSES = ("promotional", "economy", "flexible", "business")

def main():
    user_mgr = UserManagerModule()
    flight_mgr = FlightManagementModule()
    booking_eng = BookingEngineModule()
    payment_mod = PaymentAndTicketModule()
    history_mgr = HistoryAndManagementModule()

    user_mgr.load_users_from_file()
    flight_mgr.load_airports_from_file()
    flight_mgr.load_flights_from_file(history_mgr=history_mgr)
    network = AirportNetworkModule(len(flight_mgr.airport_ids))
    network.build(flight_mgr.flights_list.head)

    print("=== FLIGHT TICKET BOOKING SYSTEM (TERMINAL CLI) ===")

    notifications = {}

    while True:
        print("\n1. Register\n2. Login\n3. Exit")
        choice = input("Select option: ")
        
        if choice == "1":
            u = input("Username: ")
            p = input("Password: ")
            success, msg = user_mgr.register_user(u, p) #msg : message
            print(msg)
        elif choice == "2":
            while True:
                u = input("Username: ").strip()
                if not u:
                    print("Login cancelled.")
                    break
                p = input("Password: ")
                success, msg = user_mgr.authenticate_user(u, p)
                print(msg)
                if success:
                    username = user_mgr.current_user["username"]
                    show_notifications(notifications, username)
                    user_menu(user_mgr, flight_mgr, booking_eng, payment_mod, history_mgr, network, notifications)
                    break
                retry = input("Try again? Press y (if Yes) or n (if No): ").strip().lower()
                if retry != "y":
                  break
        
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid option!")
def display_flight_details(flights, flight_mgr):
    for f in flights:
        sc = f["seat_classes"]
        print(
        f"ID: {f['flight_id']} | "
        f"Origin ID: {f['origin_id']} -> Destination ID: {f['destination_id']} | "
        f"Flight time: {f['flight_time']} hour(s)"
        )
        print(
            f"   Classes -> Promotional: {sc['promotional']['seats']} (${sc['promotional']['price']}) | "
            f"Economy: {sc['economy']['seats']} (${sc['economy']['price']}) | "
            f"Flexible: {sc['flexible']['seats']} (${sc['flexible']['price']}) | "
            f"Business: {sc['business']['seats']} (${sc['business']['price']})"
        )
def ask_quantity(cls):
    while True:
        s = input(f"Number of {cls} tickets (0 to skip): ").strip()
        if s.isdigit():
            return int(s)
        print("Please enter a whole number >= 0.")

def ask_request():
    request = {cls: ask_quantity(cls) for cls in CLASSES}
    return {cls: qty for cls, qty in request.items() if qty > 0}

def resolve_shortages(booking_eng, flight, request, username):
    
    shortages = booking_eng.find_shortages(flight, request)
    while shortages:
        for cls, left in shortages.items():
            print(f"Not enough {cls} seats: you want {request[cls]}, only {left} left.")
        choice = input("1. Change ticket class | 2. Cancel booking | 3. Join waitlist: ").strip()
        if choice == "2":
            print("Booking cancelled.")
            return None
        if choice == "3":
            for cls in shortages:
                booking_eng.add_to_waitlist(username, flight["flight_id"], cls, request[cls])
            print("Added to the priority waitlist. This booking was not completed.")
            return None
        if choice != "1":
            print("Invalid option!")
            continue
        old = next(iter(shortages))
        excess = request[old] - shortages[old]
        new = input(f"Move {excess} extra {old} ticket(s) to which class? ").strip().lower()
        if new not in CLASSES or new == old:
            print("Invalid class!")
            continue
        request = booking_eng.change_class(request, old, new, excess)
        shortages = booking_eng.find_shortages(flight, request)
    return request

def issue_tickets(
    booking_eng, payment_mod, history_mgr,
    username, flight, request, leg="one-way"
    ):
    flight_id = flight["flight_id"]

    for ticket_class, quantity in request.items():
        for _ in range(quantity):
            booking_eng.select_ticket (
                flight_id, username, ticket_class, trip_type=leg
            )

    for booking in booking_eng.process_booking_queue():
        ticket_class = booking["ticket_class"]
        price = flight["seat_classes"][ticket_class]["price"]
        success, code = payment_mod.process_payment(booking, price)

        if not success:
            raise RuntimeError(f"Payment failed: {code}")

        history_mgr.add_booking_to_history(
            username,
            flight_id,
            {ticket_class: code},
            ticket_class,
        )
        print(f"Ticket Code: {code} | {flight_id} | {ticket_class}")
def ask_airport(label, flight_mgr):
    while True:
        text = input(f"{label} (Enter a keyword to search for related airports): ").strip().upper()
        if not text:
            return text
        matches = flight_mgr.suggest_airports(text)
        if text in matches:
            return text
        if matches:
            print("Matching airports:", ", ".join(matches))
        else:
            print("Airport not found.")

def add_notification(notifications, username, message):
    notifications.setdefault(username, []).append(message)

def show_notifications(notifications, username):
    messages = notifications.pop(username, [])

    if messages:
        print("\n--- Notifications ---")
        for message in messages:
            print(f"- {message}")

def user_menu(user_mgr, flight_mgr, booking_eng, payment_mod, history_mgr, network, notifications):
    while True:
        print(f"\n--- USER MENU ({user_mgr.current_user['username']}) ---")
        print("1. Find Route (Cost/Time/Segments)")
        print("2. Search Round-Trip Options (Any Date)")
        print("3. Book One-Way Route (Direct or Connecting)")
        print("4. Book Flight (Round-Trip)")
        print("5. View My Bookings")
        print("6. Cancel Ticket")
        print("7. Logout")
        choice = input("Select option: ").strip()

        if choice == "1":
            origin_code = ask_airport("Origin", flight_mgr)
            destination_code = ask_airport("Destination", flight_mgr)

            origin_id = flight_mgr.airport_ids.get(origin_code)
            destination_id = flight_mgr.airport_ids.get(destination_code)

            if origin_id is None or destination_id is None:
                print("Airport not found.")
                continue

            route_options = [
                ("Cheapest route", "cost", "VND"),
                ("Fastest route", "duration", "hours"),
                ("Fewest segments", "segments", "segments"),
            ]

            for title, criterion, unit in route_options:
                result = network.find_route(origin_id, destination_id, criterion)

                print(f"\n--- {title} ---")
                if result is None:
                    print("No route found.")
                    continue

                for flight in result["flights"]:
                    print(
                        f"{flight['flight_id']}: "
                        f"{flight['origin_id']} -> {flight['destination_id']} | "
                        f"{flight['price']} VND | {flight['flight_time']} hours"
                    )

                print(f"Total: {result['total']} {unit}")

        elif choice == "2":
            orig = ask_airport("Origin_code", flight_mgr)
            dest = ask_airport("Destination_code", flight_mgr)
            try:
                results = flight_mgr.search_round_trip(orig, dest, network)
            except ValueError as error:
                print(error)
                continue

            labels = {
                "cost": ("Cheapest", "VND"),
                "duration": ("Fastest", "hours"),
                "segments": ("Fewest segments", "segments"),
            }

            for criterion, (label, unit) in labels.items():
                print(f"\n=== {label} round trip ===")

                for direction in ("outbound", "inbound"):
                    result = results[criterion][direction]
                    print(f"\n--- {direction.title()} ---")

                    if result is None:
                        print("No route found.")
                        continue

                    display_flight_details(result["flights"], flight_mgr)
                    print(f"Total {criterion}: {result['total']} {unit}")

        elif choice == "3":
            origin_code = ask_airport("Origin", flight_mgr)
            destination_code = ask_airport("Destination", flight_mgr)

            origin_id = flight_mgr.airport_ids.get(origin_code)
            destination_id = flight_mgr.airport_ids.get(destination_code)

            if origin_id is None or destination_id is None:
                print("Airport not found.")
                continue

            criteria = {
                "1": "cost",
                "2": "duration",
                "3": "segments",
            }
            criterion_choice = input(
                "Choose route: 1. Cheapest  2. Fastest  3. Fewest segments: "
            ).strip()
            criterion = criteria.get(criterion_choice)

            if criterion is None:
                print("Invalid criterion.")
                continue

            route = network.find_route(origin_id, destination_id, criterion)
            if route is None:
                print("No route found.")
                continue

            route_flights = route["flights"]
            if not route_flights:
                print("Origin and destination are the same.")
                continue

            print(f"\n {criterion} Route:")
            display_flight_details(route_flights, flight_mgr)
            print(f"Route total by {criterion}: {route['total']}")

            username = user_mgr.current_user["username"]
            request = ask_request()
            if not request:
                print("No tickets selected.")
                continue

            # Chuẩn bị yêu cầu và chọn ghế cho từng chặng trước khi xác nhận.
            requests_by_flight = {}
            preparation_failed = False

            for flight in route_flights:
                print(f"\nPreparing flight {flight['flight_id']}")
                leg_request = resolve_shortages(
                    booking_eng, flight, request.copy(), username
                )
                if leg_request is None: # yêu cầu đặt vé cho một chặng cụ thể
                    preparation_failed = True
                    break

                requests_by_flight[flight["flight_id"]] = leg_request

            if preparation_failed:
                continue

            # Xác nhận từng chặng. Nếu một chặng thất bại, trả lại ghế đã giữ ở chặng trước.
            confirmed = []
            booking_total = 0
            booking_failed = False

            for flight in route_flights:
                flight_id = flight["flight_id"]
                leg_request = requests_by_flight[flight_id]

                #tổng số vé đặt ở từng chuyến (từng chặng)
                leg_total = booking_eng.confirm_booking(
                    flight_mgr, flight_id, leg_request
                )
                if leg_total is None:
                    for confirmed_flight, confirmed_request in confirmed:
                        confirmed_id = confirmed_flight["flight_id"]
                        for ticket_class, quantity in confirmed_request.items():
                            for _ in range(quantity):
                                flight_mgr.release_seat_by_class(
                                    confirmed_id, ticket_class
                                )

                    print("Booking failed: seats are no longer available.")
                    booking_failed = True
                    break

                confirmed.append((flight, leg_request))
                #tổng số vé đặt tổng cộng trên cả quãng đường (1 hoặc nhiều chặng bay)
                booking_total += leg_total

            if booking_failed:
                continue

            # Chỉ xuất vé sau khi tất cả các chặng đã được xác nhận.
            for flight in route_flights:
                flight_id = flight["flight_id"]
                issue_tickets(
                    booking_eng,
                    payment_mod,
                    history_mgr,
                    username,
                    flight,
                    requests_by_flight[flight_id],
                    leg="connecting",
                )

            print(f"Connecting-route booking successful! Total: ${booking_total}")
        elif choice == "4":
            origin_code = ask_airport("Origin", flight_mgr)
            destination_code = ask_airport("Destination", flight_mgr)

            if origin_code == destination_code:
                print("Origin and destination must be different.")
                continue

            criteria = {"1": "cost", "2": "duration", "3": "segments"}
            criterion_choice = input(
                "Choose route: 1. Cheapest  2. Fastest  3. Fewest segments: "
            ).strip()
            criterion = criteria.get(criterion_choice)

            if criterion is None:
                print("Invalid criterion.")
                continue

            try:
                results = flight_mgr.search_round_trip(
                    origin_code, destination_code, network
                )
            except ValueError as error:
                print(error)
                continue

            outbound = results[criterion]["outbound"]
            inbound = results[criterion]["inbound"]

            if outbound is None or inbound is None:
                print("No complete round-trip route found.")
                continue

            route_plan = [
                ("round-trip-outbound", outbound["flights"]),
                ("round-trip-inbound", inbound["flights"]),
            ]

            for leg, flights in route_plan:
                print(f"\n--- {leg} ---")
                display_flight_details(flights, flight_mgr)

            username = user_mgr.current_user["username"]
            request = ask_request()
            if not request:
                print("No tickets selected.")
                continue

            prepared = []
            preparation_failed = False

            # Chuẩn bị yêu cầu và chọn ghế cho từng chặng của cả hai chiều.
            for leg, flights in route_plan:
                for flight in flights:
                    print(f"\nPreparing {leg}: {flight['flight_id']}")
                    leg_request = resolve_shortages(
                        booking_eng, flight, request.copy(), username
                    )
                    if leg_request is None:
                        preparation_failed = True
                        break

                    prepared.append({
                        "leg": leg,
                        "flight": flight,
                        "request": leg_request,
                    })

                if preparation_failed:
                    break

            if preparation_failed:
                continue

            confirmed = []
            booking_total = 0
            booking_failed = False

            for item in prepared:
                flight = item["flight"]
                flight_id = flight["flight_id"]
                leg_total = booking_eng.confirm_booking(
                    flight_mgr, flight_id, item["request"]
                )

                if leg_total is None:
                    for confirmed_item in confirmed:
                        confirmed_id = confirmed_item["flight"]["flight_id"]
                        for ticket_class, quantity in confirmed_item["request"].items():
                            for _ in range(quantity):
                                flight_mgr.release_seat_by_class(
                                    confirmed_id, ticket_class
                                )

                    print("Booking failed: seats are no longer available.")
                    booking_failed = True
                    break

                confirmed.append(item)
                booking_total += leg_total

            if booking_failed:
                continue

            for item in prepared:
                issue_tickets(
                    booking_eng,
                    payment_mod,
                    history_mgr,
                    username,
                    item["flight"],
                    item["request"],
                    leg=item["leg"],
                )

            print(
                "Round-trip booking successful! "
                f"Total paid: ${round(booking_total, 2)}"
            )
        elif choice == "5":
            bookings = history_mgr.view_user_bookings(user_mgr.current_user["username"])
            print("My Bookings:")
            for b in bookings:
                print("  -", b)
            if not bookings:
                print("No flights found")

            
        elif choice == "6":
            username = user_mgr.current_user["username"]
            bookings = history_mgr.view_user_bookings(username)
            if not bookings:
                print("No tickets yet.")
                continue
            print("My Bookings:")
            for b in bookings:
                print("  -", b)
            code = input("Enter ticket ID to cancel (Press Enter to return): ").strip()
            if code:
                ok, msg, info = history_mgr.cancel_ticket(username, code)
                print(msg)
                if not ok:
                    continue
                flight_id, ticket_class = info
                flight_mgr.release_seat_by_class(flight_id, ticket_class)
                promoted = booking_eng.promote_from_waitlist(flight_id)
                flight = flight_mgr.get_flight_by_id(flight_id)
                print(
                    f"Available {ticket_class} seats on {flight_id}: "
                    f"{flight['seat_classes'][ticket_class]['seats']}"
                )
                if promoted:
                    message = (
                        f"Waitlist update for flight {flight_id}: "
                        "your request was selected. Please use option 3 / 4 to try booking; "
                        "seat availability may have changed."
                    )
                    add_notification(notifications, promoted["username"], message)

        elif choice == "7":
            user_mgr.current_user = None
            break


def run_demo():
    flight_mgr = FlightManagementModule()
    booking_eng = BookingEngineModule()
    payment_mod = PaymentAndTicketModule()
    history_mgr = HistoryAndManagementModule()

    flight_mgr.load_flights_from_file(history_mgr=history_mgr)

    curr = flight_mgr.flights_list.head
    flight = None
    while curr:
        if curr.data["available_seats"] > 0:
            flight = curr.data
            break
        curr = curr.next

    if flight is None:
        raise RuntimeError("No flights with available seats were found.")

    request = booking_eng.select_ticket (
        flight["flight_id"], "demo_user", "economy",
    )
    processed = booking_eng.process_booking_queue()
    if not processed:
        raise RuntimeError("The booking request was not processed.")

    success, ticket = payment_mod.process_payment(
        processed[-1], flight["price"]
    )
    if not success:
        raise RuntimeError(f"Demo payment failed: {ticket}")

    print("Demo booking successful!")
    print(f"Flight: {flight['flight_id']}")
    print(f"Amount: {flight['price']} VND")
    print(f"Ticket: {ticket}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        run_demo()
    else:
        main()
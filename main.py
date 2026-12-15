import sys

from src.user_manager import UserManagerModule
from src.flight_manager import FlightManagementModule
from src.booking_engine import BookingEngineModule
from src.payment_module import PaymentAndTicketModule
from src.history_module import HistoryAndManagementModule
CLASSES = ("promotional", "economy", "flexible", "business")

def main():
    user_mgr = UserManagerModule()
    flight_mgr = FlightManagementModule()
    booking_eng = BookingEngineModule()
    payment_mod = PaymentAndTicketModule()
    history_mgr = HistoryAndManagementModule()

    user_mgr.load_users_from_file()
    flight_mgr.load_flights_from_file()
    flight_mgr.load_airports_from_file()

    print("=== FLIGHT TICKET BOOKING SYSTEM (TERMINAL CLI) ===")
    
    while True:
        print("\n1. Register\n2. Login\n3. Exit")
        choice = input("Select option: ")
        
        if choice == "1":
            u = input("Username: ")
            p = input("Password: ")
            success, msg = user_mgr.register_user(u, p)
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
                    user_menu(user_mgr, flight_mgr, booking_eng, payment_mod, history_mgr)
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
        orig_name = flight_mgr.get_airport_name(f["origin"])
        dest_name = flight_mgr.get_airport_name(f["destination"])
        print(f"ID: {f['flight_id']} | {orig_name} -> {dest_name} | Depart: {f['depart_time']} | Arrive: {f['arrive_time']}")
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
def ask_seats(request, history_mgr, flight_id):
    tickets, chosen = [], set()
    for cls, qty in request.items():
        for i in range(qty):
            while True:
                seat = input(f"Seat number for {cls} ticket {i + 1} (e.g., 12A): ").strip().upper()
                if not seat:
                    print("Seat cannot be empty.")
                elif seat in chosen or history_mgr.is_seat_taken(flight_id, seat):
                    print(f"Seat {seat} is sold out. Please choose another seat.")
                else:
                    break
            chosen.add(seat)
            tickets.append((cls, seat))
    return tickets

def issue_tickets(booking_eng, payment_mod, history_mgr, username, flight, tickets, leg="one-way"):
    f_id = flight["flight_id"]
    for cls, seat in tickets:
        booking_eng.select_seat(f_id, seat, username, cls, trip_type=leg)
    for (cls, seat), req in zip(tickets, booking_eng.process_booking_queue()):
        price = flight["seat_classes"][cls]["price"]
        success, code = payment_mod.process_payment(req, price)
        if success:
            history_mgr.add_booking_to_history(
                username, f"{code} | {f_id} | {cls} | Seat {seat} | ${price} | {leg}"
            )
            print(f"Ticket Code: {code} | {f_id} | {cls} | Seat {seat}")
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

def user_menu(user_mgr, flight_mgr, booking_eng, payment_mod, history_mgr):
    while True:
        print(f"\n--- USER MENU ({user_mgr.current_user['username']}) ---")
        print("1. Search Flights (One-Way)")
        print("2. Search Flights (Round-Trip)")
        print("3. Book Flight (One-Way)")
        print("4. Book Flight (Round-Trip)")
        print("5. View My Bookings")
        print("6. Cancel Ticket")
        print("7. Logout")
        choice = input("Select option: ").strip()

        if choice == "1":
            orig = ask_airport("Origin", flight_mgr)
            dest = ask_airport("Destination", flight_mgr)
            date = input("Date (YYYY-MM-DD): ").strip()
            flights = flight_mgr.search_flights(orig, dest, date)
            sorted_flights = flight_mgr.sort_flights_by_price(flights)
            print(f"\nFound {len(sorted_flights)} flights:")
            display_flight_details(sorted_flights, flight_mgr)

        elif choice == "2":
            orig = ask_airport("Origin", flight_mgr)
            dest = ask_airport("Destination", flight_mgr)
            dep_date = input("Depart Date (YYYY-MM-DD): ").strip()
            ret_date = input("Return Date (YYYY-MM-DD): ").strip()
            rt_flights = flight_mgr.search_round_trip(orig, dest, dep_date, ret_date)
            print(f"\n--- OUTBOUND FLIGHTS ({len(rt_flights['outbound'])}) ---")
            display_flight_details(rt_flights["outbound"], flight_mgr)
            print(f"\n--- INBOUND FLIGHTS ({len(rt_flights['inbound'])}) ---")
            display_flight_details(rt_flights["inbound"], flight_mgr)

        elif choice == "3":
            f_id = input("Enter Flight ID: ").strip()
            flight = flight_mgr.get_flight_by_id(f_id)
            if not flight:
                print("Invalid Flight ID!")
                continue

            display_flight_details([flight], flight_mgr)
            username = user_mgr.current_user["username"]
            request = ask_request()
            if not request:
                print("No tickets selected.")
                continue

            request = resolve_shortages(booking_eng, flight, request, username)
            if request is None:
                continue

            tickets = ask_seats(request, history_mgr, f_id)
            total = booking_eng.confirm_booking(flight_mgr, f_id, request)
            if total is None:
                print("Booking failed: seats are no longer available.")
                continue

            issue_tickets(booking_eng, payment_mod, history_mgr, username, flight, tickets)
            print(f"Booking successful! Total: ${total}")

        elif choice == "4":
            out_id = input("Outbound Flight ID: ").strip()
            in_id = input("Inbound Flight ID: ").strip()
            out_flight = flight_mgr.get_flight_by_id(out_id)
            in_flight = flight_mgr.get_flight_by_id(in_id)
            if not out_flight or not in_flight or out_id == in_id:
                print("Invalid Flight IDs! Outbound and inbound must be two different flights.")
                continue

            display_flight_details([out_flight, in_flight], flight_mgr)
            username = user_mgr.current_user["username"]
            request = ask_request()
            if not request:
                print("No tickets selected.")
                continue

            out_req = resolve_shortages(booking_eng, out_flight, request, username)
            if out_req is None:
                continue
            in_req = resolve_shortages(booking_eng, in_flight, request, username)
            if in_req is None:
                continue

            print("--- Outbound seats ---")
            out_tickets = ask_seats(out_req, history_mgr, out_id)
            print("--- Inbound seats ---")
            in_tickets = ask_seats(in_req, history_mgr, in_id)

            total_out = booking_eng.confirm_booking(flight_mgr, out_id, out_req)
            total_in = booking_eng.confirm_booking(flight_mgr, in_id, in_req)
            if total_out is None or total_in is None:
                print("Booking failed: seats are no longer available.")
                continue

            issue_tickets(booking_eng, payment_mod, history_mgr, username, out_flight, out_tickets, "round-trip-outbound")
            issue_tickets(booking_eng, payment_mod, history_mgr, username, in_flight, in_tickets, "round-trip-inbound")
            print(f"Round-trip booking successful! Total paid (5% off): ${round((total_out + total_in) * 0.95, 2)}")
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
                 if ok:
                    flight_id, ticket_class = info
                    flight_mgr.release_seat_by_class(flight_id, ticket_class)
                    promoted = booking_eng.promote_from_waitlist(flight_id)
                    if promoted:
                        print(
                            f"[Waitlist Notice] Priority passenger '{promoted['username']}' "
                            f"({promoted['ticket_class']}, {promoted['quantity']} ticket(s)) "
                            f"has been promoted for flight {flight_id}!"
                        )

        elif choice == "7":
            user_mgr.current_user = None
            break


def run_demo():
    flight_mgr = FlightManagementModule()
    booking_eng = BookingEngineModule()
    payment_mod = PaymentAndTicketModule()

    flight_mgr.load_flights_from_file()

    curr = flight_mgr.flights_list.head
    flight = None
    while curr:
        if curr.data["available_seats"] > 0:
            flight = curr.data
            break
        curr = curr.next

    if flight is None:
        raise RuntimeError("No flights with available seats were found.")

    request = booking_eng.select_seat(
        flight["flight_id"], "DEMO-1", "demo_user"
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
    print(f"Seat: {request['seat_number']}")
    print(f"Amount: {flight['price']} VND")
    print(f"Ticket: {ticket}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        run_demo()
    else:
        main()
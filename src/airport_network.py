import math
from src.models import SinglyLinkedList, MinHeap, Queue

class AirportNetworkModule:
    def __init__(self, airport_count):
        # airport_id trong CSV đánh số từ 1
        self.adjacency = [
            SinglyLinkedList() for _ in range(airport_count + 1)
        ]

    def add_flight(self, flight):
        origin_id = flight["origin_id"]
        destination_id = flight["destination_id"]

        if not 1 <= origin_id < len(self.adjacency):
            raise ValueError(f"Invalid origin_id: {origin_id}")
        if not 1 <= destination_id < len(self.adjacency):
            raise ValueError(f"Invalid destination_id: {destination_id}")
        if origin_id == destination_id:
            raise ValueError("Self-loop flights are not allowed")

        cost = flight["price"]
        duration = flight["flight_time"]
        if cost < 0 or duration < 0:
            raise ValueError("Dijkstra requires non-negative weights")

        self.adjacency[origin_id].append({
            "to": destination_id,
            "flight": flight,
            "cost": cost,
            "duration": duration,
        })

    def remove_flight(self, origin_id, flight_id):
        if not isinstance(origin_id, int) or not 1 <= origin_id < len(self.adjacency):
            raise ValueError(f"Invalid origin_id: {origin_id}")

        linked_list = self.adjacency[origin_id]
        previous = None
        current = linked_list.head

        while current:
            if current.data["flight"]["flight_id"] == flight_id:
                if previous is None:
                    linked_list.head = current.next
                else:
                    previous.next = current.next
                if linked_list.tail is current:
                    linked_list.tail = previous
                return True

            previous = current
            current = current.next

        return False

    def build(self, flights_head):
        # Reset để gọi build lại không làm trùng cạnh.
        self.adjacency = [
            SinglyLinkedList() for _ in range(len(self.adjacency))
        ]

        current = flights_head
        while current:
            self.add_flight(current.data)
            current = current.next

    def find_route(self, origin_id, destination_id, criterion):
        if criterion not in ("cost", "duration", "segments"):
            raise ValueError(
                "criterion must be 'cost', 'duration', or 'segments'"
            )

        for airport_id in (origin_id, destination_id):
            if not isinstance(airport_id, int) or not 1 <= airport_id < len(self.adjacency):
                raise ValueError(f"Invalid airport_id: {airport_id}")

        if origin_id == destination_id:
            return {"flights": [], "total": 0}

        if criterion == "segments": #đồ thị có hướng, ko có trọng số (tối ưu theo số cạnh)
            return self._bfs(origin_id, destination_id)

        #2 TH còn lại: 'cost', 'duration' ==> đồ thị có hướng với trọng số là cost hoặc duration (tối ưu theo tổng trọng số MIN)
        return self._dijkstra(origin_id, destination_id, criterion)

    def _dijkstra(self, origin_id, destination_id, criterion):
        distances = [math.inf] * len(self.adjacency)
        parent_airport = [None] * len(self.adjacency)
        parent_flight = [None] * len(self.adjacency)

        distances[origin_id] = 0
        heap = MinHeap()
        heap.push((0, origin_id))

        while heap.heap:
            distance, airport_id = heap.pop()

            # Bỏ bản ghi cũ nếu đã tìm được đường tốt hơn.
            if distance > distances[airport_id]:
                continue

            if airport_id == destination_id:
                break

            current = self.adjacency[airport_id].head
            while current:
                edge = current.data
                next_id = edge["to"]
                new_distance = distance + edge[criterion]

                if new_distance < distances[next_id]:
                    distances[next_id] = new_distance
                    parent_airport[next_id] = airport_id
                    parent_flight[next_id] = edge["flight"]
                    heap.push((new_distance, next_id))

                current = current.next

        return self._make_result(
            origin_id, destination_id,
            parent_airport, parent_flight, distances[destination_id]
        )

    def _bfs(self, origin_id, destination_id):
        visited = [False] * len(self.adjacency)
        parent_airport = [None] * len(self.adjacency)
        parent_flight = [None] * len(self.adjacency)

        queue = Queue()
        visited[origin_id] = True
        queue.enqueue(origin_id)

        while not queue.is_empty():
            airport_id = queue.dequeue()
            if airport_id == destination_id:
                break

            current = self.adjacency[airport_id].head
            while current:
                edge = current.data
                next_id = edge["to"]

                if not visited[next_id]:
                    visited[next_id] = True
                    parent_airport[next_id] = airport_id
                    parent_flight[next_id] = edge["flight"]
                    queue.enqueue(next_id)

                current = current.next

        if not visited[destination_id]:
            return None

        result = self._make_result(
            origin_id, destination_id,
            parent_airport, parent_flight, None
        )
        result["total"] = len(result["flights"])
        return result

    @staticmethod
    def _make_result(
        origin_id, destination_id, parent_airport, parent_flight, total
    ):
        if total == math.inf:
            return None

        flights = []
        current_id = destination_id

        while current_id != origin_id:
            previous_id = parent_airport[current_id]
            flight = parent_flight[current_id]
            if previous_id is None or flight is None:
                return None
            flights.append(flight)
            current_id = previous_id

        flights.reverse()
        return {"flights": flights, "total": total}
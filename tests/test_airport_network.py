import unittest

from src.airport_network import AirportNetworkModule
from src.models import SinglyLinkedList


def flight(flight_id, origin_id, destination_id, price=10, flight_time=1):
    return {
        "flight_id": flight_id,
        "origin_id": origin_id,
        "destination_id": destination_id,
        "price": price,
        "flight_time": flight_time,
    }


class SinglyLinkedListTests(unittest.TestCase):
    def test_append_tracks_tail(self):
        linked_list = SinglyLinkedList()
        first = {"value": 1}
        second = {"value": 2}

        linked_list.append(first)
        linked_list.append(second)

        self.assertIs(linked_list.head.data, first)
        self.assertIs(linked_list.head.next.data, second)
        self.assertIs(linked_list.tail.data, second)
        self.assertIsNone(linked_list.tail.next)


class AirportNetworkTests(unittest.TestCase):
    def setUp(self):
        self.network = AirportNetworkModule(3)

    def test_remove_one_flight_from_parallel_edges(self):
        first = flight("F1", 1, 2, price=10)
        second = flight("F2", 1, 2, price=20)
        self.network.add_flight(first)
        self.network.add_flight(second)

        self.assertTrue(self.network.remove_flight(1, "F1"))
        route = self.network.find_route(1, 2, "cost")
        self.assertEqual(route["flights"], [second])
        self.assertIs(self.network.adjacency[1].head.data["flight"], second)
        self.assertIs(self.network.adjacency[1].tail.data["flight"], second)

    def test_remove_head_and_tail_updates_linked_list(self):
        self.network.add_flight(flight("F1", 1, 2))
        self.network.add_flight(flight("F2", 1, 3))

        self.assertTrue(self.network.remove_flight(1, "F1"))
        self.assertIs(self.network.adjacency[1].head, self.network.adjacency[1].tail)
        self.assertTrue(self.network.remove_flight(1, "F2"))
        self.assertIsNone(self.network.adjacency[1].head)
        self.assertIsNone(self.network.adjacency[1].tail)

    def test_remove_missing_flight_returns_false(self):
        self.assertFalse(self.network.remove_flight(1, "missing"))

    def test_self_loop_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Self-loop"):
            self.network.add_flight(flight("F1", 1, 1))


if __name__ == "__main__":
    unittest.main()

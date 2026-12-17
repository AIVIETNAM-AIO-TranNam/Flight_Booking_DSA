import unittest

from src.models import DoublyLinkedList, SinglyLinkedList, SinglyLinkedListWithoutTail


class SinglyLinkedListTests(unittest.TestCase):
    def test_append_and_popleft_preserve_fifo_and_tail(self):
        linked_list = SinglyLinkedList()
        first = {"value": 1}
        second = {"value": 2}

        linked_list.append(first)
        linked_list.append(second)

        self.assertIs(linked_list.popleft(), first)
        self.assertIs(linked_list.head.data, second)
        self.assertIs(linked_list.tail.data, second)
        self.assertIs(linked_list.popleft(), second)
        self.assertIsNone(linked_list.head)
        self.assertIsNone(linked_list.tail)

    def test_popleft_empty_returns_none_and_append_can_reuse_list(self):
        linked_list = SinglyLinkedList()
        self.assertIsNone(linked_list.popleft())

        linked_list.append("first")
        self.assertEqual(linked_list.popleft(), "first")
        linked_list.append("second")

        self.assertIs(linked_list.head, linked_list.tail)
        self.assertIsNone(linked_list.head.next)


class SinglyLinkedListWithoutTailTests(unittest.TestCase):
    def test_append_and_popleft_work_without_tail_attribute(self):
        first = {"value": 1}
        second = {"value": 2}
        linked_list = SinglyLinkedListWithoutTail([first])

        linked_list.append(second)

        self.assertFalse(hasattr(linked_list, "tail"))
        self.assertIs(linked_list.popleft(), first)
        self.assertIs(linked_list.popleft(), second)
        self.assertIsNone(linked_list.head)

    def test_popleft_empty_returns_none_and_append_can_reuse_list(self):
        linked_list = SinglyLinkedListWithoutTail()
        self.assertIsNone(linked_list.popleft())

        linked_list.append("first")
        self.assertEqual(linked_list.popleft(), "first")
        linked_list.append("second")

        self.assertFalse(hasattr(linked_list, "tail"))
        self.assertEqual(linked_list.head.data, "second")
        self.assertIsNone(linked_list.head.next)


class DoublyLinkedListTests(unittest.TestCase):
    def test_append_and_popleft_preserve_fifo_links(self):
        linked_list = DoublyLinkedList()
        first = {"value": 1}
        second = {"value": 2}

        linked_list.append(first)
        linked_list.append(second)

        self.assertIs(linked_list.head.data, first)
        self.assertIs(linked_list.tail.data, second)
        self.assertIs(linked_list.head.next, linked_list.tail)
        self.assertIs(linked_list.tail.previous, linked_list.head)

        self.assertIs(linked_list.popleft(), first)
        self.assertIsNone(linked_list.head.previous)
        self.assertIs(linked_list.popleft(), second)
        self.assertIsNone(linked_list.head)
        self.assertIsNone(linked_list.tail)
        self.assertEqual(linked_list.size, 0)

    def test_popleft_empty_returns_none_and_append_can_reuse_list(self):
        linked_list = DoublyLinkedList()
        self.assertIsNone(linked_list.popleft())

        linked_list.append("first")
        self.assertEqual(linked_list.popleft(), "first")
        linked_list.append("second")

        self.assertIs(linked_list.head, linked_list.tail)
        self.assertIsNone(linked_list.head.previous)
        self.assertIsNone(linked_list.tail.next)
        self.assertEqual(linked_list.size, 1)


if __name__ == "__main__":
    unittest.main()

class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class SinglyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None

    def append(self, data):
        new_node = Node(data)
        if not self.head:
            self.head = self.tail = new_node
            return
        self.tail.next = new_node
        self.tail = new_node

    def popleft(self):
        if self.head is None:
            return None

        data = self.head.data
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        return data


class SinglyLinkedListWithoutTail:
    def __init__(self, values=()):
        self.head = None
        previous = None
        for data in values:
            new_node = Node(data)
            if previous is None:
                self.head = new_node
            else:
                previous.next = new_node
            previous = new_node

    def append(self, data):
        new_node = Node(data)
        if self.head is None:
            self.head = new_node
            return

        current = self.head
        while current.next:
            current = current.next
        current.next = new_node

    def popleft(self):
        if self.head is None:
            return None

        data = self.head.data
        self.head = self.head.next
        return data


class DoublyNode:
    def __init__(self, data):
        self.data = data
        self.previous = None
        self.next = None


class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def append(self, data):
        new_node = DoublyNode(data)
        if self.tail is None:
            self.head = self.tail = new_node
        else:
            new_node.previous = self.tail
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def popleft(self):
        if self.head is None:
            return None

        data = self.head.data
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        else:
            self.head.previous = None
        self.size -= 1
        return data


class HashTable:
    def __init__(self, capacity=16):
        self.capacity = capacity
        self.size = 0
        self.table = [[] for _ in range(capacity)]

    def _hash(self, key):
        return hash(key) % self.capacity

    def _resize(self):                      
        old = self.table
        self.capacity *= 2
        self.table = [[] for _ in range(self.capacity)]
        for bucket in old:
            for k, v in bucket:
                self.table[self._hash(k)].append([k, v])

    def insert(self, key, value):
        bucket = self.table[self._hash(key)]
        for kv in bucket:
            if kv[0] == key:                
                kv[1] = value
                return
        bucket.append([key, value])
        self.size += 1
        if self.size > 0.75 * self.capacity:
            self._resize()

    def get(self, key, default=None):
        for k, v in self.table[self._hash(key)]:
            if k == key:
                return v
        return default

    def delete(self, key):
        bucket = self.table[self._hash(key)]
        for kv in bucket:
            if kv[0] == key:
                bucket.remove(kv)
                self.size -= 1
                return True
        return False

    def __contains__(self, key):
        return any(k == key for k, _ in self.table[self._hash(key)])

    def __len__(self):
        return self.size


class Queue:
    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, item):
        node = Node(item)
        if self.rear is None:
            self.front = self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self.size += 1

    def dequeue(self):
        if self.front is None:
            return None
        data = self.front.data
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self.size -=1
        return data

    def is_empty(self):
        return self.front is None

class PriorityQueue:
    def __init__(self):
        self.heap = [] #heap relates to binary tree

    def enqueue_with_priority(self, item, priority):
        self.heap.append((priority, item))
        self._heapify_up(len(self.heap) - 1)

    def dequeue_highest_priority(self):
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()[1]
        root = self.heap[0][1]
        self.heap[0] = self.heap.pop()
        self._heapify_down(0)
        return root

    def _heapify_up(self, i): #Moves a high-priority element upward toward the top of the queue. (USE AFTER ADDING A NEW ONE INTO HEAP)
        p = (i - 1) // 2 #"p" is the index of "i"'s parent
        if i > 0 and self.heap[i][0] > self.heap[p][0]: # max-heap
            self.heap[i], self.heap[p] = self.heap[p], self.heap[i]
            self._heapify_up(p)

    def _heapify_down(self, i): 
    #Pushes a lower-priority element down from the root so the next highest-priority item rises to the top. (USE AFTER REMOVING THE ROOT / TOP OF A HEAP, the "bottom/last" item of priority queue are push to the top position ==> heapify down to re-arrange the priority queue)
        largest = i
        l = 2 * i + 1 #index "l" is left child of index "i"
        r = 2 * i + 2 #index "r" is right child of index "i"
        if l < len(self.heap) and self.heap[l][0] > self.heap[largest][0]:
            largest = l
        if r < len(self.heap) and self.heap[r][0] > self.heap[largest][0]:
            largest = r
        if largest != i:
            self.heap[i], self.heap[largest] = self.heap[largest], self.heap[i]
            self._heapify_down(largest)

class TrieNode:
    def __init__(self):
        self.children = {}
        self.values = []

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word, value=None):
        node = self.root
        for ch in word.lower(): #character
            node = node.children.setdefault(ch, TrieNode())
        value = word if value is None else value
        if value not in node.values:
            node.values.append(value)

    def suggest(self, prefix, limit=5):
        node = self.root
        for ch in prefix.lower():
            if ch not in node.children:
                return []
            node = node.children[ch]

        results = []
        def dfs(n): #deep-first search
            for v in n.values:
                if len(results) >= limit:
                    return
                results.append(v)
            for ch in sorted(n.children):
                if len(results) >= limit:
                    return
                dfs(n.children[ch])
        dfs(node)
        return results

class MinHeap:
    def __init__(self):
        self.heap = []

    def push(self, item):
        self.heap.append(item)
        i = len(self.heap) - 1
        while i > 0:
            parent = (i - 1) // 2
            if self.heap[parent] <= self.heap[i]:
                break
            self.heap[parent], self.heap[i] = self.heap[i], self.heap[parent]
            i = parent

    def pop(self):
        if not self.heap:
            return None

        root = self.heap[0]
        last = self.heap.pop()
        if self.heap:
            self.heap[0] = last
            i = 0
            while True:
                left, right = 2 * i + 1, 2 * i + 2
                smallest = i
                if left < len(self.heap) and self.heap[left] < self.heap[smallest]:
                    smallest = left
                if right < len(self.heap) and self.heap[right] < self.heap[smallest]:
                    smallest = right
                if smallest == i:
                    break
                self.heap[i], self.heap[smallest] = self.heap[smallest], self.heap[i]
                i = smallest
        return root
        

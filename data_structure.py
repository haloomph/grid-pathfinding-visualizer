class Stack:

    def __init__(self, maxSize=10000):
        self.maxSize = maxSize
        self.data = [None] * maxSize
        self.top = -1

    def push(self, item):
        if self.top >= self.maxSize - 1:
            return False

        self.top = self.top + 1
        self.data[self.top] = item
        return True

    def pop(self):
        if self.top < 0:
            return None

        item = self.data[self.top]
        self.data[self.top] = None
        self.top = self.top - 1
        return item

    def peek(self):
        if self.top < 0:
            return None
        return self.data[self.top]

    def is_empty(self):
        return self.top < 0

    def size(self):
        return self.top + 1

    def clear(self):
        while not self.is_empty():
            self.pop()


class PriorityQueue:

    def __init__(self, maxSize=10000):
        self.maxSize = maxSize
        self.data = [None] * maxSize
        self.sizeValue = 0

    def _parent(self, index):
        return (index - 1) // 2

    def _leftChild(self, index):
        return 2 * index + 1

    def _rightChild(self, index):
        return 2 * index + 2

    def _swap(self, i, j):
        temp = self.data[i]
        self.data[i] = self.data[j]
        self.data[j] = temp

    def _heapifyUp(self, index):
        while index > 0:
            parentIdx = self._parent(index)
            if self.data[index][0] < self.data[parentIdx][0]:
                self._swap(index, parentIdx)
                index = parentIdx
            else:
                break

    def _heapifyDown(self, index):
        while True:
            smallest = index
            left = self._leftChild(index)
            right = self._rightChild(index)

            if left < self.sizeValue and self.data[left][0] < self.data[smallest][0]:
                smallest = left

            if right < self.sizeValue and self.data[right][0] < self.data[smallest][0]:
                smallest = right

            if smallest != index:
                self._swap(index, smallest)
                index = smallest
            else:
                break

    def insert(self, priority, item):
        if self.sizeValue >= self.maxSize:
            return False

        self.data[self.sizeValue] = (priority, item)
        self.sizeValue = self.sizeValue + 1

        self._heapifyUp(self.sizeValue - 1)
        return True

    def extract_min(self):
        if self.sizeValue <= 0:
            return None

        minElement = self.data[0]

        self.sizeValue = self.sizeValue - 1
        if self.sizeValue > 0:
            self.data[0] = self.data[self.sizeValue]
            self.data[self.sizeValue] = None

            self._heapifyDown(0)
        else:
            self.data[0] = None

        return minElement

    def peek(self):
        if self.sizeValue <= 0:
            return None
        return self.data[0]

    def is_empty(self):
        return self.sizeValue <= 0

    def size(self):
        return self.sizeValue

    def clear(self):
        while not self.is_empty():
            self.extract_min()


class Queue:

    def __init__(self, maxSize=10000):
        self.maxSize = maxSize
        self.data = [None] * maxSize
        self.front = 0
        self.rear = -1
        self.count = 0

    def enqueue(self, item):
        if self.count >= self.maxSize:
            return False

        self.rear = (self.rear + 1) % self.maxSize
        self.data[self.rear] = item
        self.count = self.count + 1
        return True

    def dequeue(self):
        if self.count <= 0:
            return None

        item = self.data[self.front]
        self.data[self.front] = None

        self.front = (self.front + 1) % self.maxSize
        self.count = self.count - 1
        return item

    def peek(self):
        if self.count <= 0:
            return None
        return self.data[self.front]

    def is_empty(self):
        return self.count <= 0

    def size(self):
        return self.count

    def clear(self):
        while not self.is_empty():
            self.dequeue()


def testPriorityQueue():
    print("testing priority queue")
    pq = PriorityQueue(10)

    print("inserting: (5, 'E'), (3, 'C'), (7, 'G'), (1, 'A'), (9, 'I')")
    pq.insert(5, 'E')
    pq.insert(3, 'C')
    pq.insert(7, 'G')
    pq.insert(1, 'A')
    pq.insert(9, 'I')

    print("size:", pq.size())

    print("peek (min):", pq.peek())

    print("extracting all elements:")
    while not pq.is_empty():
        print(" ", pq.extract_min())

    print("is empty:", pq.is_empty())
    print("priority queue test complete")
    print()


def testStack():
    print("testing stack")
    stack = Stack(5)

    print("pushing 1, 2, 3")
    stack.push(1)
    stack.push(2)
    stack.push(3)
    print("size:", stack.size())

    print("peek:", stack.peek())

    print("pop:", stack.pop())
    print("pop:", stack.pop())
    print("size:", stack.size())

    print("is empty:", stack.is_empty())
    stack.pop()
    print("is empty:", stack.is_empty())
    print("stack test complete")
    print()


def testQueue():
    print("testing queue")
    queue = Queue(5)

    print("enqueuing 1, 2, 3")
    queue.enqueue(1)
    queue.enqueue(2)
    queue.enqueue(3)
    print("size:", queue.size())

    print("peek:", queue.peek())

    print("dequeue:", queue.dequeue())
    print("dequeue:", queue.dequeue())
    print("size:", queue.size())

    print("enqueuing 4, 5, 6, 7")
    queue.enqueue(4)
    queue.enqueue(5)
    queue.enqueue(6)
    queue.enqueue(7)
    print("size:", queue.size())

    print("is empty:", queue.is_empty())
    while not queue.is_empty():
        print("dequeue:", queue.dequeue())
    print("is empty:", queue.is_empty())
    print("queue test complete")
    print()


if __name__ == "__main__":
    testPriorityQueue()
    testStack()
    testQueue()

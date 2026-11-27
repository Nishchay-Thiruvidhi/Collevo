class QueueNode:
    # a single node in the linked list
    def __init__(self, data):
        self.data = data    # the actual data stored
        self.next = None    # pointer to next node


class Queue:

    def __init__(self):
        self.front = None   # first node (we dequeue from here)
        self.rear = None    # last node (we enqueue after here)
        self._size = 0      # number of elements

    def enqueue(self, item):
        # add an item to the back of the queue
        new_node = QueueNode(item)

        if self.rear is None:
            # queue was empty - new node is both front and rear
            self.front = new_node
            self.rear = new_node
        else:
            # link current rear to new node, update rear
            self.rear.next = new_node
            self.rear = new_node

        self._size += 1

    def dequeue(self):
        # remove and return the item from the front
        if self.is_empty():
            raise IndexError("dequeue from an empty queue")

        # grab data from front node
        data = self.front.data

        # move front to the next node
        self.front = self.front.next

        # if front is now None, queue is empty - reset rear too
        if self.front is None:
            self.rear = None

        self._size -= 1
        return data

    def peek(self):
        # look at front item without removing it
        if self.is_empty():
            raise IndexError("peek from an empty queue")
        return self.front.data

    def is_empty(self):
        # check if queue has no elements
        return self._size == 0

    def __len__(self):
        return self._size

    def to_list(self):
        # convert queue to a regular python list
        result = []
        current = self.front
        while current is not None:
            result.append(current.data)
            current = current.next
        return result

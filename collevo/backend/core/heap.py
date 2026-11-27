class MaxHeap:

    def __init__(self):
        self.heap = []   # we store the heap as a simple list

    def _parent(self, i):
        # get parent index of node at index i
        return (i - 1) // 2

    def _left(self, i):
        # get left child index
        return 2 * i + 1

    def _right(self, i):
        # get right child index
        return 2 * i + 2

    def _sift_up(self, i):
        # after inserting at the end, bubble the element UP
        # until it's smaller than its parent (heap property restored)
        while i > 0:
            parent = self._parent(i)
            # compare timestamps - if current is newer than parent, swap
            if self.heap[i]['created_at'] > self.heap[parent]['created_at']:
                self.heap[i], self.heap[parent] = self.heap[parent], self.heap[i]
                i = parent   # keep checking from parent position
            else:
                break   # heap property is fine, stop

    def _sift_down(self, i):
        # after removing root, bubble the new root DOWN
        # until it's bigger than both children
        size = len(self.heap)

        while True:
            largest = i
            left = self._left(i)
            right = self._right(i)

            # check if left child exists and is bigger
            if left < size and self.heap[left]['created_at'] > self.heap[largest]['created_at']:
                largest = left

            # check if right child exists and is bigger
            if right < size and self.heap[right]['created_at'] > self.heap[largest]['created_at']:
                largest = right

            # if largest changed, swap and continue
            if largest != i:
                self.heap[i], self.heap[largest] = self.heap[largest], self.heap[i]
                i = largest
            else:
                break   # heap property restored

    def insert(self, item):
        # add a new item to the heap
        # step 1: append to end (keeps tree complete)
        # step 2: sift up to correct position
        self.heap.append(item)
        self._sift_up(len(self.heap) - 1)

    def extract_max(self):
        # remove and return the item with the highest timestamp (root)
        # step 1: save the root (that's our max)
        # step 2: move last element to root
        # step 3: sift down to fix the heap
        if self.is_empty():
            raise IndexError("extract_max from an empty heap")

        if self.size() == 1:
            return self.heap.pop()

        max_item = self.heap[0]
        self.heap[0] = self.heap.pop()   # move last to root
        self._sift_down(0)                # fix heap property

        return max_item

    def peek(self):
        # look at the max item without removing it
        if self.is_empty():
            raise IndexError("peek from an empty heap")
        return self.heap[0]

    def size(self):
        # how many elements in the heap
        return len(self.heap)

    def is_empty(self):
        # check if heap has no elements
        return len(self.heap) == 0

    def build_heap(self, items):
        # build a heap from a list of items in O(n) time
        # instead of inserting one by one (which would be O(n log n))
        # we start from the last non-leaf and sift down each node
        self.heap = list(items)

        if len(self.heap) <= 1:
            return

        # last non-leaf node is at index (n // 2 - 1)
        last_non_leaf = len(self.heap) // 2 - 1
        for i in range(last_non_leaf, -1, -1):
            self._sift_down(i)

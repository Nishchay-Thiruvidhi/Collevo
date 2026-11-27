class Stack:

    def __init__(self):
        self.items = []   # the top of stack is items[-1]

    def push(self, item):
        # push an item onto the top of the stack
        self.items.append(item)

    def pop(self):
        # remove and return the top item
        if self.is_empty():
            raise IndexError("pop from an empty stack")
        return self.items.pop()

    def peek(self):
        # look at the top item without removing it
        if self.is_empty():
            raise IndexError("peek from an empty stack")
        return self.items[-1]

    def is_empty(self):
        # check if stack has no elements
        return len(self.items) == 0

    def __len__(self):
        return len(self.items)

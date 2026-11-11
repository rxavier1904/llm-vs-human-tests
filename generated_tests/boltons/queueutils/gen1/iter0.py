# -*- coding: utf-8 -*-
import pytest
from boltons.queueutils import (
    PriorityQueue,
    BasePriorityQueue,
    HeapPriorityQueue,
    SortedPriorityQueue,
)

QUEUE_CLASSES = [HeapPriorityQueue, SortedPriorityQueue, PriorityQueue]


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_init_invalid_kwargs(cls):
    with pytest.raises(TypeError, match="unexpected keyword arguments"):
        cls(invalid_arg=True)


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_empty_queue(cls):
    pq = cls()
    assert len(pq) == 0
    with pytest.raises(IndexError, match="pop on empty queue"):
        pq.pop()
    with pytest.raises(IndexError, match="peek on empty queue"):
        pq.peek()


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_empty_queue_defaults(cls):
    pq = cls()
    assert pq.pop(default=None) is None
    assert pq.pop(default="empty_marker") == "empty_marker"
    assert pq.peek(default=None) is None
    assert pq.peek(default=False) is False


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_basic_ordering(cls):
    pq = cls()
    pq.add("low", 0)
    pq.add("high", 2)
    pq.add("medium", 1)

    assert len(pq) == 3
    assert pq.peek() == "high"
    assert len(pq) == 3

    assert pq.pop() == "high"
    assert len(pq) == 2
    assert pq.pop() == "medium"
    assert pq.pop() == "low"
    assert len(pq) == 0


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_fifo_same_priority(cls):
    pq = cls()
    pq.add("first", 1)
    pq.add("second", 1)
    pq.add("third", 1)

    assert pq.pop() == "first"
    assert pq.pop() == "second"
    assert pq.pop() == "third"


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_default_priority(cls):
    pq = cls()
    pq.add("explicit_zero", 0)
    pq.add("default_zero")
    pq.add("high", 5)

    assert pq.pop() == "high"
    # Both had priority 0, so FIFO ordering applies
    assert pq.pop() == "explicit_zero"
    assert pq.pop() == "default_zero"


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_update_priority(cls):
    pq = cls()
    pq.add("task1", 1)
    pq.add("task2", 2)
    assert len(pq) == 2

    # Update task1 to highest priority
    pq.add("task1", 5)
    assert len(pq) == 2
    assert pq.peek() == "task1"
    assert pq.pop() == "task1"
    assert pq.pop() == "task2"


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_update_priority_decrease(cls):
    pq = cls()
    pq.add("task1", 10)
    pq.add("task2", 5)

    # Demote task1
    pq.add("task1", 1)
    assert len(pq) == 2
    assert pq.pop() == "task2"
    assert pq.pop() == "task1"


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_remove(cls):
    pq = cls()
    pq.add("task1", 1)
    pq.add("task2", 2)
    pq.add("task3", 3)

    assert len(pq) == 3
    pq.remove("task2")
    assert len(pq) == 2

    # Task2 should be skipped during pop
    assert pq.pop() == "task3"
    assert pq.pop() == "task1"
    assert len(pq) == 0


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_remove_head(cls):
    pq = cls()
    pq.add("task1", 1)
    pq.add("task2", 2)
    pq.remove("task2")  # Removing top priority element

    assert len(pq) == 1
    assert pq.peek() == "task1"
    assert pq.pop() == "task1"


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_remove_nonexistent_raises_keyerror(cls):
    pq = cls()
    pq.add("task1", 1)
    with pytest.raises(KeyError):
        pq.remove("task2")


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_readd_removed_task(cls):
    pq = cls()
    pq.add("task1", 1)
    pq.remove("task1")
    assert len(pq) == 0

    pq.add("task1", 10)
    assert len(pq) == 1
    assert pq.pop() == "task1"


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_custom_priority_key(cls):
    # Ascending numerical order (smaller number = higher priority)
    pq = cls(priority_key=lambda p: float(p or 0))
    pq.add("low_priority", 100)
    pq.add("high_priority", 1)
    pq.add("medium_priority", 50)

    assert pq.pop() == "high_priority"
    assert pq.pop() == "medium_priority"
    assert pq.pop() == "low_priority"


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_cull_multiple_removed(cls):
    pq = cls()
    for i in range(5):
        pq.add(f"task_{i}", i)

    # Remove all except task_0
    for i in range(1, 5):
        pq.remove(f"task_{i}")

    assert len(pq) == 1
    assert pq.peek() == "task_0"
    assert pq.pop() == "task_0"
    assert len(pq) == 0


@pytest.mark.parametrize("cls", QUEUE_CLASSES)
def test_unhashable_task_raises_typeerror(cls):
    pq = cls()
    with pytest.raises(TypeError):
        pq.add(["unhashable", "list"], 1)


def test_base_priority_queue_defaults_and_abstracts():
    bpq = BasePriorityQueue()
    assert BasePriorityQueue._push_entry([], None) is None
    assert BasePriorityQueue._pop_entry([]) is None

    with pytest.raises(IndexError, match="empty priority queue"):
        bpq._cull(raise_exc=True)

    assert bpq._cull(raise_exc=False) is None

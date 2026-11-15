# -*- coding: utf-8 -*-

import pytest
from boltons.queueutils import (
    BasePriorityQueue,
    HeapPriorityQueue,
    SortedPriorityQueue,
    PriorityQueue,
)

QUEUES = [HeapPriorityQueue, SortedPriorityQueue, PriorityQueue]


@pytest.mark.parametrize("queue_cls", QUEUES)
def test_basic_operations(queue_cls):
    pq = queue_cls()
    assert len(pq) == 0

    pq.add("low", 0)
    pq.add("high", 2)
    pq.add("medium 1", 1)
    pq.add("medium 2", 1)

    assert len(pq) == 4
    assert pq.peek() == "high"
    assert len(pq) == 4

    assert pq.pop() == "high"
    assert pq.peek() == "medium 1"
    assert len(pq) == 3

    assert pq.pop() == "medium 1"
    assert pq.pop() == "medium 2"
    assert pq.pop() == "low"
    assert len(pq) == 0


@pytest.mark.parametrize("queue_cls", QUEUES)
def test_fifo_for_equal_priorities(queue_cls):
    pq = queue_cls()
    pq.add("first", 5)
    pq.add("second", 5)
    pq.add("third", 5)

    assert pq.pop() == "first"
    assert pq.pop() == "second"
    assert pq.pop() == "third"


@pytest.mark.parametrize("queue_cls", QUEUES)
def test_update_priority(queue_cls):
    pq = queue_cls()
    pq.add("task", 1)
    pq.add("other", 2)
    assert len(pq) == 2

    # Promote task to higher priority than "other"
    pq.add("task", 3)
    assert len(pq) == 2

    assert pq.pop() == "task"
    assert pq.pop() == "other"


@pytest.mark.parametrize("queue_cls", QUEUES)
def test_remove(queue_cls):
    pq = queue_cls()
    pq.add("a", 1)
    pq.add("b", 2)
    pq.add("c", 3)

    pq.remove("b")
    assert len(pq) == 2

    assert pq.pop() == "c"
    assert pq.pop() == "a"
    assert len(pq) == 0

    with pytest.raises(KeyError):
        pq.remove("nonexistent")


@pytest.mark.parametrize("queue_cls", QUEUES)
def test_empty_queue_errors_and_defaults(queue_cls):
    pq = queue_cls()

    with pytest.raises(IndexError):
        pq.peek()

    with pytest.raises(IndexError):
        pq.pop()

    sentinel = object()
    assert pq.peek(default=sentinel) is sentinel
    assert pq.pop(default=sentinel) is sentinel

    # Test queue after items are added and removed (lazy culling check)
    pq.add("temp", 1)
    pq.remove("temp")
    assert len(pq) == 0

    with pytest.raises(IndexError):
        pq.peek()

    with pytest.raises(IndexError):
        pq.pop()

    assert pq.peek(default="default") == "default"
    assert pq.pop(default="default") == "default"


@pytest.mark.parametrize("queue_cls", QUEUES)
def test_default_priority(queue_cls):
    pq = queue_cls()
    pq.add("default_prio")  # priority defaults to None -> 0
    pq.add("high_prio", 10)
    pq.add("low_prio", -10)

    assert pq.pop() == "high_prio"
    assert pq.pop() == "default_prio"
    assert pq.pop() == "low_prio"


@pytest.mark.parametrize("queue_cls", QUEUES)
def test_custom_priority_key(queue_cls):
    # Reverse default priority logic: lower numeric value = higher priority
    pq = queue_cls(priority_key=lambda p: float(p or 0))
    pq.add("task1", 10)
    pq.add("task2", 1)
    pq.add("task3", 5)

    assert pq.pop() == "task2"
    assert pq.pop() == "task3"
    assert pq.pop() == "task1"


@pytest.mark.parametrize("queue_cls", QUEUES)
def test_invalid_init_arg(queue_cls):
    with pytest.raises(TypeError) as exc_info:
        queue_cls(unknown_param=True)
    assert "unexpected keyword arguments" in str(exc_info.value)


def test_priority_queue_alias():
    assert PriorityQueue is SortedPriorityQueue


def test_base_priority_queue_abstract_methods():
    bpq = BasePriorityQueue()
    assert BasePriorityQueue._push_entry([], None) is None
    assert BasePriorityQueue._pop_entry([]) is None

    # Adding to BasePriorityQueue directly doesn't push properly because _push_entry is a no-op
    bpq.add("test", 1)
    assert len(bpq) == 1
    # peek/pop fail with IndexError when backend list remains empty
    with pytest.raises(IndexError):
        bpq.peek()

# -*- coding: utf-8 -*-

import pytest
from boltons.queueutils import (
    BasePriorityQueue,
    HeapPriorityQueue,
    SortedPriorityQueue,
    PriorityQueue,
)


@pytest.fixture(params=[HeapPriorityQueue, SortedPriorityQueue])
def pq_cls(request):
    """Fixture providing queue implementation classes."""
    return request.param


def test_priority_queue_alias():
    """Verify that PriorityQueue points to SortedPriorityQueue."""
    assert PriorityQueue is SortedPriorityQueue


def test_init_unexpected_kwargs(pq_cls):
    """Verify initialization fails with unexpected keyword arguments."""
    with pytest.raises(TypeError, match="unexpected keyword arguments"):
        pq_cls(invalid_arg=True)


def test_basic_add_pop_peek_len(pq_cls):
    """Verify standard usage: add, peek, pop, and len."""
    pq = pq_cls()
    assert len(pq) == 0

    pq.add('low priority task', 0)
    pq.add('high priority task', 2)
    pq.add('medium priority task 1', 1)
    pq.add('medium priority task 2', 1)

    assert len(pq) == 4
    assert pq.peek() == 'high priority task'
    assert len(pq) == 4

    assert pq.pop() == 'high priority task'
    assert pq.peek() == 'medium priority task 1'
    assert len(pq) == 3

    assert pq.pop() == 'medium priority task 1'
    assert pq.pop() == 'medium priority task 2'
    assert pq.pop() == 'low priority task'
    assert len(pq) == 0


def test_fifo_tie_breaking(pq_cls):
    """Verify items with equal priority maintain FIFO order."""
    pq = pq_cls()
    pq.add('first', 5)
    pq.add('second', 5)
    pq.add('third', 5)

    assert pq.pop() == 'first'
    assert pq.pop() == 'second'
    assert pq.pop() == 'third'


def test_update_task_priority(pq_cls):
    """Verify re-adding an existing task updates its priority."""
    pq = pq_cls()
    pq.add('task1', 1)
    pq.add('task2', 5)

    assert len(pq) == 2
    assert pq.peek() == 'task2'

    # Elevate task1 priority above task2
    pq.add('task1', 10)
    assert len(pq) == 2
    assert pq.peek() == 'task1'
    assert pq.pop() == 'task1'
    assert pq.pop() == 'task2'


def test_update_task_priority_lower(pq_cls):
    """Verify lowering a task's priority shifts its position back."""
    pq = pq_cls()
    pq.add('task1', 10)
    pq.add('task2', 5)

    pq.add('task1', 1)
    assert pq.pop() == 'task2'
    assert pq.pop() == 'task1'


def test_remove_existing_task(pq_cls):
    """Verify explicit removal of tasks."""
    pq = pq_cls()
    pq.add('a', 1)
    pq.add('b', 2)
    pq.add('c', 3)

    pq.remove('b')
    assert len(pq) == 2

    assert pq.pop() == 'c'
    assert pq.pop() == 'a'
    assert len(pq) == 0


def test_remove_head_task(pq_cls):
    """Verify removing the highest priority item triggers proper culling on peek/pop."""
    pq = pq_cls()
    pq.add('a', 1)
    pq.add('b', 2)

    pq.remove('b')
    assert len(pq) == 1
    assert pq.peek() == 'a'
    assert pq.pop() == 'a'


def test_remove_nonexistent_task(pq_cls):
    """Verify removing a task not in the queue raises KeyError."""
    pq = pq_cls()
    pq.add('a', 1)

    with pytest.raises(KeyError):
        pq.remove('b')


def test_empty_queue_pop(pq_cls):
    """Verify pop behavior on an empty queue."""
    pq = pq_cls()
    with pytest.raises(IndexError, match='pop on empty queue'):
        pq.pop()

    default_obj = object()
    assert pq.pop(default=default_obj) is default_obj
    assert pq.pop(default=None) is None


def test_empty_queue_peek(pq_cls):
    """Verify peek behavior on an empty queue."""
    pq = pq_cls()
    with pytest.raises(IndexError, match='peek on empty queue'):
        pq.peek()

    default_obj = object()
    assert pq.peek(default=default_obj) is default_obj
    assert pq.peek(default=None) is None


def test_pop_and_peek_after_removing_all_elements(pq_cls):
    """Verify pop/peek raise IndexError when all items were removed via remove()."""
    pq = pq_cls()
    pq.add('a', 1)
    pq.add('b', 2)

    pq.remove('a')
    pq.remove('b')

    assert len(pq) == 0
    with pytest.raises(IndexError, match='peek on empty queue'):
        pq.peek()
    with pytest.raises(IndexError, match='pop on empty queue'):
        pq.pop()


def test_custom_priority_key(pq_cls):
    """Verify custom priority key function (e.g. min-heap style: smaller = higher priority)."""
    pq = pq_cls(priority_key=lambda p: float(p))
    pq.add('task_1', 1)
    pq.add('task_2', 2)
    pq.add('task_0', 0)

    assert pq.pop() == 'task_0'
    assert pq.pop() == 'task_1'
    assert pq.pop() == 'task_2'


def test_default_priority_value(pq_cls):
    """Verify default priority (None) is treated as 0."""
    pq = pq_cls()
    pq.add('default_task')
    pq.add('positive_task', 1)
    pq.add('negative_task', -1)

    assert pq.pop() == 'positive_task'
    assert pq.pop() == 'default_task'
    assert pq.pop() == 'negative_task'


def test_hashable_objects_as_tasks(pq_cls):
    """Verify queue handles various hashable types as tasks."""
    pq = pq_cls()
    task_tuple = (1, 2)
    task_int = 42

    pq.add(task_tuple, priority=1)
    pq.add(task_int, priority=2)

    assert len(pq) == 2
    assert pq.pop() == task_int
    assert pq.pop() == task_tuple


def test_base_priority_queue_abstract_methods():
    """Verify BasePriorityQueue default staticmethods do nothing."""
    bpq = BasePriorityQueue()
    assert bpq._push_entry([], []) is None
    assert bpq._pop_entry([]) is None

    bpq.add('task', 1)
    assert len(bpq) == 1
    # Because _push_entry is a no-op on BasePriorityQueue, _pq remains empty.
    with pytest.raises(IndexError):
        bpq.peek()

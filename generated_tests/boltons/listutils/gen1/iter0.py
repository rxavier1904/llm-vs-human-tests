# -*- coding: utf-8 -*-

import pytest
from boltons.listutils import BList, BarrelList, SplayList


class TestBarrelList:
    def test_alias(self):
        assert BList is BarrelList

    def test_init_empty(self):
        bl = BarrelList()
        assert len(bl) == 0
        assert list(bl) == []
        assert bl.lists == [[]]

    def test_init_with_iterable(self):
        data = [1, 2, 3, 4, 5]
        bl = BarrelList(data)
        assert len(bl) == 5
        assert list(bl) == data

    def test_from_iterable(self):
        bl = BarrelList.from_iterable(range(5))
        assert isinstance(bl, BarrelList)
        assert list(bl) == [0, 1, 2, 3, 4]

    def test_append_and_extend(self):
        bl = BarrelList()
        bl.append(10)
        assert list(bl) == [10]
        bl.extend([20, 30])
        assert list(bl) == [10, 20, 30]

    def test_getitem_single_element(self):
        bl = BarrelList([10, 20, 30, 40])
        assert bl[0] == 10
        assert bl[2] == 30
        assert bl[-1] == 40
        assert bl[-4] == 10

        with pytest.raises(IndexError):
            _ = bl[4]
        with pytest.raises(IndexError):
            _ = bl[-5]

    def test_setitem_single_element(self):
        bl = BarrelList([10, 20, 30])
        bl[1] = 25
        assert list(bl) == [10, 25, 30]
        bl[-1] = 35
        assert list(bl) == [10, 25, 35]

        with pytest.raises(IndexError):
            bl[5] = 100

    def test_delitem_single_element(self):
        bl = BarrelList([10, 20, 30, 40])
        del bl[1]
        assert list(bl) == [10, 30, 40]
        del bl[-1]
        assert list(bl) == [10, 30]

        with pytest.raises(IndexError):
            del bl[10]

    def test_contains(self):
        bl = BarrelList([1, 2, 3])
        assert 2 in bl
        assert 5 not in bl

    def test_len(self):
        bl = BarrelList(range(10))
        assert len(bl) == 10

    def test_reversed(self):
        bl = BarrelList([1, 2, 3, 4])
        assert list(reversed(bl)) == [4, 3, 2, 1]

    def test_count(self):
        bl = BarrelList([1, 2, 2, 3, 2, 4])
        assert bl.count(2) == 3
        assert bl.count(5) == 0

    def test_index(self):
        bl = BarrelList([10, 20, 30, 20])
        assert bl.index(20) == 1
        assert bl.index(30) == 2

        with pytest.raises(ValueError):
            bl.index(99)

    def test_repr(self):
        bl = BarrelList([1, 2, 3])
        assert repr(bl) == "BarrelList([1, 2, 3])"

    def test_pop_default(self):
        bl = BarrelList([1, 2, 3])
        assert bl.pop() == 3
        assert list(bl) == [1, 2]

        bl_empty = BarrelList()
        with pytest.raises(IndexError):
            bl_empty.pop()

    def test_pop_indexed(self):
        bl = BarrelList([10, 20, 30, 40])
        assert bl.pop(1) == 20
        assert list(bl) == [10, 30, 40]
        assert bl.pop(-1) == 40
        assert list(bl) == [10, 30]

        with pytest.raises(IndexError):
            bl.pop(10)

    def test_balancing_on_insert(self):
        bl = BarrelList()
        bl._size_factor = 2
        for i in range(50):
            bl.insert(0, i)
        assert len(bl) == 50
        assert list(bl) == list(reversed(range(50)))
        assert len(bl.lists) > 1

    def test_multi_sublist_operations(self):
        bl = BarrelList()
        bl.lists = [[0, 1, 2], [3, 4, 5], [6, 7, 8, 9]]
        assert len(bl) == 10
        assert list(bl) == list(range(10))

        # Indexing across sublists
        assert bl[0] == 0
        assert bl[4] == 4
        assert bl[8] == 8
        assert bl[-1] == 9

        # Setitem across sublists
        bl[4] = 99
        assert bl[4] == 99
        assert list(bl) == [0, 1, 2, 3, 99, 5, 6, 7, 8, 9]

        # Contains across sublists
        assert 99 in bl
        assert 4 not in bl

        # Count across sublists
        bl.append(99)
        assert bl.count(99) == 2

        # Index across sublists
        assert bl.index(99) == 4

        # Reversed across sublists
        assert list(reversed(bl)) == list(reversed(list(bl)))

        # Pop from multi-sublist
        val = bl.pop(4)
        assert val == 99
        assert list(bl) == [0, 1, 2, 3, 5, 6, 7, 8, 9, 99]

    def test_slice_getitem(self):
        bl = BarrelList(range(20))
        bl.lists = [list(range(0, 5)), list(range(5, 10)), list(range(10, 15)), list(range(15, 20))]

        sliced = bl[2:12]
        assert isinstance(sliced, BarrelList)
        assert list(sliced) == list(range(2, 12))

        sliced_step = bl[1:15:2]
        assert list(sliced_step) == list(range(1, 15, 2))

        sliced_neg_step = bl[15:5:-2]
        assert list(sliced_neg_step) == list(range(15, 5, -2))

    def test_slice_setitem(self):
        # Single list
        bl1 = BarrelList([1, 2, 3, 4, 5])
        bl1[1:4] = [20, 30]
        assert list(bl1) == [1, 20, 30, 5]

        # Multi sublists
        bl2 = BarrelList()
        bl2.lists = [[1, 2], [3, 4], [5, 6]]
        bl2[1:5] = [9, 9, 9]
        assert list(bl2) == [1, 9, 9, 9, 6]

    def test_slice_delitem(self):
        bl = BarrelList()
        bl.lists = [[0, 1, 2], [3, 4, 5], [6, 7, 8]]
        del bl[2:7]
        assert list(bl) == [0, 1, 7, 8]

        # Step deletion fallback
        bl2 = BarrelList(range(10))
        del bl2[1:8:2]
        assert list(bl2) == [0, 2, 4, 6, 8, 9]

    def test_del_slice_same_sublist(self):
        bl = BarrelList()
        bl.lists = [[0, 1, 2, 3], [4, 5, 6]]
        bl.del_slice(1, 3)
        assert list(bl) == [0, 3, 4, 5, 6]

    def test_sort(self):
        # Single sublist sort
        bl1 = BarrelList([5, 3, 1, 4, 2])
        bl1.sort()
        assert list(bl1) == [1, 2, 3, 4, 5]

        # Multi sublist sort
        bl2 = BarrelList()
        bl2.lists = [[5, 3], [1, 9], [4, 2]]
        bl2.sort()
        assert list(bl2) == [1, 2, 3, 4, 5, 9]

    def test_reverse(self):
        bl = BarrelList()
        bl.lists = [[1, 2], [3, 4], [5, 6]]
        bl.reverse()
        assert list(bl) == [6, 5, 4, 3, 2, 1]

    def test_large_scale_operations(self):
        bl = BarrelList(range(10000))
        bl._size_factor = 50
        for i in range(500):
            bl.insert(i * 10, -i)
        assert len(bl) == 10500
        assert len(bl.lists) > 1

        for _ in range(500):
            bl.pop(0)
        assert len(bl) == 10000


class TestSplayList:
    def test_shift(self):
        sl = SplayList([10, 20, 30, 40, 50])
        sl.shift(3, 0)
        assert sl == [40, 10, 20, 30, 50]

        sl.shift(2, 2)  # Same index no-op
        assert sl == [40, 10, 20, 30, 50]

        sl.shift(1, 3)
        assert sl == [40, 20, 30, 10, 50]

    def test_shift_default_dest(self):
        sl = SplayList(['a', 'b', 'c'])
        sl.shift(2)
        assert sl == ['c', 'a', 'b']

    def test_swap(self):
        sl = SplayList([1, 2, 3, 4])
        sl.swap(0, 3)
        assert sl == [4, 2, 3, 1]

        sl.swap(1, 2)
        assert sl == [4, 3, 2, 1]

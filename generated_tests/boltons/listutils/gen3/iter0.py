import pytest
import operator

from boltons.listutils import BList, BarrelList, SplayList


def test_blist_alias():
    assert BList is BarrelList


class TestBarrelList:
    def test_init_empty(self):
        bl = BarrelList()
        assert len(bl) == 0
        assert list(bl) == []
        assert bl.lists == [[]]

    def test_init_with_iterable(self):
        bl = BarrelList(range(10))
        assert len(bl) == 10
        assert list(bl) == list(range(10))

    def test_from_iterable(self):
        bl = BarrelList.from_iterable([1, 2, 3])
        assert isinstance(bl, BarrelList)
        assert list(bl) == [1, 2, 3]

    def test_repr(self):
        bl = BarrelList([1, 2, 3])
        assert repr(bl) == "BarrelList([1, 2, 3])"

    def test_append_extend(self):
        bl = BarrelList()
        bl.append(1)
        bl.extend([2, 3, 4])
        assert list(bl) == [1, 2, 3, 4]

    def test_balancing_and_indexing(self):
        bl = BarrelList()
        bl._size_factor = 2  # force frequent rebalancing
        for i in range(50):
            bl.insert(0, i)
        assert len(bl.lists) > 1
        assert len(bl) == 50
        assert list(bl) == list(range(49, -1, -1))

    def test_getitem_single_index(self):
        bl = BarrelList(range(10))
        assert bl[0] == 0
        assert bl[9] == 9
        assert bl[-1] == 9
        assert bl[-10] == 0

        with pytest.raises(IndexError):
            _ = bl[10]

        with pytest.raises(IndexError):
            _ = bl[-11]

    def test_getitem_slice(self):
        bl = BarrelList(range(20))
        bl._size_factor = 2
        bl.sort()  # trigger rebalancing/multi-lists if any

        assert list(bl[2:8]) == list(range(2, 8))
        assert list(bl[::2]) == list(range(0, 20, 2))
        assert list(bl[-5:]) == list(range(15, 20))
        assert list(bl[::-1]) == list(range(19, -1, -1))

    def test_setitem_single_index(self):
        bl = BarrelList(range(5))
        bl[2] = 99
        assert list(bl) == [0, 1, 99, 3, 4]
        bl[-1] = 100
        assert list(bl) == [0, 1, 99, 3, 100]

        with pytest.raises(IndexError):
            bl[10] = 5

    def test_setitem_slice(self):
        # Single list setitem slice
        bl = BarrelList([1, 2, 3, 4, 5])
        bl[1:4] = [20, 30]
        assert list(bl) == [1, 20, 30, 5]

        # Multi-list setitem slice
        bl = BarrelList(range(20))
        bl._size_factor = 2
        for i in range(20):
            bl.insert(0, i)
        bl[2:10] = [100, 200]
        assert isinstance(bl, BarrelList)

    def test_delitem_single_index(self):
        bl = BarrelList(range(5))
        del bl[2]
        assert list(bl) == [0, 1, 3, 4]

        bl._size_factor = 2
        for i in range(20):
            bl.insert(0, i)

        del bl[0]
        del bl[-1]
        with pytest.raises(IndexError):
            del bl[100]

    def test_delitem_slice(self):
        bl = BarrelList(range(10))
        del bl[2:5]
        assert list(bl) == [0, 1, 5, 6, 7, 8, 9]

        bl = BarrelList(range(20))
        bl._size_factor = 2
        for i in range(20):
            bl.insert(0, i)
        # Multi-list del slice with step
        del bl[::2]
        assert len(bl) == 10

        # Exception on invalid slice end/start translations
        with pytest.raises(IndexError):
            bl.del_slice(100, 105)

    def test_pop(self):
        bl = BarrelList(range(5))
        assert bl.pop() == 4
        assert bl.pop(0) == 0
        assert bl.pop(-1) == 3
        assert list(bl) == [1, 2]

        bl._size_factor = 2
        for i in range(20):
            bl.insert(0, i)
        val = bl.pop(5)
        assert isinstance(val, int)

        with pytest.raises(IndexError):
            bl.pop(100)

        # Special pop index arguments
        bl.pop(None)
        bl.pop(())

    def test_contains(self):
        bl = BarrelList([1, 2, 3, 4, 5])
        bl._size_factor = 2
        bl.insert(0, 0)
        assert 3 in bl
        assert 99 not in bl

    def test_count_and_index(self):
        bl = BarrelList([1, 2, 2, 3, 2, 4])
        bl._size_factor = 2
        bl.insert(0, 2)

        assert bl.count(2) == 4
        assert bl.count(99) == 0

        assert bl.index(3) == list(bl).index(3)
        with pytest.raises(ValueError):
            bl.index(999)

    def test_sort(self):
        # Single underlying list
        bl = BarrelList([4, 2, 1, 3])
        bl.sort()
        assert list(bl) == [1, 2, 3, 4]

        # Multi-list sort
        bl = BarrelList([10 - i for i in range(10)])
        bl._size_factor = 2
        for i in range(10):
            bl.insert(0, i * 2)
        bl.sort()
        assert list(bl) == sorted(list(bl))

    def test_reverse(self):
        bl = BarrelList(range(10))
        bl._size_factor = 2
        for i in range(10):
            bl.insert(0, i)
        expected = list(bl)
        expected.reverse()

        bl.reverse()
        assert list(bl) == expected

    def test_reversed_iterator(self):
        bl = BarrelList(range(10))
        assert list(reversed(bl)) == list(reversed(range(10)))

    def test_legacy_slice_methods(self):
        bl = BarrelList(range(10))
        res = bl.__getslice__(1, 4)
        assert list(res) == [1, 2, 3]

        bl.__setslice__(1, 4, [10, 20])
        assert list(bl) == [0, 10, 20, 4, 5, 6, 7, 8, 9]

        bl._size_factor = 2
        bl.insert(0, 99)
        bl.__setslice__(1, 3, [30])
        assert isinstance(bl, BarrelList)


class TestSplayList:
    def test_shift(self):
        sl = SplayList([10, 20, 30, 40, 50])
        sl.shift(3, 0)
        assert sl == [40, 10, 20, 30, 50]

        sl.shift(2)  # default dest_index=0
        assert sl == [20, 40, 10, 30, 50]

        sl.shift(1, 1)  # same index
        assert sl == [20, 40, 10, 30, 50]

    def test_swap(self):
        sl = SplayList([1, 2, 3, 4])
        sl.swap(0, 3)
        assert sl == [4, 2, 3, 1]

        sl.swap(1, 2)
        assert sl == [4, 3, 2, 1]

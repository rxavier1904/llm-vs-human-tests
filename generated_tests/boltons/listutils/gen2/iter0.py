import pytest
from boltons.listutils import BList, BarrelList, SplayList


def test_alias():
    assert BList is BarrelList


class TestBarrelList:
    def test_init_and_len(self):
        bl = BarrelList()
        assert len(bl) == 0
        assert list(bl) == []

        bl2 = BarrelList([1, 2, 3])
        assert len(bl2) == 3
        assert list(bl2) == [1, 2, 3]

    def test_repr(self):
        bl = BarrelList([1, 2, 3])
        assert repr(bl) == "BarrelList([1, 2, 3])"

    def test_from_iterable(self):
        bl = BarrelList.from_iterable(range(5))
        assert isinstance(bl, BarrelList)
        assert list(bl) == [0, 1, 2, 3, 4]

    def test_append_and_extend(self):
        bl = BarrelList()
        bl.append(1)
        bl.append(2)
        assert list(bl) == [1, 2]

        bl.extend([3, 4, 5])
        assert list(bl) == [1, 2, 3, 4, 5]

    def test_contains(self):
        bl = BarrelList([10, 20, 30])
        assert 20 in bl
        assert 40 not in bl

    def test_getitem_single(self):
        bl = BarrelList([10, 20, 30])
        assert bl[0] == 10
        assert bl[1] == 20
        assert bl[-1] == 30
        assert bl[-3] == 10

        with pytest.raises(IndexError):
            _ = bl[3]
        with pytest.raises(IndexError):
            _ = bl[-4]

    def test_setitem_single(self):
        bl = BarrelList([10, 20, 30])
        bl[1] = 25
        assert list(bl) == [10, 25, 30]
        bl[-1] = 35
        assert list(bl) == [10, 25, 35]

        with pytest.raises(IndexError):
            bl[5] = 100

    def test_delitem_single(self):
        bl = BarrelList([10, 20, 30])
        del bl[1]
        assert list(bl) == [10, 30]

        del bl[-1]
        assert list(bl) == [10]

        with pytest.raises(IndexError):
            del bl[5]

    def test_insert(self):
        bl = BarrelList([10, 30])
        bl.insert(1, 20)
        assert list(bl) == [10, 20, 30]
        bl.insert(0, 0)
        assert list(bl) == [0, 10, 20, 30]

    def test_pop(self):
        bl = BarrelList([10, 20, 30, 40])
        assert bl.pop() == 40
        assert list(bl) == [10, 20, 30]

        assert bl.pop(0) == 10
        assert list(bl) == [20, 30]

        assert bl.pop(-1) == 30
        assert list(bl) == [20]

        with pytest.raises(IndexError):
            bl.pop(10)

    def test_pop_empty(self):
        bl = BarrelList()
        with pytest.raises(IndexError):
            bl.pop()

    def test_iteration_and_reverse(self):
        bl = BarrelList([1, 2, 3, 4])
        assert list(iter(bl)) == [1, 2, 3, 4]
        assert list(reversed(bl)) == [4, 3, 2, 1]

        bl.reverse()
        assert list(bl) == [4, 3, 2, 1]

    def test_count_and_index(self):
        bl = BarrelList([1, 2, 2, 3, 2])
        assert bl.count(2) == 3
        assert bl.count(4) == 0

        assert bl.index(2) == 1
        assert bl.index(3) == 3

        with pytest.raises(ValueError):
            bl.index(99)

    def test_sort(self):
        bl = BarrelList([4, 1, 3, 2])
        bl.sort()
        assert list(bl) == [1, 2, 3, 4]

    def test_slicing_getitem(self):
        bl = BarrelList(range(10))
        sub = bl[2:7]
        assert isinstance(sub, BarrelList)
        assert list(sub) == [2, 3, 4, 5, 6]

        assert list(bl[:3]) == [0, 1, 2]
        assert list(bl[7:]) == [7, 8, 9]
        assert list(bl[::2]) == [0, 2, 4, 6, 8]
        assert list(bl[::-1]) == [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]

    def test_slicing_setitem(self):
        bl = BarrelList(range(5))
        bl[1:4] = [10, 20]
        assert list(bl) == [0, 10, 20, 4]

    def test_slicing_delitem(self):
        bl = BarrelList(range(10))
        del bl[2:5]
        assert list(bl) == [0, 1, 5, 6, 7, 8, 9]

        del bl[::2]
        assert list(bl) == [1, 6, 8]

    def test_multi_sublist_balancing_and_operations(self):
        bl = BarrelList()
        bl._size_factor = 2  # Force low size limit for splitting sublists

        for i in range(100):
            bl.append(i)
            bl._balance_list(-1)

        assert len(bl.lists) > 1
        assert len(bl) == 100
        assert list(bl) == list(range(100))

        # Test index, count, contains across sublists
        assert 50 in bl
        assert bl.index(50) == 50
        assert bl.count(50) == 1

        # Test getitem across sublists
        assert bl[50] == 50
        assert bl[-1] == 99

        # Test setitem across sublists
        bl[50] = 500
        assert bl[50] == 500

        # Test slicing across sublists
        sub = bl[45:55]
        assert list(sub) == [45, 46, 47, 48, 49, 500, 51, 52, 53, 54]

        # Test setitem slice across multi-sublists
        bl[45:55] = [0]
        assert bl[45] == 0
        assert len(bl) == 91

        # Test sort across sublists
        bl.sort()
        assert list(bl) == sorted(bl)

        # Test pop across sublists
        val = bl.pop(0)
        assert val == 0

        # Test delitem single across sublists
        del bl[10]
        assert len(bl) == 89

    def test_del_slice_cross_lists(self):
        bl = BarrelList()
        bl._size_factor = 2
        for i in range(50):
            bl.insert(i, i)

        del bl[5:45]
        assert list(bl) == list(range(5)) + list(range(45, 50))

    def test_translate_index_out_of_bounds(self):
        bl = BarrelList([1, 2, 3])
        list_idx, rel_idx = bl._translate_index(10)
        assert list_idx is None and rel_idx is None

        list_idx, rel_idx = bl._translate_index(-10)
        assert list_idx is None and rel_idx is None


class TestSplayList:
    def test_shift(self):
        sl = SplayList([10, 20, 30, 40])
        sl.shift(2)  # Shift element at index 2 (30) to dest 0
        assert sl == [30, 10, 20, 40]

        sl.shift(1, 3)  # Shift element at index 1 (10) to dest 3
        assert sl == [30, 20, 40, 10]

        sl.shift(1, 1)  # Same dest index, no-op
        assert sl == [30, 20, 40, 10]

    def test_swap(self):
        sl = SplayList([10, 20, 30, 40])
        sl.swap(0, 3)
        assert sl == [40, 20, 30, 10]

        sl.swap(1, 2)
        assert sl == [40, 30, 20, 10]

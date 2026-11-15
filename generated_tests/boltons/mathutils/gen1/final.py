import pytest
from boltons.mathutils import clamp, ceil, floor, Bits


# ==============================================================================
# Tests for clamp()
# ==============================================================================

def test_clamp_basic():
    assert clamp(1.0, 0, 5) == 1.0
    assert clamp(-1.0, 0, 5) == 0
    assert clamp(101.0, 0, 5) == 5
    assert clamp(123, upper=5) == 5
    assert clamp(-10, lower=0) == 0
    assert clamp(3) == 3


def test_clamp_mixed_types():
    assert clamp(2.5, 1, 3) == 2.5
    assert clamp(0, -1.5, 1.5) == 0
    assert clamp(10, 0, 5.5) == 5.5


def test_clamp_invalid_bounds():
    with pytest.raises(ValueError, match="expected upper bound"):
        clamp(3, lower=10, upper=5)


# ==============================================================================
# Tests for ceil()
# ==============================================================================

def test_ceil_without_options():
    assert ceil(3.1) == 4
    assert ceil(3.0) == 3
    assert ceil(-2.5) == -2


def test_ceil_with_options():
    options = [1.5, 2.5, 4, 6, 10]
    assert ceil(3.5, options=options) == 4
    assert ceil(4, options=options) == 4
    assert ceil(1.0, options=options) == 1.5
    assert ceil(10, options=options) == 10


def test_ceil_with_unsorted_options():
    options = [10, 1.5, 6, 4, 2.5]
    assert ceil(3.5, options=options) == 4


def test_ceil_no_matching_options():
    with pytest.raises(ValueError, match="no ceil options greater than or equal to"):
        ceil(100, options=[1, 2, 5])


# ==============================================================================
# Tests for floor()
# ==============================================================================

def test_floor_without_options():
    assert floor(3.9) == 3
    assert floor(3.0) == 3
    assert floor(-2.5) == -3


def test_floor_with_options():
    options = [1.5, 2.5, 4, 6, 10]
    assert floor(3.5, options=options) == 2.5
    assert floor(2.5, options=options) == 2.5
    assert floor(100, options=options) == 10
    assert floor(1.5, options=options) == 1.5


def test_floor_with_unsorted_options():
    options = [10, 1.5, 6, 4, 2.5]
    assert floor(3.5, options=options) == 2.5


def test_floor_no_matching_options():
    with pytest.raises(ValueError, match="no floor options less than or equal to"):
        floor(0, options=[1, 2, 5])


# ==============================================================================
# Tests for Bits
# ==============================================================================

class TestBits:
    def test_init_default(self):
        b = Bits()
        assert b.val == 0
        assert b.len == 1

    def test_init_int(self):
        b = Bits(5)
        assert b.val == 5
        assert b.len == 3

        b_len = Bits(5, len_=8)
        assert b_len.val == 5
        assert b_len.len == 8

    def test_init_list(self):
        b = Bits([True, False, True])
        assert b.val == 5
        assert b.len == 3

        b_empty = Bits([])
        assert b_empty.val == 0
        assert b_empty.len == 0

    def test_init_bin_str(self):
        b = Bits('1010')
        assert b.val == 10
        assert b.len == 4

        b_empty = Bits('')
        assert b_empty.val == 0
        assert b_empty.len == 0

    def test_init_hex_str(self):
        b = Bits('0x0F')
        assert b.val == 15
        assert b.len == 8

    def test_init_bytes(self):
        b = Bits(b'1100')
        assert b.val == 12
        assert b.len == 4

    def test_init_invalid_negative(self):
        with pytest.raises(ValueError, match="Bits cannot represent negative values"):
            Bits(-1)

    def test_init_invalid_len_overflow(self):
        with pytest.raises(ValueError, match="cannot be represented with"):
            Bits(16, len_=3)

    def test_init_invalid_type(self):
        with pytest.raises(TypeError, match="initialized with bad type"):
            Bits(3.14)

    def test_from_classmethods(self):
        assert Bits.from_list([True, False]) == Bits('10')
        assert Bits.from_bin('101') == Bits(5, 3)
        assert Bits.from_hex('0x0F') == Bits(15, 8)
        assert Bits.from_hex('0F') == Bits(15, 8)
        assert Bits.from_hex(b'0x0F') == Bits(15, 8)
        assert Bits.from_int(5, 4) == Bits(5, 4)
        assert Bits.from_bytes(b'\x0f') == Bits('0x0f')

    def test_getitem_indexing(self):
        b = Bits('10110')
        assert b[0] is True
        assert b[1] is False
        assert b[2] is True
        assert b[3] is True
        assert b[4] is False

    def test_getitem_out_of_bounds(self):
        b = Bits('101')
        with pytest.raises(IndexError):
            _ = b[3]

    def test_getitem_invalid_type(self):
        b = Bits('101')
        with pytest.raises(TypeError):
            _ = b['0']

    def test_getitem_slicing(self):
        b = Bits('11010')
        sliced = b[1:4]
        assert isinstance(sliced, Bits)
        assert sliced == Bits('101')

    def test_len(self):
        b = Bits('10110')
        assert len(b) == 5

    def test_equality(self):
        b1 = Bits('101')
        b2 = Bits(5, 3)
        b3 = Bits(5, 4)
        assert b1 == b2
        assert b1 != b3
        assert (b1 == "101") is False

    def test_bitwise_or(self):
        b1 = Bits('1000')
        b2 = Bits('0011')
        res = b1 | b2
        assert res == Bits('1011')
        assert res.len == 4

        with pytest.raises(TypeError):
            _ = b1 | 5

    def test_bitwise_and(self):
        b1 = Bits('1100')
        b2 = Bits('1010')
        res = b1 & b2
        assert res == Bits('1000')
        assert res.len == 4

        with pytest.raises(TypeError):
            _ = b1 & 5

    def test_lshift(self):
        b = Bits('101')
        res = b << 2
        assert res == Bits('10100')
        assert res.len == 5

    def test_rshift(self):
        b = Bits('10100')
        res = b >> 2
        assert res == Bits('101')
        assert res.len == 3

    def test_hash(self):
        b1 = Bits('101')
        b2 = Bits(5, 3)
        assert hash(b1) == hash(b2)
        assert isinstance(hash(b1), int)

    def test_repr(self):
        b = Bits('0101')
        assert repr(b) == "Bits('0101')"

    def test_conversions(self):
        b = Bits('0101')
        assert b.as_int() == 5
        assert b.as_bin() == '0101'
        assert b.as_list() == [True, False, True]

        b_hex = Bits('0x41')
        assert b_hex.as_hex() == '41'
        assert b_hex.as_bytes() == b'A'

import pytest
import boltons.mathutils as mathutils
from boltons.mathutils import Bits, clamp, ceil, floor


# =============================================================================
# Tests for clamp
# =============================================================================

def test_clamp_basic():
    assert clamp(1.0, 0, 5) == 1.0
    assert clamp(-1.0, 0, 5) == 0
    assert clamp(101.0, 0, 5) == 5


def test_clamp_defaults():
    assert clamp(123, upper=5) == 5
    assert clamp(-123, lower=-5) == -5
    assert clamp(10) == 10


def test_clamp_mixed_types():
    assert clamp(3.14, 1, 5) == 3.14
    assert clamp(0, 1.5, 5.5) == 1.5


def test_clamp_invalid_bounds():
    with pytest.raises(ValueError, match="expected upper bound"):
        clamp(5, lower=10, upper=0)


# =============================================================================
# Tests for ceil
# =============================================================================

def test_ceil_without_options():
    assert ceil(3.5) == 4
    assert ceil(3.0) == 3
    assert ceil(-3.5) == -3


def test_ceil_with_options():
    options = [1.5, 2.5, 4, 6, 10, 25, 35, 50]
    assert ceil(3.5, options=options) == 4
    assert ceil(4, options=options) == 4
    assert ceil(1.0, options=options) == 1.5


def test_ceil_unsorted_options():
    options = [50, 1.5, 10, 4, 2.5, 6, 35, 25]
    assert ceil(3.5, options=options) == 4


def test_ceil_options_exceeded():
    options = [1, 2, 3]
    with pytest.raises(ValueError, match="no ceil options greater than or equal to"):
        ceil(4, options=options)


# =============================================================================
# Tests for floor
# =============================================================================

def test_floor_without_options():
    assert floor(3.5) == 3
    assert floor(3.0) == 3
    assert floor(-3.5) == -4


def test_floor_with_options():
    options = [1.5, 2.5, 4, 6, 10, 25, 35, 50]
    assert floor(3.5, options=options) == 2.5
    assert floor(2.5, options=options) == 2.5
    assert floor(100, options=options) == 50


def test_floor_unsorted_options():
    options = [50, 1.5, 10, 4, 2.5, 6, 35, 25]
    assert floor(3.5, options=options) == 2.5


def test_floor_options_exceeded():
    options = [10, 20, 30]
    with pytest.raises(ValueError, match="no floor options less than or equal to"):
        floor(5, options=options)


# =============================================================================
# Tests for Bits
# =============================================================================

class TestBits:

    def test_init_default(self):
        b = Bits()
        assert b.val == 0
        assert b.len == 1

    def test_init_int(self):
        b = Bits(5)
        assert b.val == 5
        assert b.len == 3  # '101' is 3 bits
        assert b.as_bin() == '101'

    def test_init_int_with_explicit_len(self):
        b = Bits(5, len_=8)
        assert b.val == 5
        assert b.len == 8
        assert b.as_bin() == '00000101'

    def test_init_list(self):
        b = Bits([True, False, 1, 0])
        assert b.as_bin() == '1010'
        assert b.len == 4

    def test_init_bytes(self):
        b = Bits(b'1010')
        assert b.as_bin() == '1010'
        assert b.len == 4

    def test_init_str_bin(self):
        b = Bits('1010')
        assert b.as_bin() == '1010'
        assert b.len == 4

        empty = Bits('')
        assert empty.val == 0
        assert empty.len == 0

    def test_init_str_hex(self):
        b = Bits('0xA')
        assert b.val == 10
        assert b.len == 4

        b_lower = Bits('0x0f')
        assert b_lower.val == 15
        assert b_lower.len == 8

    def test_init_invalid_type(self):
        with pytest.raises(TypeError, match="initialized with bad type"):
            Bits(3.14)

    def test_init_negative_value(self):
        with pytest.raises(ValueError, match="cannot represent negative values"):
            Bits(-5)

    def test_init_value_exceeds_len(self):
        with pytest.raises(ValueError, match="cannot be represented with"):
            Bits(16, len_=3)

    def test_getitem_index(self):
        b = Bits('1010')
        assert b[0] is True
        assert b[1] is False
        assert b[2] is True
        assert b[3] is False

    def test_getitem_out_of_bounds(self):
        b = Bits('1010')
        with pytest.raises(IndexError):
            _ = b[4]

    def test_getitem_invalid_key_type(self):
        b = Bits('1010')
        with pytest.raises(TypeError):
            _ = b['0']

    def test_getitem_slice(self):
        b = Bits('110011')
        sliced = b[1:4]
        assert isinstance(sliced, Bits)
        assert sliced.as_bin() == '100'

    def test_len(self):
        b = Bits('10101')
        assert len(b) == 5

    def test_equality(self):
        b1 = Bits('1010')
        b2 = Bits('1010')
        b3 = Bits('101')
        b4 = Bits(10, len_=5)

        assert b1 == b2
        assert b1 != b3
        assert b1 != b4
        assert (b1 == "1010") is False

    def test_bitwise_or(self):
        b1 = Bits('1010')
        b2 = Bits('0110')
        result = b1 | b2
        assert result == Bits('1110')

        with pytest.raises(TypeError):
            _ = b1 | "1010"

    def test_bitwise_and(self):
        b1 = Bits('1010')
        b2 = Bits('0110')
        result = b1 & b2
        assert result == Bits('0010')

        with pytest.raises(TypeError):
            _ = b1 & "1010"

    def test_lshift(self):
        b = Bits('101')
        shifted = b << 2
        assert shifted.as_bin() == '10100'
        assert shifted.len == 5

    def test_rshift(self):
        b = Bits('10100')
        shifted = b >> 2
        assert shifted.as_bin() == '101'
        assert shifted.len == 3

    def test_hash(self):
        b1 = Bits('1010')
        b2 = Bits('1010')
        assert hash(b1) == hash(b2)
        assert hash(b1) == hash(10)

    def test_representations(self):
        b = Bits('1010')
        assert b.as_list() == [True, False, True, False]
        assert b.as_bin() == '1010'
        assert b.as_hex() == '0A'
        assert b.as_int() == 10
        assert b.as_bytes() == b'\x0a'

    def test_hex_padding(self):
        b = Bits('101010101')  # 9 bits
        assert b.as_hex() == '0155'
        assert b.as_bytes() == b'\x01\x55'

    def test_classmethods(self):
        b_list = Bits.from_list([True, False, True])
        assert b_list == Bits('101')

        b_bin = Bits.from_bin('1100')
        assert b_bin == Bits('1100')

        b_hex_str = Bits.from_hex('0xA')
        assert b_hex_str == Bits('1010')

        b_hex_str_no_prefix = Bits.from_hex('A')
        assert b_hex_str_no_prefix == Bits('1010')

        b_hex_bytes = Bits.from_hex(b'0xA')
        assert b_hex_bytes == Bits('1010')

        b_int = Bits.from_int(5, len_=4)
        assert b_int == Bits('0101')

        b_bytes = Bits.from_bytes(b'\x0a')
        assert b_bytes.as_int() == 10

    def test_repr(self):
        b = Bits('1010')
        assert repr(b) == "Bits('1010')"

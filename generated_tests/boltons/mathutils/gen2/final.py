import pytest
from boltons.mathutils import clamp, ceil, floor, Bits


class TestClamp:
    def test_clamp_within_bounds(self):
        assert clamp(3, 0, 5) == 3
        assert clamp(1.0, 0, 5) == 1.0

    def test_clamp_below_lower(self):
        assert clamp(-1.0, 0, 5) == 0
        assert clamp(-10, -5, 5) == -5

    def test_clamp_above_upper(self):
        assert clamp(101.0, 0, 5) == 5
        assert clamp(10, -5, 5) == 5

    def test_clamp_default_bounds(self):
        assert clamp(123, upper=5) == 5
        assert clamp(-123, lower=0) == 0
        assert clamp(42) == 42

    def test_clamp_equal_bounds(self):
        assert clamp(3, 5, 5) == 5
        assert clamp(10, 5, 5) == 5

    def test_clamp_invalid_bounds_raises_value_error(self):
        with pytest.raises(ValueError, match="expected upper bound"):
            clamp(3, lower=5, upper=2)


class TestCeil:
    def test_ceil_without_options(self):
        assert ceil(3.2) == 4
        assert ceil(3.0) == 3
        assert ceil(-3.2) == -3

    def test_ceil_with_options(self):
        csa = [1.5, 2.5, 4, 6, 10, 25, 35, 50]
        assert ceil(3.5, options=csa) == 4
        assert ceil(4, options=csa) == 4
        assert ceil(1.0, options=csa) == 1.5

    def test_ceil_with_unsorted_options(self):
        options = [10, 2.5, 50, 1.5]
        assert ceil(2.0, options=options) == 2.5

    def test_ceil_exceeds_max_option_raises_value_error(self):
        options = [1.5, 2.5, 4]
        with pytest.raises(ValueError, match="no ceil options greater than or equal to"):
            ceil(5, options=options)


class TestFloor:
    def test_floor_without_options(self):
        assert floor(3.8) == 3
        assert floor(3.0) == 3
        assert floor(-3.2) == -4

    def test_floor_with_options(self):
        csa = [1.5, 2.5, 4, 6, 10, 25, 35, 50]
        assert floor(3.5, options=csa) == 2.5
        assert floor(2.5, options=csa) == 2.5
        assert floor(100, options=csa) == 50

    def test_floor_with_unsorted_options(self):
        options = [10, 2.5, 50, 1.5]
        assert floor(3.0, options=options) == 2.5

    def test_floor_below_min_option_raises_value_error(self):
        options = [1.5, 2.5, 4]
        with pytest.raises(ValueError, match="no floor options less than or equal to"):
            floor(1.0, options=options)


class TestBits:
    def test_init_default(self):
        b = Bits()
        assert b.val == 0
        assert b.len == 1

    def test_init_int(self):
        b = Bits(5)
        assert b.val == 5
        assert b.len == 3  # '101'
        
        b_padded = Bits(5, 8)
        assert b_padded.val == 5
        assert b_padded.len == 8

    def test_init_list(self):
        b = Bits([True, False, True])
        assert b.val == 5
        assert b.len == 3

    def test_init_binary_string(self):
        b = Bits('101')
        assert b.val == 5
        assert b.len == 3

        b_bytes = Bits(b'101')
        assert b_bytes.val == 5
        assert b_bytes.len == 3

    def test_init_hex_string(self):
        b = Bits('0x0f')
        assert b.val == 15
        assert b.len == 8

    def test_init_empty_string(self):
        b = Bits('')
        assert b.val == 0
        assert b.len == 0

    def test_init_negative_value_raises_value_error(self):
        with pytest.raises(ValueError, match="Bits cannot represent negative values"):
            Bits(-1)

    def test_init_value_exceeds_len_raises_value_error(self):
        with pytest.raises(ValueError, match="cannot be represented with"):
            Bits(10, len_=2)

    def test_init_bad_type_raises_type_error(self):
        with pytest.raises(TypeError, match="initialized with bad type"):
            Bits(3.14)

    def test_getitem_single_index(self):
        b = Bits('1010')
        assert b[0] is True
        assert b[1] is False
        assert b[2] is True
        assert b[3] is False

    def test_getitem_out_of_bounds(self):
        b = Bits('101')
        with pytest.raises(IndexError):
            _ = b[3]

    def test_getitem_slice(self):
        b = Bits('1010')
        sliced = b[1:3]
        assert isinstance(sliced, Bits)
        assert sliced.as_bin() == '01'

    def test_getitem_invalid_type(self):
        b = Bits('101')
        with pytest.raises(TypeError):
            _ = b['invalid']

    def test_len(self):
        b = Bits(5, 8)
        assert len(b) == 8

    def test_equality(self):
        b1 = Bits('101')
        b2 = Bits(5, 3)
        b3 = Bits(5, 4)
        assert b1 == b2
        assert b1 != b3
        assert b1 != "101"

    def test_bitwise_or(self):
        b1 = Bits('1000')
        b2 = Bits('0010')
        res = b1 | b2
        assert res.as_bin() == '1010'
        assert res.len == 4

        with pytest.raises(TypeError):
            _ = b1 | 5

    def test_bitwise_and(self):
        b1 = Bits('1100')
        b2 = Bits('1010')
        res = b1 & b2
        assert res.as_bin() == '1000'
        assert res.len == 4

        with pytest.raises(TypeError):
            _ = b1 & 5

    def test_shift_left(self):
        b = Bits('101')
        res = b << 2
        assert res.as_bin() == '10100'
        assert res.len == 5

    def test_shift_right(self):
        b = Bits('1010')
        res = b >> 2
        assert res.as_bin() == '10'
        assert res.len == 2

    def test_hash(self):
        b1 = Bits('101')
        b2 = Bits(5, 3)
        assert hash(b1) == hash(b2)
        assert hash(b1) == hash(5)

    def test_as_list(self):
        b = Bits('101')
        assert b.as_list() == [True, False, True]

    def test_as_bin(self):
        b = Bits(5, 5)
        assert b.as_bin() == '00101'

    def test_as_hex(self):
        b = Bits('11110000')
        assert b.as_hex() == 'F0'

    def test_as_int(self):
        b = Bits('101')
        assert b.as_int() == 5

    def test_as_bytes(self):
        b = Bits('01000001')  # ASCII 'A'
        assert b.as_bytes() == b'A'

    def test_classmethod_from_list(self):
        b = Bits.from_list([True, False, True])
        assert b == Bits('101')

    def test_classmethod_from_bin(self):
        b = Bits.from_bin('101')
        assert b == Bits('101')

    def test_classmethod_from_hex(self):
        b1 = Bits.from_hex('0x0F')
        b2 = Bits.from_hex('0F')
        b3 = Bits.from_hex(b'0F')
        assert b1.val == 15
        assert b2.val == 15
        assert b3.val == 15

    def test_classmethod_from_int(self):
        b = Bits.from_int(5, 4)
        assert b.val == 5
        assert b.len == 4

    def test_classmethod_from_bytes(self):
        b = Bits.from_bytes(b'A')
        assert b.as_bin() == '01000001'

    def test_repr(self):
        b = Bits('101')
        assert repr(b) == "Bits('101')"

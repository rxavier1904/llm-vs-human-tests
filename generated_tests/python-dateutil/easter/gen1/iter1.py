import datetime
import pytest

from dateutil.easter import (
    EASTER_JULIAN,
    EASTER_ORTHODOX,
    EASTER_WESTERN,
    easter,
)


def test_constants():
    """Verifica se as constantes públicas possuem os valores numéricos esperados."""
    assert EASTER_JULIAN == 1
    assert EASTER_ORTHODOX == 2
    assert EASTER_WESTERN == 3


@pytest.mark.parametrize("invalid_method", [0, 4, -1, 10, 99])
def test_invalid_method_value_raises_value_error(invalid_method):
    """Verifica se valores inteiros de método fora do intervalo [1, 3] disparam ValueError."""
    with pytest.raises(ValueError, match="invalid method"):
        easter(2024, method=invalid_method)


@pytest.mark.parametrize("invalid_type_method", ["3", None, [1], 2.5])
def test_invalid_method_type_raises_type_error(invalid_type_method):
    """Verifica se tipos incompatíveis com a comparação de método disparam TypeError."""
    with pytest.raises(TypeError):
        easter(2024, method=invalid_type_method)


def test_default_method_is_western():
    """Verifica se o método padrão é EASTER_WESTERN (3)."""
    assert easter(2024) == easter(2024, method=EASTER_WESTERN)


@pytest.mark.parametrize(
    "year, expected_date",
    [
        (1583, datetime.date(1583, 4, 10)),
        (1600, datetime.date(1600, 4, 2)),
        (1700, datetime.date(1700, 4, 11)),
        (1800, datetime.date(1800, 4, 13)),
        (1900, datetime.date(1900, 4, 15)),
        (2000, datetime.date(2000, 4, 23)),
        (2020, datetime.date(2020, 4, 12)),
        (2021, datetime.date(2021, 4, 4)),
        (2022, datetime.date(2022, 4, 17)),
        (2023, datetime.date(2023, 4, 9)),
        (2024, datetime.date(2024, 3, 31)),
        (2025, datetime.date(2025, 4, 20)),
        (4099, datetime.date(4099, 4, 19)),
    ],
)
def test_easter_western(year, expected_date):
    """Testa o cálculo da Páscoa pelo método ocidental (Gregoriano)."""
    result = easter(year, method=EASTER_WESTERN)
    assert isinstance(result, datetime.date)
    assert result == expected_date


@pytest.mark.parametrize(
    "year, expected_date",
    [
        (1583, datetime.date(1583, 4, 10)),
        (1600, datetime.date(1600, 4, 2)),
        (1601, datetime.date(1601, 4, 22)),
        (1900, datetime.date(1900, 4, 22)),
        (2000, datetime.date(2000, 4, 30)),
        (2020, datetime.date(2020, 4, 19)),
        (2024, datetime.date(2024, 5, 5)),
        (2025, datetime.date(2025, 4, 20)),
    ],
)
def test_easter_orthodox(year, expected_date):
    """Testa o cálculo da Páscoa Ortodoxa (convertida para o calendário Gregoriano)."""
    result = easter(year, method=EASTER_ORTHODOX)
    assert isinstance(result, datetime.date)
    assert result == expected_date


@pytest.mark.parametrize(
    "year, expected_date",
    [
        (326, datetime.date(326, 4, 3)),
        (1583, datetime.date(1583, 3, 31)),
        (2020, datetime.date(2020, 4, 6)),
        (2024, datetime.date(2024, 4, 22)),
    ],
)
def test_easter_julian(year, expected_date):
    """Testa o cálculo da Páscoa pelo método Juliano original."""
    result = easter(year, method=EASTER_JULIAN)
    assert isinstance(result, datetime.date)
    assert result == expected_date


def test_orthodox_year_1600_boundary():
    """Testa a transição do ajuste de conversão e para o ano 1600 no método Ortodoxo."""
    res_1600 = easter(1600, method=EASTER_ORTHODOX)
    res_1601 = easter(1601, method=EASTER_ORTHODOX)

    assert isinstance(res_1600, datetime.date)
    assert isinstance(res_1601, datetime.date)

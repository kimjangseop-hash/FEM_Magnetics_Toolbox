
import pytest

from peri_magnetics.models.peri_core_effective_parameters import calculate


@pytest.mark.parametrize(
    "geometry, dimensions, expected",
    [
        (
            "EE",
            {
                "A": 16.1, "B": 7.3, "C": 5.0,
                "D": 11.8, "E": 4.0, "F": 5.2,
            },
            (20.79, 33.24, 691.28),
        ),
        (
            "ER",
            {
                "A": 42.15, "B": 21, "C": 14.7,
                "D": 31, "E": 14.7, "F": 15.6,
            },
            (170.32, 98.69, 16809.13),
        ),
        (
            "EQ",
            {
                "A": 30, "B": 8, "C": 20,
                "D1": 26, "D2": 19.45, "E": 11, "F": 5.3,
            },
            (107.89, 47.54, 5129.33),
        ),
        (
            "EFD",
            {
                "A": 30, "B": 15, "C1": 9.1, "C2": 4.9,
                "D": 22.4, "E": 14.6, "F": 11.2,
                "q": 1, "K": 0.75,
            },
            (69.31, 67.96, 4710.57),
        ),
        (
            "PQ",
            {
                "A": 26.5, "B": 12.375, "C": 19,
                "D": 8.05, "E": 22.5, "F": 12, "G": 16,
            },
            (126.62, 53.99, 6836.60),
        ),
    ],
)
def test_geometry_calculations(geometry, dimensions, expected):
    result = calculate(geometry, dimensions)

    assert result.ae_mm2 == pytest.approx(expected[0], rel=0.01)
    assert result.le_mm == pytest.approx(expected[1], rel=0.01)
    assert result.ve_mm3 == pytest.approx(expected[2], rel=0.01)


def test_pq_j_l_approximation():
    dimensions = {
        "A": 26.5, "B": 12.375, "C": 19,
        "D": 8.05, "E": 22.5, "F": 12, "G": 16,
    }

    result = calculate("PQ", dimensions)

    assert result.approximation_used is True
    assert result.approximated_dimensions == ("J", "L")
    assert result.pq_j_used_mm == pytest.approx(6.0)
    assert result.pq_l_used_mm == pytest.approx(14.3333333333)


@pytest.mark.parametrize(
    "geometry, dimensions",
    [
        ("EE", {
            "A": 16.1, "B": 7.3, "C": 0,
            "D": 11.8, "E": 4.0, "F": 5.2,
        }),
        ("ER", {
            "A": 42.15, "B": 21, "C": 14.7,
            "D": 31, "E": 14.7, "F": 22,
        }),
        ("EQ", {
            "A": 30, "B": 8, "C": 20,
            "D1": 26, "D2": 0, "E": 11, "F": 5.3,
        }),
        ("EFD", {
            "A": 30, "B": 15, "C1": 9.1, "C2": 4.9,
            "D": 22.4, "E": 23, "F": 11.2,
            "q": 1, "K": 0.75,
        }),
        ("PQ", {
            "A": 26.5, "B": 12.375, "C": 19,
            "D": 8.05, "E": 22.5, "F": 23, "G": 16,
        }),
    ],
)
def test_invalid_geometry_dimensions_are_rejected(geometry, dimensions):
    with pytest.raises(ValueError):
        calculate(geometry, dimensions)

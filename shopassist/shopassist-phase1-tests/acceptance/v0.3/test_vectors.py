"""v0.3 lab: vector maths by hand in lab/vectors.py (no numpy inside your functions).

Required API: dot(a, b), norm(a), cosine(a, b) on plain Python lists of floats.
"""
import math
import pytest
from vectors import dot, norm, cosine


def test_dot():
    assert dot([1, 2, 3], [4, 5, 6]) == 32


def test_norm():
    assert norm([3, 4]) == pytest.approx(5.0)


def test_cosine_identical_is_one():
    assert cosine([1, 2, 3], [1, 2, 3]) == pytest.approx(1.0)


def test_cosine_orthogonal_is_zero():
    assert cosine([1, 0], [0, 1]) == pytest.approx(0.0)


def test_cosine_opposite_is_minus_one():
    assert cosine([1, 2], [-1, -2]) == pytest.approx(-1.0)


def test_cosine_ignores_length():
    assert cosine([1, 1], [10, 10]) == pytest.approx(1.0)


def test_length_mismatch_raises():
    with pytest.raises(ValueError):
        dot([1, 2], [1, 2, 3])

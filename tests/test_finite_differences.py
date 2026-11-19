"""Tests for finite-difference derivative operators."""

import numpy as np
import pytest

from minipde.finite_differences import first_derivative, second_derivative


def test_derivatives_are_exact_for_a_quadratic_on_uniform_mesh() -> None:
    """The stencils reproduce first and second derivatives of a quadratic."""
    mesh = np.linspace(-1.0, 1.0, 5)
    values = mesh**2 + 3.0 * mesh + 1.0

    np.testing.assert_allclose(first_derivative(mesh, values), 2.0 * mesh + 3.0)
    np.testing.assert_allclose(second_derivative(mesh, values), 2.0)


def test_second_derivative_supports_three_mesh_points() -> None:
    mesh = np.array([0.0, 0.5, 1.0])
    values = mesh**2

    np.testing.assert_allclose(second_derivative(mesh, values), 2.0)


@pytest.mark.parametrize(
    ("mesh", "values", "message"),
    [
        ([0.0, 1.0], [0.0, 1.0], "at least 3"),
        ([0.0, 0.5, 1.1], [0.0, 0.25, 1.21], "equally spaced"),
        ([0.0, 0.5, 1.0], [0.0, 0.25], "same number"),
        ([[0.0, 0.5, 1.0]], [[0.0, 0.25, 1.0]], "one-dimensional"),
    ],
)
def test_first_derivative_rejects_invalid_inputs(
    mesh: list[float] | list[list[float]],
    values: list[float] | list[list[float]],
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        first_derivative(mesh, values)

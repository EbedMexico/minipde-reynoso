"""Tests for the operatos1 finite-difference operators."""

import numpy as np

from minipde.operatos1 import first_derivative, second_derivative


def test_derivative_operators_work_from_operatos1() -> None:
    """Both operators calculate derivatives on an equally spaced mesh."""
    mesh = np.linspace(-1.0, 1.0, 5)
    values = mesh**2 + 3.0 * mesh + 1.0

    np.testing.assert_allclose(first_derivative(mesh, values), 2.0 * mesh + 3.0)
    np.testing.assert_allclose(second_derivative(mesh, values), 2.0)

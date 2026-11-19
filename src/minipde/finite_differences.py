"""Finite-difference derivative operators for one-dimensional uniform meshes."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def _validate_inputs(
    x: ArrayLike, values: ArrayLike
) -> tuple[NDArray[np.float64], NDArray[np.float64], float]:
    """Convert and validate a mesh and its associated solution values."""
    mesh = np.asarray(x, dtype=np.float64)
    solution = np.asarray(values, dtype=np.float64)

    if mesh.ndim != 1 or solution.ndim != 1:
        raise ValueError("x and values must be one-dimensional arrays")
    if mesh.size != solution.size:
        raise ValueError("x and values must have the same number of elements")
    if mesh.size < 3:
        raise ValueError("at least 3 mesh points are required")

    spacings = np.diff(mesh)
    spacing = spacings[0]
    if not np.isfinite(spacings).all() or spacing == 0.0:
        raise ValueError("x must be a finite, strictly monotone, equally spaced mesh")
    if not np.allclose(spacings, spacing, rtol=1e-10, atol=0.0):
        raise ValueError("x must be an equally spaced mesh")

    return mesh, solution, spacing


def first_derivative(x: ArrayLike, values: ArrayLike) -> NDArray[np.float64]:
    """Approximate the first derivative on an equally spaced mesh.

    Uses centered differences at interior points and second-order one-sided
    differences at the endpoints.
    """
    _, solution, spacing = _validate_inputs(x, values)
    derivative = np.empty_like(solution)

    derivative[1:-1] = (solution[2:] - solution[:-2]) / (2.0 * spacing)
    derivative[0] = (
        -3.0 * solution[0] + 4.0 * solution[1] - solution[2]
    ) / (2.0 * spacing)
    derivative[-1] = (
        3.0 * solution[-1] - 4.0 * solution[-2] + solution[-3]
    ) / (2.0 * spacing)

    return derivative


def second_derivative(x: ArrayLike, values: ArrayLike) -> NDArray[np.float64]:
    """Approximate the second derivative on an equally spaced mesh.

    Uses centered differences at interior points and second-order one-sided
    differences at the endpoints.
    """
    _, solution, spacing = _validate_inputs(x, values)
    derivative = np.empty_like(solution)
    spacing_squared = spacing**2

    derivative[1:-1] = (
        solution[:-2] - 2.0 * solution[1:-1] + solution[2:]
    ) / spacing_squared

    if solution.size == 3:
        derivative[0] = derivative[1]
        derivative[-1] = derivative[1]
    else:
        derivative[0] = (
            2.0 * solution[0]
            - 5.0 * solution[1]
            + 4.0 * solution[2]
            - solution[3]
        ) / spacing_squared
        derivative[-1] = (
            2.0 * solution[-1]
            - 5.0 * solution[-2]
            + 4.0 * solution[-3]
            - solution[-4]
        ) / spacing_squared

    return derivative

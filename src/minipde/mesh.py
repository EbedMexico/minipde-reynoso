"""Mesh generation utilities."""

from __future__ import annotations

import numpy as np


def uniform_mesh(x_min: float, x_max: float, n_points: int) -> np.ndarray:
    """Generate an equally spaced one-dimensional mesh.

    Parameters
    ----------
    x_min, x_max
        Endpoints of the domain.
    n_points
        Number of points in the mesh. Must be at least two.

    Returns
    -------
    numpy.ndarray
        The mesh points, including both domain endpoints.
    """
    if n_points < 2:
        raise ValueError("n_points must be at least 2")

    return np.linspace(x_min, x_max, n_points)

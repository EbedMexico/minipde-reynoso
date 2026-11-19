"""Tests for the mesh1 module."""

import numpy as np

from minipde.mesh1 import uniform_mesh


def test_uniform_mesh_is_available_from_mesh1() -> None:
    """The mesh1 module exposes the equally spaced mesh generator."""
    mesh = uniform_mesh(0.0, 1.0, 3)

    np.testing.assert_allclose(mesh, [0.0, 0.5, 1.0])

"""Tests for mesh generation utilities."""

import numpy as np
import pytest

from minipde.mesh import uniform_mesh


def test_uniform_mesh_includes_endpoints_and_has_equal_spacing() -> None:
    """The mesh must include both endpoints and use equal spacing."""
    mesh = uniform_mesh(-1.0, 1.0, 5)

    assert len(mesh) == 5
    assert mesh[0] == -1.0
    assert mesh[-1] == 1.0
    np.testing.assert_allclose(np.diff(mesh), 0.5)


def test_uniform_mesh_requires_at_least_two_points() -> None:
    """A mesh needs at least two points to span a domain."""
    with pytest.raises(ValueError, match="at least 2"):
        uniform_mesh(0.0, 1.0, 1)

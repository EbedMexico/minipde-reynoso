"""Boundary-condition containers and validation."""

from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class DirichletRobin:
    u_left: float
    h_right: float
    u_infinity: float

    def validate(self) -> None:
        values = np.asarray(
            [self.u_left, self.h_right, self.u_infinity],
            dtype=float,
        )
        if not np.all(np.isfinite(values)):
            raise ValueError("boundary data must be finite")
        if self.h_right < 0:
            raise ValueError("Robin coefficient h_right must be non-negative")

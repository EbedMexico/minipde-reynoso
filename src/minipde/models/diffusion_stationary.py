"""Conservative finite differences for stationary 1-D diffusion."""

from dataclasses import dataclass

import numpy as np
from scipy.sparse import diags

from minipde.boundary_conditions import DirichletRobin
from minipde.linear_solvers import thomas
from minipde.mesh import uniform_grid


@dataclass(frozen=True)
class DiffusionProblem:
    length: float
    conductivity: object
    source: object
    boundary: DirichletRobin

    def validate(self) -> None:
        if not np.isfinite(self.length) or self.length <= 0:
            raise ValueError("length must be finite and positive")
        self.boundary.validate()


def harmonic_interface(k_left: float, k_right: float) -> float:
    if k_left <= 0 or k_right <= 0:
        raise ValueError("conductivity must be positive")
    return 2.0 * k_left * k_right / (k_left + k_right)


def assemble_diffusion_stationary(
    problem: DiffusionProblem,
    node_count: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Assemble the conservative tridiagonal system with Dirichlet-Robin data."""
    if isinstance(node_count, bool) or not isinstance(node_count, (int, np.integer)):
        raise TypeError("node_count must be an integer")
    if node_count < 3:
        raise ValueError("node_count must be at least 3")
    problem.validate()

    x = uniform_grid(0.0, problem.length, int(node_count))
    h = float(x[1] - x[0])
    k = np.asarray(problem.conductivity(x), dtype=float)
    q = np.asarray(problem.source(x), dtype=float)

    if k.shape != x.shape or q.shape != x.shape:
        raise ValueError("conductivity and source must match the mesh")
    if not np.all(np.isfinite(k)) or np.any(k <= 0):
        raise ValueError("conductivity must be finite and strictly positive")
    if not np.all(np.isfinite(q)):
        raise ValueError("source must be finite")

    n = x.size
    lower = np.zeros(n - 1)
    diagonal = np.zeros(n)
    upper = np.zeros(n - 1)
    b = q.copy()

    diagonal[0] = 1.0
    upper[0] = 0.0
    b[0] = problem.boundary.u_left

    k_interfaces = np.empty(n - 1)
    for i in range(n - 1):
        k_interfaces[i] = harmonic_interface(k[i], k[i + 1])

    for i in range(1, n - 1):
        k_minus = k_interfaces[i - 1]
        k_plus = k_interfaces[i]
        lower[i - 1] = -k_minus / (h * h)
        diagonal[i] = (k_minus + k_plus) / (h * h)
        upper[i] = -k_plus / (h * h)

    # Backward finite-difference approximation of u'(L), combined with the
    # Robin condition. This is valid for the cell-centered conservative stencil.
    k_right = k[-1]
    robin_h = problem.boundary.h_right
    lower[-1] = k_right / h
    diagonal[-1] = -(k_right / h + robin_h)
    b[-1] = -robin_h * problem.boundary.u_infinity

    A = diags(
        diagonals=(lower, diagonal, upper),
        offsets=(-1, 0, 1),
        shape=(n, n),
        format="csr",
    )
    return A, b, x


def solve_diffusion_stationary(
    problem: DiffusionProblem,
    node_count: int,
    method: str = "thomas",
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Solve with Thomas by default and return (u, x, residual matrix RHS)."""
    A, b, x = assemble_diffusion_stationary(problem, node_count)
    if method == "thomas":
        dense = A.toarray()
        u = thomas(
            np.diag(dense, -1),
            np.diag(dense),
            np.diag(dense, 1),
            b,
        )
    elif method in {"dense_direct", "numpy"}:
        u = np.linalg.solve(A.toarray(), b)
    elif method in {"sparse_direct", "scipy"}:
        from scipy.sparse.linalg import spsolve

        u = spsolve(A, b)
    else:
        raise ValueError("unknown method")
    return np.asarray(u, dtype=float), x, b


def residual_norm(A: object, u: np.ndarray, b: np.ndarray) -> float:
    residual = np.asarray(A @ u - b, dtype=float).ravel()
    return float(np.linalg.norm(residual, ord=np.inf))


def discrete_l2_error(u: np.ndarray, exact: np.ndarray, h: float) -> float:
    u = np.asarray(u, dtype=float)
    exact = np.asarray(exact, dtype=float)
    if u.shape != exact.shape:
        raise ValueError("numerical and exact arrays must have equal shapes")
    return float(np.sqrt(h * np.sum((u - exact) ** 2)))


def observed_orders(h: np.ndarray, errors: np.ndarray) -> np.ndarray:
    h = np.asarray(h, dtype=float)
    errors = np.asarray(errors, dtype=float)
    if h.shape != errors.shape or h.size < 2:
        raise ValueError("h and error arrays must be compatible")
    if np.any(h <= 0) or np.any(errors <= 0):
        raise ValueError("h and errors must be positive")
    return np.log(errors[:-1] / errors[1:]) / np.log(h[:-1] / h[1:])


def global_balance(
    x: np.ndarray,
    u: np.ndarray,
    conductivity: object,
    source: object,
) -> float:
    """Calculate the conservative global-energy balance defect."""
    h = float(x[1] - x[0])
    k = np.asarray(conductivity(x), dtype=float)
    q = np.asarray(source(x), dtype=float)

    u_left = (u[1] - u[0]) / h
    u_right = (u[-1] - u[-2]) / h
    left_flux = k[0] * u_left
    right_flux = k[-1] * u_right
    integral_q = float(np.trapezoid(q, x))
    return float(abs(left_flux - right_flux - integral_q))

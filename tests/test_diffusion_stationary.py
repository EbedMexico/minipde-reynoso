import numpy as np

from minipde import (
    DirichletRobin,
    DiffusionProblem,
    assemble_diffusion_stationary,
    harmonic_interface,
    solve_diffusion_stationary,
)


def manufactured_exact(x):
    return 1.0 + 0.1 * x + 0.2 * np.sin(np.pi * x)


def conductivity(x):
    return 1.0 + 0.5 * x + 0.2 * np.sin(np.pi * x)


def manufactured_source(x):
    k = conductivity(x)
    kp = 0.5 + 0.2 * np.pi * np.cos(np.pi * x)
    up = 0.1 + 0.2 * np.pi * np.cos(np.pi * x)
    upp = -0.2 * np.pi**2 * np.sin(np.pi * x)
    return -(kp * up + k * upp)


def boundary():
    h = 4.0
    u_exact_right = manufactured_exact(1.0)
    k_right = conductivity(np.array([1.0]))[0]
    u_prime_right = 0.1 + 0.2 * np.pi * np.cos(np.pi)
    u_infinity = u_exact_right + k_right * u_prime_right / h
    return DirichletRobin(
        u_left=manufactured_exact(0.0),
        h_right=h,
        u_infinity=u_infinity,
    )


def test_assembly_is_tridiagonal_and_uses_harmonic_interface():
    problem = DiffusionProblem(1.0, conductivity, manufactured_source, boundary())
    A, b, x = assemble_diffusion_stationary(problem, 21)

    assert A.shape == (21, 21)
    dense = A.toarray()
    rows, cols = np.where(dense != 0)
    assert np.all(np.abs(rows - cols) <= 1)
    assert harmonic_interface(1.0, 3.0) == 1.5
    assert np.isfinite(b).all()
    assert x[0] == 0.0 and x[-1] == 1.0


def test_dirichlet_and_robin_conditions():
    problem = DiffusionProblem(1.0, conductivity, manufactured_source, boundary())
    u, x, b = solve_diffusion_stationary(problem, 81)
    A, _, _ = assemble_diffusion_stationary(problem, 81)

    assert u[0] == 1.0
    assert np.max(np.abs(A @ u - b)) < 1e-7

    h = x[1] - x[0]
    k_right = conductivity(np.array([x[-1]]))[0]
    robin_residual = (
        -k_right * (u[-1] - u[-2]) / h
        - problem.boundary.h_right
        * (u[-1] - problem.boundary.u_infinity)
    )
    assert abs(robin_residual) < 1.0e-5


def test_manufactured_solution_reference_and_convergence():
    problem = DiffusionProblem(1.0, conductivity, manufactured_source, boundary())
    errors = []

    for n in (21, 41, 81, 161):
        u, x, _ = solve_diffusion_stationary(problem, n)
        h = x[1] - x[0]
        exact = manufactured_exact(x)
        errors.append(np.sqrt(h * np.sum((u - exact) ** 2)))

    orders = np.log2(np.array(errors[:-1]) / np.array(errors[1:]))
    assert np.all(orders > 1.5)

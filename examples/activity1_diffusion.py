"""Reproducible Activity 1 convergence and physical-case study."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from minipde import (
    DirichletRobin,
    DiffusionProblem,
    assemble_diffusion_stationary,
    global_balance,
    observed_orders,
    residual_norm,
    solve_diffusion_stationary,
)


L = 1.0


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


def manufactured_boundary():
    h_right = 4.0
    u_right = manufactured_exact(L)
    u_prime_right = 0.1 + 0.2 * np.pi * np.cos(np.pi * L)
    k_right = conductivity(np.array([L]))[0]
    u_infinity = u_right + k_right * u_prime_right / h_right
    return DirichletRobin(1.0, h_right, u_infinity)


def run_manufactured():
    problem = DiffusionProblem(
        L,
        conductivity,
        manufactured_source,
        manufactured_boundary(),
    )
    sizes = (21, 41, 81, 161)
    hs = []
    linf_errors = []
    l2_errors = []
    residuals = []
    balances = []

    root = Path(__file__).resolve().parents[1]
    figures = root / "figures"
    reports = root / "reports"
    figures.mkdir(exist_ok=True)
    reports.mkdir(exist_ok=True)

    for n in sizes:
        u, x, b = solve_diffusion_stationary(problem, n)
        A, _, _ = assemble_diffusion_stationary(problem, n)
        exact = manufactured_exact(x)
        h = float(x[1] - x[0])
        hs.append(h)
        linf_errors.append(float(np.max(np.abs(u - exact))))
        l2_errors.append(float(np.sqrt(h * np.sum((u - exact) ** 2))))
        residuals.append(residual_norm(A, u, b))
        balances.append(global_balance(x, u, conductivity, manufactured_source))

    orders_linf = [float("nan")] + observed_orders(
        np.array(hs),
        np.array(linf_errors),
    ).tolist()
    orders_l2 = [float("nan")] + observed_orders(
        np.array(hs),
        np.array(l2_errors),
    ).tolist()

    csv_path = reports / "actividad1_results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            ["N", "h", "Error Linf", "Error L2",
             "p Linf", "p L2", "Residuo", "Balance"]
        )
        for row in zip(
            sizes, hs, linf_errors, l2_errors,
            orders_linf, orders_l2, residuals, balances,
        ):
            writer.writerow(row)

    u, x, _ = solve_diffusion_stationary(problem, 161)
    exact = manufactured_exact(x)
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ax.plot(x, exact, "k-", label="Solución exacta")
    ax.plot(x, u, "o", markevery=8, label="Solución numérica (N=161)")
    ax.set_xlabel("Posición x (m)")
    ax.set_ylabel("Temperatura u (K)")
    ax.set_title("Caso manufacturado con k(x) variable")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "actividad1_solucion_manufacturada.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ax.loglog(hs, linf_errors, "o-", label=r"$L^\infty$")
    ax.loglog(hs, l2_errors, "s-", label=r"$L^2$ discreta")
    h_ref = np.array(hs)
    scale = linf_errors[0] / hs[0] ** 2
    ax.loglog(h_ref, scale * h_ref**2, "--", label=r"$O(h^2)$")
    ax.set_xlabel("Paso de malla h (m)")
    ax.set_ylabel("Error")
    ax.set_title("Convergencia del caso manufacturado")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "actividad1_convergencia.png", dpi=180)
    plt.close(fig)

    return sizes, hs, linf_errors, l2_errors, residuals, balances


def run_physical_case():
    k = lambda x: 2.0 + 0.8 * np.tanh(5.0 * (x - 0.5))
    q = lambda x: 120.0 * np.exp(-40.0 * (x - 0.65) ** 2)
    boundary = DirichletRobin(u_left=350.0, h_right=18.0, u_infinity=300.0)
    problem = DiffusionProblem(L, k, q, boundary)
    u, x, _ = solve_diffusion_stationary(problem, 161)

    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ax.plot(x, u, "b-", label="Perfil físico")
    ax.plot(x, k(x), "r--", label="Conductividad k(x)")
    ax.set_xlabel("Posición x (m)")
    ax.set_ylabel("Temperatura u (K) / conductividad k (W m⁻¹ K⁻¹)")
    ax.set_title("Caso físico con conductividad variable")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(
        Path(__file__).resolve().parents[1]
        / "figures"
        / "actividad1_caso_fisico.png",
        dpi=180,
    )
    plt.close(fig)


if __name__ == "__main__":
    sizes, hs, linf, l2, residuals, balances = run_manufactured()
    run_physical_case()
    print("N,h,ErrorLinf,ErrorL2,Residuo,Balance")
    for row in zip(sizes, hs, linf, l2, residuals, balances):
        print(",".join(f"{value:.6e}" for value in row))

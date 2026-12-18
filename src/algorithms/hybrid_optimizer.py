"""Optimizador híbrido cuántico-clásico Maestro_Multiescala (ALGMATH-04).

Autoría: Lázaro López Paz (El Prat de Llobregat, Barcelona, España) & Inteligencia Artificial.
Clasificación: [MODELO] Algoritmo Maestro_Multiescala con compresión logarítmica y variable compleja.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

from src.quantum_core.ansatz_hamiltonian import parameterized_hamiltonian_expectation


def complex_metamaterial_response(omega_rad_s: float, omega_res: float = 1e11, gamma: float = 5e9) -> complex:
    """[MODELO] Permitividad efectiva compleja epsilon(omega) = eps_inf - omega_p^2 / (omega^2 + i*gamma*omega)."""
    eps_inf = 1.0
    omega_p = 0.4 * omega_res
    denom = (omega_rad_s ** 2 - omega_res ** 2) + 1j * gamma * omega_rad_s
    return complex(eps_inf - (omega_p ** 2) / denom)


def logarithmic_observable(signal_val: float, ref_val: float = 1e-12) -> float:
    """[MODELO] Transformación logarítmica S_log = log10(|S / S_ref| + 1)."""
    return float(np.log10(abs(signal_val) / max(ref_val, 1e-30) + 1.0))


def maestro_multiescala(
    theta_init: np.ndarray | None = None,
    lambda_log: float = 0.05,
    tol: float = 1e-6,
) -> dict[str, object]:
    """Ejecuta el bucle híbrido Maestro_Multiescala minimizando J(theta)."""
    if theta_init is None:
        theta_init = np.array([0.8, 0.4], dtype=float)

    def objective(theta: np.ndarray) -> float:
        e_q = parameterized_hamiltonian_expectation(theta)
        reg = lambda_log * float(np.sum(np.log1p(theta ** 2)))
        return e_q + reg

    res = minimize(objective, theta_init, method="BFGS", tol=tol)
    eps_c = complex_metamaterial_response(1.0e11)
    return {
        "converged": bool(res.success),
        "theta_opt": [float(v) for v in res.x],
        "j_opt": float(res.fun),
        "n_iter": int(res.nit),
        "eps_real": float(np.real(eps_c)),
        "eps_imag": float(np.imag(eps_c)),
    }

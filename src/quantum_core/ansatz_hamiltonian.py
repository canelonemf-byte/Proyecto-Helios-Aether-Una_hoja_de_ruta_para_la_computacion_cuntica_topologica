"""Núcleo cuántico (QMETA-02 / SUB-Q-CIRC) para Proyecto Helios-Aether.

Autoría: Lázaro López Paz (El Prat de Llobregat, Barcelona, España) & Inteligencia Artificial.
Clasificación: [HECHO] álgebra de Clifford / Jordan-Wigner; [MODELO] simulación de braiding y H(theta).
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import expm


I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.array([[1, 0], [0, -1]], dtype=complex)
H_GATE = (1.0 / np.sqrt(2.0)) * np.array([[1, 1], [1, -1]], dtype=complex)
CNOT_01 = np.array(
    [
        [1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 0, 1],
        [0, 0, 1, 0],
    ],
    dtype=complex,
)


def rz(theta: float) -> np.ndarray:
    return np.array(
        [[np.exp(-1j * theta / 2.0), 0], [0, np.exp(1j * theta / 2.0)]],
        dtype=complex,
    )


def majorana_operators_jw() -> list[np.ndarray]:
    """[HECHO] Representación exacta de Jordan-Wigner de 4 modos de Majorana en 2 qubits."""
    g1 = np.kron(X, I2)
    g2 = np.kron(Y, I2)
    g3 = np.kron(Z, X)
    g4 = np.kron(Z, Y)
    return [g1, g2, g3, g4]


def verify_clifford_algebra() -> float:
    """Verifica {gamma_i, gamma_j} = 2 delta_ij I. Retorna el error máximo de Frobenius."""
    gammas = majorana_operators_jw()
    eye4 = np.eye(4, dtype=complex)
    max_err = 0.0
    for i in range(4):
        for j in range(4):
            anticomm = gammas[i] @ gammas[j] + gammas[j] @ gammas[i]
            target = 2.0 * (1.0 if i == j else 0.0) * eye4
            err = float(np.linalg.norm(anticomm - target))
            if err > max_err:
                max_err = err
    return max_err


def braiding_unitary(i: int, j: int) -> np.ndarray:
    """[MODELO] Operador de trenzado no abeliano B_ij = exp((pi/4) * gamma_i * gamma_j)."""
    gammas = majorana_operators_jw()
    return expm((np.pi / 4.0) * (gammas[i] @ gammas[j]))


def circuit_b12() -> np.ndarray:
    return np.kron(rz(-np.pi / 2.0), I2)


def circuit_b23() -> np.ndarray:
    u_h = np.kron(H_GATE, H_GATE)
    u_rz = np.kron(I2, rz(-np.pi / 2.0))
    return u_h @ CNOT_01 @ u_rz @ CNOT_01 @ u_h


def circuit_b34() -> np.ndarray:
    return np.kron(I2, rz(-np.pi / 2.0))


def verify_braiding_and_qasm_equivalence() -> dict[str, float]:
    """Compara matrices exactas B_ij vs descomposición de puertas OpenQASM (H, CNOT, Rz)."""
    b12_exact = braiding_unitary(0, 1)
    b23_exact = braiding_unitary(1, 2)
    b34_exact = braiding_unitary(2, 3)

    # Alineación de fase global en U(4)
    def phase_aligned_err(u_a: np.ndarray, u_b: np.ndarray) -> float:
        overlap = np.trace(u_a.conj().T @ u_b)
        phase = overlap / np.abs(overlap) if np.abs(overlap) > 0 else 1.0
        return float(np.linalg.norm(u_a - phase * u_b))

    comm_norm = float(np.linalg.norm(b12_exact @ b23_exact - b23_exact @ b12_exact))
    return {
        "clifford_max_err": verify_clifford_algebra(),
        "err_b12_frobenius": phase_aligned_err(b12_exact, circuit_b12()),
        "err_b23_frobenius": phase_aligned_err(b23_exact, circuit_b23()),
        "err_b34_frobenius": phase_aligned_err(b34_exact, circuit_b34()),
        "commutator_b12_b23_norm": comm_norm,
    }


def parameterized_hamiltonian_expectation(theta: np.ndarray) -> float:
    """[MODELO] Valor esperado <psi(theta)|H(theta)|psi(theta)> para ansatz topológico 2-qubit."""
    t0, t1 = float(theta[0]), float(theta[1])
    gammas = majorana_operators_jw()
    # H_eff = i * (cos(t0)*g1*g2 + sin(t1)*g3*g4 + 0.5*g2*g3)
    h_eff = 1j * (
        np.cos(t0) * (gammas[0] @ gammas[1])
        + np.sin(t1) * (gammas[2] @ gammas[3])
        + 0.5 * (gammas[1] @ gammas[2])
    )
    # Hermitizar numéricamente
    h_eff = 0.5 * (h_eff + h_eff.conj().T)
    psi = np.kron(rz(t0), rz(t1)) @ np.array([1.0, 0.0, 0.0, 0.0], dtype=complex)
    return float(np.real(psi.conj().T @ h_eff @ psi))

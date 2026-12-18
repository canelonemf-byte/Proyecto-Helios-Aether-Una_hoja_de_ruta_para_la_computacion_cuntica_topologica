"""Emulador NISQ local para el circuito OpenQASM 3.0 de Helios-Aether.

Simula la secuencia B_23 * B_12 sobre |+0> (lectura interferométrica en base X)
comparando el resultado ideal frente a ruido típico de procesadores NISQ
(error de puerta CNOT p_cx, error de puerta de 1 qubit p_1q y error de lectura p_ro).

Autoría: Lázaro López Paz (El Prat de Llobregat, Barcelona, España) & Inteligencia Artificial.
"""

from __future__ import annotations

import json
import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.array([[1, 0], [0, -1]], dtype=complex)
H = (1.0 / np.sqrt(2.0)) * np.array([[1, 1], [1, -1]], dtype=complex)


def rz(theta: float) -> np.ndarray:
    return np.array(
        [[np.exp(-0.5j * theta), 0], [0, np.exp(0.5j * theta)]], dtype=complex
    )


def kron2(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.kron(a, b)


CNOT_01 = np.array(
    [
        [1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 0, 1],
        [0, 0, 1, 0],
    ],
    dtype=complex,
)

PAULIS_1Q = [I2, X, Y, Z]
PAULIS_2Q = [kron2(a, b) for a in PAULIS_1Q for b in PAULIS_1Q]


def apply_unitary(rho: np.ndarray, u: np.ndarray) -> np.ndarray:
    return u @ rho @ u.conj().T


def depolarizing_1q(rho: np.ndarray, qubit: int, p: float) -> np.ndarray:
    if p <= 0.0:
        return rho
    out = (1.0 - p) * rho
    for pauli in (X, Y, Z):
        u = kron2(pauli, I2) if qubit == 0 else kron2(I2, pauli)
        out = out + (p / 3.0) * (u @ rho @ u.conj().T)
    return out


def depolarizing_2q(rho: np.ndarray, p: float) -> np.ndarray:
    if p <= 0.0:
        return rho
    out = (1.0 - p) * rho
    for pauli in PAULIS_2Q[1:]:
        out = out + (p / 15.0) * (pauli @ rho @ pauli.conj().T)
    return out


def simulate_helios_qasm3_nisq(
    p_1q: float = 5e-4,
    p_cx: float = 1e-2,
    p_ro: float = 1.5e-2,
) -> dict[str, object]:
    """Ejecuta la matriz densidad del circuito QASM3 en régimen ideal y ruidoso."""
    psi0 = np.zeros(4, dtype=complex)
    psi0[0] = 1.0
    rho_ideal = np.outer(psi0, psi0.conj())
    rho_noisy = rho_ideal.copy()

    # Secuencia exacta de helios_majorana_braiding_qasm3.qasm
    single_gates = [
        (kron2(H, I2), 0),
        (kron2(rz(-np.pi / 2), I2), 0),
        (kron2(H, I2), 0),
        (kron2(I2, H), 1),
    ]
    for u, q in single_gates:
        rho_ideal = apply_unitary(rho_ideal, u)
        rho_noisy = depolarizing_1q(apply_unitary(rho_noisy, u), q, p_1q)

    rho_ideal = apply_unitary(rho_ideal, CNOT_01)
    rho_noisy = depolarizing_2q(apply_unitary(rho_noisy, CNOT_01), p_cx)

    rho_ideal = apply_unitary(rho_ideal, kron2(I2, rz(-np.pi / 2)))
    rho_noisy = depolarizing_1q(
        apply_unitary(rho_noisy, kron2(I2, rz(-np.pi / 2))), 1, p_1q
    )

    rho_ideal = apply_unitary(rho_ideal, CNOT_01)
    rho_noisy = depolarizing_2q(apply_unitary(rho_noisy, CNOT_01), p_cx)

    for u, q in [
        (kron2(H, I2), 0),
        (kron2(I2, H), 1),
        (kron2(H, I2), 0),
    ]:
        rho_ideal = apply_unitary(rho_ideal, u)
        rho_noisy = depolarizing_1q(apply_unitary(rho_noisy, u), q, p_1q)

    probs_ideal = np.real(np.diag(rho_ideal))
    probs_noisy_pre_ro = np.real(np.diag(rho_noisy))

    # Matriz de error de lectura simétrico por qubit
    m_ro = np.array([[1.0 - p_ro, p_ro], [p_ro, 1.0 - p_ro]], dtype=float)
    probs_noisy = np.kron(m_ro, m_ro) @ probs_noisy_pre_ro

    # Fidelidad de estado Uhlmann-simplificada (respecto a estado puro ideal)
    state_fidelity = float(np.real(np.trace(rho_ideal @ rho_noisy)))
    tvd = float(0.5 * np.sum(np.abs(probs_ideal - probs_noisy)))

    labels = ["00", "01", "10", "11"]
    return {
        "noise_params": {"p_1q": p_1q, "p_cx": p_cx, "p_ro": p_ro},
        "probs_ideal": {lbl: float(p) for lbl, p in zip(labels, probs_ideal)},
        "probs_nisq_expected": {lbl: float(p) for lbl, p in zip(labels, probs_noisy)},
        "state_fidelity": state_fidelity,
        "total_variation_distance": tvd,
    }


if __name__ == "__main__":
    print(json.dumps(simulate_helios_qasm3_nisq(), indent=2, ensure_ascii=False))

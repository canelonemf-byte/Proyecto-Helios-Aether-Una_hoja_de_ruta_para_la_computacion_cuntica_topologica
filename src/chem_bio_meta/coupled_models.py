"""Modelos físicos acoplados (QMETA-02 / CHEMBIO-03) para elevar TRL 1 -> TRL 2-3.

Autoría: Lázaro López Paz (El Prat de Llobregat, Barcelona, España) & Inteligencia Artificial.
Incluye:
1. Simulación Ginzburg-Landau 3D en cavidad de silicio con rugosidad vs pasivación 4He [MODELO].
2. Modelo espectral RMN/NEMS para estados ligados de Majorana vs Andreev superficiales [MODELO].
3. Modelo de acoplamiento espín-fonón y carga térmica en Cr2Ge2Te6/grafeno a T < 1 K [MODELO].
"""

from __future__ import annotations

import numpy as np


KB_SI = 1.380649e-23  # J/K [HECHO]
HBAR_SI = 1.054571817e-34  # J*s [HECHO]


def ginzburg_landau_3d_cavity(
    nx: int = 29,
    ny: int = 29,
    nz: int = 11,
    half_width_xi: float = 8.0,
    cavity_thickness_xi: float = 3.0,
    roughness_nm: float = 0.5,
    he4_passivated: bool = False,
    n_steps: int = 140,
) -> dict[str, float]:
    """[MODELO] Simulación 3D Ginzburg-Landau de vórtice SQV en cavidad confinada.

    Modela supresión del parámetro de orden en las paredes z = +-L/2 (dispersión difusa
    sin 4He vs especular con recubrimiento isotópico 4He) y rugosidad superficial Ra.
    """
    x = np.linspace(-half_width_xi, half_width_xi, nx)
    y = np.linspace(-half_width_xi, half_width_xi, ny)
    z = np.linspace(-cavity_thickness_xi / 2.0, cavity_thickness_xi / 2.0, nz)
    dx = float(x[1] - x[0])
    dz = float(z[1] - z[0])

    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    xi_nm = 10.0  # Longitud de coherencia típica en 3He [HECHO]

    # Defecto de rugosidad desplazado en (x0=2.0*xi, y0=0)
    r_def = np.sqrt((X - 2.0) ** 2 + Y ** 2 + (np.abs(Z) - cavity_thickness_xi / 2.0) ** 2)
    pin_strength = (roughness_nm / xi_nm) * (0.18 if he4_passivated else 1.25)
    v_pin = pin_strength * np.exp(-(r_def ** 2) / 1.5)

    # Condición de contorno en paredes z: supresión difusa vs especular (4He)
    wall_dist = (cavity_thickness_xi / 2.0) - np.abs(Z)
    wall_suppression = 0.0 if he4_passivated else 0.65 * np.exp(-wall_dist / 0.6)
    alpha_eff = -1.0 + v_pin + wall_suppression

    # Inicialización de vórtice cerca del centro
    r_v = np.sqrt((X - 0.5) ** 2 + Y ** 2 + 1e-6)
    theta = np.arctan2(Y, X - 0.5)
    psi = np.tanh(r_v / np.sqrt(2.0)) * np.exp(1j * theta)

    dt = 0.03
    for _ in range(n_steps):
        lap = np.zeros_like(psi)
        lap[1:-1, 1:-1, 1:-1] = (
            (psi[2:, 1:-1, 1:-1] + psi[:-2, 1:-1, 1:-1] - 2.0 * psi[1:-1, 1:-1, 1:-1]) / (dx ** 2)
            + (psi[1:-1, 2:, 1:-1] + psi[1:-1, :-2, 1:-1] - 2.0 * psi[1:-1, 1:-1, 1:-1]) / (dx ** 2)
            + (psi[1:-1, 1:-1, 2:] + psi[1:-1, 1:-1, :-2] - 2.0 * psi[1:-1, 1:-1, 1:-1]) / (dz ** 2)
        )
        dF = alpha_eff * psi + (np.abs(psi) ** 2) * psi - lap
        psi[1:-1, 1:-1, 1:-1] -= dt * dF[1:-1, 1:-1, 1:-1]
        # Fronteras laterales Neumann; z según pasivación 4He
        psi[0, :, :] = psi[1, :, :]
        psi[-1, :, :] = psi[-2, :, :]
        psi[:, 0, :] = psi[:, 1, :]
        psi[:, -1, :] = psi[:, -2, :]
        if he4_passivated:
            psi[:, :, 0] = psi[:, :, 1]
            psi[:, :, -1] = psi[:, :, -2]
        else:
            psi[:, :, 0] = 0.35 * psi[:, :, 1]
            psi[:, :, -1] = 0.35 * psi[:, :, -2]

    # Energía libre Ginzburg-Landau integrada
    gx, gy, gz = np.gradient(psi, dx, dx, dz)
    grad_sq = np.abs(gx) ** 2 + np.abs(gy) ** 2 + np.abs(gz) ** 2
    f_density = alpha_eff * (np.abs(psi) ** 2) + 0.5 * (np.abs(psi) ** 4) + grad_sq
    free_energy_au = float(np.sum(f_density) * (dx ** 2) * dz)

    # Posición del núcleo en el plano medio z=0
    mid_z = nz // 2
    amp_mid = np.abs(psi[:, :, mid_z])
    ix, iy = np.unravel_index(np.argmin(amp_mid), amp_mid.shape)
    mean_order_param = float(np.mean(np.abs(psi)))

    return {
        "roughness_nm": float(roughness_nm),
        "he4_passivated": float(1.0 if he4_passivated else 0.0),
        "free_energy_au": free_energy_au,
        "core_x_xi": float(x[ix]),
        "core_y_xi": float(y[iy]),
        "mean_order_parameter": mean_order_param,
    }


def nmr_nems_majorana_andreev_separation(
    temp_k: float = 0.001,
    gap_delta_k: float = 0.0015,
    he4_passivated: bool = True,
) -> dict[str, float]:
    """[MODELO] Separación espectral entre modo cero de Majorana (E=0) y estados de Andreev (ABS).

    Calcula la relación de contraste espectral en función de la temperatura T [K] y del
    ensanchamiento por dispersión superficial (reducido con pasivación 4He).
    """
    e_axis = np.linspace(-1.5 * gap_delta_k, 1.5 * gap_delta_k, 1001)  # unidades de K (E/kB)
    gamma_broadening = (0.04 if he4_passivated else 0.28) * gap_delta_k + 0.35 * temp_k

    # Pico de Majorana centrado en E = 0
    lorentz_m = (gamma_broadening / np.pi) / (e_axis ** 2 + gamma_broadening ** 2)
    # Banda de estados de Andreev superficiales centrados en +- E_abs
    e_abs = (0.75 if he4_passivated else 0.22) * gap_delta_k
    amp_abs = 0.35 if he4_passivated else 1.40
    lorentz_abs = amp_abs * (
        (gamma_broadening / np.pi) / ((e_axis - e_abs) ** 2 + gamma_broadening ** 2)
        + (gamma_broadening / np.pi) / ((e_axis + e_abs) ** 2 + gamma_broadening ** 2)
    )

    zero_idx = len(e_axis) // 2
    majorana_peak = float(lorentz_m[zero_idx])
    andreev_leakage_at_zero = float(lorentz_abs[zero_idx])
    contrast_ratio = majorana_peak / max(andreev_leakage_at_zero, 1e-12)

    return {
        "temp_k": float(temp_k),
        "he4_passivated": float(1.0 if he4_passivated else 0.0),
        "gamma_broadening_mk": float(gamma_broadening * 1e3),
        "majorana_zero_peak": majorana_peak,
        "andreev_leakage_at_zero": andreev_leakage_at_zero,
        "spectral_contrast_ratio": float(contrast_ratio),
    }


def crgete3_graphene_spin_phonon_noise(
    temp_k: float = 0.5,
    bias_current_na: float = 10.0,
    contact_resistance_ohm: float = 500.0,
    phonon_coupling_mev: float = 0.8,
) -> dict[str, float]:
    """[MODELO] Carga térmica Joule + acoplamiento espín-fonón en Cr2Ge2Te6/grafeno (T < 1 K).

    Evalúa si la disipación térmica de la Cámara 2 supera el presupuesto de potencia
    de un refrigerador de dilución típico a 10 mK (~1 uW).
    """
    i_amp = bias_current_na * 1e-9
    p_joule_w = (i_amp ** 2) * contact_resistance_ohm

    # Flujo fonónico efectivo (modelo fenomenológico dependiente de temperatura)
    p_phonon_w = 1.2e-9 * (phonon_coupling_mev ** 2) * (temp_k ** 3)
    p_total_w = p_joule_w + p_phonon_w

    # Ruido térmico de corriente de Johnson-Nyquist en ancho de banda BW = 1 MHz
    bw_hz = 1e6
    i_noise_rms_a = np.sqrt(4.0 * KB_SI * temp_k * bw_hz / contact_resistance_ohm)
    snr_current = i_amp / i_noise_rms_a

    # Presupuesto típico de enfriamiento a 10 mK (~1e-6 W = 1 uW) [HECHO]
    dilution_budget_w = 1e-6
    thermal_margin_ratio = dilution_budget_w / max(p_total_w, 1e-30)

    return {
        "temp_k": float(temp_k),
        "p_joule_w": float(p_joule_w),
        "p_phonon_w": float(p_phonon_w),
        "p_total_w": float(p_total_w),
        "johnson_noise_rms_a": float(i_noise_rms_a),
        "current_snr": float(snr_current),
        "dilution_budget_margin_factor": float(thermal_margin_ratio),
    }

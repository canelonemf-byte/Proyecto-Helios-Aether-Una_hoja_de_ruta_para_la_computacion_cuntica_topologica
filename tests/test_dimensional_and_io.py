"""Pruebas unitarias de coherencia cuántica, física multiescala y estructura del repositorio.

Compatible con `python -m unittest` y `pytest`.
Autoría: Lázaro López Paz (El Prat de Llobregat, Barcelona, España) & Inteligencia Artificial.
"""

from __future__ import annotations

import unittest

from src.algorithms.hybrid_optimizer import maestro_multiescala
from src.bots.repo_auditor import run_audit
from src.chem_bio_meta.coupled_models import (
    crgete3_graphene_spin_phonon_noise,
    ginzburg_landau_3d_cavity,
    nmr_nems_majorana_andreev_separation,
)
from src.quantum_core.ansatz_hamiltonian import verify_braiding_and_qasm_equivalence
from src.quantum_core.nisq_benchmark import simulate_helios_qasm3_nisq
from src.quantum_core.run_ibm_quantum import DEFAULT_QASM2, DEFAULT_QASM3, run_on_ibm_quantum


class TestHeliosAetherMultiscale(unittest.TestCase):
    def test_clifford_and_qasm_equivalence(self) -> None:
        metrics = verify_braiding_and_qasm_equivalence()
        self.assertLess(metrics["clifford_max_err"], 1e-12)
        self.assertLess(metrics["err_b12_frobenius"], 1e-12)
        self.assertLess(metrics["err_b23_frobenius"], 1e-12)
        self.assertLess(metrics["err_b34_frobenius"], 1e-12)
        self.assertAlmostEqual(metrics["commutator_b12_b23_norm"], 2.0, places=6)

    def test_ibm_quantum_runner_dry_run_qasm2_and_qasm3(self) -> None:
        res3 = run_on_ibm_quantum(DEFAULT_QASM3, dry_run=True)
        res2 = run_on_ibm_quantum(DEFAULT_QASM2, dry_run=True)
        self.assertEqual(res3["status"], "OK")
        self.assertEqual(res2["status"], "OK")
        self.assertTrue(res3["circuit"]["ready_for_qiskit_import"])
        self.assertTrue(res2["circuit"]["ready_for_qiskit_import"])

    def test_nisq_benchmark_fidelity_bounds(self) -> None:
        res = simulate_helios_qasm3_nisq()
        self.assertGreater(res["state_fidelity"], 0.90)
        self.assertLess(res["total_variation_distance"], 0.05)

    def test_ginzburg_landau_3d_he4_passivation_reduces_energy_suppression(self) -> None:
        diffuse = ginzburg_landau_3d_cavity(roughness_nm=0.8, he4_passivated=False, n_steps=80)
        specular = ginzburg_landau_3d_cavity(roughness_nm=0.8, he4_passivated=True, n_steps=80)
        # Con pasivación 4He el parámetro de orden promedio se preserva mejor que sin pasivación
        self.assertGreater(specular["mean_order_parameter"], diffuse["mean_order_parameter"])

    def test_nmr_nems_contrast_improves_with_he4_passivation(self) -> None:
        unpass = nmr_nems_majorana_andreev_separation(temp_k=0.001, he4_passivated=False)
        passiv = nmr_nems_majorana_andreev_separation(temp_k=0.001, he4_passivated=True)
        self.assertGreater(passiv["spectral_contrast_ratio"], unpass["spectral_contrast_ratio"])

    def test_crgete3_graphene_thermal_budget(self) -> None:
        res = crgete3_graphene_spin_phonon_noise(temp_k=0.5, bias_current_na=10.0)
        self.assertGreater(res["dilution_budget_margin_factor"], 1.0)
        self.assertGreater(res["current_snr"], 1.0)

    def test_maestro_multiescala_converges(self) -> None:
        opt = maestro_multiescala()
        self.assertTrue(opt["converged"])

    def test_repo_auditor_passes(self) -> None:
        audit = run_audit()
        self.assertEqual(audit["veredicto"], "PASS")


if __name__ == "__main__":
    unittest.main()

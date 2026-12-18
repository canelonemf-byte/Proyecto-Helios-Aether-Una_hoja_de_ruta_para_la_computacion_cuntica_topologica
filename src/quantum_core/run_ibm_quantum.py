"""Lanzador para ejecutar los circuitos OpenQASM de Helios-Aether en IBM Quantum o Qiskit local.

Uso:
  1. Validación local sin conexión ni credenciales:
     python src/quantum_core/run_ibm_quantum.py --dry-run
  2. Simulación exacta local con Qiskit StatevectorSampler + comparación estadística:
     python src/quantum_core/run_ibm_quantum.py --local-qiskit --shots 2048
  3. Ejecución en QPU real o simulador en la nube de IBM Quantum Platform:
     PowerShell: $env:IBM_QUANTUM_TOKEN="..."; python src/quantum_core/run_ibm_quantum.py --shots 2048
     Bash:       export IBM_QUANTUM_TOKEN="..." && python src/quantum_core/run_ibm_quantum.py --shots 2048

Nota de rigor: este script ejecuta la lógica equivalente Jordan-Wigner de 4 modos
de Majorana sobre qubits NISQ externos ([MODELO]); no constituye un qubit
topológico físico en Helio-3 superfluido (Cámara 1, TRL 1-2).

Autoría: Lázaro López Paz (El Prat de Llobregat, Barcelona, España) & Inteligencia Artificial.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_QASM3 = ROOT / "src" / "quantum_core" / "circuits" / "helios_majorana_braiding_qasm3.qasm"
DEFAULT_QASM2 = ROOT / "src" / "quantum_core" / "circuits" / "helios_majorana_braiding_qasm2.qasm"


def inspect_qasm_file(qasm_path: Path) -> dict[str, object]:
    """Lee y valida metadatos básicos del archivo OpenQASM sin requerir Qiskit."""
    if not qasm_path.exists():
        raise FileNotFoundError(f"No se encontró el archivo OpenQASM: {qasm_path}")

    content = qasm_path.read_text(encoding="utf-8")
    lines = [ln.strip() for ln in content.splitlines() if ln.strip() and not ln.strip().startswith("//")]
    header = lines[0] if lines else ""
    gate_lines = [
        ln
        for ln in lines
        if not ln.startswith(("OPENQASM", "include", "qubit", "bit", "qreg", "creg"))
    ]
    return {
        "qasm_path": str(qasm_path.relative_to(ROOT)),
        "header": header,
        "non_empty_lines": len(lines),
        "instruction_count": len(gate_lines),
        "ready_for_qiskit_import": header.startswith("OPENQASM"),
    }


def compare_counts_with_benchmark(counts: dict[str, int]) -> dict[str, object]:
    """Compara los conteos medidos frente a la distribución uniforme ideal (0.25) del circuito."""
    states = ("00", "01", "10", "11")
    total_shots = sum(int(counts.get(s, 0)) for s in states)
    if total_shots <= 0:
        raise ValueError("El diccionario de conteos debe tener al menos 1 disparo.")

    expected_prob = 0.25
    expected_count = total_shots * expected_prob
    probs = {s: round(int(counts.get(s, 0)) / total_shots, 6) for s in states}
    tvd = 0.5 * sum(abs((int(counts.get(s, 0)) / total_shots) - expected_prob) for s in states)
    chi2 = sum(((int(counts.get(s, 0)) - expected_count) ** 2) / expected_count for s in states)

    return {
        "total_shots": total_shots,
        "probs": probs,
        "tvd_vs_ideal": round(tvd, 6),
        "chi2_vs_ideal": round(chi2, 4),
        "chi2_critical_95pct_df3": 7.8147,
        "consistent_with_uniform_95pct": chi2 <= 7.8147,
    }


def run_on_ibm_quantum(
    qasm_path: Path,
    backend_name: str | None = None,
    shots: int = 1024,
    channel: str = "ibm_quantum_platform",
    instance: str | None = None,
    dry_run: bool = False,
    local_qiskit: bool = False,
) -> dict[str, object]:
    """Carga el circuito OpenQASM y lo ejecuta en local (dry-run/Qiskit) o en IBM Quantum Runtime."""
    summary = inspect_qasm_file(qasm_path)
    if dry_run:
        return {
            "mode": "dry_run",
            "status": "OK",
            "circuit": summary,
            "note": "Validación local completada. Para enviar a hardware real, omita --dry-run y defina IBM_QUANTUM_TOKEN.",
        }

    if local_qiskit:
        try:
            from qiskit import qasm2, qasm3
            from qiskit.primitives import StatevectorSampler
        except ImportError as exc:
            raise RuntimeError("Dependencia faltante. Instale con: pip install qiskit") from exc

        source_text = qasm_path.read_text(encoding="utf-8")
        circuit = qasm3.loads(source_text) if summary["header"].startswith("OPENQASM 3") else qasm2.loads(source_text)
        res = StatevectorSampler().run([circuit], shots=shots).result()
        counts = res[0].data.c.get_counts()
        return {
            "mode": "local_qiskit_statevector_sampler",
            "status": "OK",
            "shots": shots,
            "circuit": summary,
            "counts": counts,
            "benchmark_comparison": compare_counts_with_benchmark(counts),
        }

    try:
        from qiskit import qasm2, qasm3
        from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
        from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
    except ImportError as exc:
        raise RuntimeError(
            "Dependencias faltantes. Instale con: pip install qiskit qiskit-ibm-runtime"
        ) from exc

    token = os.environ.get("IBM_QUANTUM_TOKEN", "").strip()
    if not token:
        raise EnvironmentError(
            "Falta la variable de entorno IBM_QUANTUM_TOKEN. Exporte su API Key de https://quantum.cloud.ibm.com/ antes de ejecutar."
        )
    if token.startswith(("azI6", "wxov2")):
        raise EnvironmentError(
            "La credencial cargada en IBM_QUANTUM_TOKEN pertenece a IBM watsonx Orchestrate, no a IBM Quantum Platform. "
            "Verifique que su cuenta esté activa en https://cloud.ibm.com/ y genere una API Key (~44 caracteres) en https://quantum.cloud.ibm.com/."
        )

    source_text = qasm_path.read_text(encoding="utf-8")
    if summary["header"].startswith("OPENQASM 3"):
        circuit = qasm3.loads(source_text)
    else:
        circuit = qasm2.loads(source_text)

    service_kwargs: dict[str, object] = {"channel": channel, "token": token}
    if instance:
        service_kwargs["instance"] = instance
    service = QiskitRuntimeService(**service_kwargs)
    backend = (
        service.backend(backend_name)
        if backend_name
        else service.least_busy(operational=True, simulator=False, min_num_qubits=circuit.num_qubits)
    )
    pass_manager = generate_preset_pass_manager(backend=backend, optimization_level=1)
    isa_circuit = pass_manager.run(circuit)

    sampler = SamplerV2(mode=backend)
    job = sampler.run([isa_circuit], shots=shots)
    result = job.result()
    counts = result[0].join_data().get_counts()

    return {
        "mode": "ibm_quantum_runtime",
        "backend": backend.name,
        "job_id": job.job_id(),
        "shots": shots,
        "circuit": summary,
        "counts": counts,
        "benchmark_comparison": compare_counts_with_benchmark(counts),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Ejecutar circuito OpenQASM de Helios-Aether en IBM Quantum o Qiskit local."
    )
    parser.add_argument(
        "--qasm",
        type=Path,
        default=DEFAULT_QASM3,
        help="Ruta al archivo .qasm (por defecto: helios_majorana_braiding_qasm3.qasm).",
    )
    parser.add_argument(
        "--backend",
        type=str,
        default=None,
        help="Nombre del procesador de IBM Quantum (si se omite, elige el menos ocupado).",
    )
    parser.add_argument("--shots", type=int, default=1024, help="Número de repeticiones (shots).")
    parser.add_argument(
        "--channel",
        type=str,
        default="ibm_quantum_platform",
        choices=["ibm_quantum_platform", "ibm_cloud"],
        help="Canal de QiskitRuntimeService (por defecto: ibm_quantum_platform).",
    )
    parser.add_argument(
        "--instance",
        type=str,
        default=None,
        help="CRN o nombre de instancia opcional en IBM Quantum Platform.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Valida el archivo OpenQASM localmente sin conectar a IBM Quantum.",
    )
    parser.add_argument(
        "--local-qiskit",
        action="store_true",
        help="Ejecuta el circuito localmente con Qiskit StatevectorSampler y calcula TVD/chi2.",
    )
    args = parser.parse_args()

    output = run_on_ibm_quantum(
        qasm_path=args.qasm,
        backend_name=args.backend,
        shots=args.shots,
        channel=args.channel,
        instance=args.instance,
        dry_run=args.dry_run,
        local_qiskit=args.local_qiskit,
    )
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

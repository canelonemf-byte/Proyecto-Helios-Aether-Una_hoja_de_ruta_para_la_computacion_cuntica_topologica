"""Lanzador opcional para ejecutar los circuitos OpenQASM de Helios-Aether en IBM Quantum.

Uso:
  1. ValidaciÃ³n local sin conexiÃ³n ni credenciales:
     python src/quantum_core/run_ibm_quantum.py --dry-run
  2. EjecuciÃ³n en QPU real o simulador cloud de IBM Quantum:
     export IBM_QUANTUM_TOKEN="..."
     python src/quantum_core/run_ibm_quantum.py --shots 2048

Nota de rigor: este script ejecuta la lÃ³gica equivalente Jordan-Wigner de 4 modos
de Majorana sobre qubits NISQ externos ([MODELO]); no constituye un qubit
topolÃ³gico fÃ­sico en Helio-3 superfluido (CÃ¡mara 1, TRL 1-2).

AutorÃ­a: LÃ¡zaro LÃ³pez Paz (El Prat de Llobregat, Barcelona, EspaÃ±a) & Inteligencia Artificial.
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
    """Lee y valida metadatos bÃ¡sicos del archivo OpenQASM sin requerir Qiskit."""
    if not qasm_path.exists():
        raise FileNotFoundError(f"No se encontrÃ³ el archivo OpenQASM: {qasm_path}")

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


def run_on_ibm_quantum(
    qasm_path: Path,
    backend_name: str | None = None,
    shots: int = 1024,
    channel: str = "ibm_quantum_platform",
    dry_run: bool = False,
) -> dict[str, object]:
    """Carga el circuito OpenQASM y lo envÃ­a a IBM Quantum Runtime o valida en dry-run."""
    summary = inspect_qasm_file(qasm_path)
    if dry_run:
        return {
            "mode": "dry_run",
            "status": "OK",
            "circuit": summary,
            "note": "ValidaciÃ³n local completada. Para enviar a hardware real, omita --dry-run y defina IBM_QUANTUM_TOKEN.",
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
            "Falta la variable de entorno IBM_QUANTUM_TOKEN. Exporte su token antes de ejecutar."
        )

    source_text = qasm_path.read_text(encoding="utf-8")
    if summary["header"].startswith("OPENQASM 3"):
        circuit = qasm3.loads(source_text)
    else:
        circuit = qasm2.loads(source_text)

    service = QiskitRuntimeService(channel=channel, token=token)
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
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Ejecutar circuito OpenQASM de Helios-Aether en IBM Quantum."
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
        help="Nombre del backend IBM Quantum (si se omite, elige el menos ocupado).",
    )
    parser.add_argument("--shots", type=int, default=1024, help="NÃºmero de disparos (shots).")
    parser.add_argument(
        "--channel",
        type=str,
        default="ibm_quantum_platform",
        choices=["ibm_quantum_platform", "ibm_cloud"],
        help="Canal de QiskitRuntimeService.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Valida el archivo OpenQASM localmente sin conectar a IBM Quantum.",
    )
    args = parser.parse_args()

    output = run_on_ibm_quantum(
        qasm_path=args.qasm,
        backend_name=args.backend,
        shots=args.shots,
        channel=args.channel,
        dry_run=args.dry_run,
    )
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


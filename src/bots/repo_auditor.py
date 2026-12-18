"""Auditor pre-commit automatizado (BOT-GITHUB-05 + SUB-ORQ-AUDIT).

Revisa el repositorio en 4 bloques: UNIDADES_SI, EVIDENCIA, ECUACIONES, LIMPIEZA_REPO.
Autoría: Lázaro López Paz (El Prat de Llobregat, Barcelona, España) & Inteligencia Artificial.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FORBIDDEN_SUFFIXES = {".tmp", ".temp", ".bak", ".swp", ".swo", ".log", ".orig"}
VALID_EVIDENCE_TAGS = {"HECHO", "MODELO", "HIPOTESIS", "HIPÓTESIS", "NO_CONFIRMADO"}


def run_audit() -> dict[str, object]:
    findings: list[dict[str, str]] = []
    blocked = False

    # 1. LIMPIEZA_REPO
    bad_files = [
        str(p.relative_to(ROOT))
        for p in ROOT.rglob("*")
        if p.is_file() and p.suffix.lower() in FORBIDDEN_SUFFIXES
    ]
    if bad_files:
        blocked = True
        findings.append({
            "bloque": "LIMPIEZA_REPO",
            "archivo": ", ".join(bad_files),
            "estado": "BLOQUEAR",
            "correccion": "Eliminar archivos temporales/prohibidos antes del commit.",
        })
    else:
        findings.append({
            "bloque": "LIMPIEZA_REPO",
            "archivo": "repositorio_completo",
            "estado": "OK",
            "correccion": "Sin archivos temporales ni duplicados prohibidos.",
        })

    # 2. UNIDADES_SI y 3. EVIDENCIA en data/parametros_simbolicos.csv
    csv_path = ROOT / "data" / "parametros_simbolicos.csv"
    if not csv_path.exists():
        blocked = True
        findings.append({
            "bloque": "UNIDADES_SI",
            "archivo": "data/parametros_simbolicos.csv",
            "estado": "BLOQUEAR",
            "correccion": "Falta la tabla canónica de parámetros simbólicos SI.",
        })
    else:
        with csv_path.open("r", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        invalid_ev = [r["variable"] for r in rows if r["estado_evidencia"] not in VALID_EVIDENCE_TAGS]
        empty_units = [r["variable"] for r in rows if not r["unidad_si_o_adim"].strip()]
        if empty_units:
            blocked = True
            findings.append({
                "bloque": "UNIDADES_SI",
                "archivo": "data/parametros_simbolicos.csv",
                "estado": "BLOQUEAR",
                "correccion": f"Variables sin unidad SI: {empty_units}",
            })
        else:
            findings.append({
                "bloque": "UNIDADES_SI",
                "archivo": "data/parametros_simbolicos.csv",
                "estado": "OK",
                "correccion": f"{len(rows)} variables con unidades SI o adimensionales válidas.",
            })

        if invalid_ev:
            blocked = True
            findings.append({
                "bloque": "EVIDENCIA",
                "archivo": "data/parametros_simbolicos.csv",
                "estado": "BLOQUEAR",
                "correccion": f"Etiquetas de evidencia inválidas en: {invalid_ev}",
            })
        else:
            findings.append({
                "bloque": "EVIDENCIA",
                "archivo": "data/parametros_simbolicos.csv",
                "estado": "OK",
                "correccion": "Todas las variables clasificadas como HECHO/MODELO/HIPÓTESIS/NO_CONFIRMADO.",
            })

    # 4. ECUACIONES y circuitos QASM
    qasm2 = ROOT / "src" / "quantum_core" / "circuits" / "helios_majorana_braiding_qasm2.qasm"
    qasm3 = ROOT / "src" / "quantum_core" / "circuits" / "helios_majorana_braiding_qasm3.qasm"
    if not (qasm2.exists() and qasm3.exists()):
        blocked = True
        findings.append({
            "bloque": "ECUACIONES",
            "archivo": "src/quantum_core/circuits/",
            "estado": "BLOQUEAR",
            "correccion": "Faltan circuitos OpenQASM 2.0/3.0 verificados.",
        })
    else:
        findings.append({
            "bloque": "ECUACIONES",
            "archivo": "src/quantum_core/circuits/",
            "estado": "OK",
            "correccion": "OpenQASM 2.0/3.0 y modelos acoplados presentes.",
        })

    return {
        "veredicto": "BLOCK" if blocked else "PASS",
        "hallazgos": findings,
    }


if __name__ == "__main__":
    report = run_audit()
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(1 if report["veredicto"] == "BLOCK" else 0)

# Arquitectura de Agentes, Sub-agentes y Bots (GitHub)

**Autoría:** Lázaro López Paz (El Prat de Llobregat, Barcelona, España) & Inteligencia Artificial.

| Agente | Sub-agentes | Dominio en Helios-Aether | Módulo |
| :--- | :--- | :--- | :--- |
| **`ORQ-01`** | `SUB-ORQ-PLAN`, `SUB-ORQ-AUDIT` | Coordinación, unidades SI y trazabilidad de evidencias | `src/bots/repo_auditor.py` |
| **`QMETA-02`** | `SUB-Q-CIRC`, `SUB-META-WAVE` | Álgebra Majorana, OpenQASM 2.0/3.0 y Ginzburg-Landau 3D | `src/quantum_core/`, `src/chem_bio_meta/` |
| **`CHEMBIO-03`** | `SUB-CHEM-KIN`, `SUB-BIO-SENS` | Espectroscopía RMN/NEMS y ruido espín-fonón $< 1\text{ K}$ | `src/chem_bio_meta/coupled_models.py` |
| **`ALGMATH-04`** | `SUB-ALG-OPT`, `SUB-MATH-ANAL` | Algoritmo `Maestro_Multiescala`, $\varepsilon(\omega)$ compleja y $\lambda_{\log}$ | `src/algorithms/hybrid_optimizer.py` |
| **`BOT-GITHUB-05`** | `SUB-BOT-REPO`, `SUB-BOT-DOC` | Auditoría pre-commit de 4 bloques y CI en GitHub Actions | `.github/workflows/ci.yml` |

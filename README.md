# Proyecto Helios-Aether: Repositorio Cuántico-Multiescala

**Repositorio Oficial:** `https://github.com/canelonemf-byte/Proyecto-Helios-Aether-Una_hoja_de_ruta_para_la_computacion_cuntica_topologica.git`  
**Autoría Conceptual:** Lázaro López Paz (El Prat de Llobregat, Barcelona, España)  
**Formalización Técnica, Código y Auditoría:** Inteligencia Artificial  
**Licencia:** MIT (Ciencia Abierta)

---

## Visión General

Este repositorio consolida la **versión optimizada y auditable** del **Proyecto Helios-Aether** acoplada al marco cuántico-multiescala (`ORQ-01`, `QMETA-02`, `CHEMBIO-03`, `ALGMATH-04`, `BOT-GITHUB-05`). Separa estrictamente lo ejecutable hoy en simulador clásico y QPU NISQ externos de los cuellos de botella experimentales de ciencia básica (**TRL 1–2**).

## Criterio de Evidencia y Rigor Científico

Todo parámetro, ecuación y resultado en este repositorio se clasifica en cuatro niveles:
* **`[HECHO]`**: Principios físicos, constantes SI y resultados experimentales establecidos en literatura.
* **`[MODELO]`**: Simulaciones numéricas (Ginzburg-Landau 3D, espectroscopía RMN/NEMS, modelo espín-fonón, circuitos OpenQASM).
* **`[HIPÓTESIS]`**: Acoplamientos propuestos pendientes de demostración empírica integrada.
* **`[NO_CONFIRMADO]`**: Variables físicas o de hardware sin medición verificada asignada (`Ra_min`, `T_loc`, `T_2`, `gamma_k`, `LOD`, `n_q`).

## Tres Vías de Ejecución para Elevar TRL 1 → TRL 2–3

1. **Simulación Ginzburg-Landau 3D en cavidades de Si + pasivación $^4\text{He}$:** `src/chem_bio_meta/coupled_models.py::ginzburg_landau_3d_cavity`
2. **Modelo espectral RMN / NEMS (Majorana vs. Andreev superficiales):** `src/chem_bio_meta/coupled_models.py::nmr_nems_majorana_andreev_separation`
3. **Caracterización térmica y espín-fonón en $\text{Cr}_2\text{Ge}_2\text{Te}_6$/grafeno ($T < 1\text{ K}$):** `src/chem_bio_meta/coupled_models.py::crgete3_graphene_spin_phonon_noise`

Además, incluye circuitos verificados **OpenQASM 2.0 y 3.0** (`src/quantum_core/circuits/`) y un lanzador opcional para **IBM Quantum** (`src/quantum_core/run_ibm_quantum.py`) para probar la lógica equivalente de *braiding* de 4 modos de Majorana en hardware NISQ externo.

## Ejecución Rápida y Auditoría Pre-Commit

```bash
pip install -r requirements.txt
python src/bots/repo_auditor.py
python -m unittest discover -s tests -v
```

## Ejecución Opcional en IBM Quantum (QPU Externo)

1. Instala las dependencias opcionales de Qiskit:
   ```bash
   pip install qiskit qiskit-ibm-runtime
   ```
2. Exporta tu token de API (nunca guardes tokens en el repositorio):
   ```bash
   export IBM_QUANTUM_TOKEN="tu_token_de_ibm_quantum"
   ```
3. Verifica en modo local (`--dry-run`) o lanza el circuito hacia un backend real:
   ```bash
   python src/quantum_core/run_ibm_quantum.py --dry-run
   python src/quantum_core/run_ibm_quantum.py --shots 2048
   ```

## Sincronización con GitHub

```bash
git init
git add .
git commit -m "feat: helios-aether multiscale TRL2 simulations, OpenQASM 2/3, and IBM Quantum runner"
git branch -M main
git remote add origin https://github.com/canelonemf-byte/Proyecto-Helios-Aether-Una_hoja_de_ruta_para_la_computacion_cuntica_topologica.git
git push -u origin main
```

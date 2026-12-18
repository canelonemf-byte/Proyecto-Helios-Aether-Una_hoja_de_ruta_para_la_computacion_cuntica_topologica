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

## Tres Vías de Ejecución para Elevar TRL 1 → TRL 2–3 y Protocolo de Cámara 2

1. **Simulación Ginzburg-Landau 3D en cavidades de Si + pasivación $^4\text{He}$:** `src/chem_bio_meta/coupled_models.py::ginzburg_landau_3d_cavity`
2. **Modelo espectral RMN / NEMS (Majorana vs. Andreev superficiales):** `src/chem_bio_meta/coupled_models.py::nmr_nems_majorana_andreev_separation`
3. **Caracterización térmica y espín-fonón en $\text{Cr}_2\text{Ge}_2\text{Te}_6$/grafeno ($T < 1\text{ K}$):** `src/chem_bio_meta/coupled_models.py::crgete3_graphene_spin_phonon_noise`
4. **Protocolo experimental de banco de pruebas para la Cámara 2 (Raman + voltaje de puerta):** `docs/protocolo_camara2_raman_gate_tuning.md`

Además, incluye circuitos verificados **OpenQASM 2.0 y 3.0** (`src/quantum_core/circuits/`), el benchmark NISQ (`src/quantum_core/nisq_benchmark.py`), los resultados verificados con Qiskit `StatevectorSampler` (`data/qiskit_local_verification.json`) y el lanzador para **IBM Quantum Platform** (`src/quantum_core/run_ibm_quantum.py`).

## Resultados de Verificación Local con Qiskit (`[MODELO]`)

Ejecución verificada en Windows PowerShell (`python src/quantum_core/run_ibm_quantum.py --local-qiskit --shots 2048`):

* **Distribución medida (`counts`):** `{"00": 500, "01": 500, "10": 539, "11": 509}` (sobre 2.048 repeticiones).
* **Distancia de variación total (`tvd_vs_ideal`):** `0.013184` (desviación del 1,32 % frente al reparto uniforme ideal del 25 % por estado).
* **Prueba de chi-cuadrado ($\chi^2$):** `2.0039` (muy por debajo del umbral crítico `7.8147` al 95 % de confianza, `consistent_with_uniform_95pct: true`).

## Ejecución Rápida y Auditoría Pre-Commit

```bash
pip install -r requirements.txt
python src/bots/repo_auditor.py
python -m unittest discover -s tests -v
```

## Ejecución en Qiskit Local o IBM Quantum Platform (QPU Externo)

1. Instala las dependencias opcionales de Qiskit:
   ```bash
   pip install qiskit qiskit-ibm-runtime
   ```
2. Valida en modo local o con el simulador exacto de Qiskit (`StatevectorSampler`):
   ```bash
   python src/quantum_core/run_ibm_quantum.py --dry-run
   python src/quantum_core/run_ibm_quantum.py --local-qiskit --shots 2048
   ```
3. Para enviar a hardware real, genera una **API Key** en `https://quantum.cloud.ibm.com/` (con una instancia activa, por ejemplo *Open Plan*), expórtala y ejecuta:
   ```bash
   export IBM_QUANTUM_TOKEN="tu_api_key_de_quantum_cloud"
   python src/quantum_core/run_ibm_quantum.py --shots 2048
   ```
   *(El script usa `channel="ibm_quantum_platform"` por defecto y compara automáticamente los `counts` obtenidos frente a la referencia ideal y el benchmark NISQ).*

## Sincronización con GitHub

```bash
git add .
git commit -m "docs: actualiza documentacion en espanol y resultados locales de Qiskit"
git push
```

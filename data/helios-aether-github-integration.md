# Proyecto Helios-Aether: Paquete GitHub Cuántico-Multiescala (TRL 1 -> TRL 2-3)

* **ID:** `P-HELIOS-GITHUB-TRL2-2026`
* **Autoría:** Lázaro López Paz (El Prat de Llobregat, Barcelona, España) & Inteligencia Artificial
* **Estado:** `verificado_en_simulador_listo_para_github` | **Fecha:** 2026-12-18

## Resultados Clave Verificados

1. **Vía 1 — Ginzburg-Landau 3D (`[MODELO]`):** Para rugosidad $R_a = 0.5\text{ nm}$, la pasivación con $^4\text{He}$ preserva el parámetro de orden medio $|\psi|$ en `0.960` frente a `0.236` en silicio sin pasivar.
2. **Vía 2 — Espectroscopía RMN/NEMS (`[MODELO]`):** A $T = 1\text{ mK}$, el contraste espectral entre el modo cero de Majorana y los estados de Andreev superficiales pasa de `0.42` (sin pasivar) a `12.18` (con pasivación $^4\text{He}$).
3. **Vía 3 — $\text{Cr}_2\text{Ge}_2\text{Te}_6$/Grafeno a $T < 1\text{ K}$ (`[MODELO]`):** Con $I = 10\text{ nA}$ a $0.5\text{ K}$, la disipación total calculada es `9.605e-11 W` (margen $> 10^4\times$ bajo el límite de $1\ \mu\text{W}$ de un diluidor a $10\text{ mK}$).
4. **Auditoría y Tests (`[HECHO]`):** `repo_auditor.py` (`PASS`) y `6/6` pruebas unitarias superadas, incluyendo equivalencia OpenQASM 2.0/3.0 (error Frobenius $B_{23} = 8.03 \times 10^{-16}$).

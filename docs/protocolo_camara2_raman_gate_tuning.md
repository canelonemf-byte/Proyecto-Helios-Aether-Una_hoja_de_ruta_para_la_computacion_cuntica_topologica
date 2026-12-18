# Protocolo Experimental: Banco de Pruebas de la Cámara 2 (Grafeno de Ángulo Mágico + Cr₂Ge₂Te₆)

**Proyecto:** Helios-Aether (Arquitectura Tricapa)  
**Alcance:** Validación aislada de la Cámara 2 sin dependencia de la Cámara 1 ($^3\text{He}$ superfluido, TRL 1–2)  
**Autoría Conceptual:** Lázaro López Paz (El Prat de Llobregat, Barcelona, España)  
**Formalización Técnica:** Inteligencia Artificial

---

## 1. Objetivo y Criterio de Evidencia

Evaluar experimentalmente en un banco de pruebas independiente la inyección de espín por efecto de proximidad, la sintonización electrostática por voltaje de puerta (*gate voltage*) y el ruido magnético introducido por el acoplamiento espín-fonón en heteroestructuras de van der Waals de **grafeno bicapa rotado al ángulo mágico ($\sim 1{,}1^\circ$) + $\text{Cr}_2\text{Ge}_2\text{Te}_6$ (CGT)**.

| Componente / Mecanismo | Nivel de Evidencia | Estado Técnico |
| :--- | :--- | :--- |
| Apilado vdW CGT/grafeno e inyección de espín por proximidad | `[HECHO]` (TRL 3–4) | Validado en laboratorio; apertura de desdoblamiento de espín ($\sim 15\text{ meV}$) y válvulas de espín sin carga. |
| Ferromagnetismo emergente en grafeno mágico ($\sim 1{,}1^\circ$) | `[HECHO]` (TRL 4) | Demostrado cerca de $3/4$ de llenado con efecto Hall anómalo cuantizado sintonizable por puerta. |
| Medición de acoplamiento espín-fonón en CGT mediante Raman | `[HECHO]` | Observado mediante desplazamiento de frecuencia y división de modos fonónicos ($E_g^4, A_g^1, E_g^3$) en torno a $T_C \approx 30\text{--}70\text{ K}$. |
| Interacción exacta carga–espín–fonón en imanes 2D | `[NO_CONFIRMADO]` | Mecanismo abierto en la literatura que requiere caracterización experimental directa. |
| Detección mecánica/fotónica de un vórtice de $^3\text{He}$ a $0{,}001\text{ K}$ | `[HIPÓTESIS]` (TRL 1–2) | Señal cubierta por ruido térmico de membrana a $0{,}001\text{ K}$; fuera del alcance de este banco aislado. |

---

## 2. Protocolo en Cuatro Fases

### Fase A: Fabricación y Apilado de la Heteroestructura (`[HECHO]`, TRL 3–4)
1. **Exfoliación / Síntesis:** Obtener láminas ultrafinas de $\text{Cr}_2\text{Ge}_2\text{Te}_6$ (desde bicapa hasta multicapa) y monocapas de grafeno mediante exfoliación micromecánica o crecimiento epitaxial controlado.
2. **Ensamblaje de van der Waals:** Transferir el grafeno bicapa rotado al ángulo mágico ($\sim 1{,}1^\circ$) sobre el sustrato ferromagnético aislante de $\text{Cr}_2\text{Ge}_2\text{Te}_6$, aprovechando la ausencia de restricción de emparejamiento de red en interfaces vdW.
3. **Encapsulado y electrodos de puerta:** Encapsular con nitruro de boro hexagonal (hBN) como dieléctrico y depositar electrodos metálicos de puerta superior e inferior ($V_g$) para modular la densidad de portadores sin introducir tensión mecánica parásita.

### Fase B: Auditoría Espín-Fonón mediante Espectroscopía Raman (`[HECHO]`)
1. **Barrido térmico ($300\text{ K} \rightarrow < 70\text{ K}$):** Registrar espectros micro-Raman con baja potencia de excitación para evitar calentamiento local mientras se enfría la muestra por debajo de la temperatura de Curie del CGT ($T_C \approx 30\text{--}70\text{ K}$ según espesor; $\sim 61\text{--}68\text{ K}$ en bloque).
2. **Identificación de la firma espín-fonón:** Cuantificar la inflexión energética y la división (*splitting*) de los modos fonónicos característicos del CGT ($E_g^4, A_g^1, E_g^3$) al establecerse el orden ferromagnético.
3. **Magneto-Raman bajo campo externo ($B$):** Aplicar campo magnético perpendicular y en plano para medir desplazamientos de frecuencia y cambios de polarización que permitan parametrizar el ruido espín-fonón de la interfaz.

### Fase C: Sintonización por Voltaje de Puerta y Transporte de Espín (`[HECHO]` / `[MODELO]`)
1. **Barrido de voltaje de puerta ($V_g$):** En fase ferromagnética del CGT, barrer $V_g$ para desplazar el nivel de Fermi del grafeno mágico hacia las bandas planas y singularidades de Van Hove.
2. **Medición de transporte y efecto Hall anómalo (AHE):** Registrar magnetorresistencia y señal Hall anómala en función de $V_g$ y $B$ para determinar el punto de operación con máxima polarización de espín y mínima disipación de carga.
3. **Correlación simultánea Raman + Puerta:** Repetir la lectura Raman a distintos $V_g$ para verificar si la modulación electrostática de portadores en el grafeno altera los modos fonónicos del $\text{Cr}_2\text{Ge}_2\text{Te}_6$ adyacente.

### Fase D: Caracterización en Criogenia Profunda ($T < 1\text{ K}$) (`[HIPÓTESIS]` / `[NO_CONFIRMADO]`)
1. **Descenso en refrigerador de dilución (TRL 8):** Enfriar el dispositivo caracterizado por debajo de $1\text{ K}$ (referencia de modelo numérico: $T = 0{,}5\text{ K}$, corriente de sesgo $10\text{ nA}$ en `src/chem_bio_meta/coupled_models.py::crgete3_graphene_spin_phonon_noise`).
2. **Variables pendientes de medición (`[NO_CONFIRMADO]`):**
   * Temperatura local real en la interfaz ($T_{\text{loc}}$).
   * Tiempo de coherencia de espín ($T_2$) bajo ruido espín-fonón.
   * Disipación térmica real frente al presupuesto del refrigerador de dilución.

---

## 3. Criterio de Éxito para Pasar a Integración
El banco de pruebas de la Cámara 2 se considerará validado a nivel TRL 4 cuando se disponga de curvas reproducibles de **polarización de espín vs. $V_g$** junto con el mapa de **desplazamiento Raman ($E_g^4, A_g^1, E_g^3$) vs. $T$ y $B$** en criogenia sub-Kelvin sin superar el presupuesto térmico de dilución.

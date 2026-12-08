# Código Fuente y Simulaciones Reproducibles (`src/`) / Source Code & Reproducible Simulations (ES / EN)

> **🇪🇸 Página en evolución y corrección permanente:** este directorio se actualiza en espiral junto con el Corpus IGLV, separando siempre lo que se postula, lo que se simula o modela y lo que se comprueba, y corrigiendo o retirando lo que no aguante el contraste.
>
> **🇬🇧 Page under continuous evolution and correction:** this directory is updated in a spiral alongside the IGLV Corpus, keeping postulates, models/simulations, and tests or measurements clearly separated, and correcting or withdrawing whatever does not hold up under scrutiny.

Esta carpeta aloja las implementaciones ejecutables en Python vinculadas a las especificaciones formales del **Corpus IGLV** (edición canónica 2026, centrada en *Lo común a todo lo diferenciado*, evolución de *Una teoría de todo. Operativa. Desde dentro*). Cada guion contrasta un modelo o mecanismo dentro de un dominio acotado con parámetros explícitos; no sustituye a la contrastación empírica real ni equivale a una demostración universal.

*This folder houses the executable Python implementations linked to the formal specifications of the **IGLV Corpus** (2026 canonical edition, centered on Lo común a todo lo diferenciado, evolved from Una teoría de todo. Operativa. Desde dentro). Each script tests a model or mechanism within a bounded domain under explicit parameters; it does not replace real-world empirical testing or equate to a universal proof.*

---

## Scripts en `src/` y Prototipos Vinculados / Scripts in `src/` & Linked Prototypes

1. **`operium_cascada.py`** — *El Operium y la Cascada de Extracción* (confrontación de impactos $C_1$, presión operativa y mutación estructural `_metacierre`). DOI: [`10.5281/zenodo.24302409`](https://doi.org/10.5281/zenodo.24302409).
2. **`motor_ignicion_v5.py`** — *Especificación Formal del Motor Ignición v5* (simulación estocástica Monte Carlo de viabilidad disipativa sin subsidio externo). DOI: [`10.5281/zenodo.23911868`](https://doi.org/10.5281/zenodo.23911868).
3. **`cyber_synekia_normativa.py`** — *Cyber-Synekia* (verificación topológica BFS y persistencia normativa/relacional). DOI: [`10.5281/zenodo.23853133`](https://doi.org/10.5281/zenodo.23853133).
4. **`mi_star_sat_v0_3.py`** — *MI\*-SAT v0.3* (solver SAT educativo con análisis estructural incremental). DOI: [`10.5281/zenodo.23881112`](https://doi.org/10.5281/zenodo.23881112).
5. **`contraste_acotacion_reajuste_v4.py`** — *Verificador de corte artificial* (contraste formal entre acotación rígida y verificación/reajuste de referencia con coste; delimita mecánica del cálculo frente a vida real). DOI: [`10.5281/zenodo.24730090`](https://doi.org/10.5281/zenodo.24730090).
6. **`benchmark_tgeo_ignicion_v5_v2.py`** — *Corpus IGLV — Fase A (`v2`): Predicción de degradación, horizonte de colapso ($t^*$) y autorregulación acotada* (simulación Monte Carlo con $N=500$, $T=300$, `seed=42`, $R_{\text{ingreso}}=4.2$ y barrido de `reg_cost` de `0.00` a `6.00` frente a vigilancia reactiva, regla fija y alarma simple; `v2` incorpora lectura didáctica centrada en la utilidad y exportación a CSV en `resultados_fase_a_v2.csv`). DOI `v2`: [`10.5281/zenodo.24861393`](https://doi.org/10.5281/zenodo.24861393) · DOI `v1`: [`10.5281/zenodo.24858950`](https://doi.org/10.5281/zenodo.24858950).
7. **Prototipo experimental `docs/mi v4.py` (+ informe `docs/mi v4.pdf`)** — *Evaluación empírica y análisis de ramificación en MI\*-SAT v0.4 sobre fórmulas modulares permutadas* (`MIStarSolverAdaptive`, DPLL puro sin CDCL, comparando `classic`, `activity`, `mistar` y `adaptive` con sensor CV sobre vecinos únicos y `cv_threshold = 0.27` en 10 permutaciones aleatorias `shuffle_cnf` sobre instancias modulares de 40–60 variables; licencia `CC BY-NC 4.0`).

---

## Alcance, Límites y Criterios de Falsabilidad / Scope, Limits & Falsifiability

- **Límite de simulación, coste y escala:** las simulaciones y *benchmarks* contrastan reglas y márgenes en entornos acotados; cuando el coste de regulación (`reg_cost`) supera la ganancia de viabilidad, el entorno carece de reposición, o el *overhead* de análisis en Python puro (`_choose()` y Tarjan en `MI*-SAT v0.4`) supera el ahorro en el árbol en instancias pequeñas/medianas, la ventaja en tiempo total puede reducirse o no darse. Asimismo, `MI*-SAT v0.4` es un DPLL puro sin CDCL evaluado en instancias modulares sintéticas de 40–60 variables y no implica superioridad general frente a solvers CDCL ni *benchmarks* externos estándar.
- **Criterios de falsabilidad y contraejemplos:** el marco queda delimitado o refutado si se verifica persistencia operativa sin base ECA ($E, C, A$), regulación determinista sin coste ni acoplamiento ante perturbaciones reales, estado operativo desligado de trayectoria y acotación, o contradicción sistemática frente a predicciones de los modelos.

---

## Requisitos y Licencia / Requirements & License

- **Python 3.10+:** `numpy` para `operium_cascada.py`, `motor_ignicion_v5.py` y `benchmark_tgeo_ignicion_v5_v2.py`; librería estándar pura para `cyber_synekia_normativa.py`, `mi_star_sat_v0_3.py`, `contraste_acotacion_reajuste_v4.py` y `docs/mi v4.py`.
- **Licencia de código:** *Creative Commons Attribution-NonCommercial 4.0 International* (`CC BY-NC 4.0`).

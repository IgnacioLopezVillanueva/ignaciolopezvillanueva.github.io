# Código Fuente y Simulaciones Reproducibles (`src/`) / Source Code & Reproducible Simulations (ES / EN)

Esta carpeta aloja las implementaciones ejecutables en Python vinculadas a las especificaciones formales del Corpus IGLV (edición canónica 2026, centrada en *Lo común a todo lo diferenciado*, evolución de *Una teoría de todo. Operativa. Desde dentro*). Puedes consultar los paquetes y códigos completos en los DOIs correspondientes:

1. `operium_cascada.py` — *El Operium y la Cascada de Extracción* (confrontación de impactos $C_1$, presión operativa y mutación estructural `_metacierre`): DOI: [`10.5281/zenodo.24302409`](https://doi.org/10.5281/zenodo.24302409)
2. `motor_ignicion_v5.py` — *Especificación Formal del Motor Ignición v5* (simulación estocástica Monte Carlo de viabilidad acotada): DOI: [`10.5281/zenodo.23911868`](https://doi.org/10.5281/zenodo.23911868)
3. `cyber_synekia_normativa.py` — *Cyber-Synekia* (verificación topológica BFS del Convenio): DOI: [`10.5281/zenodo.23853133`](https://doi.org/10.5281/zenodo.23853133)
4. `mi_star_sat_v0_3.py` — *MI\*-SAT v0.3* (solver SAT educativo con análisis estructural incremental): DOI: [`10.5281/zenodo.23881112`](https://doi.org/10.5281/zenodo.23881112)
5. `contraste_acotacion_reajuste_v4.py` — *Verificador de corte artificial* (contraste formal entre acotación rígida y verificación/reajuste de referencia con coste; delimita mecánica del cálculo frente a vida real): DOI: [`10.5281/zenodo.24730090`](https://doi.org/10.5281/zenodo.24730090)
6. `benchmark_tgeo_ignicion_v5_v2.py` (paquete Fase A v2, `CC BY-NC 4.0`) — *Corpus IGLV — Fase A: Predicción de degradación, horizonte de colapso ($t^*$) y autorregulación acotada* (contraste Monte Carlo con $N = 500$, $T = 300$, `seed=42`, $R_{\text{ingreso}} = 4.2$ y barrido de `reg_cost` de `0.00` a `6.00` frente a vigilancia reactiva, regla fija y alarma simple; incluye lectura didáctica centrada en la utilidad y exportación a CSV en `resultados_fase_a_v2.csv`): DOI v2: [`10.5281/zenodo.24861393`](https://doi.org/10.5281/zenodo.24861393) · DOI v1: [`10.5281/zenodo.24858950`](https://doi.org/10.5281/zenodo.24858950)

---

## Requisitos / Requirements

- Python 3.10+ (`numpy` para `operium_cascada.py`, `motor_ignicion_v5.py` y `benchmark_tgeo_ignicion_v5_v2.py`; librería estándar pura para `cyber_synekia_normativa.py`, `mi_star_sat_v0_3.py` y `contraste_acotacion_reajuste_v4.py`).
- Licencia de código en `src/`: **Creative Commons Attribution-NonCommercial 4.0 International (`CC BY-NC 4.0`)**.

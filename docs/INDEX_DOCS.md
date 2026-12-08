# Índice de Documentación (`docs/`) — Corpus IGLV
# Documentation Index (`docs/`) — IGLV Corpus (ES / EN)

> **🇪🇸 Página en evolución y corrección permanente:** este índice y los documentos de apoyo se revisan de forma continua en espiral, separando siempre lo que se postula, lo que se simula o modela y lo que se comprueba, y corrigiendo o retirando lo que no aguante el contraste.
>
> **🇬🇧 Page under continuous evolution and correction:** this index and supporting documents are revised continuously in a spiral, keeping postulates, models/simulations, and tests or measurements clearly separated, and correcting or withdrawing whatever does not hold up under scrutiny.

Este directorio reúne las notas técnicas, guías de lectura, marcos metodológicos y documentos de apoyo del **Corpus IGLV** (*Lo común a todo lo diferenciado* / *What Is Common to Everything Differentiated*). Su función es complementar el recorrido principal en [`index.html`](../index.html), [`README.md`](../README.md) y [`GLOSSARY.md`](../GLOSSARY.md) manteniendo la separación entre postulados, modelos/simulaciones y contrastes o mediciones.

*This directory brings together technical notes, reading guides, methodological frameworks, and supporting documents for the **IGLV Corpus** (Lo común a todo lo diferenciado / What Is Common to Everything Differentiated). It complements the main path in [`index.html`](../index.html), [`README.md`](../README.md), and [`GLOSSARY.md`](../GLOSSARY.md) while keeping postulates, models/simulations, and tests or measurements distinct.*

---

## 1. Organización de Referencia / Reference Organization

| Área / Area | Contenido / Contents | Piezas y Scripts Vinculados / Linked Works & Scripts |
| :--- | :--- | :--- |
| **Ontología y Persistencia** (*Ontology & Persistence*) | Observador encapsulado, *Operium* (Fase 0), Evento de Corte, Principio G, persistencia sucesiva y relacional. | *Persistencia* (`10.5281/zenodo.23458503`), *Cyber-synekia* (`10.5281/zenodo.23853133`), *Separabilidad aditiva* (`10.5281/zenodo.23852995`). |
| **Núcleo Ontésico y Metamatemática** (*Ontesic Core & Metamathematics*) | Clausura geométrica y ética, sistemas capaces, apertura expresiva y lectura operativa de límites formales (Gödel, Popper, $P \neq NP$). | *IGNATIUM LEX EXISTENTIAE* (`10.5281/zenodo.20527435`), *ONTESIA* (`10.5281/zenodo.20670809`), *Ontesis g* (`10.5281/zenodo.21001680`), `src/mi_star_sat_v0_3.py`. |
| **Arquitectura `Ignición` (Estratos 1–3)** (*Ignition Architecture, Layers 1–3*) | Teoría consolidada, cascada de extracción desde el *Operium*, iteraciones de código `v1–v7` y motor disipativo sin subsidio ($R_{\text{ingreso}}=0$). | *Ignición* (`10.5281/zenodo.21670117`), *Operium y Cascada* (`10.5281/zenodo.24302409`), *Iteración v5–v7* (`10.5281/zenodo.23852880`), *Motor Ignición v5* (`10.5281/zenodo.23911868`), `src/operium_cascada.py`, `src/motor_ignicion_v5.py`. |
| **Sistema Cian y Lógica `LPAC`** (*Cyan System & LPAC Logic*) | Magnitudes $(G, R, B)$, cinco reglas paraconsistentes, regulación adaptativa ($\mathbf{MI}^*$) y evaluación empírica DPLL (`MI*-SAT v0.4`) en instancias modulares permutadas con sensor CV sobre vecinos únicos (`cv_threshold = 0.27`). | *El Sistema Cian* (`10.5281/zenodo.18128653`), *P vs NP como Condición de Diseño* (`10.5281/zenodo.18076505`), *MI\*-SAT v0.4 (evaluación y ramificación, dec. 2026)*, `src/cyber_synekia_normativa.py`, `docs/mi v4.py`, `docs/mi v4.pdf`. |
| **Medición `TGEO`, Criterio `ECA` y `Fase A`** (*TGEO Measurement, ECA Criterion & Phase A*) | Consistencia dimensional ($[A]=[E]$), caja negra vs. caja blanca, operador $O_t(E_t, C_t, A_t)$, capas anidadas, contraste de corte y benchmarks Monte Carlo (`v1` / `v2`). | *TGEO* (`10.5281/zenodo.24584195`), *Operador $O_t$ v4* (`10.5281/zenodo.24635779`), *Verificador v4* (`10.5281/zenodo.24730090`), *Fase A v1/v2* (`10.5281/zenodo.24858950` / `10.5281/zenodo.24861393`), `src/contraste_acotacion_reajuste_v4.py`, `src/benchmark_tgeo_ignicion_v5_v2.py`. |

---

## 2. Criterios de Mantener los Documentos Sincronizados / Sync Guidelines

- **Idioma y paridad:** cada ficha o nota relevante debe mantener equivalencia terminológica con [`GLOSSARY.md`](../GLOSSARY.md) en español e inglés.
- **Trazabilidad y falsabilidad:** toda referencia a una pieza publicada debe citar su DOI verificado de Zenodo o su archivo correspondiente en `src/` o `docs/`, manteniendo visibles los criterios de falsabilidad y contraejemplos frente a blindajes retóricos.
- **Licenciamiento de código:** los scripts y benchmarks (incluidos los prototipos experimentales en `src/` o `docs/`, como `docs/mi v4.py`) se mantienen bajo licencia `CC BY-NC 4.0`, distinguiendo claramente simulaciones controladas y estimaciones acotadas de resultados empíricos externos.
- **Orden del recorrido:** la navegación principal del sitio sigue el recorrido en espiral (**0. Observador → 1. Ontología → 2. Ciencia y Falsabilidad → 3. Laboratorio**) y enlaza con la guía de lectura, las piezas archivadas y la citación.

---

**Autor / Author:** Ignacio López Villanueva · ORCID: [`0009-0008-4817-5228`](https://orcid.org/0009-0008-4817-5228)

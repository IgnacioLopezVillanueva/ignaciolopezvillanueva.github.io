# -*- coding: utf-8 -*-
"""
================================================================================
CORPUS IGLV — FASE A (Versión 2.0): Banco de Pruebas Comparativo
TGEO (E, C, A + t*) + Motor Ignición v5 (Metacierre)
frente a Vigilancia Reactiva, Regla Fija y Alarma Simple de Coherencia.

¿PARA QUÉ SIRVE ESTE SCRIPT? (FOCO EN LA UTILIDAD)
--------------------------------------------------------------------------------
Muchos sistemas —técnicos, organizativos o ecológicos— no fallan de golpe
sin avisar, sino que acumulan desgaste interno hasta que el margen se agota.
Este script compara cuatro formas distintas de responder a ese desgaste:

  1. Reactivo: actúa solo cuando el indicador visible (reserva) ya está bajo.
  2. Regla Fija: hace mantenimiento cada X pasos, sin mirar el estado real.
  3. Alarma Simple: vigila un umbral de coherencia, pero sin estimar horizonte
     ni reconfigurar el estado interno.
  4. TGEO + Ignición v5: estima cuánto margen queda antes de un posible fallo
     (t*) y reajusta el sistema (metacierre) teniendo en cuenta el coste.

Su utilidad práctica no es prometer supervivencia mágica, sino ayudar a ver:
  - Dónde compensa anticiparse (por ejemplo, ante baches o cortes de entrada).
  - Cuándo deja de ser rentable intervenir si cada ajuste cuesta demasiado caro.

GUÍA RÁPIDA DE USO (Para revisores, lectores o experimentación en Colab):
--------------------------------------------------------------------------------
1. Solo requiere Python 3 y 'numpy' (ya disponibles en Google Colab).
2. Ejecución: python benchmark_tgeo_ignicion_v5_v2.py
3. Exporta una tabla resumen en 'resultados_fase_a_v2.csv' (si EXPORTAR_CSV=True).
4. Para probar tus propios supuestos, edita únicamente el "PANEL DE CONTROL".

Licencia: Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)
Autor: Ignacio López Villanueva (ORCID: 0009-0008-4817-5228)
================================================================================
"""

import csv
from dataclasses import dataclass, replace
from typing import Dict, List
import numpy as np


# ==============================================================================
# PANEL DE CONTROL (Edita aquí si quieres probar otros parámetros)
# ==============================================================================
N_TRAYECTORIAS = 500          # Número de simulaciones Monte Carlo por escenario
PASOS_MAXIMOS = 300           # Duración máxima de cada simulación (T)
SEMILLA_ALEATORIA = 42        # Garantiza que todos los modelos vivan los mismos choques
EXPORTAR_CSV = True           # Guarda los resultados en 'resultados_fase_a_v2.csv'
NOMBRE_CSV = "resultados_fase_a_v2.csv"
# ==============================================================================


@dataclass
class EnvConfig:
    """Parámetros del entorno: define qué tan duro es el medio y cuánto cuesta actuar."""
    T: int = PASOS_MAXIMOS            # Horizonte máximo de pasos
    n_runs: int = N_TRAYECTORIAS      # Trayectorias Monte Carlo por escenario
    seed: int = SEMILLA_ALEATORIA     # Semilla base para reproducibilidad exacta
    R_init: float = 100.0             # Reserva inicial disponible
    K_init: float = 100.0             # Capacidad estructural inicial
    E_base: float = 4.5               # Coste estructural base de sostenimiento por paso
    R_ingreso: float = 0.0            # Reposición externa media por paso
    regimen_ingreso: str = "constante"  # "constante", "sequia" o "rachas"
    shock_scale: float = 3.2          # Escala de choques externos (exponencial)
    omega_irr: float = 28.0           # Umbral de choque exógeno irreversible (fatal)
    drift_rate: float = 0.012         # Tasa de acumulación de fricción/deriva interna
    reg_cost: float = 0.35            # Coste operativo por cada intervención/ajuste


class SharedEnvironment:
    """
    Genera trayectorias idénticas de rendimiento, choques, deriva e ingreso.
    Así todos los controladores enfrentan exactamente la misma historia y la
    comparación es justa.
    """
    def __init__(self, cfg: EnvConfig):
        self.cfg = cfg

    def _generate_income_series(self, rng: np.random.Generator) -> np.ndarray:
        T = self.cfg.T
        base = self.cfg.R_ingreso
        if base <= 0.0 or self.cfg.regimen_ingreso == "constante":
            return np.full(T, base, dtype=float)

        if self.cfg.regimen_ingreso == "sequia":
            # Simula un corte temporal de entradas en el tramo central
            serie = np.full(T, base, dtype=float)
            serie[int(T * 0.33):int(T * 0.60)] = 0.0
            return serie

        if self.cfg.regimen_ingreso == "rachas":
            # Simula entradas irregulares: alterna periodos vacíos con picos
            activos = rng.random(T) < 0.35
            return np.where(activos, base / 0.35, 0.0)

        return np.full(T, base, dtype=float)

    def sample_trajectory(self, rng: np.random.Generator) -> Dict[str, np.ndarray]:
        T = self.cfg.T
        return {
            "gross_yield": np.maximum(0.0, rng.normal(loc=5.2, scale=1.4, size=T)),
            "shocks": rng.exponential(scale=self.cfg.shock_scale, size=T),
            "context_noise": np.abs(rng.normal(loc=self.cfg.drift_rate, scale=0.008, size=T)),
            "income": self._generate_income_series(rng),
        }


class BaseController:
    """Base común del sistema: lleva la reserva (R), capacidad (K), coherencia (C) y causas de fallo."""
    name = "Base"

    def __init__(self, cfg: EnvConfig):
        self.cfg = cfg
        self.R = cfg.R_init
        self.K = cfg.K_init
        self.tension = 0.0
        self.C = 1.0
        self.alive = True
        self.death_step = cfg.T
        self.death_cause = "survived"
        self.warn_steps: List[int] = []
        self.interventions = 0
        self.total_reg_cost = 0.0

    def check_fatal_shock(self, shock: float, t: int) -> bool:
        """Comprueba si ocurre un golpe externo tan grande que supera el límite físico."""
        if shock >= self.cfg.omega_irr:
            self.alive = False
            self.death_step = t
            self.death_cause = "fatal_shock_omega_irr"
            return True
        return False

    def check_collapse(self, t: int) -> bool:
        """Comprueba si el sistema se agota por falta de reserva, coherencia o capacidad."""
        if self.R <= 0.0 or self.K <= 10.0 or self.C <= 0.05:
            self.alive = False
            self.death_step = t
            if self.R <= 0.0:
                self.death_cause = "inanition_R_depleted"
            elif self.C <= 0.05:
                self.death_cause = "coherence_collapse"
            else:
                self.death_cause = "structural_collapse_K"
            return True
        return False


class ReactiveStaticBaseline(BaseController):
    """
    Rival 1 — Vigilancia reactiva: solo reacciona cuando la reserva baja de 25.
    Útil como referencia básica de 'apagar fuegos cuando ya se ve humo'.
    """
    name = "1. Reactivo (Umbral en Reserva)"

    def step(self, t: int, gross_yield: float, shock: float, context_noise: float, income: float):
        if not self.alive or self.check_fatal_shock(shock, t):
            return

        self.tension += context_noise + 0.015 * shock
        self.C = float(np.clip(1.0 - 0.45 * self.tension, 0.0, 1.0))

        A = gross_yield * self.C
        E = self.cfg.E_base * (1.0 + 0.25 * self.tension)

        if self.R < 25.0:
            self.warn_steps.append(t)
            self.interventions += 1
            cost = self.cfg.reg_cost * 1.5
            self.total_reg_cost += cost
            self.R -= cost
            self.tension = max(0.0, self.tension - 0.12)

        self.R += income + A - E - 0.5 * shock
        self.K = max(0.0, self.K - 0.15 * max(0.0, shock - 4.0))
        self.check_collapse(t)


class FixedRuleBaseline(BaseController):
    """
    Rival 2 — Regla fija: interviene cada 15 pasos pase lo que pase.
    Representa rutinas periódicas ciegas al estado real del sistema.
    """
    name = "2. Regla Fija (Cada 15 pasos)"

    def step(self, t: int, gross_yield: float, shock: float, context_noise: float, income: float):
        if not self.alive or self.check_fatal_shock(shock, t):
            return

        self.tension += context_noise + 0.015 * shock
        self.C = float(np.clip(1.0 - 0.45 * self.tension, 0.0, 1.0))

        A = gross_yield * self.C
        E = self.cfg.E_base * (1.0 + 0.25 * self.tension)

        if t > 0 and t % 15 == 0:
            self.interventions += 1
            cost = self.cfg.reg_cost
            self.total_reg_cost += cost
            self.R -= cost
            self.tension = max(0.0, self.tension - 0.20)

        if self.R < 30.0:
            self.warn_steps.append(t)

        self.R += income + A - E - 0.5 * shock
        self.K = max(0.0, self.K - 0.15 * max(0.0, shock - 4.0))
        self.check_collapse(t)


class SimpleCoherenceAlarmBaseline(BaseController):
    """
    Rival 3 — Alarma simple: vigila si la coherencia cae por debajo de 0.72,
    pero no proyecta horizontes (t*) ni realiza reconfiguración interna (_metacierre).
    """
    name = "3. Alarma Simple (Umbral C < 0.72)"

    def step(self, t: int, gross_yield: float, shock: float, context_noise: float, income: float):
        if not self.alive or self.check_fatal_shock(shock, t):
            return

        self.tension += context_noise + 0.015 * shock
        self.C = float(np.clip(1.0 - 0.45 * self.tension, 0.0, 1.0))

        if self.C < 0.72:
            self.warn_steps.append(t)
            self.interventions += 1
            cost = self.cfg.reg_cost
            self.total_reg_cost += cost
            self.R -= cost
            self.tension = max(0.0, self.tension - 0.22)
            self.C = float(np.clip(1.0 - 0.45 * self.tension, 0.0, 1.0))

        A = gross_yield * self.C
        E = self.cfg.E_base * (1.0 + 0.25 * self.tension)

        self.R += income + A - E - 0.5 * shock
        self.K = max(0.0, self.K - 0.15 * max(0.0, shock - 4.0))
        self.check_collapse(t)


class TGEOIgnicionSystem(BaseController):
    """
    Sistema Propuesto — TGEO + Ignición v5:
    Combina medición operativa (E, C, A, C_eff), seguimiento de viabilidad (U),
    estimación de horizonte crítico (t*) y reajuste acotado (_metacierre).
    """
    name = "4. TGEO + Ignición v5 (t* + Metacierre)"

    def __init__(self, cfg: EnvConfig):
        super().__init__(cfg)
        self.U = 0.85
        self.U_min = 0.45
        self.U_hist: List[float] = [self.U]
        self.M = np.eye(4)

    def _metacierre(self, shock: float):
        """Reajusta la matriz interna y alivia parte de la tensión acumulada."""
        pert = np.full((4, 4), 0.05 * self.tension) + np.diag([0.1 * shock] * 4)
        self.M = 0.85 * self.M + 0.15 * pert
        eigvals, eigvecs = np.linalg.eigh(self.M)
        eigvals_clipped = np.clip(eigvals, 0.2, 1.35)
        self.M = eigvecs @ np.diag(eigvals_clipped) @ eigvecs.T
        self.tension = max(0.0, self.tension * 0.52)

    def _estimate_t_star(self, net_balance: float) -> float:
        """Estima en cuántos pasos podría agotarse el margen si sigue la tendencia actual."""
        horizons = []
        if net_balance < -1e-6:
            horizons.append(self.R / abs(net_balance))
        if len(self.U_hist) >= 5:
            dU = (self.U_hist[-1] - self.U_hist[-5]) / 4.0
            if dU < -1e-6 and self.U > (self.U_min * 0.5):
                horizons.append((self.U - self.U_min * 0.5) / abs(dU))
        return min(horizons) if horizons else float("inf")

    def step(self, t: int, gross_yield: float, shock: float, context_noise: float, income: float):
        if not self.alive or self.check_fatal_shock(shock, t):
            return

        self.tension += context_noise + 0.015 * shock
        self.C = float(np.clip(1.0 - 0.45 * self.tension, 0.0, 1.0))

        A = gross_yield * self.C
        E = self.cfg.E_base * (1.0 + 0.25 * self.tension)
        C_eff = A / max(E, 1e-6)

        s_ceff = float(np.clip(C_eff / 1.2, 1e-4, 1.0))
        s_coh = float(np.clip(self.C, 1e-4, 1.0))
        s_res = float(np.clip(self.R / self.cfg.R_init, 1e-4, 1.0))
        S_t = (s_ceff * s_coh * s_res) ** (1.0 / 3.0)

        lam = 0.18
        self.U = self.U + lam * (S_t - self.U)
        self.U_hist.append(self.U)

        net_balance = income + A - E - 0.5 * shock
        t_star = self._estimate_t_star(net_balance)

        needs_regulation = (
            (self.U <= self.U_min)
            or (C_eff < 0.92 and self.tension > 0.25)
            or (t_star < 18.0)
        )

        cost = 0.0
        if needs_regulation:
            self.warn_steps.append(t)
            self.interventions += 1
            cost = self.cfg.reg_cost
            self.total_reg_cost += cost
            self._metacierre(shock)
            self.C = float(np.clip(1.0 - 0.45 * self.tension, 0.0, 1.0))
            A = gross_yield * self.C
            E = self.cfg.E_base * (1.0 + 0.25 * self.tension)

        self.R += income + A - E - 0.5 * shock - cost
        self.K = max(0.0, self.K - 0.15 * max(0.0, shock - 4.0))
        self.check_collapse(t)


def simulate_models(cfg: EnvConfig) -> Dict[str, Dict[str, List[float]]]:
    """Ejecuta N trayectorias Monte Carlo para todos los modelos bajo la misma semilla."""
    env = SharedEnvironment(cfg)
    rng = np.random.default_rng(cfg.seed)

    models_cls = [
        ReactiveStaticBaseline,
        FixedRuleBaseline,
        SimpleCoherenceAlarmBaseline,
        TGEOIgnicionSystem,
    ]
    stats: Dict[str, Dict[str, List[float]]] = {
        m.name: {
            "death_step": [],
            "survived": [],
            "lead_time": [],
            "interventions": [],
            "reg_cost": [],
            "final_R": [],
            "fatal_shock_deaths": [],
            "internal_deaths": [],
        }
        for m in models_cls
    }

    for _ in range(cfg.n_runs):
        traj = env.sample_trajectory(rng)
        for cls in models_cls:
            model = cls(cfg)
            for t in range(cfg.T):
                model.step(
                    t,
                    traj["gross_yield"][t],
                    traj["shocks"][t],
                    traj["context_noise"][t],
                    traj["income"][t],
                )
                if not model.alive:
                    break

            st = stats[model.name]
            st["death_step"].append(model.death_step)
            st["survived"].append(1.0 if model.alive else 0.0)
            st["interventions"].append(model.interventions)
            st["reg_cost"].append(model.total_reg_cost)
            st["final_R"].append(max(0.0, model.R))
            st["fatal_shock_deaths"].append(
                1.0 if model.death_cause == "fatal_shock_omega_irr" else 0.0
            )
            st["internal_deaths"].append(
                1.0
                if model.death_cause
                in ("inanition_R_depleted", "coherence_collapse", "structural_collapse_K")
                else 0.0
            )
            if not model.alive and model.warn_steps:
                lead = model.death_step - model.warn_steps[0]
                st["lead_time"].append(max(0, lead))
            elif not model.alive:
                st["lead_time"].append(0)

    return stats


def run_benchmark(scenario_name: str, cfg: EnvConfig, csv_rows: List[dict]):
    """Muestra los resultados de un escenario en formato legible y guarda filas en CSV."""
    stats = simulate_models(cfg)
    print(f"\n{'=' * 92}")
    print(
        f"ESCENARIO: {scenario_name}\n"
        f"Parámetros: N={cfg.n_runs}, T={cfg.T}, R_ingreso={cfg.R_ingreso} ({cfg.regimen_ingreso}), "
        f"omega_irr={cfg.omega_irr}, reg_cost={cfg.reg_cost}"
    )
    print(f"{'=' * 92}")
    header = (
        f"{'Modelo':<40} | {'Tm':>6} | {'P10':>5} | {'Surv%':>6} | {'Anticip':>7} | "
        f"{'Intv':>5} | {'CosteR':>6} | {'FalloInt%':>9} | {'ChoqueFat%':>10}"
    )
    print(header)
    print("-" * len(header))

    for name, st in stats.items():
        tm = float(np.mean(st["death_step"]))
        p10 = float(np.percentile(st["death_step"], 10))
        surv = 100.0 * float(np.mean(st["survived"]))
        lead = float(np.mean(st["lead_time"])) if st["lead_time"] else 0.0
        intv = float(np.mean(st["interventions"]))
        cost = float(np.mean(st["reg_cost"]))
        f_int = 100.0 * float(np.mean(st["internal_deaths"]))
        f_shk = 100.0 * float(np.mean(st["fatal_shock_deaths"]))

        print(
            f"{name:<40} | {tm:6.1f} | {p10:5.1f} | {surv:5.1f}% | {lead:7.1f} | "
            f"{intv:5.1f} | {cost:6.2f} | {f_int:8.1f}% | {f_shk:9.1f}%"
        )

        csv_rows.append({
            "Bloque": "Escenario",
            "Escenario": scenario_name,
            "Modelo": name,
            "reg_cost": cfg.reg_cost,
            "Tm_Medio": round(tm, 2),
            "P10_Peor10pct": round(p10, 2),
            "Supervivencia_pct": round(surv, 2),
            "Anticipacion_pasos": round(lead, 2),
            "Intervenciones": round(intv, 2),
            "Coste_Acumulado": round(cost, 2),
            "Fallo_Interno_pct": round(f_int, 2),
            "Choque_Fatal_pct": round(f_shk, 2),
        })


def run_sensitivity_reg_cost(base_cfg: EnvConfig, costs: List[float], csv_rows: List[dict]):
    """Muestra hasta qué coste de intervención (reg_cost) compensa regular."""
    print(f"\n{'=' * 98}")
    print(
        f"BARRIDO DE SENSIBILIDAD SOBRE reg_cost "
        f"(N={base_cfg.n_runs}, T={base_cfg.T}, omega_irr={base_cfg.omega_irr})"
    )
    print(f"{'=' * 98}")
    header = (
        f"{'reg_cost':>8} | {'Tm_React':>8} | {'Tm_Fija':>7} | {'Tm_Alarma':>9} | "
        f"{'Tm_Prop':>7} | {'Intv_Prop':>9} | {'CosteR_Prop':>11} | {'Ventaja_vs_Alarma':>17}"
    )
    print(header)
    print("-" * len(header))

    for c in costs:
        cfg_c = replace(base_cfg, reg_cost=c)
        stats = simulate_models(cfg_c)
        tm_r = float(np.mean(stats["1. Reactivo (Umbral en Reserva)"]["death_step"]))
        tm_f = float(np.mean(stats["2. Regla Fija (Cada 15 pasos)"]["death_step"]))
        tm_a = float(np.mean(stats["3. Alarma Simple (Umbral C < 0.72)"]["death_step"]))
        st_p = stats["4. TGEO + Ignición v5 (t* + Metacierre)"]
        tm_p = float(np.mean(st_p["death_step"]))
        intv_p = float(np.mean(st_p["interventions"]))
        cost_p = float(np.mean(st_p["reg_cost"]))
        gain = tm_p - tm_a

        print(
            f"{c:8.2f} | {tm_r:8.1f} | {tm_f:7.1f} | {tm_a:9.1f} | "
            f"{tm_p:7.1f} | {intv_p:9.1f} | {cost_p:11.2f} | {gain:+17.1f}"
        )

        csv_rows.append({
            "Bloque": "Sensibilidad_reg_cost",
            "Escenario": f"Barrido reg_cost={c:.2f}",
            "Modelo": "4. TGEO + Ignición v5 (t* + Metacierre)",
            "reg_cost": c,
            "Tm_Medio": round(tm_p, 2),
            "P10_Peor10pct": round(float(np.percentile(st_p["death_step"], 10)), 2),
            "Supervivencia_pct": round(100.0 * float(np.mean(st_p["survived"])), 2),
            "Anticipacion_pasos": "",
            "Intervenciones": round(intv_p, 2),
            "Coste_Acumulado": round(cost_p, 2),
            "Fallo_Interno_pct": round(100.0 * float(np.mean(st_p["internal_deaths"])), 2),
            "Choque_Fatal_pct": round(100.0 * float(np.mean(st_p["fatal_shock_deaths"])), 2),
        })


def print_takeaways():
    """Resume de forma didáctica qué enseña esta simulación y dónde está su utilidad."""
    print(f"\n{'=' * 98}")
    print("LECTURA DIDÁCTICA DE UTILIDAD — FASE A (v2)")
    print(f"{'=' * 98}")
    print(
        "- Anticipación útil: cuando hay desgaste interno o cortes de entrada (como la sequía del\n"
        "  escenario D), actuar a tiempo según el estado y el horizonte (t*) ayuda a sostener mejor\n"
        "  la viabilidad que esperar a un umbral tardío o seguir una rutina fija.\n"
        "- Límite honesto del coste: si cada intervención es cara (reg_cost alto), el gasto de\n"
        "  regular se come la ganancia. Identificar ese punto de cruce evita aplicar ajustes caros\n"
        "  donde no compensan.\n"
        "- Alcance del modelo: es una herramienta de contraste y criterio de regulación acotada,\n"
        "  no una garantía absoluta frente a entornos sin reposición o choques extremos."
    )


if __name__ == "__main__":
    filas_csv: List[dict] = []

    print("INICIANDO BENCHMARK FASE A (v2) — CORPUS IGLV")
    print("Leyenda: Tm = Vida media | P10 = Vida en el 10% peor | Surv% = Supervivencia al paso T")

    cfg_a = EnvConfig(
        shock_scale=3.0, omega_irr=45.0, drift_rate=0.014,
        reg_cost=0.35, R_ingreso=0.0, regimen_ingreso="constante"
    )
    run_benchmark("A. Degradación Progresiva y Choques Moderados (Sin ingreso)", cfg_a, filas_csv)

    cfg_b = EnvConfig(
        shock_scale=4.2, omega_irr=22.0, drift_rate=0.014,
        reg_cost=0.35, R_ingreso=0.0, regimen_ingreso="constante"
    )
    run_benchmark("B. Entorno Hostil con Choques Irreversibles (Techo 1/q)", cfg_b, filas_csv)

    cfg_c = EnvConfig(
        shock_scale=3.0, omega_irr=45.0, drift_rate=0.014,
        reg_cost=0.35, R_ingreso=4.2, regimen_ingreso="constante"
    )
    run_benchmark("C. Reposición Parcial Constante (R_ingreso = 4.2)", cfg_c, filas_csv)

    cfg_d = EnvConfig(
        shock_scale=3.0, omega_irr=45.0, drift_rate=0.014,
        reg_cost=0.35, R_ingreso=4.2, regimen_ingreso="sequia"
    )
    run_benchmark("D. Sequía Temporal (Corte de R_ingreso entre t=99 y t=179)", cfg_d, filas_csv)

    cfg_e = EnvConfig(
        shock_scale=3.0, omega_irr=45.0, drift_rate=0.014,
        reg_cost=0.35, R_ingreso=4.2, regimen_ingreso="rachas"
    )
    run_benchmark("E. Ingreso Intermitente a Rachas (Media = 4.2, alta varianza)", cfg_e, filas_csv)

    cost_grid = [0.00, 0.15, 0.35, 0.60, 1.00, 1.50, 2.50, 4.00, 6.00]
    run_sensitivity_reg_cost(cfg_a, cost_grid, filas_csv)

    print_takeaways()

    if EXPORTAR_CSV and filas_csv:
        with open(NOMBRE_CSV, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(filas_csv[0].keys()))
            writer.writeheader()
            writer.writerows(filas_csv)
        print(f"\n[OK] Resultados exportados correctamente a: {NOMBRE_CSV}")

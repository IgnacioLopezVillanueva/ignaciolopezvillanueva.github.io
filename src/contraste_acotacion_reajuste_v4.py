#!/usr/bin/env python3
"""
================================================================================
TÍTULO:
    Contraste formal mínimo entre acotación rígida y verificación/reajuste
    ante perturbaciones fuera de margen.

AUTOR:
    Ignacio López Villanueva (ORCID: 0009-0008-4817-5228)

LICENCIA:
    Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)

DESCRIPCIÓN Y LÍMITES EPISTEMOLÓGICOS (GUÍA DE USO INCLUIDA):
    Este script constituye un experimento computacional autocontenido diseñado
    para contrastar formalmente dos regímenes de operación ante desvíos del entorno:
      1. Modelo ideal-errado (acotación rígida): opera bajo una regla fija
         establecida de antemano. Cuando las perturbaciones superan el margen
         previsto en el diseño, el sistema no recalibra y colapsa o agota su
         capacidad operativa.
      2. Proceso de verificación y reajuste: contrasta la desviación observada
         en cada paso y reabre o recalibra su margen operativo dentro de los
         límites materiales disponibles.

    SENTENCIA Y ADVERTENCIA METODOLÓGICA FUNDAMENTAL:
    Por tanto, el código verifica el origen "artificial". No puede
    verificar/identificar vida, quedando fuera de su dominio. La máquina solo
    verifica lo que puede verificar dentro de sus propias reglas y variables: lo
    verificado aquí es mecánica del cálculo, NO vida real. Este código no
    demuestra cómo es la vida ni captura el impulso vivo por sostenerse ni la
    caída real en el mundo físico; únicamente muestra la consistencia formal del
    contraste bajo supuestos explícitos.

GUÍA DE USO:
    1. Requisitos: Python 3.8 o superior (solo utiliza librería estándar: `random`,
       `math`, `statistics`, `argparse`, `dataclasses`). No requiere instalaciones
       externas.
    2. Ejecución básica (valores por defecto, semilla fija = 42):
           python contraste_acotacion_reajuste-v4.py
    3. Ejecución con parámetros personalizados:
           python contraste_acotacion_reajuste-v4.py --pasos 200 --semilla 123 --intensidad 1.35
    4. Interpretación de la salida:
       - 'Pasos sostenidos': número de iteraciones antes de que el error
         acumulado o instantáneo supere el umbral crítico de ruptura.
       - 'Colapso': indica si el régimen excedió su margen estructural.
       - 'Reajustes hechos': número de recalibraciones activas ejecutadas.
       - 'Reserva restante': integridad/energía remanente tras el desgaste basal
         y los costes de operación.
================================================================================
"""

import argparse
import math
import random
import statistics
from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class ResultadoSimulacion:
    nombre_regimen: str
    pasos_totales: int
    pasos_sostenidos: int
    colapso: bool
    paso_colapso: int
    error_medio: float
    reajustes_realizados: int
    reserva_final: float


def generar_entorno(pasos: int, semilla: int, intensidad_deriva: float) -> List[float]:
    """
    Genera una secuencia reproducible de perturbaciones externas que combinan
    ruido acotado con una deriva progresiva y sacudidas fuera de diseño.
    """
    rng = random.Random(semilla)
    perturbaciones = []
    deriva = 0.0
    for t in range(pasos):
        # Deriva lenta que saca al entorno del régimen estacionario inicial
        deriva += 0.015 * intensidad_deriva
        ruido = rng.gauss(0.0, 0.25 * intensidad_deriva)
        # Sacudida ocasional fuera de margen (10% de probabilidad)
        choque = rng.choice([0.0] * 9 + [rng.uniform(0.8, 1.6) * intensidad_deriva])
        valor = math.sin(t * 0.12) * 0.4 + deriva + ruido + choque
        perturbaciones.append(valor)
    return perturbaciones


def ejecutar_modelo_rigido(
    perturbaciones: List[float],
    cota_diseno: float = 1.0,
    umbral_ruptura: float = 2.5,
    reserva_inicial: float = 100.0,
) -> ResultadoSimulacion:
    """
    Régimen 1: Acotación rígida (modelo ideal-errado).
    Mantiene una referencia fija (= 0.0) y una tolerancia estática (`cota_diseno`).
    Cada desvío por encima de la cota erosiona la integridad del sistema sin reajuste.
    """
    referencia_fija = 0.0
    reserva = reserva_inicial
    errores = []
    pasos_sostenidos = 0
    colapso = False
    paso_colapso = -1

    for t, estado_entorno in enumerate(perturbaciones, start=1):
        desvio = abs(estado_entorno - referencia_fija)
        errores.append(desvio)

        if desvio > cota_diseno:
            exceso = desvio - cota_diseno
            # Daño no lineal cuando se excede el margen previsto en el plano
            reserva -= (exceso ** 2) * 8.0
        else:
            reserva -= 0.15  # desgaste basal inevitable

        if reserva <= 0.0 or desvio > umbral_ruptura:
            reserva = max(0.0, reserva)
            colapso = True
            paso_colapso = t
            break

        pasos_sostenidos = t

    return ResultadoSimulacion(
        nombre_regimen="1. Acotación rígida (Modelo ideal-errado)",
        pasos_totales=len(perturbaciones),
        pasos_sostenidos=pasos_sostenidos,
        colapso=colapso,
        paso_colapso=paso_colapso,
        error_medio=statistics.mean(errores) if errores else 0.0,
        reajustes_realizados=0,
        reserva_final=reserva,
    )


def ejecutar_verificacion_reajuste(
    perturbaciones: List[float],
    cota_inicial: float = 1.0,
    umbral_ruptura: float = 2.5,
    reserva_inicial: float = 100.0,
    tasa_reajuste: float = 0.45,
) -> ResultadoSimulacion:
    """
    Régimen 2: Verificación y reajuste.
    Contrasta el error observado en cada paso. Cuando detecta salida de margen,
    recalibra su referencia interna asumiendo un coste energético finito.
    """
    referencia_viva = 0.0
    cota_actual = cota_inicial
    reserva = reserva_inicial
    errores = []
    pasos_sostenidos = 0
    reajustes = 0
    colapso = False
    paso_colapso = -1

    for t, estado_entorno in enumerate(perturbaciones, start=1):
        desvio = abs(estado_entorno - referencia_viva)
        errores.append(desvio)

        if desvio > cota_actual:
            # Verificación activa: reabre el recorte y desplaza la referencia
            correccion = (estado_entorno - referencia_viva) * tasa_reajuste
            referencia_viva += correccion
            reajustes += 1

            # Nuevo desvío residual tras el ajuste y coste material de recalibrar
            desvio_residual = abs(estado_entorno - referencia_viva)
            coste_ajuste = 0.65 + (desvio_residual * 1.2)
            reserva -= coste_ajuste
        else:
            # Desgaste basal inevitable (ningún sistema es eterno)
            reserva -= 0.15
            desvio_residual = desvio

        if reserva <= 0.0 or desvio_residual > umbral_ruptura:
            reserva = max(0.0, reserva)
            colapso = True
            paso_colapso = t
            break

        pasos_sostenidos = t

    return ResultadoSimulacion(
        nombre_regimen="2. Verificación y reajuste (Recalibración)",
        pasos_totales=len(perturbaciones),
        pasos_sostenidos=pasos_sostenidos,
        colapso=colapso,
        paso_colapso=paso_colapso,
        error_medio=statistics.mean(errores) if errores else 0.0,
        reajustes_realizados=reajustes,
        reserva_final=reserva,
    )


def imprimir_informe(
    resultados: Tuple[ResultadoSimulacion, ResultadoSimulacion],
    semilla: int,
    intensidad: float,
) -> None:
    print("=" * 76)
    print("CONTRASTE FORMAL: ACOTACIÓN RÍGIDA VS. VERIFICACIÓN Y REAJUSTE")
    print(f"Parámetros: semilla={semilla} | intensidad_deriva={intensidad}")
    print("-" * 76)
    print("NOTA EPISTEMOLÓGICA: Resultado estrictamente formal (mecánica de cálculo).")
    print("Verifica el origen 'artificial'. No puede verificar/identificar vida.")
    print("=" * 76)

    for res in resultados:
        estado = (
            f"COLAPSO en paso {res.paso_colapso}"
            if res.colapso
            else "SOSTENIDO hasta fin de ventana"
        )
        print("\n[" + res.nombre_regimen + "]")
        print(f"  Estado final        : {estado}")
        print(f"  Pasos sostenidos    : {res.pasos_sostenidos} / {res.pasos_totales}")
        print(f"  Error medio obs.    : {res.error_medio:.4f}")
        print(f"  Reajustes hechos    : {res.reajustes_realizados}")
        print(f"  Reserva restante    : {res.reserva_final:.2f} / 100.00")

    print("\n" + "=" * 76)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Contraste formal mínimo entre acotación rígida y verificación/reajuste."
    )
    parser.add_argument(
        "--pasos",
        type=int,
        default=150,
        help="Número de iteraciones de la simulación (por defecto: 150)",
    )
    parser.add_argument(
        "--semilla",
        type=int,
        default=42,
        help="Semilla aleatoria para reproducibilidad (por defecto: 42)",
    )
    parser.add_argument(
        "--intensidad",
        type=float,
        default=1.0,
        help="Intensidad de deriva y perturbación (por defecto: 1.0)",
    )
    args = parser.parse_args()

    entorno = generar_entorno(
        pasos=args.pasos, semilla=args.semilla, intensidad_deriva=args.intensidad
    )
    res_rigido = ejecutar_modelo_rigido(entorno)
    res_reajuste = ejecutar_verificacion_reajuste(entorno)
    imprimir_informe(
        (res_rigido, res_reajuste), semilla=args.semilla, intensidad=args.intensidad
    )


if __name__ == "__main__":
    main()

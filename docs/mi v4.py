#!/usr/bin/env python3
"""
MI*-SAT v0.4: Solver DPLL experimental con seleccion adaptativa por CV
y benchmark reproducible sobre instancias modulares permutadas.
Licencia del codigo: CC BY-NC 4.0
"""
from __future__ import annotations

import math
import random
import statistics
import sys
import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple

sys.setrecursionlimit(20000)


@dataclass
class CNF:
    nvars: int
    clauses: List[List[int]]


class MIStarSolverAdaptive:
    def __init__(
        self,
        cnf: CNF,
        heuristic: str = "adaptive",
        cv_threshold: float = 0.27,
    ):
        self.cnf = cnf
        self.heuristic = heuristic
        self.cv_threshold = cv_threshold
        self.nvars = cnf.nvars
        self.assignment: Dict[int, bool] = {}
        self.clause_satisfied = [False] * len(cnf.clauses)
        self.clause_lit_count = [len(c) for c in cnf.clauses]

        self.occurs: Dict[int, List[int]] = {
            i: [] for i in range(1, self.nvars + 1)
        }
        for c_idx, clause in enumerate(cnf.clauses):
            for lit in clause:
                self.occurs[abs(lit)].append(c_idx)

        self.init_pos = [0] * (self.nvars + 1)
        self.init_neg = [0] * (self.nvars + 1)
        self.activity = [0.0] * (self.nvars + 1)
        self.polarity = [0] * (self.nvars + 1)

        for clause in cnf.clauses:
            for lit in clause:
                if lit > 0:
                    self.init_pos[lit] += 1
                else:
                    self.init_neg[abs(lit)] += 1

        self.decisions = 0
        self.nodes = 0
        self.conflicts = 0
        self.tarjan_calls = 0
        self.total_choose_time = 0.0
        self.total_propagate_time = 0.0
        self.start_time = 0.0

    def _assign(
        self,
        v: int,
        val: bool,
        trail: List[Tuple[int, List[int], List[int]]],
    ):
        self.assignment[v] = val
        sat_clauses = []
        reduced_clauses = []

        for c_idx in self.occurs[v]:
            if self.clause_satisfied[c_idx]:
                continue
            is_satisfied = any(
                abs(lit) == v and (lit > 0) == val
                for lit in self.cnf.clauses[c_idx]
            )
            if is_satisfied:
                self.clause_satisfied[c_idx] = True
                sat_clauses.append(c_idx)
            else:
                self.clause_lit_count[c_idx] -= 1
                reduced_clauses.append(c_idx)

        trail.append((v, sat_clauses, reduced_clauses))

    def _unassign(self, state: Tuple[int, List[int], List[int]]):
        v, sat_clauses, reduced_clauses = state
        self.assignment.pop(v, None)
        for c_idx in sat_clauses:
            self.clause_satisfied[c_idx] = False
        for c_idx in reduced_clauses:
            self.clause_lit_count[c_idx] += 1

    def _propagate(
        self, trail: List[Tuple[int, List[int], List[int]]]
    ) -> bool:
        t0 = time.perf_counter()
        changed = True
        while changed:
            changed = False
            for c_idx, clause in enumerate(self.cnf.clauses):
                if self.clause_satisfied[c_idx]:
                    continue
                if self.clause_lit_count[c_idx] == 0:
                    self.conflicts += 1
                    for lit in clause:
                        self.activity[abs(lit)] += 1.0
                    self.total_propagate_time += time.perf_counter() - t0
                    return False
                if self.clause_lit_count[c_idx] == 1:
                    unassigned_lit = next(
                        (
                            lit
                            for lit in clause
                            if abs(lit) not in self.assignment
                        ),
                        None,
                    )
                    if unassigned_lit is not None:
                        v = abs(unassigned_lit)
                        self._assign(v, unassigned_lit > 0, trail)
                        changed = True
                        break
        self.total_propagate_time += time.perf_counter() - t0
        return True

    def _has_structural_relief_from_degs(
        self, active: Set[int], degs_map: Dict[int, int]
    ) -> bool:
        n = len(active)
        if n < 6:
            return False
        total_d = 0
        for v in active:
            total_d += degs_map.get(v, 0)
        mean_d = total_d / n
        if mean_d == 0:
            return False
        var_d = 0.0
        for v in active:
            diff = degs_map.get(v, 0) - mean_d
            var_d += diff * diff
        var_d /= n
        cv = math.sqrt(var_d) / mean_d
        return cv >= self.cv_threshold

    def _choose(self) -> Optional[int]:
        t0 = time.perf_counter()
        asg = self.assignment
        heuristic = self.heuristic

        if heuristic == "classic":
            for v in range(1, self.nvars + 1):
                if v not in asg:
                    self.total_choose_time += time.perf_counter() - t0
                    return v
            self.total_choose_time += time.perf_counter() - t0
            return None

        clauses = self.cnf.clauses
        sat = self.clause_satisfied
        act = self.activity

        active: Set[int] = set()
        edges: Set[Tuple[int, int]] = set()

        for c_idx, clause in enumerate(clauses):
            if sat[c_idx]:
                continue
            vars_ = [abs(lit) for lit in clause if abs(lit) not in asg]
            if not vars_:
                continue
            for v in vars_:
                active.add(v)
            n_vars = len(vars_)
            if n_vars > 1:
                for i in range(n_vars):
                    a = vars_[i]
                    for j in range(i + 1, n_vars):
                        b = vars_[j]
                        edges.add((a, b) if a < b else (b, a))

        if not active:
            self.total_choose_time += time.perf_counter() - t0
            return None

        degs_map: Dict[int, int] = {v: 0 for v in active}
        for u, w in edges:
            degs_map[u] += 1
            degs_map[w] += 1

        maxdeg = max(degs_map.values(), default=1) or 1
        maxact = max((act[v] for v in active), default=1.0) or 1.0
        best_v = None
        best_score = -float("inf")

        use_tarjan = heuristic == "mistar" or (
            heuristic == "adaptive"
            and self._has_structural_relief_from_degs(active, degs_map)
        )

        if not use_tarjan:
            for v in active:
                degree = degs_map[v]
                score = act[v] / maxact + 0.001 * degree / maxdeg
                if score > best_score:
                    best_v, best_score = v, score
            self.total_choose_time += time.perf_counter() - t0
            return best_v

        self.tarjan_calls += 1
        adj: Dict[int, Set[int]] = {v: set() for v in active}
        for u, w in edges:
            adj[u].add(w)
            adj[w].add(u)

        discovery: Dict[int, int] = {}
        low: Dict[int, int] = {}
        parent: Dict[int, int] = {}
        time_stamp = 0
        cut_nodes_impact = {v: 0 for v in active}
        visited: Set[int] = set()

        def dfs_tarjan(u: int):
            nonlocal time_stamp
            discovery[u] = low[u] = time_stamp
            time_stamp += 1
            visited.add(u)
            children = 0
            for w in adj.get(u, ()):
                if w not in active:
                    continue
                if w not in visited:
                    parent[w] = u
                    children += 1
                    dfs_tarjan(w)
                    low[u] = min(low[u], low[w])
                    if u not in parent and children > 1:
                        cut_nodes_impact[u] = children - 1
                    if u in parent and low[w] >= discovery[u]:
                        cut_nodes_impact[u] += 1
                elif w != parent.get(u):
                    low[u] = min(low[u], discovery[w])

        base_components = 0
        for node in active:
            if node not in visited:
                base_components += 1
                dfs_tarjan(node)

        n_active = len(active)
        denom_sep = max(1, n_active - 1)
        init_pos = self.init_pos
        init_neg = self.init_neg

        for v in active:
            degree = degs_map[v]
            activity_score = act[v] / maxact
            comp = base_components + cut_nodes_impact[v]
            separation = min(1.0, max(0, comp - 1) / denom_sep)
            influence = degree / maxdeg
            p, n = init_pos[v], init_neg[v]
            polarity_balance = 1.0 - abs(p - n) / max(1, p + n)
            structural = (
                0.60 * separation
                + 0.25 * influence
                + 0.15 * polarity_balance
            )
            cost = degree / denom_sep
            score = activity_score + 0.35 * structural - 0.10 * cost
            if score > best_score:
                best_v, best_score = v, score

        self.total_choose_time += time.perf_counter() - t0
        return best_v

    def _search(self) -> bool:
        self.nodes += 1
        local_trail: List[Tuple[int, List[int], List[int]]] = []
        if not self._propagate(local_trail):
            for state in reversed(local_trail):
                self._unassign(state)
            return False
        v = self._choose()
        if v is None:
            return True
        self.decisions += 1
        preferred = True if self.polarity[v] >= 0 else False
        for val in (preferred, not preferred):
            branch_trail: List[Tuple[int, List[int], List[int]]] = []
            self._assign(v, val, branch_trail)
            if self._search():
                return True
            for state in reversed(branch_trail):
                self._unassign(state)
        self.activity[v] += 0.5
        for state in reversed(local_trail):
            self._unassign(state)
        return False

    def solve(self) -> Tuple[bool, Dict[int, bool], dict]:
        self.start_time = time.perf_counter()
        sat = self._search()
        elapsed = time.perf_counter() - self.start_time
        model = {
            i: self.assignment.get(i, False)
            for i in range(1, self.nvars + 1)
        }
        stats = {
            "decisions": self.decisions,
            "nodes": self.nodes,
            "conflicts": self.conflicts,
            "tarjan_calls": self.tarjan_calls,
            "time_total_sec": elapsed,
            "time_choose_sec": self.total_choose_time,
            "time_propagate_sec": self.total_propagate_time,
            "heuristic": self.heuristic,
            "cv_threshold": self.cv_threshold,
        }
        return sat, model, stats


def gen_modular(clusters: int, v_per_c: int, c_per_c: int, bridges: int, seed: int) -> CNF:
    rng = random.Random(seed)
    clauses = []
    for c in range(clusters):
        start = c * v_per_c + 1
        cvars = list(range(start, start + v_per_c))
        for _ in range(c_per_c):
            vs = rng.sample(cvars, 3)
            clauses.append([v if rng.random() < 0.5 else -v for v in vs])
    for c in range(clusters - 1):
        v1 = (c + 1) * v_per_c
        v2 = v1 + 1
        for _ in range(bridges):
            v3 = rng.randint(c * v_per_c + 1, (c + 2) * v_per_c)
            clauses.append([
                v1 if rng.random() < 0.5 else -v1,
                v2 if rng.random() < 0.5 else -v2,
                v3 if rng.random() < 0.5 else -v3,
            ])
    return CNF(clusters * v_per_c, clauses)


def shuffle_cnf(cnf: CNF, seed: int) -> CNF:
    rng = random.Random(seed)
    vars_list = list(range(1, cnf.nvars + 1))
    shuffled_vars = vars_list[:]
    rng.shuffle(shuffled_vars)
    perm = {old_v: new_v for old_v, new_v in zip(vars_list, shuffled_vars)}
    new_clauses = [
        [perm[abs(lit)] if lit > 0 else -perm[abs(lit)] for lit in clause]
        for clause in cnf.clauses
    ]
    return CNF(cnf.nvars, new_clauses)


def run_benchmark():
    perm_seeds = [2000 + i for i in range(10)]
    scenarios = [
        ("MODULAR MAYOR (60 vars, 6 clusters, SAT)", gen_modular(6, 10, 35, 2, seed=42)),
        ("MODULAR DENSA (50 vars, 5 clusters, 46 claus/cluster, UNSAT)", gen_modular(5, 10, 46, 2, seed=77)),
    ]

    for label, base_cnf in scenarios:
        shuffled = [shuffle_cnf(base_cnf, s) for s in perm_seeds]
        base_sat, _, _ = MIStarSolverAdaptive(base_cnf, "adaptive", 0.27).solve()
        print(f"\n=== {label} | Base: {'SAT' if base_sat else 'UNSAT'} | 10 permutaciones ===")
        print(f"{'Modo':<10} | {'Decis':>6} | {'Confl':>6} | {'Tarjan':>6} | {'Total(s)':>9} | {'Choose(s)':>9}")
        print("-" * 64)

        configs = [
            ("adapt_0.22", "adaptive", 0.22),
            ("adapt_0.27", "adaptive", 0.27),
            ("adapt_0.35", "adaptive", 0.35),
            ("mistar", "mistar", 0.27),
            ("activity", "activity", 0.27),
            ("classic", "classic", 0.27),
        ]
        for tag, h, cv in configs:
            runs = []
            for inst in shuffled:
                sat, _, st = MIStarSolverAdaptive(inst, heuristic=h, cv_threshold=cv).solve()
                assert sat == base_sat
                runs.append(st)
            print(
                f"{tag:<10} | "
                f"{statistics.median(r['decisions'] for r in runs):>6.1f} | "
                f"{statistics.median(r['conflicts'] for r in runs):>6.1f} | "
                f"{statistics.median(r['tarjan_calls'] for r in runs):>6.1f} | "
                f"{statistics.median(r['time_total_sec'] for r in runs):>9.4f} | "
                f"{statistics.median(r['time_choose_sec'] for r in runs):>9.4f}"
            )


if __name__ == "__main__":
    run_benchmark()
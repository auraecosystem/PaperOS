"""Reference implementation of the adaptive derivation (D=*) SAT baseline.

This is a transparent DPLL-style SAT solver with:
- clause normalization,
- unit propagation,
- pure-literal elimination,
- adaptive branching,
- independent SAT-assignment validation,
- operation counters.

It is intentionally NOT claimed to solve SAT in polynomial time.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Optional

Literal = int
Clause = tuple[Literal, ...]
Formula = tuple[Clause, ...]


@dataclass
class Stats:
    decisions: int = 0
    propagations: int = 0
    pure_assignments: int = 0
    conflicts: int = 0
    recursive_nodes: int = 0
    max_depth: int = 0
    reductions: int = 0


@dataclass
class SolveResult:
    satisfiable: bool
    assignment: Optional[dict[int, bool]]
    stats: Stats
    validated: bool
    method: str = "adaptive-dpll"


def normalize_formula(clauses: Iterable[Iterable[int]]) -> Formula:
    """Normalize clauses; remove duplicate literals and tautological clauses."""
    normalized: list[Clause] = []
    for raw in clauses:
        lits = set(int(x) for x in raw)
        if 0 in lits:
            raise ValueError("Literal 0 is invalid; use positive/negative variable IDs.")
        if any(-lit in lits for lit in lits):
            # A tautological clause is always true and can be removed.
            continue
        normalized.append(tuple(sorted(lits, key=lambda x: (abs(x), x < 0))))
    return tuple(normalized)


def validate_assignment(formula: Formula, assignment: dict[int, bool]) -> bool:
    """Check every original clause against a complete assignment."""
    for clause in formula:
        if not any(
            assignment.get(abs(lit), False) if lit > 0
            else not assignment.get(abs(lit), False)
            for lit in clause
        ):
            return False
    return True


def _simplify(formula: Formula, assignment: dict[int, bool]) -> Formula:
    """Apply assignments to a formula, dropping satisfied clauses/literals."""
    out: list[Clause] = []
    for clause in formula:
        satisfied = False
        remaining: list[int] = []
        for lit in clause:
            value = assignment.get(abs(lit))
            if value is None:
                remaining.append(lit)
            elif (lit > 0 and value) or (lit < 0 and not value):
                satisfied = True
                break
        if not satisfied:
            out.append(tuple(remaining))
    return tuple(out)


def _unit_and_pure_reduce(
    formula: Formula,
    assignment: dict[int, bool],
    stats: Stats,
) -> tuple[Formula, dict[int, bool], bool]:
    """Repeatedly apply unit propagation and pure-literal elimination."""
    current = formula
    assigned = dict(assignment)

    while True:
        current = _simplify(current, assigned)

        if any(len(clause) == 0 for clause in current):
            stats.conflicts += 1
            return current, assigned, False
        if not current:
            return current, assigned, True

        units = [clause[0] for clause in current if len(clause) == 1]
        if units:
            changed = False
            for lit in units:
                var, value = abs(lit), lit > 0
                old = assigned.get(var)
                if old is not None and old != value:
                    stats.conflicts += 1
                    return current, assigned, False
                if old is None:
                    assigned[var] = value
                    stats.propagations += 1
                    stats.reductions += 1
                    changed = True
            if changed:
                continue

        polarity: dict[int, set[bool]] = {}
        for clause in current:
            for lit in clause:
                polarity.setdefault(abs(lit), set()).add(lit > 0)

        pure = [(var, next(iter(signs))) for var, signs in polarity.items()
                if len(signs) == 1 and var not in assigned]
        if pure:
            for var, value in pure:
                assigned[var] = value
                stats.pure_assignments += 1
                stats.reductions += 1
            continue

        return current, assigned, True


def _choose_variable(formula: Formula, assignment: dict[int, bool]) -> int:
    """Choose a variable from a shortest unresolved clause, frequency tie-break."""
    unresolved = [c for c in formula if c]
    shortest_len = min(len(c) for c in unresolved)
    pool = [c for c in unresolved if len(c) == shortest_len]
    scores: dict[int, int] = {}
    for clause in pool:
        for lit in clause:
            var = abs(lit)
            if var not in assignment:
                scores[var] = scores.get(var, 0) + 1
    if not scores:
        # Defensive fallback; normally the formula is either satisfied or conflict.
        for clause in unresolved:
            for lit in clause:
                if abs(lit) not in assignment:
                    scores[abs(lit)] = scores.get(abs(lit), 0) + 1
    return max(scores, key=lambda v: (scores[v], -v))


def _dpll(
    formula: Formula,
    assignment: dict[int, bool],
    stats: Stats,
    depth: int,
) -> Optional[dict[int, bool]]:
    stats.recursive_nodes += 1
    stats.max_depth = max(stats.max_depth, depth)

    reduced, assigned, consistent = _unit_and_pure_reduce(
        formula, assignment, stats
    )
    if not consistent:
        return None
    if not reduced:
        return assigned

    variable = _choose_variable(reduced, assigned)
    stats.decisions += 1

    # Positive and negative paths: construct both alternatives in a
    # deterministic order; each branch is recursively checked.
    for value in (True, False):
        branch = dict(assigned)
        branch[variable] = value
        answer = _dpll(reduced, branch, stats, depth + 1)
        if answer is not None:
            return answer
    return None


def solve(clauses: Iterable[Iterable[int]]) -> SolveResult:
    """Run D(*) and independently validate any returned satisfying assignment."""
    original = normalize_formula(clauses)
    stats = Stats()
    assignment = _dpll(original, {}, stats, 0)

    if assignment is None:
        # The solver reaches UNSAT by exhaustive branch closure, but this
        # prototype does not emit an independently checkable UNSAT certificate.
        return SolveResult(False, None, stats, validated=False)

    # Complete don't-care variables deterministically for stable output.
    all_vars = {abs(lit) for clause in original for lit in clause}
    complete = {var: assignment.get(var, False) for var in all_vars}
    valid = validate_assignment(original, complete)
    if not valid:
        raise AssertionError("Internal error: candidate failed independent validation.")
    return SolveResult(True, complete, stats, validated=valid)


def pigeonhole_formula(pigeons: int, holes: int) -> Formula:
    """CNF encoding: each pigeon occupies >=1 hole; each hole has <=1 pigeon."""
    if pigeons < 1 or holes < 1:
        raise ValueError("pigeons and holes must both be positive")
    var = lambda i, j: i * holes + j + 1
    clauses: list[list[int]] = []

    for i in range(pigeons):
        clauses.append([var(i, j) for j in range(holes)])

    for j in range(holes):
        for i in range(pigeons):
            for k in range(i + 1, pigeons):
                clauses.append([-var(i, j), -var(k, j)])

    return normalize_formula(clauses)

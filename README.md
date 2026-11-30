# Adaptive Derivation Operator (`* ≡ D`) — executable baseline

**Status:** research prototype, not a P = NP proof and not a polynomial-time SAT solver.

This package turns the current research notes into a reproducible baseline:
an adaptive SAT-solving loop with reduction, positive/negative branching,
and validation.

## 1. Working mathematical model

Let a SAT instance be a CNF formula \(\Phi\). The reference operator is:

\[
D(\Phi) = \operatorname{Validate}\big(
  \operatorname{DPLL}(\operatorname{Reduce}(\Phi))
\big).
\]

The internal state is:

\[
X_i=(\Phi_i,\alpha_i,\mathcal{H}_i),
\]

where:
- \(\Phi_i\) is the residual formula;
- \(\alpha_i\) is the partial assignment;
- \(\mathcal{H}_i\) is the search/derivation history and operation counters.

A transition applies deterministic reductions (unit propagation and pure-literal
elimination), then chooses a variable and explores positive and negative branches.

The prototype uses these components:

| Research concept | Executable interpretation |
|---|---|
| `W` workforce/resources | one local deterministic solver process; no parallel speedup assumed |
| `M` method | adaptive DPLL policy |
| `T` time | measured operation counts; wall-clock time is not a proof |
| `S` scope | current residual CNF and its variables/clauses |
| `F` formula | normalized CNF |
| `rho` reduction | unit propagation and pure-literal elimination |
| `D+`, `D-` | positive and negative decision branches |
| `V` validation | independent evaluation of a returned SAT assignment |
| consensus | deliberately not used as a correctness proof |

## 2. Important notation repairs

The notes use `R` both for resources and reduction, and `P` both for proof and
the complexity class P. Avoid these collisions:

\[
D=(W,M,T,S,F,\rho,V)
\]

Use \(\mathsf{Res}\) for computational resources if a separate resource field
is needed. Use \(P_{\!f}\) for proof evidence, and reserve \(P\) for the
complexity class.

The proposed validation conjunction should be written:

\[
V_{\mathrm{accept}} =
C \land P_{\!f} \land Rep \land K.
\]

For an ordinary SAT candidate, clause evaluation verifies satisfiability in
polynomial time. It does **not** prove that an UNSAT result is correct. A
proof-producing UNSAT solver needs a checkable refutation certificate (for
example, a resolution proof or a DRAT/LRAT-style certificate) and a separate
proof checker.

Agreement among multiple workers is a useful diagnostic, not a substitute
for proof. Correlated methods can share the same error.

## 3. What the current experiments establish

The recorded examples demonstrate:
- unit propagation on unit clauses;
- deriving a common consequence by resolution;
- detecting an XOR contradiction using linear-algebraic structure;
- finding and validating a satisfying assignment;
- detecting the small pigeonhole contradiction PHP(3,2), with branching.

These are valid demonstrations of structured reasoning. They do not establish
a new general SAT algorithm. The notes themselves identify the main gap:
arbitrary formulas may require exponentially many branches or intermediate
derivations.

## 4. Complexity boundary

For input size \(n\), a polynomial-time claim requires a single constant \(k\)
such that every input in the target class is solved in at most \(O(n^k)\)
steps, with all costs included:
- method/structure selection;
- reductions and intermediate-object construction;
- branch exploration;
- worker coordination and communication (if parallel);
- proof or certificate generation;
- validation.

The present DPLL baseline has exponential worst-case search. Parallel execution
can reduce elapsed time on selected instances, but does not by itself reduce
total work or prove a polynomial bound.

## 5. Run

Requires Python 3.10+.

```bash
python -m unittest discover -s tests -v
```

Example:

```python
from adaptive_derivation import solve, pigeonhole_formula

print(solve([[1, 2], [-1, 2], [1, -2], [-1, -2]]).satisfiable)
print(solve(pigeonhole_formula(3, 2)).satisfiable)
```

Expected output:

```text
False
False
```

## 6. Next research milestone

The next serious experiment is not to add more workers or relabel resolution.
It is to define a new, sound derivation rule and test it on formula families
where the current rule system demonstrably scales poorly.

Every proposed rule must specify:
1. exact input and output representation;
2. a soundness proof (equivalence or implication direction stated precisely);
3. whether it preserves satisfiability;
4. how the rule is discovered/selected;
5. time and space cost, including intermediate objects;
6. a termination argument;
7. an independently checkable SAT/UNSAT result.

A useful experiment matrix should include random 3-SAT, structured XOR systems,
PHP(n+1,n), and formulas selected to stress resolution. Record variables,
clauses, decisions, propagations, conflicts, generated clauses, runtime, and
peak memory. Benchmark results are evidence about tested instances, not a
proof of an asymptotic bound.

## 7. Research conclusion

The strongest justified statement today is:

> The adaptive derivation framework is a useful architecture for coordinating
> structure discovery, reductions, candidate construction, counter-analysis,
> and validation. Its current executable baseline is a DPLL-style SAT solver.
> A sound, complete, polynomially bounded universal derivation procedure
> remains a conjecture, not a demonstrated result.

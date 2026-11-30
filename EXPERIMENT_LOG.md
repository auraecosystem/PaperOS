# D=* research execution log

Generated from the executable reference implementation on the current test set.

| Instance | Result | Recursive nodes | Decisions | Unit propagations | Pure assignments | Conflicts | Independently validated |
|---|---:|---:|---:|---:|---:|---:|---:|
| unit SAT | SAT | 1 | 0 | 1 | 0 | 0 | yes |
| two-variable resolution-style UNSAT | UNSAT | 3 | 1 | 2 | 0 | 2 | no |
| three-variable 3-CNF SAT | SAT | 3 | 2 | 1 | 0 | 0 | yes |
| PHP(3,2) UNSAT | UNSAT | 3 | 1 | 9 | 0 | 2 | no |
| PHP(2,2) SAT | SAT | 2 | 1 | 3 | 0 | 0 | yes |

## Interpretation

- SAT assignments are checked against every clause in the normalized input.
- UNSAT results are produced by exhaustive DPLL branch closure, but the
  prototype does not yet export a separately checkable UNSAT proof certificate;
  therefore the `validated` flag is `no` for UNSAT.
- These are finite-instance measurements. They do not establish an asymptotic
  polynomial-time bound.
- The implementation is a baseline for measuring the proposed D=* architecture,
  not evidence that the P-vs-NP conjecture has been solved.

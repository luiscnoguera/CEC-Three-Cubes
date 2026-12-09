# CEC-3C — Quantum Existential Compaction for Three Cubes

**Research prototype v1.0 · 8 December 2026**

A bounded exact ideal quantum decision family for the signed integer equation

```
x³ + y³ + z³ = k,   |x|, |y|, |z| <= B.
```

**Not a solution of an open three-cubes instance, not a quantum speedup, and not a hardware result.** A zero applies to the requested finite box or index interval only, except for the unconditional mod-9 obstruction. The algebraic preprocessing is strong enough to make a purely classical verification inexpensive for each pair. The experimental question is whether the segmented quantum architecture and majority readout can be implemented reliably, not whether quantum computing is necessary for this predicate.

## Main proved result

For any integer k and nonnegative integer B, a finite classical controller can generate ideal circuits of **at most nine simultaneous circuit qubits and at most 125 elementary X/H/Z/CX/CCX gates per segment**, excluding measurement and optional output fanout. Each segment produces a deterministic one-bit decision in the ideal model. A complete controller run decides the requested finite domain exactly, without measuring candidate indices. The bound is pre-transpilation; it does not establish physical error tolerance. The number of pair queries remains quadratic in B. The direct algebraic reduction is known from the three-cubes literature (Booker and Sutherland); the segment construction is documented here without a claim of novelty.

- [Paper (PDF)](paper/CEC_3C.pdf) and [LaTeX source](paper/CEC_3C.tex): full proof and resource/noise analysis.
- `cec3c/core.py`: bounded reduction, complete pair index, independent classical reference.
- `cec3c/quantum.py`: CRT bit features, injective anchors, exact reversible Grover circuit, sparse integer-amplitude simulator, QASM export.
- `cec3c/search.py`: interval decision, bisection, witness verification, inconclusive outcomes.
- `cec3c/ibm.py`: optional IBM Quantum Compute adapter using the current client-side Sampler API.
- `tests/results.txt`: recorded exact simulation results and limitations.
- `examples/`: emitted OpenQASM positive and negative controls, and bounded search examples.

## Start locally (Python 3.10+; no external libraries)

```bash
python -m unittest discover -s tests -v
python -m cec3c 3 2 --locate
python -m cec3c 4 2
python -m cec3c 114 10
python -m cec3c 3 2 --pair 2 1 --export-qasm examples/my_control
```

The first positive search returns (1,1,1), after five bisection queries in this ordering. The `114` example tests only B=10; it has no implication about larger bounds. `--lo` and `--hi` select a half-open interval of pair indices, with `0 <= lo <= hi <= (4B+1)(2B+1)`. `--max-pairs` limits work per decision query (default 10,000). `null` means incomplete/inconclusive, not zero. Use `--locate` to recover a canonical witness after a positive decision. Every returned witness is independently verified with exact integers. The bisection proof assumes reliable decisions. A wrong noisy negative can misdirect the search.

## Connect IBM Quantum (optional; real jobs consume account resources)

```bash
python -m pip install -r requirements-ibm.txt
# Enter the API key locally, not in GitHub, chat, or code:
read -rs -p 'IBM Quantum API key: ' IBM_QUANTUM_API_KEY; echo
export IBM_QUANTUM_API_KEY
# If needed, set the instance CRN from your IBM account:
# export IBM_QUANTUM_INSTANCE='YOUR_INSTANCE_CRN'
python -m cec3c 3 2 --pair 2 1 --ibm --shots 100 --max-jobs 20
python -m cec3c 6 2 --pair 2 1 --ibm --shots 100 --max-jobs 20
unset IBM_QUANTUM_API_KEY
```

These are positive and negative **pair** controls; the positive requires 11 ideal segments, and the negative can stop on the first zero. Do not start large searches before comparing real control data against the ideal results. You may specify `--backend NAME`. Otherwise the adapter chooses an operational backend with >=9 qubits. Existing saved Qiskit account credentials can also be used. Account permissions, instance selection, quotas and access to a supported backend are prerequisites. The adapter transpiles for the selected backend, records job IDs, and uses a strict majority over 100 shots by default. `--agreement 97/100` is an optional abstention threshold, not a confidence level. `--max-jobs` caps submissions across the command, including bisection. If a tie, budget exhaustion, or other inconclusive segment prevents decision, the controller returns null unless another decisive segment rules the pair out. API exceptions propagate rather than being treated as zeros.

IBM integration follows the December 2026 Sampler quickstart: Qiskit 2.6.2+ and qiskit-ibm-runtime 0.52.x, using `qiskit_ibm_runtime.executor_sampler.Sampler`. The adapter was tested against mocked service, transpiler, sampler, and count responses. The packages could not be installed in the authoring environment, so the optional Qiskit parser/Statevector test was skipped and no real IBM job was submitted. The integration still needs a real local setup and positive/negative hardware calibration.

Optional spatial redundancy: export a circuit with `--copies 100` together with `--export-qasm`. This yields 108 nominal circuit qubits (9+99) and 100 measured copies of the computed flag. This does not correct a common upstream gate error. The IBM adapter uses fresh shots, not spatial copies. No secret is included in the archive.

## Verification summary

- 76,659 exact pair/index comparisons against independent exhaustive triple enumeration.
- 256 local Boolean ANF input tests; all five exact Grover promise patterns.
- 251 prepared blocks, 5,211 exact ideal segment simulations, 41,688 reversible oracle basis/flag inputs (including auxiliary restoration).
- 60 complete small-domain decisions and positive bisection checks.
- Four known positive controls, including large representations of 33, 42 and 3.
- 113 gates maximum observed (125 proved upper bound); 271 CX-equivalents maximum observed if every CCX is decomposed into six CX, before routing. No hardware-native depth is claimed.
- Mocked IBM adapter passed; optional actual Qiskit test skipped locally.

## Public references

1. A. R. Booker, *Cracking the problem with 33*, https://arxiv.org/abs/1903.04284.
2. A. R. Booker and A. V. Sutherland, *On a question of Mordell*, https://arxiv.org/abs/2007.01209 (2020/2021).
3. IBM, *Sampler quickstart*, https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/get-started-with-sampler.
4. L. K. Grover, *A fast quantum mechanical algorithm for database search*, https://arxiv.org/abs/quant-ph/9605043.

AI-assisted research draft associated with luiscnoguera; independent review invited. No novelty, peer-review, formal proof-assistant, quantum advantage, or hardware claim. No license assigned on the owner's behalf. See `PUBLISH.md` for repository setup and reproduction.

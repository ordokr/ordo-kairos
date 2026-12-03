# Documents and runners

An index, not a summary. Verdicts and figures live in the documents linked below and nowhere else,
so this page cannot disagree with them.

## Reading order

1. [`AXIOMS.md`](AXIOMS.md): the rules every gate is judged against.
2. [`PROTOCOL.md`](PROTOCOL.md): every registration in the order it was written, with its
   amendments and a `STATUS` line.
3. `*-RESULTS.md`: one per run, each dated, each naming the command that produced it.
4. [`CORRECTIONS.md`](CORRECTIONS.md): every defect found, by pass. Each pass from 4 onward is
   held by a test in `tests/test_regressions.py`, and a meta-test fails if a new pass is not.
5. [`EVIDENCE.md`](EVIDENCE.md): the literature the design rests on. [`../SPEC.md`](../SPEC.md)
   records the original design intent.

## Gates, runners and results

Run every runner from the repository root as `python -m runners.<name>`. The table follows the order
of `PROTOCOL.md`.

| Gate or class | Where in `PROTOCOL.md` | Runner | Results |
|---|---|---|---|
| Feasibility census | none; its results record Decision 001 | `census` | [`CENSUS-RESULTS.md`](CENSUS-RESULTS.md) |
| Look 2: replication on disjoint events | Look 2 | `replicate` | [`LOOK2-RESULTS.md`](LOOK2-RESULTS.md) |
| Look 3: the same, past the offset ceiling | Look 3 | `replicate --windowed` | [`LOOK3-RESULTS.md`](LOOK3-RESULTS.md) |
| Gate 0: null worlds for Kairos itself | Gate 0 | `gate0` | [`GATE0-RESULTS.md`](GATE0-RESULTS.md) |
| Gate 0b: stratified search | Gate 0, § Gate 0b | `gate0b` | [`GATE0B-RESULTS.md`](GATE0B-RESULTS.md) |
| Gate B: null worlds for Class B | Gate B | `gateb` | [`GATEB-RESULTS.md`](GATEB-RESULTS.md) |
| Leg-set exhaustiveness | Gate B, § What Gate B does not license | `exhaustiveness` | [`LEGSET-RESULTS.md`](LEGSET-RESULTS.md) |
| Class B candidate scan | licensed by Gate B | `scanb` | [`SCANB-RESULTS.md`](SCANB-RESULTS.md) |
| Gate C: semantic-identity null gate | Gate C | `gatec` | `PROTOCOL.md`, § What the null gate found |
| Gate C: cross-venue measurement | Gate C | `scanc` | `PROTOCOL.md`, § What the measurement found |
| Gate C2: a third venue | Gate C, § The stopping rule was followed | `venues` | `PROTOCOL.md`, same section |
| Gate C2: matcher recall | Gate C, § What Gate C2 found | `recall` | `PROTOCOL.md`, same section |
| Gate C3: the alignment table | Gate C, § Gate C3 | `align`, then `adjudicate` | [`ALIGNMENT.json`](ALIGNMENT.json) |
| Gate D.0: Class C dead-on-arrival | Class C | `gated` | [`GATED-RESULTS.md`](GATED-RESULTS.md) |
| Gate 1: does `q_ref` earn its existence? | Gate 1 | `gate1` | [`GATE1-RESULTS.md`](GATE1-RESULTS.md) |
| Gate 2a: forecast superiority | Gate 2 | `gate2` | [`GATE2A-RESULTS.md`](GATE2A-RESULTS.md) |
| Gate 3.0: does the maker's fill arrive? | Gate 2, § Gate 3.0 | `gate3` | [`GATE3-RESULTS.md`](GATE3-RESULTS.md) |
| Gate 4.0: capacity ceiling | Gate 4, § Gate 4.0 | `gate4` | [`GATE4-RESULTS.md`](GATE4-RESULTS.md) |
| Gate M.0: maker dead-on-arrival | Class M | `gatem` | [`GATEM-RESULTS.md`](GATEM-RESULTS.md) |
| Gate M: what a maker keeps | Class M, § Gate M | `gatem --nulls`, then `scanm` | [`SCANM-RESULTS.md`](SCANM-RESULTS.md) |
| Gate R: subsidy capture | Class R | `gater` | [`GATER-RESULTS.md`](GATER-RESULTS.md) |
| Gate F: funding carry | Class F | `gatef --nulls`, then `gatef` | [`GATEF-RESULTS.md`](GATEF-RESULTS.md) |
| Gate M2: the subsidised maker | Class M2 | `gatem2` | [`GATEM2-RESULTS.md`](GATEM2-RESULTS.md) |
| Gate S: subsidy persistence | Class S | `gates` | [`GATES-RESULTS.md`](GATES-RESULTS.md) |
| Gate K.0: Kalshi | Class K | `gatek` | [`GATEK-RESULTS.md`](GATEK-RESULTS.md) |
| Gate SM.0: Smarkets | Class SM | `gatesm` | [`GATESM-RESULTS.md`](GATESM-RESULTS.md) |
| Gate N.0: new listings | Class N | `gaten` | [`GATEN-RESULTS.md`](GATEN-RESULTS.md) |
| Gates 5 and 6 | Gate 5, Gate 6 | none; not run | none |

`demo` is not a gate. It runs the decision core on synthetic and published inputs, and its
output is labelled `[IN-SAMPLE - NOT EVIDENCE]`.

The alignment inputs `alignment-candidates.json` (written by `align`) and `alignment-groups.json`
(the frozen group labels) sit beside `ALIGNMENT.json`, which `adjudicate` rebuilds from them
byte-for-byte.

## Paths in dated documents

Until the runners moved into `runners/`, they sat at the repository root. The protocol, the results
documents and the corrections log are dated records, so they still say `python gatem.py`, not
`python -m runners.gatem`. They are not rewritten, because a record edited to match the present is
no longer a record. File names did not change: `gatem.py` in any document is `runners/gatem.py`.

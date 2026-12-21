# UG-013 MHC-012 — Octagonal Living Architecture

## Purpose

This experiment explores a self-expanding modular-computer concept with:
- a square logical grid using four- or eight-neighbor links;
- a candidate-module acceptance gate before joining the active array;
- a repair queue with bounded repair capacity;
- a hybrid electronic/biological archive allocation;
- rerouting of transient link disturbances.

This is a **conceptual stochastic network/reliability simulation**, not a model of semiconductor physics, bacterial physiology, quartz piezoelectricity, magnetic spin transport, or DNA chemistry.

## Run

Requires Python 3 and only the standard library:

```sh
python3 simulations/ug013_mhc012_octagonal.py
python3 simulations/ug013_mhc012_octagonal.py --seed 13012 --cycles 100 --trials 1200 --side 30
```

Output is JSON. A fixed seed makes the run reproducible for the same Python random-number implementation.

## Model assumptions

| Parameter | Value | Status |
|---|---:|---|
| Structural material budget | 5 abstract units/cycle | Design assumption |
| Candidate modules | 1/cycle | Design assumption |
| Candidate acceptance | 98% | Hypothetical test-gate probability |
| Repair capacity | 2 modules/cycle | Design assumption |
| Per-module damage probability | 0.0005 per healthy module-cycle | Hypothetical |
| Transient link disturbance probability | 0.0001 per modeled link-cycle | Hypothetical |
| Memory capacity | 50 abstract units/module | Design assumption |
| Electronic / biological split | 70% / 30% | Design assumption |
| Archive upkeep | 0.001 resource units/module-cycle | Bookkeeping assumption |
| Repair cost | 2 resource units/repair | Bookkeeping assumption |

The eight-neighbor network is a **Moore-neighborhood mesh** on a square logical grid. It is not a literal regular-octagon tiling. A regular-octagon physical tessellation needs a separate geometry, packing, routing, and fabrication study.

## Fixed-seed reference run

Seed 13012, 100 growth cycles, 1,200 network trials per failure level, and a 30 × 30 grid:

### Growth and repair

| Metric | Result |
|---|---:|
| Installed modules | 99 |
| Candidate modules rejected to quarantine | 1 |
| Healthy modules at end | 99 |
| Structural units generated | 500 |
| Structural units allocated to installed modules | 495 |
| Structural units reserved after rejection | 5 |
| Damage events | 1 |
| Repairs completed | 1 |
| Unrepaired modules at end | 0 |
| Memory capacity | 4,950 abstract units |
| Electronic allocation | 3,465 abstract units |
| Biological archive allocation | 1,485 abstract units |

Resource accounting:
- Growth: 500 normalized resource units
- Repair: 2 normalized resource units
- Archive upkeep: 4.993 normalized resource units
- Total: 506.993 normalized resource units

These are accounting units, not joules, watts, bytes, or measured material yields.

### Network connectivity

Metric: mean fraction of surviving nodes contained in the largest connected component. Each topology/failure combination uses 1,200 randomized 30 × 30 grids.

| Failed modules | Four-neighbor | Eight-neighbor |
|---:|---:|---:|
| 10% | 99.9647% | 99.9983% |
| 20% | 99.4550% | 99.9833% |
| 30% | 95.1549% | 99.8659% |

These results support the limited conclusion that diagonal links improved connectivity in this independent-random-node-failure model. They do **not** establish better silicon performance, lower energy, higher clock speed, or resilience to correlated failures.

## Biology: evidence versus assumptions

Established research areas motivating the concept include bacterial cellulose production, extracellular electron transfer in electroactive microbes, and experimental DNA-based data storage. None supplies the numerical growth, repair, acceptance, or archive parameters used here.

This simulation does **not** model living bacteria constructing semiconductor devices, self-replicating electronics, biological repair of active circuitry, or DNA read/write performance. A plausible early engineering concept is a physically isolated biological-materials module that grows a scaffold around prefabricated, independently tested electronic modules.

## Limitations and next tests

1. Add spatial growth and explicit physical module coordinates.
2. Model correlated failures, regional damage, shared power loss, and disconnected repair access.
3. Add routing overhead, latency, bandwidth, and energy costs for diagonal links.
4. Model quarantine, rework, and acceptance tests as a state machine.
5. Keep biological production parameters unknown until an organism, substrate, environment, and measured yield are specified.
6. Compare a true octagon-square tiling against the logical eight-neighbor mesh.

**Interpretation:** this is a reproducible architecture experiment that helps choose what to investigate. It is not evidence that a self-growing biological CPU has been built or that the assumed parameters are biologically achievable.

# UG-013 MHC-013 — Self-Reorganizing Octagonal Architecture

## Purpose
MHC-013 tests independent random failures, clustered full-height stripe failures, four- versus eight-neighbor meshes, a sparse long-range bridge layer, and a 100-cycle module admission/repair queue.

This is a graph-connectivity and bookkeeping model, not a hardware or biological simulation.

## Run
```sh
python3 simulations/ug013_mhc013_self_reorganizing.py
python3 simulations/ug013_mhc013_self_reorganizing.py --seed 13013 --side 30 --trials 400 --cycles 100
```

## Reference results
Seed 13013; 30×30 mesh; 400 trials per network condition.

### Independent random module failures
| Failed nodes | 4-neighbor largest component | 8-neighbor largest component | 4-neighbor gateway connection | 8-neighbor gateway connection |
|---:|---:|---:|---:|---:|
| 10% | 99.9687% | 99.9994% | 99.0625% | 99.8750% |
| 20% | 99.5367% | 99.9800% | 90.9792% | 98.5417% |
| 30% | 95.4613% | 99.8773% | 72.5208% | 93.6250% |

### Clustered full-height stripe failures
| Failed band width | 4-neighbor largest component | 8-neighbor largest component | 4-neighbor gateway connection | 8-neighbor gateway connection |
|---:|---:|---:|---:|---:|
| 10% | 76.7778% | 76.5463% | 53.7500% | 54.1250% |
| 20% | 76.6771% | 77.1042% | 54.3750% | 53.8750% |
| 30% | 75.7381% | 74.3690% | 53.2500% | 53.7500% |

**Finding:** diagonal links help with scattered failures but do not solve a continuous cut across the array.

### Sparse cross-region bridges
One abstract bridge attempt per 5×5 tile, connecting a surviving local node to a surviving node in another tile:

| Failed band width | Largest component | Corner gateways connected | Mean added links |
|---:|---:|---:|---:|
| 10% | 100% | 100% | 35.93 |
| 20% | 100% | 100% | 33.35 |
| 30% | 100% | 100% | 29.90 |

This is an idealized graph overlay. Wire length, congestion, latency, energy, endpoint fabrication, and physical feasibility are not modeled. It motivates research into redundant cross-region paths; it is not a predicted chip result.

### Module admission and repair lifecycle
| Metric | Result |
|---|---:|
| Cycles | 100 |
| Accepted modules | 96 |
| Quarantined candidates | 4 |
| Damage events | 2 |
| Repairs completed | 2 |
| Unrepaired at end | 0 |
| Maximum repair queue | 0 |
| Online modules at end | 96 |
| Active memory capacity | 4,800 abstract units |

Assumptions: 98% acceptance probability, 0.0005 damage probability per healthy module-cycle, two repairs per cycle, and 50 abstract memory units per module. These are invented test parameters, not biological or electronics measurements.

## Design interpretation
1. Keep eight-neighbor local links for alternate short paths.
2. Investigate a sparse, independently powered cross-region bridge network for cut-set failures.
3. Quarantine each new module until identity, structure, power, link, and memory checks pass.
4. Recompute routes after isolation while preserving an independent control path.
5. Model physical bridge cost before claiming a net advantage.

## Evidence boundaries
Bacterial cellulose, microbial extracellular electron transfer, DNA data storage, quartz piezoelectric sensing, and magnetic transport are separate research areas that motivate the broader concept. MHC-013 does not simulate those mechanisms. It does not model bacteria constructing semiconductor circuits.

## Next work
- Explicit packet routing, hop count, congestion, latency, and packet loss.
- Correlated power failure and gateway loss.
- Bounded-length bridge layouts and routing-energy estimates.
- Hot-swappable prefabricated module replacement and a protected control plane.
- Literal octagon-square physical packing, separately from the logical mesh.

# UG-013 MHC-014 — Octagonal Mesh Routing and Gateway PCB Concept

## Objective
MHC-014 advances MHC-013 from graph connectivity into packet-routing behavior. It compares a four-neighbor grid, an eight-neighbor logical mesh, and an eight-neighbor mesh with sparse long-range bypass links.

The PCB concept is a low-voltage mesh gateway/controller test board. It can provide eight differential neighbor links for a future bench demonstrator. It does **not** implement magnetic-hole memory cells, a self-growing CPU, or biological construction.

## Simulation configuration
- 20 × 20 logical nodes; 20 deterministic seeds (0–19).
- 12 traffic batches per seed; 40 packet attempts per batch.
- Faults: random node removal at 15%, or a contiguous three-column vertical cut (15% of width).
- Topologies: 4-neighbor; 8-neighbor Moore grid; 8-neighbor plus sparse long-range bridges.
- Congestion penalty: each prior edge use adds 10% of base route cost.
- Packet-loss proxy: 0.15% per hop plus a congestion-overflow term.
- Per-hop processing penalty: 0.15 dimensionless latency units.
- Relative edge energy proxy: orthogonal 1.0, diagonal 1.4, bridge 2.5.

These are toy-model parameters, not measured network values. Latency is not milliseconds and energy is not joules.

## Results
Averages across 20 seeds; attempts and delivered packets are per-seed averages (480 attempts per seed).

| Topology | Fault case | Delivery ratio | Mean latency | P95 latency | Mean hops | Energy proxy / packet |
|---|---|---:|---:|---:|---:|---:|
| 4-neighbor | Random 15% | 88.70% | 23.87 | 47.15 | 13.52 | 13.52 |
| 8-neighbor | Random 15% | 98.21% | 15.42 | 28.20 | 9.45 | 11.18 |
| 8-neighbor + bridges | Random 15% | 98.48% | 14.29 | 26.37 | 8.45 | 10.26 |
| 4-neighbor | Vertical cut 15% | 50.00% | 12.79 | 25.43 | 9.47 | 9.47 |
| 8-neighbor | Vertical cut 15% | 50.16% | 10.05 | 20.61 | 7.23 | 8.18 |
| 8-neighbor + bridges | Vertical cut 15% | 97.69% | 14.94 | 28.59 | 8.05 | 9.97 |

### Interpretation
1. Diagonal connectivity improves delivery under scattered random node failures.
2. Diagonal edges alone do not bypass a continuous cut: delivery stays near 50% because many random source/destination pairs lie on opposite sides.
3. Sparse bridges restore cross-cut reachability in this idealized model, raising delivery to about 97.69%.
4. Bridges are not free: their modeled edge-energy cost is higher, and detours can increase latency.

Delivery ratio includes unreachable pairs and the toy packet-loss process. It is not a hardware reliability estimate.

## PCB concept: eight-port mesh gateway
**Board envelope:** 100 × 80 mm, proposed four-layer stack-up (signal / ground / power / signal). The supplied SVG is a placement concept, not a routed fabrication-ready PCB.

### Functional blocks
- Raspberry Pi Pico / RP2040 supervisory MCU.
- Four NXP SC16IS752IPW dual-UART bridge ICs in TSSOP-28, providing eight serial channels over shared SPI.
- Eight Analog Devices MAX3485EESA+T 3.3 V half-duplex RS-485 transceivers in SOIC-8, one per neighbor port.
- Eight 3-pin differential connectors, J1–J8.
- One ESD protection array per external port (exact part selection open).
- Switchable 120 Ω termination per port; enable only at physical bus ends.
- Single-point bias network option; do not enable bias at every node.
- Dedicated 3.3 V regulator rail for UART bridges/transceivers with local decoupling.
- Test points for 5 V, 3.3 V, GND, SPI, IRQ, and UART/driver-enable signals.

### Port orientation
P0 North, P1 North-East, P2 East, P3 South-East, P4 South, P5 South-West, P6 West, P7 North-West. This is an eight-direction logical interface, not an octagonal semiconductor die.

### External connector pinout
| Pin | Signal |
|---|---|
| 1 | GND |
| 2 | RS-485 A |
| 3 | RS-485 B |

Use twisted-pair cable for A/B and consistent polarity. For the first bench prototype, use short cables, a common reference ground, and conservative data rates. Review protection, isolation, grounding, and EMC before field wiring.

### Half-duplex control
Each SC16IS752 UART connects to one MAX3485. UART RTS controls both DE and active-low /RE. Configure SC16IS752 automatic RS-485 RTS direction mode with RTS polarity inversion enabled: transmit must produce RTS high (DE=1, /RE=1); idle/receive must produce RTS low (DE=0, /RE=0). Verify the register setup and turnaround timing against the NXP datasheet and bench-test one channel before scaling. Firmware needs collision detection/retry behavior.

### Power and safety
- 5 V input through the Pico USB/power path.
- Separate 3.3 V regulator for the eight transceivers and four UART bridges; do not assume spare current from the Pico 3V3 pin.
- Add input protection, per-port ESD protection, local bypass capacitors, and documented grounding.
- Low-voltage bench concept only; not safety-certified. Do not connect to mains, automotive, or outdoor long-run wiring.

## Engineering gates before fabrication
1. Select exact manufacturer part numbers and verify footprints.
2. Build a complete KiCad schematic and netlist.
3. Confirm SC16IS752 addressing, SPI timing, IRQ wiring, and RTS behavior.
4. Calculate regulator peak current and thermal dissipation.
5. Finalize termination/bias for the cable topology.
6. Review ESD, common-mode range, isolation, and connector pinout.
7. Route differential pairs with controlled return paths; run ERC/DRC and inspect clearances.
8. Bench-test with known-good transceivers before connecting any experimental MHC cell.

## Reproducibility
```bash
python3 simulations/ug013_mhc014_mesh_routing.py > simulations/results/ug013_mhc014_seed13014.json
```
No third-party Python packages are required.


## Schematic design draft (2026-12-21)

The simulation source was independently rerun and all six committed result sets reproduced to the reported precision. A pin-level schematic design draft and updated candidate-MPN BOM are now in `pcb/UG013_MHC014_SCHEMATIC_DESIGN.md` and `pcb/BOM_schematic_draft.csv`. These are not yet a native KiCad schematic or a routed board. Exact regulator, oscillator, TVS, connector, termination/bias implementation, power budget, ERC/DRC and physical routing remain open.

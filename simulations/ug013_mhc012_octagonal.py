#!/usr/bin/env python3
"""UG-013 MHC-012: octagonal living-architecture toy simulation.

Standard-library only. Network/reliability abstraction, NOT semiconductor,
bacterial-growth, or materials physics.
"""
import argparse
import json
import math
import random
import statistics


def largest_component_fraction(side, failure_probability, diagonals, rng):
    total = side * side
    alive = [rng.random() >= failure_probability for _ in range(total)]
    seen = bytearray(total)
    offsets = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if diagonals:
        offsets += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    largest = 0
    alive_count = sum(alive)
    for start, is_alive in enumerate(alive):
        if not is_alive or seen[start]:
            continue
        stack = [start]
        seen[start] = 1
        size = 0
        while stack:
            node = stack.pop()
            size += 1
            row, col = divmod(node, side)
            for dr, dc in offsets:
                rr, cc = row + dr, col + dc
                if 0 <= rr < side and 0 <= cc < side:
                    nxt = rr * side + cc
                    if alive[nxt] and not seen[nxt]:
                        seen[nxt] = 1
                        stack.append(nxt)
        largest = max(largest, size)
    return largest / alive_count if alive_count else 0.0


def network_experiment(seed=13012, side=30, trials=1200):
    rng = random.Random(seed)
    results = {}
    for p_fail in (0.10, 0.20, 0.30):
        for diagonals, label in ((False, "4-neighbor"), (True, "8-neighbor")):
            values = [largest_component_fraction(side, p_fail, diagonals, rng)
                      for _ in range(trials)]
            results.setdefault(str(p_fail), {})[label] = {
                "mean_largest_component_share": statistics.mean(values),
                "standard_deviation": statistics.pstdev(values),
                "trials": trials, "grid_side": side,
            }
    return results


def growth_experiment(seed=13012, cycles=100, growth_units_per_cycle=5,
                      repair_capacity_per_cycle=2):
    rng = random.Random(seed)
    active, repair_queue = [], []
    accepted = rejected = damaged = repaired = 0
    max_backlog = structural_units = link_disturbances = 0
    repair_resource = archive_resource = 0.0

    for _cycle in range(1, cycles + 1):
        structural_units += growth_units_per_cycle
        # Hypothetical 98% module acceptance gate; not a bacterial rate.
        if rng.random() < 0.98:
            accepted += 1
            active.append({"id": accepted, "healthy": True})
        else:
            rejected += 1  # quarantined; not installed or counted as memory

        for module in active:
            if module["healthy"] and rng.random() < 0.0005:
                module["healthy"] = False
                repair_queue.append(module)
                damaged += 1

        for _ in range(min(repair_capacity_per_cycle, len(repair_queue))):
            module = repair_queue.pop(0)
            module["healthy"] = True
            repaired += 1
            repair_resource += 2.0

        max_backlog = max(max_backlog, len(repair_queue))
        # Approximate potential links; each transient disturbance is assumed
        # reroutable. Regional/correlated failures are not represented.
        n = len(active)
        potential_links = max(0, 4 * n - 3 * int(math.sqrt(n)))
        for _ in range(potential_links):
            if rng.random() < 0.0001:
                link_disturbances += 1
        archive_resource += n * 0.001

    healthy = sum(m["healthy"] for m in active)
    total_memory = accepted * 50
    return {
        "cycles": cycles,
        "candidate_modules_rejected_to_quarantine": rejected,
        "installed_modules": accepted,
        "healthy_modules_at_end": healthy,
        "structural_units_generated": structural_units,
        "structural_units_used": accepted * growth_units_per_cycle,
        "structural_units_reserved": structural_units - accepted * growth_units_per_cycle,
        "damage_events": damaged,
        "repairs_completed": repaired,
        "unrepaired_modules_at_end": len(repair_queue),
        "maximum_repair_backlog": max_backlog,
        "transient_link_disturbances_rerouted": link_disturbances,
        "memory_capacity_abstract_units": total_memory,
        "electronic_memory_abstract_units": int(total_memory * 0.70),
        "biological_archive_abstract_units": int(total_memory * 0.30),
        "resource_units": {
            "growth": float(structural_units), "repair": repair_resource,
            "archive_upkeep": archive_resource,
            "total": structural_units + repair_resource + archive_resource,
        },
    }


def run(seed=13012, cycles=100, trials=1200, side=30):
    return {
        "experiment": "UG-013 MHC-012 Octagonal Living Architecture",
        "seed": seed,
        "model_classification": "conceptual stochastic network/reliability model",
        "growth": growth_experiment(seed, cycles),
        "network": network_experiment(seed, side, trials),
        "limitations": [
            "No experimentally calibrated bacterial growth, cellulose yield, or repair kinetics.",
            "No semiconductor, magnetic-spin, quartz, thermal, or biochemical device physics.",
            "Eight-neighbor means Moore-neighborhood links on a square logical grid, not a literal regular-octagon tiling.",
            "Link disturbances are assumed recoverable by routing; correlated power or regional failures are not modeled.",
            "Memory units and resource units are abstract bookkeeping quantities, not bytes, joules, or watts.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=13012)
    parser.add_argument("--cycles", type=int, default=100)
    parser.add_argument("--trials", type=int, default=1200)
    parser.add_argument("--side", type=int, default=30)
    args = parser.parse_args()
    print(json.dumps(run(args.seed, args.cycles, args.trials, args.side), indent=2))


if __name__ == "__main__":
    main()

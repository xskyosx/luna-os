#!/usr/bin/env python3
"""UG-013 MHC-014: dependency-free octagonal-mesh routing toy simulation."""
import collections, heapq, json, math, random, statistics

GRID, SEEDS, BATCHES, FLOWS = 20, 20, 12, 40
TOPOLOGIES = ("4-neighbor", "8-neighbor", "8-neighbor+bridges")
FAULTS = ("random-15%", "vertical-stripe-15%")


def build_edges(topology):
    adj = [[] for _ in range(GRID * GRID)]
    def add(a, b, w, kind):
        adj[a].append((b, w, kind)); adj[b].append((a, w, kind))
    for y in range(GRID):
        for x in range(GRID):
            a = y * GRID + x
            if x + 1 < GRID: add(a, a + 1, 1.0, "orth")
            if y + 1 < GRID: add(a, a + GRID, 1.0, "orth")
            if topology != "4-neighbor":
                if x + 1 < GRID and y + 1 < GRID: add(a, a + GRID + 1, math.sqrt(2), "diag")
                if x > 0 and y + 1 < GRID: add(a, a + GRID - 1, math.sqrt(2), "diag")
    if topology == "8-neighbor+bridges":
        for y in range(1, GRID, 3): add(y * GRID + 7, min(GRID - 1, y + 2) * GRID + 12, 3.0, "bridge")
        for y in range(2, GRID, 5): add(y * GRID + 2, min(GRID - 1, y + 1) * GRID + 17, 4.0, "bridge")
    return adj


def failures(kind, seed):
    rng = random.Random(seed + 900000)
    if kind == "random-15%": return {i for i in range(GRID * GRID) if rng.random() < .15}
    return {y * GRID + x for y in range(GRID) for x in (9, 10, 11)}


def route(adj, failed, src, dst, loads):
    if src in failed or dst in failed: return None
    dist, prev, q = {src: 0.0}, {}, [(0.0, src)]
    while q:
        d, u = heapq.heappop(q)
        if d != dist.get(u): continue
        if u == dst: break
        for v, w, kind in adj[u]:
            if v in failed: continue
            edge = (min(u, v), max(u, v))
            nd = d + w * (1 + .10 * loads.get(edge, 0))
            if nd < dist.get(v, float("inf")):
                dist[v], prev[v] = nd, (u, w, kind)
                heapq.heappush(q, (nd, v))
    if dst not in dist: return None
    path, energy, cur = [], 0.0, dst
    while cur != src:
        parent, weight, kind = prev[cur]
        path.append((parent, cur))
        energy += {"orth": 1.0, "diag": 1.4, "bridge": 2.5}[kind]
        cur = parent
    path.reverse()
    return path, dist[dst], energy


def trial(topology, fault, seed):
    adj, failed = build_edges(topology), failures(fault, seed)
    rng = random.Random(seed + 400000)
    online = [n for n in range(GRID * GRID) if n not in failed]
    loads, latency, hops, energy = collections.Counter(), [], [], []
    delivered = lost = attempts = 0
    for _ in range(BATCHES):
        for _ in range(FLOWS):
            attempts += 1
            src, dst = rng.sample(online, 2)
            result = route(adj, failed, src, dst, loads)
            if result is None: continue
            path, cost, e = result
            overflow = sum(max(0, loads[(min(a,b),max(a,b))] - 8) for a,b in path)
            p_loss = min(.95, .0015 * len(path) + .004 * overflow)
            if rng.random() < p_loss:
                lost += 1; continue
            delivered += 1
            latency.append(cost + .15 * len(path)); hops.append(len(path)); energy.append(e)
            for a,b in path: loads[(min(a,b),max(a,b))] += 1
    return dict(attempts=attempts, delivered=delivered, delivery_ratio=delivered/attempts,
        mean_latency_units=statistics.mean(latency) if latency else None,
        p95_latency_units=sorted(latency)[int(.95*(len(latency)-1))] if latency else None,
        mean_hops=statistics.mean(hops) if hops else None,
        energy_proxy_per_delivered_packet=statistics.mean(energy) if energy else None,
        path_loss_count=lost, failed_nodes=len(failed))


def main():
    results = {}
    for topology in TOPOLOGIES:
        for fault in FAULTS:
            rows = [trial(topology, fault, s) for s in range(SEEDS)]
            results[topology + "|" + fault] = {
                k: statistics.mean([r[k] for r in rows if r[k] is not None])
                if any(r[k] is not None for r in rows) else None for k in rows[0]}
    print(json.dumps({
        "experiment": "UG-013 MHC-014", "model": "abstract graph routing with congestion and packet-loss proxies",
        "seed_range": [0, SEEDS-1], "grid": [GRID, GRID],
        "batches_per_seed": BATCHES, "flows_per_batch": FLOWS, "results": results,
        "limitations": [
            "Not a semiconductor, magnetic-hole, biological, or PCB signal-integrity model.",
            "Latency and energy are dimensionless proxies, not seconds or joules.",
            "Bridge links are ideal logical edges; physical wire cost is not modeled.",
            "Faults are static during each run; hot-swap lifecycle is not simulated.",
            "Vertical stripe is a simplified three-column cut set."
        ]}, indent=2, sort_keys=True))


if __name__ == "__main__": main()

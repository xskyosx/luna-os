#!/usr/bin/env python3
"""UG-013 MHC-013: self-reorganizing octagonal mesh toy model (stdlib only)."""
import argparse, json, math, random, statistics

def make_failures(side, fraction, mode, rng):
    total=side*side
    if mode=="random": return {i for i in range(total) if rng.random()<fraction}
    if mode=="stripe":
        width=max(1,round(side*fraction)); start=rng.randrange(0,side-width+1)
        return {r*side+c for r in range(side) for c in range(start,start+width)}
    raise ValueError("unknown failure mode")

def graph_metrics(side, failed, diagonal, rng=None, tile_links=False, tile_size=5):
    total=side*side; alive=set(range(total))-failed
    if not alive: return 0.0,0.0,0
    adj={n:set() for n in alive}
    offsets=[(-1,0),(1,0),(0,-1),(0,1)]
    if diagonal: offsets += [(-1,-1),(-1,1),(1,-1),(1,1)]
    for n in alive:
        r,c=divmod(n,side)
        for dr,dc in offsets:
            rr,cc=r+dr,c+dc
            if 0<=rr<side and 0<=cc<side and rr*side+cc in alive:
                adj[n].add(rr*side+cc)
    added=0
    if tile_links:
        tiles=math.ceil(side/tile_size)
        for tr in range(tiles):
            for tc in range(tiles):
                local=[n for n in alive if n//side//tile_size==tr and n%side//tile_size==tc]
                remote=[n for n in alive if (n//side//tile_size,n%side//tile_size)!=(tr,tc)]
                if local and remote:
                    a,b=rng.choice(local),rng.choice(remote)
                    if b not in adj[a]: added+=1
                    adj[a].add(b);adj[b].add(a)
    comp={}; sizes=[]; cid=0
    for start in alive:
        if start in comp: continue
        cid+=1; q=[start];comp[start]=cid;sz=0
        for n in q:
            sz+=1
            for nb in adj[n]:
                if nb not in comp: comp[nb]=cid;q.append(nb)
        sizes.append(sz)
    gates=[g for g in [0,side-1,side*(side-1),total-1] if g in comp]
    gateway=0.0 if not gates else sum(comp[g]==comp[gates[0]] for g in gates)/len(gates)
    return max(sizes)/len(alive),gateway,added

def network_experiment(seed=13013,side=30,trials=400):
    rng=random.Random(seed);out={}
    for mode in ("random","stripe"):
        for p in (.1,.2,.3):
            key=f"{mode}_{int(p*100)}";out[key]={}
            for diag,label in ((False,"4-neighbor"),(True,"8-neighbor")):
                vals=[graph_metrics(side,make_failures(side,p,mode,rng),diag,rng) for _ in range(trials)]
                out[key][label]={"largest_component_pct":round(100*statistics.mean(x[0] for x in vals),4),
                    "gateway_connected_pct":round(100*statistics.mean(x[1] for x in vals),4),"trials":trials}
    brng=random.Random(seed);out["stripe_with_tile_bridges"]={}
    for p in (.1,.2,.3):
        vals=[]
        for _ in range(trials):
            failed=make_failures(side,p,"stripe",brng)
            vals.append(graph_metrics(side,failed,True,brng,tile_links=True,tile_size=5))
        out["stripe_with_tile_bridges"][str(int(p*100))]={
            "largest_component_pct":round(100*statistics.mean(x[0] for x in vals),4),
            "gateway_connected_pct":round(100*statistics.mean(x[1] for x in vals),4),
            "mean_added_long_range_links":round(statistics.mean(x[2] for x in vals),2),"trials":trials}
    return out

def lifecycle_experiment(seed=13013,cycles=100):
    rng=random.Random(seed);mods=[];queue=[];accepted=rejected=damage=repairs=maxq=0
    for _ in range(cycles):
        if rng.random()<.98:
            accepted+=1;mods.append({"online":True})
        else: rejected+=1
        for m in mods:
            if m["online"] and rng.random()<.0005:
                m["online"]=False;queue.append(m);damage+=1
        for _ in range(min(2,len(queue))):
            queue.pop(0)["online"]=True;repairs+=1
        maxq=max(maxq,len(queue))
    online=sum(m["online"] for m in mods)
    return {"cycles":cycles,"candidate_modules_accepted":accepted,"candidate_modules_quarantined":rejected,
        "damage_events":damage,"repairs_completed":repairs,"unrepaired_at_end":len(queue),
        "maximum_repair_queue":maxq,"online_modules_at_end":online,
        "abstract_memory_units_at_end":online*50,
        "assumptions":{"candidate_acceptance_probability":.98,"per_module_per_cycle_damage_probability":.0005,
        "repair_capacity_modules_per_cycle":2,"abstract_memory_units_per_module":50}}

def run(seed=13013,side=30,trials=400,cycles=100):
    return {"experiment":"UG-013 MHC-013 Self-Reorganizing Octagonal Architecture","seed":seed,
        "network":network_experiment(seed,side,trials),"module_lifecycle":lifecycle_experiment(seed,cycles),
        "limitations":["Growth, acceptance, damage, repair, and memory rates are hypothetical.",
        "8-neighbor mesh is a square-grid Moore neighborhood, not physical octagon tiling.",
        "Tile bridges are abstract; wire length, routing delay, energy, congestion and fabrication are not modeled.",
        "Stripe failures are simplified full-height bands; real correlated faults vary.",
        "No bacterial cellulose, DNA storage, semiconductor, magnetic, or quartz physics is simulated.",
        "Gateway metric is the fraction of surviving corner gateways connected to the first surviving corner gateway."]}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--seed",type=int,default=13013)
    p.add_argument("--side",type=int,default=30);p.add_argument("--trials",type=int,default=400)
    p.add_argument("--cycles",type=int,default=100);a=p.parse_args()
    print(json.dumps(run(a.seed,a.side,a.trials,a.cycles),indent=2))
if __name__=="__main__": main()

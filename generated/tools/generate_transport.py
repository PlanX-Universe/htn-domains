"""
Transport HPDL Problem Generator
=================================
Generates random Transport problem instances in HPDL format.

Generation parameters:
  --num_locs      : number of locations (default: random 2-5)
  --num_trucks    : number of trucks (default: random 1-2)
  --num_packages  : number of packages (default: random 1-4)
  --capacity      : truck capacity (default: 1)
  --seed          : random seed
  --out           : output file path (default: stdout)
  --n             : generate n problems with sequential seeds (batch mode)
  --outdir        : output directory for batch mode

Road graph: random connected graph (spanning tree + extra bidirectional edges).
  - No self-loops (they cause infinite recursion in m_drive_to_via even with
    cycle detection, as (road loc loc) satisfies (not (= ?l2 ?l)) vacuously).
  - All edges bidirectional.
  - SH's decomposition-level cycle detection handles spoke-to-spoke edges safely.
"""

import random
import argparse
import os


def random_connected_graph(locs, rng, extra_edge_prob=0.3):
    """Random connected road graph: spanning tree + extra edges. No self-loops."""
    shuffled = locs[:]
    rng.shuffle(shuffled)
    edges = set()
    # spanning tree guarantees connectivity
    for i in range(1, len(shuffled)):
        a = shuffled[i]
        b = shuffled[rng.randint(0, i - 1)]
        edges.add((a, b))
        edges.add((b, a))
    # extra random bidirectional edges
    for i in range(len(locs)):
        for j in range(i + 1, len(locs)):
            if (locs[i], locs[j]) not in edges:
                if rng.random() < extra_edge_prob:
                    edges.add((locs[i], locs[j]))
                    edges.add((locs[j], locs[i]))
    return sorted(edges)


def generate_transport(num_locs, num_trucks, num_packages, capacity, rng):
    locs     = [f"city_loc_{i}" for i in range(num_locs)]
    trucks   = [f"truck_{i}"    for i in range(num_trucks)]
    packages = [f"package_{i}"  for i in range(num_packages)]
    cap_levels = [f"capacity_{i}" for i in range(capacity + 1)]

    edges = random_connected_graph(locs, rng)

    truck_locs = {t: rng.choice(locs) for t in trucks}
    truck_caps = {t: f"capacity_{capacity}" for t in trucks}

    pkg_starts = {}
    pkg_goals  = {}
    for p in packages:
        start = rng.choice(locs)
        pkg_starts[p] = start
        remaining = [l for l in locs if l != start]
        if not remaining:
            remaining = locs
        pkg_goals[p] = rng.choice(remaining)

    lines = []
    lines.append("(define (problem pfile)")
    lines.append(" (:domain domain_htn)")
    lines.append(" (:requirements)")
    lines.append(" (:objects")
    lines.append(f"     {' '.join(cap_levels)} - capacity_number")
    lines.append(f"     {' '.join(packages)} - package")
    lines.append(f"     {' '.join(locs)} - location")
    lines.append(f"     {' '.join(trucks)} - vehicle")
    lines.append(" )")

    lines.append(" (:init")
    for i in range(capacity):
        lines.append(f"     (capacity_predecessor capacity_{i} capacity_{i+1})")
    for (a, b) in edges:
        lines.append(f"     (road {a} {b})")
    for p in packages:
        lines.append(f"     (at {p} {pkg_starts[p]})")
    for t in trucks:
        lines.append(f"     (at {t} {truck_locs[t]})")
        lines.append(f"     (capacity {t} {truck_caps[t]})")
    lines.append(" )")

    lines.append(" (:goal-tasks (sequence")
    for p in packages:
        lines.append(f"     (deliver {p} {pkg_goals[p]})")
    lines.append("     )")
    lines.append(" )")
    lines.append(")")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Generate Transport HPDL problem instances.")
    parser.add_argument("--num_locs",     type=int, default=None, help="Number of locations (default: random 2-5)")
    parser.add_argument("--num_trucks",   type=int, default=None, help="Number of trucks (default: random 1-2)")
    parser.add_argument("--num_packages", type=int, default=None, help="Number of packages (default: random 1-4)")
    parser.add_argument("--capacity",     type=int, default=1,    help="Truck capacity (default: 1)")
    parser.add_argument("--seed",         type=int, default=42,   help="Random seed")
    parser.add_argument("--out",          type=str, default=None, help="Output file (default: stdout)")
    parser.add_argument("--n",            type=int, default=1,    help="Number of problems to generate (batch mode)")
    parser.add_argument("--outdir",       type=str, default=".",  help="Output directory for batch mode")
    args = parser.parse_args()

    def make_instance(seed):
        rng = random.Random(seed)
        return generate_transport(
            num_locs     = args.num_locs     or rng.randint(2, 5),
            num_trucks   = args.num_trucks   or rng.randint(1, 2),
            num_packages = args.num_packages or rng.randint(1, 4),
            capacity     = args.capacity,
            rng          = rng,
        )

    if args.n == 1:
        result = make_instance(args.seed)
        if args.out:
            with open(args.out, "w") as f:
                f.write(result + "\n")
            print(f"Written to {args.out}")
        else:
            print(result)
    else:
        os.makedirs(args.outdir, exist_ok=True)
        for i in range(args.n):
            result = make_instance(args.seed + i)
            path = os.path.join(args.outdir, f"{i:03d}.hpdl")
            with open(path, "w") as f:
                f.write(result + "\n")
        print(f"Generated {args.n} problems in {args.outdir}/")


if __name__ == "__main__":
    main()

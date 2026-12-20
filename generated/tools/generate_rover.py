"""
Rover HPDL Problem Generator
==============================
Generates random Rover problem instances in HPDL format.

Solvability is guaranteed by construction:
  - canTraverse: hub-and-spoke from waypoint0 + random extra edges (ensures full reachability)
  - visible: hub-and-spoke + random extra edges, plus every canTraverse pair (canTraverse implies visible)
  - visibleFrom: each objective is visible from at least one waypoint reachable from waypoint0
  - goals: only drawn from resources reachable by at least one rover, using
    the camera/mode/objective combinations that are actually achievable

Generation parameters:
  --num_waypoints : number of waypoints (default: random 3-6)
  --num_rovers    : number of rovers (default: random 1-2)
  --num_cameras   : total number of cameras (default: random 1-3)
  --num_objectives: number of objectives (default: random 1-3)
  --seed          : random seed
  --out           : output file path (default: stdout)
  --n             : generate n problems with sequential seeds (batch mode)
  --outdir        : output directory for batch mode
"""

import random
import argparse
import os


MODES = ["colour", "high_res", "low_res"]


def hub_and_spoke_edges(waypoints, rng, extra_edge_prob=0.4):
    """
    Hub-and-spoke traversal graph: waypoint0 connects to all others.
    Additional random edges added with probability extra_edge_prob.
    All edges bidirectional. Guarantees every waypoint is reachable from waypoint0.
    """
    hub = waypoints[0]
    edges = []
    for w in waypoints[1:]:
        edges.append((hub, w))
        edges.append((w, hub))
    # extra edges
    for i in range(1, len(waypoints)):
        for j in range(i + 1, len(waypoints)):
            if rng.random() < extra_edge_prob:
                edges.append((waypoints[i], waypoints[j]))
                edges.append((waypoints[j], waypoints[i]))
    return edges


def reachable(waypoints, edges):
    """Return set of waypoints reachable from waypoint0 via given edges."""
    adj = {w: set() for w in waypoints}
    for (a, b) in edges:
        adj[a].add(b)
    visited = set()
    stack = [waypoints[0]]
    while stack:
        cur = stack.pop()
        if cur in visited:
            continue
        visited.add(cur)
        stack.extend(adj[cur] - visited)
    return visited


def generate_rover(num_waypoints, num_rovers, num_cameras, num_objectives, rng):
    waypoints  = [f"waypoint{i}" for i in range(num_waypoints)]
    rovers     = [f"rover{i}"    for i in range(num_rovers)]
    stores     = [f"rover{i}store" for i in range(num_rovers)]
    cameras    = [f"camera{i}"   for i in range(num_cameras)]
    objectives = [f"objective{i}" for i in range(num_objectives)]

    # canTraverse: hub-and-spoke per rover (separate graph per rover)
    traverse_edges = {r: hub_and_spoke_edges(waypoints, rng) for r in rovers}

    # All waypoints are reachable from waypoint0 by construction,
    # so rovers starting anywhere can reach everywhere via waypoint0.
    rover_wps = {r: rng.choice(waypoints) for r in rovers}

    # visible: spanning tree for visibility (separate from traversal)
    # Use hub-and-spoke for simplicity and guaranteed connectivity
    visible_edges = hub_and_spoke_edges(waypoints, rng, extra_edge_prob=0.3)
    # Every traversable pair must also be visible: navigate requires (canTraverse r a b) and (visible a b),
    # and the IPC Rover generator (rovgen) only creates can_traverse along visible pairs. Added after the
    # random draws, so the random sequence (and everything else in a problem) is unchanged.
    visible_set = set(visible_edges)
    for r in rovers:
        for e in traverse_edges[r]:
            if e not in visible_set:
                visible_edges.append(e)
                visible_set.add(e)

    # Soil and rock samples at random waypoints (all reachable by construction)
    soil_wps = [w for w in waypoints if rng.random() < 0.6]
    rock_wps = [w for w in waypoints if rng.random() < 0.6]
    if not soil_wps:
        soil_wps = [rng.choice(waypoints)]
    if not rock_wps:
        rock_wps = [rng.choice(waypoints)]

    # Lander at a random waypoint
    lander_wp = rng.choice(waypoints)

    # Camera assignment: each camera belongs to one rover
    cam_rover = {cam: rng.choice(rovers) for cam in cameras}

    # Camera modes and calibration targets
    cam_supports = {cam: rng.sample(MODES, rng.randint(1, len(MODES))) for cam in cameras}
    cam_calib    = {cam: rng.choice(objectives) for cam in cameras}

    # visibleFrom: each objective visible from at least one reachable waypoint.
    # We guarantee this by always including waypoint0 (the hub) in the visible set.
    obj_visible_wps = {}
    for obj in objectives:
        # always include waypoint0 (guaranteed reachable), plus random others
        extra = [w for w in waypoints[1:] if rng.random() < 0.4]
        obj_visible_wps[obj] = list(set([waypoints[0]] + extra))

    # --- Goals: only draw from achievable resources ---
    # Soil/rock goals: all soil_wps and rock_wps are reachable (hub-and-spoke)
    possible_soil = list(soil_wps)
    possible_rock = list(rock_wps)

    # Image goals: need (obj, mode) where some camera supports mode,
    # and obj is visible from at least one reachable waypoint (guaranteed above)
    possible_image = []
    for cam in cameras:
        for mode in cam_supports[cam]:
            for obj in objectives:
                possible_image.append((obj, mode))
    possible_image = list(set(possible_image))

    all_possible = (
        [("soil",  w) for w in possible_soil] +
        [("rock",  w) for w in possible_rock] +
        [("image", g) for g in possible_image]
    )
    rng.shuffle(all_possible)
    num_goals = rng.randint(1, min(3, len(all_possible)))
    selected_goals = all_possible[:num_goals]

    # --- Build HPDL ---
    lines = []
    lines.append("(define (problem roverprob)")
    lines.append(" (:domain rover)")
    lines.append(" (:requirements :typing)")
    lines.append(" (:objects")
    lines.append(f"     general - lander")
    lines.append(f"     {' '.join(MODES)} - mode")
    lines.append(f"     {' '.join(rovers)} - rover")
    lines.append(f"     {' '.join(stores)} - store")
    lines.append(f"     {' '.join(waypoints)} - waypoint")
    lines.append(f"     {' '.join(cameras)} - camera")
    lines.append(f"     {' '.join(objectives)} - objective")
    lines.append(" )")

    lines.append(" (:init")

    for (a, b) in visible_edges:
        lines.append(f"     (visible {a} {b})")

    for w in soil_wps:
        lines.append(f"     (atSoilSample {w})")
    for w in rock_wps:
        lines.append(f"     (atRockSample {w})")

    lines.append(f"     (atLander general {lander_wp})")
    lines.append(f"     (channelFree general)")

    for r in rovers:
        store = r + "store"
        lines.append(f"     (at {r} {rover_wps[r]})")
        lines.append(f"     (available {r})")
        lines.append(f"     (storeOf {store} {r})")
        lines.append(f"     (empty {store})")
        lines.append(f"     (equippedForSoilAnalysis {r})")
        lines.append(f"     (equippedForRockAnalysis {r})")
        lines.append(f"     (equippedForImaging {r})")

    for r in rovers:
        for (a, b) in traverse_edges[r]:
            lines.append(f"     (canTraverse {r} {a} {b})")

    for cam in cameras:
        r = cam_rover[cam]
        lines.append(f"     (onBoard {cam} {r})")
        lines.append(f"     (calibrationTarget {cam} {cam_calib[cam]})")
        for mode in cam_supports[cam]:
            lines.append(f"     (supports {cam} {mode})")

    for obj in objectives:
        for w in obj_visible_wps[obj]:
            lines.append(f"     (visibleFrom {obj} {w})")

    lines.append(" )")

    lines.append(" (:goal-tasks (sequence")
    for (gtype, g) in selected_goals:
        if gtype == "soil":
            lines.append(f"     (get-soil-data {g})")
        elif gtype == "rock":
            lines.append(f"     (get-rock-data {g})")
        elif gtype == "image":
            obj, mode = g
            lines.append(f"     (get-image-data {obj} {mode})")
    lines.append("     )")
    lines.append(" )")
    lines.append(")")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Generate Rover HPDL problem instances.")
    parser.add_argument("--num_waypoints",  type=int, default=None, help="Number of waypoints (default: random 3-6)")
    parser.add_argument("--num_rovers",     type=int, default=None, help="Number of rovers (default: random 1-2)")
    parser.add_argument("--num_cameras",    type=int, default=None, help="Total number of cameras (default: random 1-3)")
    parser.add_argument("--num_objectives", type=int, default=None, help="Number of objectives (default: random 1-3)")
    parser.add_argument("--seed",           type=int, default=42,   help="Random seed")
    parser.add_argument("--out",            type=str, default=None, help="Output file (default: stdout)")
    parser.add_argument("--n",              type=int, default=1,    help="Number of problems to generate (batch mode)")
    parser.add_argument("--outdir",         type=str, default=".",  help="Output directory for batch mode")
    args = parser.parse_args()

    def make_instance(seed):
        rng = random.Random(seed)
        return generate_rover(
            num_waypoints  = args.num_waypoints  or rng.randint(3, 6),
            num_rovers     = args.num_rovers     or rng.randint(1, 2),
            num_cameras    = args.num_cameras    or rng.randint(1, 3),
            num_objectives = args.num_objectives or rng.randint(1, 3),
            rng=rng,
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

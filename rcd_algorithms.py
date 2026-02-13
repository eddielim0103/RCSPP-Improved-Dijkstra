# rcd_algorithms.py
# Python implementations of:
#  - regular resource-constrained Dijkstra (regular_rcd)
#  - improved resource-constrained Dijkstra (improved_rcd)
# plus utilities to build graphs and run experiments.

import heapq
import time
import random
import csv
import statistics

# -------------------------
# Algorithm implementations
# -------------------------

def regular_rcd(graph, source, dest, resource_limit):
    """
    Regular resource-constrained Dijkstra (priority-queue based).
    graph: dict[node] -> list of (neighbor, weight_dist, weight_res)
    returns: (path_list, (distance, resource_used)), or (None, (inf, inf)) if unreachable
    """
    dist = {node: (float('inf'), 0) for node in graph}  # (distance, resource_used)
    dist[source] = (0, 0)
    prev = {node: None for node in graph}
    pq = [(0, source, 0)]  # (distance, node, resource_used)

    visited_best = {}  # optional: keep best resource for a given (node,dist) not used here

    while pq:
        d, node, r_used = heapq.heappop(pq)
        # stale entry skip
        if d != dist[node][0] or r_used != dist[node][1]:
            # allow different resource values; this check is conservative
            pass

        if node == dest:
            break

        for neighbor, w_dist, w_res in graph.get(node, []):
            new_dist = d + w_dist
            new_res = r_used + w_res
            # Accept path only if resource constraint satisfied
            if new_res <= resource_limit and new_dist < dist[neighbor][0]:
                dist[neighbor] = (new_dist, new_res)
                prev[neighbor] = node
                heapq.heappush(pq, (new_dist, neighbor, new_res))

    if dist[dest][0] == float('inf'):
        return None, (float('inf'), float('inf'))

    # reconstruct path
    path = []
    cur = dest
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path, dist[dest]


def improved_rcd(graph_in, source, dest, resource_limit):
    """
    Improved resource-constrained Dijkstra following the three heuristics:
      1) remove edges pointing to start node,
      2) ignore edges starting from destination node,
      3) after finalizing a node, remove edges from unvisited nodes that point to it.
    This function works on a shallow copy of the graph to avoid mutating caller's graph.
    """
    # Copy graph (shallow copy of lists) so we can edit safely.
    graph = {n: list(edges) for n, edges in graph_in.items()}

    # Remove edges that point to the start node (heuristic 1)
    for n in list(graph.keys()):
        graph[n] = [(nbr, d, r) for (nbr, d, r) in graph[n] if nbr != source]

    # Setup
    dist = {node: (float('inf'), 0) for node in graph}
    dist[source] = (0, 0)
    prev = {node: None for node in graph}
    unvisited = set(graph.keys())

    # If dest not in graph or source not in graph:
    if source not in graph or dest not in graph:
        return None, (float('inf'), float('inf'))

    while dest in unvisited and unvisited:
        # choose unvisited node with min distance
        min_node = min(unvisited, key=lambda n: dist[n][0])
        # if unreachable, break
        if dist[min_node][0] == float('inf'):
            break
        unvisited.remove(min_node)

        # For each outgoing edge of min_node
        for neighbor, w_dist, w_res in graph.get(min_node, []):
            # skip neighbor if it already has finalized path (not in unvisited)
            if neighbor not in unvisited:
                continue
            d1, r1 = dist[min_node]
            new_dist = d1 + w_dist
            new_res = r1 + w_res
            if new_res <= resource_limit and new_dist < dist[neighbor][0]:
                dist[neighbor] = (new_dist, new_res)
                prev[neighbor] = min_node

        # Heuristic 2: ignore edges starting from the destination node
        graph[dest] = []

        # Heuristic 3: remove edges from nodes in unvisited to min_node (finalized)
        # This prunes incoming edges to min_node
        if unvisited:
            target = min_node
            for n in list(unvisited):
                graph[n] = [(nbr, d, r) for (nbr, d, r) in graph[n] if nbr != target]

    if dist[dest][0] == float('inf'):
        return None, (float('inf'), float('inf'))

    # reconstruct path
    path = []
    cur = dest
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path, dist[dest]


# -------------------------
# Utilities: graph builder and experiment runner
# -------------------------

def build_random_graph(n_nodes=12, edge_prob=0.25, dist_range=(1, 15), res_range=(1, 12), seed=None):
    """
    Build a random directed graph.
    Nodes labeled as 0..n_nodes-1
    edge_prob: probability for an edge u->v (no self-loops)
    dist_range, res_range: inclusive ranges for weight values
    """
    if seed is not None:
        random.seed(seed)
    graph = {i: [] for i in range(n_nodes)}
    for u in range(n_nodes):
        for v in range(n_nodes):
            if u == v:
                continue
            if random.random() < edge_prob:
                w_dist = random.randint(*dist_range)
                w_res = random.randint(*res_range)
                graph[u].append((v, w_dist, w_res))
    return graph


def build_example_graph():
    """
    Small hard-coded example similar to the paper's 6-node figure.
    Node labels: 'A','B','C','D','E','F' mapped to 0..5
    Returns graph with numeric nodes and a node-name map.
    """
    names = ['A','B','C','D','E','F']
    graph = {i: [] for i in range(len(names))}
    # Add a few edges (distance/resource) - this is illustrative, replace if you want exact paper figure
    add = lambda u, v, d, r: graph[u].append((v, d, r))
    # Example edges (you can adjust to match figure)
    add(0, 1, 11, 4)  # A -> B
    add(0, 2, 18, 9)  # A -> C
    add(0, 3, 4, 4)   # A -> D
    add(3, 1, 10, 6)  # D -> B
    add(1, 5, 15, 11) # B -> F
    add(2, 5, 14, 7)  # C -> F
    add(1, 2, 3, 2)   # B -> C
    add(2, 4, 4, 3)   # C -> E
    add(4, 5, 6, 3)   # E -> F
    return graph, names


def run_single_test(func, graph, source, dest, resource_limit):
    """
    Run one test of func (regular_rcd or improved_rcd) and time it.
    Returns: dict with path, distance, resource, runtime_seconds
    """
    t0 = time.perf_counter()
    path, (dist_val, res_val) = func(graph, source, dest, resource_limit)
    t1 = time.perf_counter()
    runtime = t1 - t0
    return {'path': path, 'distance': dist_val, 'resource': res_val, 'runtime': runtime}


def run_experiments(graph, trials=10, resource_limits=None, use_random_pairs=True, seed=None):
    """
    Run multiple trials comparing regular and improved RCD.
    - graph: graph dict
    - trials: number of (source,dest) pairs to test
    - resource_limits: list of resource limits to try (if None, a default list is used)
    - use_random_pairs: if True pick random source/dest pairs; else use deterministic pairs
    Returns results dict with lists of results for each algorithm.
    """
    if seed is not None:
        random.seed(seed)
    nodes = list(graph.keys())
    if resource_limits is None:
        resource_limits = [12] * trials

    reg_results = []
    imp_results = []

    for i in range(trials):
        if use_random_pairs:
            s, d = random.sample(nodes, 2)
        else:
            s = nodes[i % len(nodes)]
            d = nodes[(i + 1) % len(nodes)]
        rlimit = resource_limits[i] if i < len(resource_limits) else resource_limits[-1]

        rr = run_single_test(regular_rcd, graph, s, d, rlimit)
        ir = run_single_test(improved_rcd, graph, s, d, rlimit)

        reg_results.append({'source': s, 'dest': d, 'limit': rlimit, **rr})
        imp_results.append({'source': s, 'dest': d, 'limit': rlimit, **ir})

    return {'regular': reg_results, 'improved': imp_results}


def summarize_results(results):
    """
    Print a simple summary (average runtime and average path cost for reachable results).
    results: dict returned by run_experiments
    """
    def summarize_list(lst):
        runtimes = [x['runtime'] for x in lst]
        distances = [x['distance'] for x in lst if x['distance'] < float('inf')]
        reachable_count = sum(1 for x in lst if x['distance'] < float('inf'))
        avg_runtime = statistics.mean(runtimes) if runtimes else float('nan')
        avg_distance = statistics.mean(distances) if distances else float('nan')
        return avg_runtime, avg_distance, reachable_count, len(lst)

    reg = summarize_list(results['regular'])
    imp = summarize_list(results['improved'])

    print("Summary:")
    print("Regular RCD:  avg runtime = {:.6f}s, avg dist = {:.2f}, reachable {}/{}".format(reg[0], reg[1], reg[2], reg[3]))
    print("Improved RCD: avg runtime = {:.6f}s, avg dist = {:.2f}, reachable {}/{}".format(imp[0], imp[1], imp[2], imp[3]))
    if reg[0] and imp[0]:
        speedup = (reg[0] - imp[0]) / reg[0] * 100
        print("Observed speedup (avg): {:.1f}%".format(speedup))
    else:
        print("No valid timing data to compute speedup.")


def save_results_csv(results, filename_prefix="rcd_results"):
    """
    Save results to CSV files for both regular and improved runs.
    """
    for label in ['regular', 'improved']:
        fname = f"{filename_prefix}_{label}.csv"
        with open(fname, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['source', 'dest', 'limit', 'path', 'distance', 'resource', 'runtime'])
            for row in results[label]:
                writer.writerow([row['source'], row['dest'], row['limit'], row['path'], row['distance'], row['resource'], row['runtime']])
        print(f"Saved {fname}")

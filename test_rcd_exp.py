 # test_rcd.py
from rcd_algorithms import (
    build_random_graph, build_example_graph,
    run_experiments, summarize_results, save_results_csv
)

def main():
    # 1) Example small graph (6-node) to sanity-check:
    graph_example, names = build_example_graph()
    # Use node numbers directly. Example test (A->F) = 0 -> 5
    print("Running sanity tests on example graph (6 nodes):")
    # Increase resource limit to 25 for the example graph and use random pairs
    res_example = run_experiments(graph_example, trials=6, use_random_pairs=True,resource_limits=[25]*6, seed=42)
    summarize_results(res_example)
    save_results_csv(res_example, filename_prefix="example_graph")

    # 2) Random graph tests (12 nodes)
    print("\nRunning randomized tests (12 nodes)...")
    g12 = build_random_graph(n_nodes=12, edge_prob=0.35, dist_range=(1,15), res_range=(1,12), seed=42)
    res_rand = run_experiments(g12, trials=20, use_random_pairs=True,resource_limits=[30] * 20, seed=123)
    summarize_results(res_rand)
    save_results_csv(res_rand, filename_prefix="random12")

if __name__ == "__main__":
    main()
# Improved Dijkstra Algorithm for RCSPP Analysis

This project explores the **Resource-Constrained Shortest Path Problem (RCSPP)** by implementing an improved version of Dijkstra's algorithm.

### 🔍 Project Overview
[cite_start]We investigated the **Improved Resource-Constrained Dijkstra (IRCD)** algorithm, which incorporates three pruning heuristics based on **Lagrangian Relaxation** to reduce search complexity[cite: 563, 651]. 

### 🛠 Key Features (Assumptions 1-3)
The algorithm optimizes pathfinding by:
1. [cite_start]**Assumption 1:** Deleting all edges pointing to the start node[cite: 625, 661].
2. [cite_start]**Assumption 2:** Terminating the search as soon as the target node is reached[cite: 626, 664].
3. [cite_start]**Assumption 3:** Pruning edges from unvisited nodes to finalized nodes in each iteration[cite: 646, 676].

### 📊 Performance Insights
- [cite_start]**Theoretical Gain:** The improved algorithm aims to reduce edge checks and cycles by more than **32%**[cite: 563].
- **Language Analysis:** We compared the original C++ performance with our **Python implementation**. [cite_start]Our findings suggest that while pruning reduces cycles, Python's dynamic overhead (dictionaries/lists) can offset these gains in interpreted environments[cite: 43, 576].

### 💻 Tech Stack
- **Language:** Python 3.11+
- [cite_start]**Libraries:** `heapq`, `statistics`, `csv` [cite: 99, 107]
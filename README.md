# Minimum Vertex Cover Solver

This project solves the minimum vertex cover problem for a speed-focused graph-algorithms bounty. It finds the smallest set of vertices that touches every edge in an undirected graph.

## How to Run

```
python3 -P -s main.py
```

The program reads the single input file in `/input/` and writes the answer to `/output/<id>.out`, where `<id>` matches the input filename.

## Input/Output Format

**Input:** First line contains `n m` (vertices, edges). Following `m` lines each contain `u v` (1-indexed edge endpoints).

**Output:** First line: size of minimum vertex cover. Second line: space-separated list of vertices in the cover (any valid minimum cover accepted).

## Algorithm Outline

1. **Bitmask adjacency** — store neighbors as 64-bit integers for fast set operations.
2. **Connected-component decomposition** — solve each component independently and combine results.
3. **Branch-and-bound maximum independent set** — recursive search with greedy coloring upper bounds to prune aggressively.
4. **Vertex cover = n − MIS** — complement of a maximum independent set is a minimum vertex cover (Kőnig's theorem for bipartite, holds generally for this reduction).

The solver uses classic exact MIS techniques optimized for speed: vertex ordering by degree, greedy coloring for tight upper bounds, and bit-parallel branch reduction.
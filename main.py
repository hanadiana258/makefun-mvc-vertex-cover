#!/usr/bin/env python3
"""
Exact minimum vertex cover solver using branch-and-bound maximum clique on complement graph.
Uses Tomita-style search with greedy coloring bound.
"""

import os
import sys


def read_input_file(path: str):
    """Read and parse the input file."""
    with open(path, 'r') as f:
        data = f.read().strip().split()
    if not data:
        return []
    it = iter(data)
    T = int(next(it))
    graphs = []
    for _ in range(T):
        N = int(next(it))
        M = int(next(it))
        edges = []
        for _ in range(M):
            u = int(next(it))
            v = int(next(it))
            if u != v:
                edges.append((u, v))
        graphs.append((N, edges))
    return graphs


def build_adjacency(N: int, edges):
    """Build adjacency bitmasks, deduplicating edges."""
    adj = [0] * N
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def find_components(N: int, adj):
    """Find connected components using BFS on bitmasks."""
    visited = 0
    components = []
    for v in range(N):
        if not (visited >> v) & 1:
            comp_mask = 0
            queue = [v]
            visited |= 1 << v
            while queue:
                u = queue.pop()
                comp_mask |= 1 << u
                neighbors = adj[u] & ~visited
                while neighbors:
                    w = (neighbors & -neighbors).bit_length() - 1
                    visited |= 1 << w
                    queue.append(w)
                    neighbors &= neighbors - 1
            components.append(comp_mask)
    return components


def max_clique_complement(comp_mask: int, adj, N):
    """Maximum clique search on complement graph = maximum independent set on original.
    Uses Tomita-style branch-and-bound with greedy coloring."""
    # Build complement adjacency restricted to component
    comp_adj = [0] * N
    all_vertices_mask = (1 << N) - 1
    for v in range(N):
        if (comp_mask >> v) & 1:
            comp_adj[v] = (all_vertices_mask & ~adj[v] & ~(1 << v)) & comp_mask
    
    # Get vertices in component
    vertices = []
    m = comp_mask
    while m:
        v = (m & -m).bit_length() - 1
        vertices.append(v)
        m &= m - 1
    
    if not vertices:
        return 0
    if len(vertices) == 1:
        return 1
    
    # MCS ordering for initial vertex ordering (better for coloring)
    n = len(vertices)
    global_to_local = {v: i for i, v in enumerate(vertices)}
    local_adj = [0] * n
    for i, v in enumerate(vertices):
        mask = 0
        nbrs = comp_adj[v] & comp_mask
        while nbrs:
            w = (nbrs & -nbrs).bit_length() - 1
            mask |= 1 << global_to_local[w]
            nbrs &= nbrs - 1
        local_adj[i] = mask
    
    weight = [0] * n
    numbered = [False] * n
    order = [0] * n
    
    for k in range(n - 1, -1, -1):
        max_w = -1
        max_v = -1
        for i in range(n):
            if not numbered[i] and weight[i] > max_w:
                max_w = weight[i]
                max_v = i
        numbered[max_v] = True
        order[k] = max_v
        nbrs = local_adj[max_v]
        while nbrs:
            u = (nbrs & -nbrs).bit_length() - 1
            if not numbered[u]:
                weight[u] += 1
            nbrs &= nbrs - 1
    
    order = [vertices[order[i]] for i in range(n)]
    
    # Initial greedy coloring
    color = {}
    color_class_masks = []
    for v in order:
        for c, cmask in enumerate(color_class_masks):
            if (comp_adj[v] & cmask) == 0:
                color[v] = c
                color_class_masks[c] |= 1 << v
                break
        else:
            c = len(color_class_masks)
            color[v] = c
            color_class_masks.append(1 << v)
    
    # Sort by color descending (highest color first)
    # Use key function that avoids lambda overhead
    color_get = color.get
    order.sort(key=color_get, reverse=True)
    colors = [color[v] for v in order]
    
    best = 0
    
    def expand(R_size: int, P: list, colors: list):
        """Tomita-style expand.
        P: candidate vertices ordered by color descending (highest first)
        colors: color number for each vertex in P"""
        nonlocal best
        
        for i in range(len(P)):
            v = P[i]
            c = colors[i]
            
            # Pruning: R_size + c + 1 <= best
            if R_size + c + 1 <= best:
                return
            
            R_new_size = R_size + 1
            
            # New candidates: neighbors of v in complement among remaining P[i+1:]
            P_new = []
            comp_adj_v = comp_adj[v]
            for j in range(i + 1, len(P)):
                u = P[j]
                if (comp_adj_v >> u) & 1:
                    P_new.append(u)
            
            if not P_new:
                if R_new_size > best:
                    best = R_new_size
            else:
                # Recolor P_new - inline for speed
                color_new = {}
                color_class_masks_new = []
                for v2 in P_new:
                    for c2, cmask in enumerate(color_class_masks_new):
                        if (comp_adj[v2] & cmask) == 0:
                            color_new[v2] = c2
                            color_class_masks_new[c2] |= 1 << v2
                            break
                    else:
                        c2 = len(color_class_masks_new)
                        color_new[v2] = c2
                        color_class_masks_new.append(1 << v2)
                
                # Sort by color descending - use list comprehension for speed
                P_new.sort(key=color_new.get, reverse=True)
                colors_new = [color_new[v2] for v2 in P_new]
                expand(R_new_size, P_new, colors_new)
    
    expand(0, order, colors)
    return best


def solve_graph(N: int, edges):
    """Solve minimum vertex cover for one graph."""
    if N == 0:
        return 0
    adj = build_adjacency(N, edges)
    
    if all(a == 0 for a in adj):
        return 0
    
    components = find_components(N, adj)
    total_mis = 0
    for comp in components:
        total_mis += max_clique_complement(comp, adj, N)
    
    return N - total_mis


def main():
    input_dir = '/input'
    output_dir = '/output'
    
    files = os.listdir(input_dir)
    if not files:
        return
    input_file = files[0]
    input_path = os.path.join(input_dir, input_file)
    
    graphs = read_input_file(input_path)
    
    results = []
    for N, edges in graphs:
        results.append(str(solve_graph(N, edges)))
    
    os.makedirs(output_dir, exist_ok=True)
    base_name = os.path.splitext(input_file)[0]
    output_path = os.path.join(output_dir, base_name + '.out')
    
    with open(output_path, 'w') as f:
        f.write('\n'.join(results) + '\n')


if __name__ == '__main__':
    main()
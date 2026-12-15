# Phụ trách: Trần Huy Phúc
# Vai trò: Thuật toán Edmonds-Karp (BFS), Ford-Fulkerson (DFS) và tìm Min-Cut
import time
from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Set, Tuple
from src.models import FlowEdge, FlowNetwork


@dataclass
class SolverResult:
    algorithm: str
    max_flow: int
    elapsed_ms: float
    augmenting_steps: int
    edge_flows: Dict[str, int]
    reachable_from_source: Set[str]
    min_cut_edges: List[FlowEdge]


class MaxFlowSolver:
    """Bộ giải bài toán luồng cực đại & lát cắt tối thiểu cho mạng giao thông."""

    @staticmethod
    def solve_edmonds_karp(network: FlowNetwork) -> SolverResult:
        """Thuật toán Edmonds-Karp: dùng BFS tìm đường tăng luồng ít cạnh nhất O(V * E^2)."""
        network.reset_flows()
        start_time = time.perf_counter()
        max_flow = 0
        steps = 0

        while True:
            parent_edge: Dict[str, FlowEdge] = {}
            visited = {network.source}
            queue = deque([network.source])

            while queue and network.sink not in visited:
                u = queue.popleft()
                for edge in network.adj.get(u, []):
                    if edge.v not in visited and edge.residual_capacity > 0:
                        visited.add(edge.v)
                        parent_edge[edge.v] = edge
                        queue.append(edge.v)

            if network.sink not in visited:
                break

            delta = float("inf")
            curr = network.sink
            while curr != network.source:
                e = parent_edge[curr]
                delta = min(delta, e.residual_capacity)
                curr = e.u

            curr = network.sink
            while curr != network.source:
                e = parent_edge[curr]
                network.augment(e, int(delta))
                curr = e.u

            max_flow += int(delta)
            steps += 1

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        reachable, min_cut = MaxFlowSolver.find_min_cut(network)
        edge_flows = {e.edge_id: e.flow for e in network.forward_edges}

        return SolverResult(
            algorithm="Edmonds-Karp (BFS)",
            max_flow=max_flow,
            elapsed_ms=elapsed_ms,
            augmenting_steps=steps,
            edge_flows=edge_flows,
            reachable_from_source=reachable,
            min_cut_edges=min_cut,
        )

    @staticmethod
    def solve_ford_fulkerson_dfs(network: FlowNetwork) -> SolverResult:
        """Thuật toán Ford-Fulkerson kinh điển: dùng DFS tìm đường tăng luồng."""
        network.reset_flows()
        start_time = time.perf_counter()
        max_flow = 0
        steps = 0

        def dfs(u: str, pushed: int, visited: Set[str]) -> int:
            if u == network.sink:
                return pushed
            visited.add(u)
            for edge in network.adj.get(u, []):
                if edge.v not in visited and edge.residual_capacity > 0:
                    tr = dfs(edge.v, min(pushed, edge.residual_capacity), visited)
                    if tr > 0:
                        network.augment(edge, tr)
                        return tr
            return 0

        while True:
            visited: Set[str] = set()
            pushed = dfs(network.source, 10**9, visited)
            if pushed == 0:
                break
            max_flow += pushed
            steps += 1

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        reachable, min_cut = MaxFlowSolver.find_min_cut(network)
        edge_flows = {e.edge_id: e.flow for e in network.forward_edges}

        return SolverResult(
            algorithm="Ford-Fulkerson (DFS)",
            max_flow=max_flow,
            elapsed_ms=elapsed_ms,
            augmenting_steps=steps,
            edge_flows=edge_flows,
            reachable_from_source=reachable,
            min_cut_edges=min_cut,
        )

    @staticmethod
    def find_min_cut(network: FlowNetwork) -> Tuple[Set[str], List[FlowEdge]]:
        """Truy vết lát cắt tối thiểu (A, B) trên đồ thị thặng dư G_f sau khi đạt Max-Flow."""
        reachable = {network.source}
        queue = deque([network.source])
        while queue:
            u = queue.popleft()
            for edge in network.adj.get(u, []):
                if edge.v not in reachable and edge.residual_capacity > 0:
                    reachable.add(edge.v)
                    queue.append(edge.v)

        min_cut_edges = [
            e for e in network.forward_edges
            if e.u in reachable and e.v not in reachable
        ]
        return reachable, min_cut_edges
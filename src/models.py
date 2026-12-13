# Phụ trách: Lâm Nhật Khôi
# Vai trò: Cấu trúc đồ thị luồng (FlowEdge, FlowNetwork)
from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class FlowEdge:
    """Biểu diễn một cung có hướng trong mạng luồng G = (V, E) và cung ngược trong G_f."""
    edge_id: str
    u: str
    v: str
    capacity: int
    flow: int = 0
    rev_index: int = -1
    is_reverse: bool = False
    road_name: str = ""
    lane_type: str = ""
    description: str = ""

    @property
    def residual_capacity(self) -> int:
        """Sức chứa còn dư c_f(u, v) = c(u, v) - f(u, v)."""
        return self.capacity - self.flow


class FlowNetwork:
    """Cấu trúc dữ liệu mạng luồng hỗ trợ danh sách kề, cạnh ngược thặng dư và ma trận kề."""

    def __init__(self, source: str = "S", sink: str = "T"):
        self.source = source
        self.sink = sink
        self.adj: Dict[str, List[FlowEdge]] = {}
        self.forward_edges: List[FlowEdge] = []
        self._node_set = set()

    def add_node(self, node: str) -> None:
        if node not in self.adj:
            self.adj[node] = []
        self._node_set.add(node)

    @property
    def nodes(self) -> List[str]:
        others = sorted(n for n in self._node_set if n not in (self.source, self.sink))
        res = []
        if self.source in self._node_set:
            res.append(self.source)
        res.extend(others)
        if self.sink in self._node_set:
            res.append(self.sink)
        return res

    @property
    def num_vertices(self) -> int:
        return len(self._node_set)

    @property
    def num_edges(self) -> int:
        return len(self.forward_edges)

    def add_edge(
        self,
        edge_id: str,
        u: str,
        v: str,
        capacity: int,
        road_name: str = "",
        lane_type: str = "",
        description: str = ""
    ) -> None:
        """Thêm cung thuận (u -> v) với sức chứa c và cung ngược (v -> u) với sức chứa 0."""
        if capacity < 0:
            raise ValueError(f"Sức chứa cạnh {edge_id} không được âm: {capacity}")
        self.add_node(u)
        self.add_node(v)

        fwd_idx = len(self.adj[u])
        rev_idx = len(self.adj[v])

        fwd_edge = FlowEdge(
            edge_id=edge_id, u=u, v=v, capacity=capacity, flow=0,
            rev_index=rev_idx, is_reverse=False, road_name=road_name,
            lane_type=lane_type, description=description,
        )
        rev_edge = FlowEdge(
            edge_id=f"{edge_id}_REV", u=v, v=u, capacity=0, flow=0,
            rev_index=fwd_idx, is_reverse=True, road_name=road_name,
            lane_type="Reverse_residual", description=f"Cạnh ngược thặng dư của {edge_id}",
        )

        self.adj[u].append(fwd_edge)
        self.adj[v].append(rev_edge)
        self.forward_edges.append(fwd_edge)

    def augment(self, edge: FlowEdge, delta: int) -> None:
        """Cập nhật luồng thuận +delta và luồng ngược -delta trên mạng thặng dư."""
        edge.flow += delta
        rev_edge = self.adj[edge.v][edge.rev_index]
        rev_edge.flow -= delta

    def reset_flows(self) -> None:
        """Đặt lại toàn bộ lưu lượng f(e) = 0 trước khi chạy thuật toán mới."""
        for u in self.adj:
            for e in self.adj[u]:
                e.flow = 0

    def to_adjacency_matrix(self) -> tuple[List[str], List[List[int]]]:
        """Xuất ma trận kề |V| x |V| chứa sức chứa c(u, v) theo yêu cầu đề tài."""
        node_list = self.nodes
        idx_map = {name: i for i, name in enumerate(node_list)}
        n = len(node_list)
        matrix = [[0] * n for _ in range(n)]
        for e in self.forward_edges:
            matrix[idx_map[e.u]][idx_map[e.v]] += e.capacity
        return node_list, matrix

    def get_edge_by_id(self, edge_id: str) -> Optional[FlowEdge]:
        for e in self.forward_edges:
            if e.edge_id == edge_id:
                return e
        return None
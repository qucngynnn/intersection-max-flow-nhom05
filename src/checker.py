# Phụ trách: Nguyễn Tấn Quốc
# Vai trò: Kiểm tra bảo toàn luồng, Max-Flow = Min-Cut, phân tích điểm nghẽn di chuyển
from dataclasses import dataclass
from typing import List
from src.models import FlowNetwork
from src.solver import SolverResult


@dataclass
class VerificationReport:
    is_valid: bool
    capacity_ok: bool
    conservation_ok: bool
    max_flow_eq_min_cut: bool
    total_source_outflow: int
    total_sink_inflow: int
    min_cut_capacity: int
    errors: List[str]


class FlowChecker:
    """Bộ kiểm định toán học cho lời giải luồng cực đại trên mạng giao thông."""

    @staticmethod
    def verify(network: FlowNetwork, result: SolverResult) -> VerificationReport:
        errors: List[str] = []
        capacity_ok = True
        conservation_ok = True

        # 1. Kiểm tra ràng buộc sức chứa: 0 <= f(u, v) <= c(u, v)
        for edge in network.forward_edges:
            f = result.edge_flows.get(edge.edge_id, 0)
            if f < 0 or f > edge.capacity:
                capacity_ok = False
                errors.append(f"[Vi phạm sức chứa] {edge.edge_id}: f={f} ngoài [0, {edge.capacity}]")

        # 2. Kiểm tra định luật bảo toàn luồng tại mọi đỉnh trung gian v != S, T
        inflow = {n: 0 for n in network.nodes}
        outflow = {n: 0 for n in network.nodes}
        for edge in network.forward_edges:
            f = result.edge_flows.get(edge.edge_id, 0)
            outflow[edge.u] += f
            inflow[edge.v] += f

        for node in network.nodes:
            if node in (network.source, network.sink):
                continue
            if inflow[node] != outflow[node]:
                conservation_ok = False
                errors.append(f"[Vi phạm bảo toàn luồng] Đỉnh {node}: vào={inflow[node]} != ra={outflow[node]}")

        # 3. Kiểm tra luồng rời S == luồng vào T == Max-Flow
        source_out = outflow[network.source] - inflow[network.source]
        sink_in = inflow[network.sink] - outflow[network.sink]
        if source_out != result.max_flow or sink_in != result.max_flow:
            conservation_ok = False
            errors.append(f"[Sai lệch tổng luồng] S_out={source_out}, T_in={sink_in}, MaxFlow={result.max_flow}")

        # 4. Kiểm tra Định lý Ford-Fulkerson: Giá trị Max-Flow == Sức chứa Min-Cut
        min_cut_cap = sum(e.capacity for e in result.min_cut_edges)
        max_flow_eq_min_cut = (result.max_flow == min_cut_cap)
        if not max_flow_eq_min_cut:
            errors.append(f"[Sai lệch Min-Cut] Max-Flow ({result.max_flow}) != Min-Cut ({min_cut_cap})")

        is_valid = capacity_ok and conservation_ok and max_flow_eq_min_cut
        return VerificationReport(
            is_valid=is_valid,
            capacity_ok=capacity_ok,
            conservation_ok=conservation_ok,
            max_flow_eq_min_cut=max_flow_eq_min_cut,
            total_source_outflow=source_out,
            total_sink_inflow=sink_in,
            min_cut_capacity=min_cut_cap,
            errors=errors,
        )

    @staticmethod
    def cross_compare(bfs_res: SolverResult, dfs_res: SolverResult) -> bool:
        return bfs_res.max_flow == dfs_res.max_flow
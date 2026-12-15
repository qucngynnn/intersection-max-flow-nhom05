# Phụ trách: Nguyễn Tấn Quốc
# Vai trò: Chương trình chính chạy thử các kịch bản và xuất kết quả
import os
import pandas as pd
from src.datasets import (
    SCENARIO_LABELS,
    build_custom_expanded_scenario,
    build_network_from_scenario,
    get_peak_demand_stats,
    load_hang_xanh_dataframe,
)
from src.solver import MaxFlowSolver
from src.checker import FlowChecker


def main():
    os.makedirs("outputs", exist_ok=True)
    df_raw = load_hang_xanh_dataframe()
    peak_stats = get_peak_demand_stats()
    peak_demand = peak_stats["total_peak_demand"]

    # 1. Xuất ma trận kề 22x22 của mạng hiện trạng
    net_base = build_network_from_scenario("hien_trang")
    node_names, adj_matrix = net_base.to_adjacency_matrix()
    pd.DataFrame(adj_matrix, index=node_names, columns=node_names).to_csv(
        "outputs/ma_tran_ke_22x22_hien_trang.csv", encoding="utf-8-sig"
    )

    # 2. Chạy đối chiếu thuật toán & kiểm định trên các kịch bản
    scenarios = [
        ("hien_trang", SCENARIO_LABELS["hien_trang"], build_network_from_scenario("hien_trang")),
        ("cai_tao_1", SCENARIO_LABELS["cai_tao_1"], build_network_from_scenario("cai_tao_1")),
        ("cai_tao_2", SCENARIO_LABELS["cai_tao_2"], build_network_from_scenario("cai_tao_2")),
        ("mo_rong_song", "Kịch bản 3: Mở rộng sóng (+300 xe/h làn thẳng)", build_custom_expanded_scenario("cai_tao_2", 300)),
    ]

    summary_rows = []
    base_max_flow = None

    for key, label, net in scenarios:
        res_bfs = MaxFlowSolver.solve_edmonds_karp(net)
        res_dfs = MaxFlowSolver.solve_ford_fulkerson_dfs(net)
        report_bfs = FlowChecker.verify(net, res_bfs)
        cross_ok = FlowChecker.cross_compare(res_bfs, res_dfs)

        if base_max_flow is None:
            base_max_flow = res_bfs.max_flow

        improve_pct = ((res_bfs.max_flow - base_max_flow) / base_max_flow) * 100.0
        total_input_cap = sum(e.capacity for e in net.forward_edges if e.u == "S")
        demand_pct = (res_bfs.max_flow / peak_demand * 100.0) if peak_demand > 0 else 0.0
        unmet_gap = max(0, peak_demand - res_bfs.max_flow)
        if unmet_gap == 0:
            demand_verdict = "Đáp ứng 100% nhu cầu cao điểm"
        elif demand_pct >= 95.0:
            demand_verdict = f"Gần đạt ngưỡng (còn ứ đọng {unmet_gap:,} xe/h)"
        else:
            demand_verdict = f"Không đủ đáp ứng (ùn tắc {unmet_gap:,} xe/h)"

        bottleneck_str = ", ".join(f"{e.edge_id}({e.u}->{e.v}:{e.capacity})" for e in res_bfs.min_cut_edges)

        print(f"\n--- {label} ---")
        print(f"  • Edmonds-Karp (BFS) : Max-Flow = {res_bfs.max_flow:,} xe/giờ | Bước lặp = {res_bfs.augmenting_steps} | {res_bfs.elapsed_ms:.3f} ms")
        print(f"  • Ford-Fulkerson(DFS): Max-Flow = {res_dfs.max_flow:,} xe/giờ | Bước lặp = {res_dfs.augmenting_steps} | {res_dfs.elapsed_ms:.3f} ms")
        print(f"  • Đối chiếu cao điểm : {res_bfs.max_flow:,} / {peak_demand:,} xe/giờ ({demand_pct:.2f}%) -> {demand_verdict}")
        print(f"  • Checker            : Hợp lệ={report_bfs.is_valid} | Bảo toàn={report_bfs.conservation_ok} | MaxFlow==MinCut={report_bfs.max_flow_eq_min_cut} | BFS==DFS={cross_ok}")
        print(f"  • Lát cắt tối thiểu  : {bottleneck_str}")

        summary_rows.append({
            "Kịch bản": label,
            "Số đỉnh / cạnh": f"{net.num_vertices} / {net.num_edges}",
            "Tổng sức chứa đầu vào (xe/giờ)": total_input_cap,
            "Nhu cầu giờ cao điểm (xe/giờ)": peak_demand,
            "Luồng cực đại BFS (xe/giờ)": res_bfs.max_flow,
            "Luồng cực đại DFS (xe/giờ)": res_dfs.max_flow,
            "Tỷ lệ đáp ứng cao điểm (%)": round(demand_pct, 2),
            "Số xe ứ đọng (xe/giờ)": unmet_gap,
            "Kết luận đáp ứng": demand_verdict,
            "Bước lặp BFS": res_bfs.augmenting_steps,
            "Bước lặp DFS": res_dfs.augmenting_steps,
            "Thời gian BFS (ms)": round(res_bfs.elapsed_ms, 4),
            "Thời gian DFS (ms)": round(res_dfs.elapsed_ms, 4),
            "Cải thiện (%)": f"+{improve_pct:.2f}%" if improve_pct > 0 else "0.00%",
            "Lát cắt tối thiểu": bottleneck_str,
        })

        if key in ("hien_trang", "cai_tao_2"):
            df_detail = df_raw[["ma_canh", "dinh_dau", "dinh_cuoi", "tuyen_duong_thuc_te", "loai_lan"]].copy()
            df_detail["suc_chua_xe_gio"] = [net.get_edge_by_id(m).capacity for m in df_detail["ma_canh"]]
            df_detail["luong_thuc_te_xe_gio"] = [res_bfs.edge_flows[m] for m in df_detail["ma_canh"]]
            df_detail["ty_le_tai_%"] = (df_detail["luong_thuc_te_xe_gio"] / df_detail["suc_chua_xe_gio"] * 100).round(1)
            df_detail["thuoc_min_cut"] = df_detail["ma_canh"].isin({e.edge_id for e in res_bfs.min_cut_edges})
            df_detail.to_csv(f"outputs/chi_tiet_luong_{key}.csv", index=False, encoding="utf-8-sig")

    pd.DataFrame(summary_rows).to_csv("outputs/bang_tong_hop_ket_qua.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main()
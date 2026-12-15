# Phụ trách: Võ Tường Thuật
import os
import pandas as pd
from src.models import FlowNetwork

DEFAULT_CSV_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "data",
    "du_lieu_nga_tu_hang_xanh_22dinh_44canh.csv"
)

SCENARIO_COLUMNS = {
    "hien_trang": "suc_chua_hien_trang_xe_gio",
    "cai_tao_1": "suc_chua_cai_tao_1_xe_gio",
    "cai_tao_2": "suc_chua_cai_tao_2_xe_gio",
}

SCENARIO_LABELS = {
    "hien_trang": "Kịch bản 0: Hiện trạng giờ cao điểm",
    "cai_tao_1": "Kịch bản 1: Mở rộng 4 cửa thoát (E41-E44)",
    "cai_tao_2": "Kịch bản 2: Mở rộng cửa thoát + Tăng pha đèn rẽ trái",
}


def load_hang_xanh_dataframe(csv_path: str = DEFAULT_CSV_PATH) -> pd.DataFrame:
    """Đọc dữ liệu 22 đỉnh - 44 cạnh Ngã tư Hàng Xanh (đơn vị chuẩn hóa: xe/giờ)."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Không tìm thấy tệp dữ liệu CSV tại: {csv_path}")
    return pd.read_csv(csv_path, encoding="utf-8-sig")


def get_peak_demand_stats(csv_path: str = DEFAULT_CSV_PATH) -> dict:
    """Tổng hợp nhu cầu lưu lượng giờ cao điểm theo từng cửa vào và toàn nút giao."""
    df = load_hang_xanh_dataframe(csv_path)
    by_edge = {}
    if "luu_luong_cao_diem_xe_gio" in df.columns:
        for _, row in df.iterrows():
            val = row["luu_luong_cao_diem_xe_gio"]
            if pd.notna(val) and float(val) > 0:
                by_edge[str(row["ma_canh"]).strip()] = int(val)
    return {
        "total_peak_demand": sum(by_edge.values()),
        "by_edge": by_edge,
    }


def build_network_from_scenario(
    scenario_key: str = "hien_trang",
    csv_path: str = DEFAULT_CSV_PATH
) -> FlowNetwork:
    """Khởi tạo đối tượng FlowNetwork từ kịch bản được chọn trong CSV."""
    if scenario_key not in SCENARIO_COLUMNS:
        raise ValueError(f"Kịch bản không hợp lệ: {scenario_key}")

    df = load_hang_xanh_dataframe(csv_path)
    cap_col = SCENARIO_COLUMNS[scenario_key]
    network = FlowNetwork(source="S", sink="T")

    for _, row in df.iterrows():
        network.add_edge(
            edge_id=str(row["ma_canh"]).strip(),
            u=str(row["dinh_dau"]).strip(),
            v=str(row["dinh_cuoi"]).strip(),
            capacity=int(row[cap_col]),
            road_name=str(row["tuyen_duong_thuc_te"]).strip(),
            lane_type=str(row["loai_lan"]).strip(),
            description=str(row["mo_ta_chi_tiet"]).strip(),
        )
    return network


def build_custom_expanded_scenario(
    base_scenario: str = "cai_tao_2",
    extra_lane_boost: int = 300,
    csv_path: str = DEFAULT_CSV_PATH
) -> FlowNetwork:
    """Bản mở rộng sóng: mô phỏng mở thêm làn phụ tại các tuyến đi thẳng chính."""
    network = build_network_from_scenario(base_scenario, csv_path)
    main_through_edges = {"E06", "E09", "E12", "E15", "E19", "E25", "E31", "E37"}
    for edge in network.forward_edges:
        if edge.edge_id in main_through_edges:
            edge.capacity += extra_lane_boost
    return network
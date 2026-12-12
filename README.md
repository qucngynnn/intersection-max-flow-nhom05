# Đề tài 12: Tính lưu lượng phương tiện tối đa có thể thông qua một nút giao nhiều làn trong giờ cao điểm

- **Trường / Viện:** Trường Đại học Giao thông Vận tải TP.HCM (UTH) — Viện Công nghệ Thông tin và Điện, Điện tử
- **Học phần:** Cấu trúc rời rạc (Luồng cực đại trên mạng — Ford-Fulkerson / Edmonds-Karp & Lát cắt tối thiểu Min-Cut)
- **Giảng viên hướng dẫn:** Bùi Trọng Hiếu
- **Nhóm thực hiện:** **Nhóm 5** (Lâm Nhật Khôi, Trần Huy Phúc, Nguyễn Tấn Quốc, Võ Tường Thuật)
- **GitHub Repository:** [https://github.com/qucngynnn/intersection-max-flow-nhom05](https://github.com/qucngynnn/intersection-max-flow-nhom05)

---

## 1. Cấu trúc dự án

```text
Intersection_Project/
├── src/                    # 4 module mã nguồn lõi (OOP)
│   ├── __init__.py
│   ├── models.py           # (Khôi)  Cấu trúc đồ thị luồng: đỉnh, cạnh có hướng, sức chứa, cạnh ngược
│   ├── solver.py           # (Phúc)  Thuật toán Edmonds-Karp (BFS), Ford-Fulkerson (DFS) và tìm Min-Cut
│   ├── datasets.py         # (Thuật) Dữ liệu ví dụ, nút giao >= 15 đỉnh, >= 20 cạnh và kịch bản cải tạo
│   └── checker.py          # (Quốc)  Kiểm tra bảo toàn luồng, Max-Flow = Min-Cut, điểm nghẽn di chuyển
├── tests/
│   └── test_all.py         # (Quốc)  Unit test kiểm chứng tự động (chạy trên Python 3.10+ chuẩn)
├── data/                   # Dữ liệu JSON / CSV của các kịch bản nút giao
├── output/                 # Biểu đồ và kết quả thực nghiệm
├── main.py                 # (Quốc)  Chương trình chính chạy mô phỏng & so sánh kịch bản
├── requirements.txt        # Thư viện tuỳ chọn (lõi chạy trực tiếp trên Python chuẩn)
├── .gitignore
└── README.md
```

---

## 2. Phân công thành viên & Quy trình Git

| Thành viên | File phụ trách | Nhánh làm việc (`branch`) | Nhiệm vụ chính |
| :--- | :--- | :--- | :--- |
| **Lâm Nhật Khôi** | `src/models.py` | `feat/models` | Thiết kế cấu trúc đồ thị luồng (`FlowEdge`, `FlowNetwork`), hỗ trợ cạnh ngược (residual). |
| **Trần Huy Phúc** | `src/solver.py` | `feat/solver` | Cài đặt Edmonds-Karp (BFS), Ford-Fulkerson (DFS) để so sánh, và truy vết lát cắt tối thiểu (Min-Cut). |
| **Võ Tường Thuật** | `src/datasets.py` | `feat/dataset` | Thiết kế mạng nút giao 4 nhánh ($\ge 15$ đỉnh, $\ge 20$ cạnh, nguồn ảo $S$, đích ảo $T$) và kịch bản mở rộng làn. |
| **Nguyễn Tấn Quốc** | `src/checker.py`, `main.py`, `tests/test_all.py` | `feat/checker` | Kiểm tra đúng/sai đầu–cuối (bảo toàn luồng, Max-Flow = Min-Cut, đối chiếu chéo) và ráp chương trình. |

### Quy trình làm việc cho thành viên
```bash
# 1. Clone repo về máy (lần đầu)
git clone https://github.com/qucngynnn/intersection-max-flow-nhom05.git
cd intersection-max-flow-nhom05

# 2. Tạo nhánh riêng theo bảng trên (ví dụ Thuật)
git checkout -b feat/dataset

# 3. Code xong phần mình -> commit và push lên nhánh riêng
git add .
git commit -m "feat(dataset): ..."
git push -u origin feat/dataset

# 4. Khi có cập nhật mới trên main -> pull về nhánh mình
git pull origin main
```

---

## 3. Lệnh chạy dự kiến (sau khi hoàn thiện code)

```bash
python tests/test_all.py      # Chạy unit test kiểm chứng tự động
python main.py                # Chạy phân tích hiện trạng & kịch bản cải tạo nút giao
```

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
├── data/
│   └── du_lieu_nga_tu_hang_xanh_22dinh_44canh.csv  # Dữ liệu Ngã tư Hàng Xanh (22 đỉnh, 44 cạnh, giờ cao điểm 8.350 xe/h)
├── outputs/                                       # Kết quả CSV xuất từ main.py
│   ├── bang_tong_hop_ket_qua.csv                  # Tổng hợp 4 kịch bản (Max-Flow, BFS/DFS, đáp ứng cao điểm, Min-Cut)
│   ├── chi_tiet_luong_hien_trang.csv              # Lưu lượng & tải chi tiết 44 cạnh ở KB0
│   ├── chi_tiet_luong_cai_tao_2.csv               # Lưu lượng & tải chi tiết 44 cạnh ở KB2
│   └── ma_tran_ke_22x22_hien_trang.csv            # Ma trận kề trọng số 22 × 22 của hiện trạng
├── src/                                           # 4 module mã nguồn lõi (OOP)
│   ├── __init__.py
│   ├── models.py                                  # (Khôi)  Cấu trúc đồ thị luồng: đỉnh, cạnh có hướng, cạnh ngược residual
│   ├── solver.py                                  # (Phúc)  Edmonds-Karp (BFS), Ford-Fulkerson (DFS) và tìm Min-Cut
│   ├── datasets.py                                # (Thuật) Đọc CSV, dựng mạng 22 đỉnh / 44 cạnh và 4 kịch bản cải tạo
│   └── checker.py                                 # (Quốc)  Kiểm tra bảo toàn luồng, Max-Flow = Min-Cut, đối chiếu chéo
├── tests/
│   └── test_all.py                                # (Quốc)  Unit test kiểm chứng tự động (unittest)
├── giao_dien_truc_quan.html                       # Giao diện web thuyết trình & mô phỏng BFS/DFS trực quan (mở trực tiếp)
├── main.py                                        # (Quốc)  Chương trình chính chạy 4 kịch bản, kiểm định & xuất CSV
├── requirements.txt                               # Thư viện Python cần thiết (pandas; tuỳ chọn networkx)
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

## 3. Hướng dẫn chạy & thuyết trình

```bash
pip install -r requirements.txt      # Cài pandas (nếu máy chưa có)
python -m unittest discover -s tests -v   # Chạy unit test kiểm chứng tự động (4/4 test)
python main.py                            # Chạy phân tích 4 kịch bản & xuất CSV vào outputs/
```

- **Mở giao diện thuyết trình:** Mở trực tiếp file `giao_dien_truc_quan.html` bằng trình duyệt (Chrome / Edge), không cần chạy backend server.
- **4 kịch bản thực nghiệm chính:**
  - `KB0` (Hiện trạng): `5.500 / 8.350 xe/h` (`65,87%`), nghẽn tại 4 cửa thoát `E41–E44`.
  - `KB1` (Mở rộng 4 cửa thoát): `8.050 xe/h` (`+46,36%`), điểm nghẽn di chuyển vào 12 cạnh (`10` cung nội bộ + `E43, E44`).
  - `KB2` (+ Tăng pha đèn rẽ trái): `8.050 xe/h`, rút ngắn bước lặp BFS (`27 → 24`).
  - `KB3` (Mở rộng sóng `+300 xe/h` làn đi thẳng): `8.100 xe/h` (`97,01%` cao điểm), Min-Cut quay lại `E41–E44`.

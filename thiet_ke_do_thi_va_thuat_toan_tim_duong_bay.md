# Thiết kế Cấu trúc Dữ liệu & Thuật toán Tìm Đường Bay (DSA)

Tài liệu tổng hợp giải pháp biểu diễn đồ thị mạng lưới sân bay có hướng và lựa chọn thuật toán tìm đường đi tối ưu theo từng tiêu chí cho dự án đặt vé máy bay (tự cài đặt cấu trúc dữ liệu, không dùng thư viện có sẵn).

---

## 1. Lựa chọn Cấu trúc Dữ liệu Biểu diễn Đồ thị

Với bài toán mạng lưới sân bay có hướng và tự cài đặt DSA không dùng thư viện, cấu trúc phù hợp nhất là **Danh sách kề tự cài bằng danh sách liên kết (Linked Adjacency List)** — cụ thể là mảng/danh sách các sân bay, mỗi sân bay trỏ tới một danh sách liên kết đơn chứa các chuyến bay khởi hành từ sân bay đó.

### Lý do nên chọn Linked Adjacency List
* **Tiết kiệm bộ nhớ cho đồ thị thưa:** Mạng sân bay thực tế thường thưa (không phải sân bay nào cũng có đường bay thẳng tới mọi sân bay khác), do đó danh sách kề tốn ít bộ nhớ hơn ma trận kề $O(V^2)$.
* **Xử lý đa cạnh (Multi-edges) tự nhiên:** Giữa hai sân bay $A \rightarrow B$ thường có nhiều chuyến bay hoặc nhiều hãng khác nhau (khác giá vé, khác thời gian bay). Danh sách liên kết lưu trữ nhiều cạnh cùng cặp đỉnh dễ dàng mà không bị ghi đè dữ liệu.
* **Cấu trúc Node chuyến bay đề xuất:** Mỗi node cạnh có hướng lưu các trường:
  * `to_airport_id`: chỉ số sân bay đến.
  * `flight_id`: mã chuyến bay.
  * `cost`: chi phí chuyến bay ($\ge 0$).
  * `duration`: thời gian bay ($\ge 0$).
  * `next`: con trỏ trỏ tới chuyến bay tiếp theo có cùng sân bay xuất phát.

### So sánh với các phương án biểu diễn khác
* **Mảng/Vector động tự cài:** Phù hợp nếu muốn duyệt dữ liệu thân thiện với bộ nhớ đệm (cache-friendly) hoặc truy cập nhanh danh sách cạnh kề mà không cần quản lý nhiều thao tác cấp phát động (`malloc`/`new`).
* **Ma trận kề (Adjacency Matrix):** Chỉ nên dùng khi số lượng sân bay rất nhỏ (ví dụ $< 50$) cho mục đích thử nghiệm cơ bản; nếu có nhiều chuyến bay giữa cùng một cặp $A \rightarrow B$, ma trận kề mặc định sẽ bị ghi đè trừ khi thiết kế thêm cấu trúc phụ tại mỗi ô.

---

## 2. Khi nào sử dụng Dijkstra, BFS và DFS?

| Tiêu chí cần tối ưu | Thuật toán nên dùng | Lý do & Lưu ý khi tự cài đặt DSA |
| :--- | :--- | :--- |
| **Tổng chi phí chuyến bay** | **Dijkstra** | Trọng số cạnh là `cost` ($\ge 0$). Cần tự cài **Min-Heap (Binary Heap)** để lấy đỉnh có tổng chi phí nhỏ nhất tại mỗi bước. |
| **Tổng thời gian bay** | **Dijkstra** | Trọng số cạnh là `duration` ($\ge 0$). Khi chỉ tính tổng thời gian bay trên không (chưa tính thời gian chờ nối chuyến), thuật toán hoạt động giống hệt tiêu chí chi phí. |
| **Số chặng bay** | **BFS** | Mỗi chuyến bay tương đương trọng số bằng `1` (đồ thị không trọng số theo số chặng). Cần tự cài **Queue** (dùng mảng vòng hoặc danh sách liên kết). |
| **Không tối ưu trọng số** | **DFS** | **Không dùng** để tìm đường tối ưu cho 3 tiêu chí trên vì DFS không đảm bảo đường đi ngắn nhất. Chỉ phù hợp để kiểm tra tính liên thông (có đường bay từ $A \rightarrow B$ hay không) hoặc liệt kê các hành trình (cần mảng `visited` / quay lui, dễ bùng nổ nhánh nếu đồ thị có chu trình). |

---

## 3. Mẹo Kiến trúc cho Dự án Đặt Vé (Không dùng thư viện)

* **Ánh xạ mã sân bay (IATA) sang chỉ số mảng (`0..V-1`):** Tự cài bảng băm (**Hash Table**) hoặc bảng tra cứu để chuyển đổi mã sân bay (ví dụ: `HAN`, `SGN`, `DAD`) sang chỉ số đỉnh nguyên giúp truy xuất nhanh.
* **Tái sử dụng một hàm Dijkstra cho cả hai tiêu chí:** Truyền thêm tham số chế độ (`mode` là `COST` hoặc `DURATION`) hoặc con trỏ hàm lấy trọng số cạnh để tránh viết lặp lại cùng một logic tìm đường.
* **Lưu vết để truy xuất hành trình chi tiết:** Sử dụng hai mảng `parent_airport[v]` (sân bay trước đó) và `parent_flight[v]` (mã/con trỏ chuyến bay được chọn) để truy ngược từ sân bay đích $B$ về sân bay xuất phát $A$.

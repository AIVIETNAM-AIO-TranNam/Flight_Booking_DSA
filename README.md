# Flight Booking DSA

Ứng dụng đặt vé máy bay chạy trên terminal, viết bằng Python và tập trung minh họa các cấu trúc dữ liệu cùng thuật toán tự cài đặt. Chức năng chính gồm đăng ký/đăng nhập, tra cứu tuyến bay, đặt vé một chiều hoặc khứ hồi, quản lý lịch sử và hủy vé.

## Chạy chương trình

Từ thư mục gốc:

```powershell
python main.py
```

Chạy luồng demo đặt vé:

```powershell
python main.py --demo
```

Các chức năng dùng thư viện chuẩn Python. Dữ liệu đầu vào và lịch sử được lưu trong các file CSV ở `data/`.

## Cấu trúc dự án

```text
.
├── main.py                         # Entry point và giao diện terminal
├── src/
│   ├── models.py                   # Các cấu trúc dữ liệu
│   ├── user_manager.py             # Tài khoản và xác thực
│   ├── flight_manager.py           # Sân bay, chuyến bay và tìm kiếm
│   ├── airport_network.py          # Đồ thị và thuật toán tìm tuyến
│   ├── booking_engine.py           # Hàng đợi đặt vé và waitlist
│   ├── payment_module.py           # Thanh toán mô phỏng và mã vé
│   └── history_module.py           # Lịch sử và hủy vé
├── data/
│   ├── users.csv
│   ├── airports.csv
│   ├── flights.csv
│   ├── bookings.csv
│   ├── airlines.csv
│   └── benchmark/                  # Dữ liệu, kết quả và biểu đồ benchmark
├── tests/                          # Unit tests
├── pipeline_update.drawio          # Sơ đồ pipeline hệ thống
├── user_flow.drawio                # Sơ đồ luồng người dùng
└── test.ipynb                      # Thí nghiệm hiệu năng các DSA
```

## Kiến trúc và luồng xử lý

`main.py` khởi tạo các module, nạp dữ liệu CSV vào bộ nhớ, dựng mạng sân bay rồi điều phối đăng ký, đăng nhập và menu người dùng. Các module nghiệp vụ nhận dữ liệu/cấu trúc từ nhau thay vì chứa toàn bộ logic trong giao diện terminal.

| Module | Trách nhiệm | Hàm tiêu biểu |
|---|---|---|
| `UserManagerModule` | Đọc tài khoản, đăng ký và xác thực | `load_users_from_file`, `register_user`, `authenticate_user` |
| `FlightManagementModule` | Nạp sân bay/chuyến bay, gợi ý mã sân bay, tìm kiếm và quản lý ghế | `load_airports_from_file`, `load_flights_from_file`, `suggest_airports`, `search_flights`, `search_round_trip`, `book_seat_by_class`, `release_seat_by_class` |
| `AirportNetworkModule` | Lưu mạng bay có hướng và tìm tuyến | `build`, `add_flight`, `remove_flight`, `find_route` |
| `BookingEngineModule` | Kiểm tra ghế, xác nhận yêu cầu, điều phối FIFO và waitlist ưu tiên | `find_shortages`, `confirm_booking`, `select_ticket`, `process_booking_queue`, `add_to_waitlist`, `promote_from_waitlist` |
| `PaymentAndTicketModule` | Mô phỏng thanh toán và cấp mã vé | `process_payment`, `generate_ticket_code` |
| `HistoryAndManagementModule` | Lưu/xem lịch sử và hủy vé | `add_booking_to_history`, `view_user_bookings`, `cancel_ticket` |

Sau khi đăng nhập, menu người dùng có các lựa chọn: tìm tuyến; xem lựa chọn khứ hồi; đặt tuyến một chiều; đặt vé khứ hồi; xem vé đã đặt; hủy vé; đăng xuất. Khi hủy vé thành công, ghế được trả lại và waitlist được kiểm tra để gửi thông báo cho yêu cầu được đề xuất tiếp theo.

Sơ đồ chi tiết: [pipeline_update.drawio](./pipeline_update.drawio) và [user_flow.drawio](./user_flow.drawio).

### Dữ liệu trong bộ nhớ

- `UserManagerModule`: `users_table` ánh xạ username tới password và role; `current_user` lưu phiên đăng nhập.
- `FlightManagementModule`: `flights_list` lưu các chuyến; `flights_map` tra cứu theo `flight_id`; `airport_ids` đổi mã sân bay sang ID; `airports_map` tra tên; `airport_trie` gợi ý mã theo tiền tố.
- `BookingEngineModule`: `booking_queue` giữ các yêu cầu FIFO; `waitlist_pq` sắp xếp yêu cầu theo hạng vé.
- `HistoryAndManagementModule`: `history_list` lưu lịch sử; `tickets_map` tra cứu vé theo mã.
- Một chuyến bay gồm `flight_id`, `origin_id`, `destination_id`, `flight_time`, `price`, `available_seats`, `total_seats` và `seat_classes`. Mỗi hạng vé lưu số ghế còn lại và giá.

## Cấu trúc dữ liệu

Các cấu trúc được cài đặt trong `src/models.py`:

- **Singly linked list**: lưu danh sách chuyến bay, lịch sử và danh sách kề; hỗ trợ thêm cuối và lấy đầu.
- **SinglyLinkedListWithoutTail**: biến thể benchmark không lưu con trỏ cuối, dùng để đo chi phí thêm cuối khi phải duyệt danh sách.
- **Doubly linked list**: danh sách liên kết hai chiều, có thể thêm cuối và lấy đầu.
- **HashTable**: ánh xạ khóa-giá trị bằng chaining; hỗ trợ tra cứu, thêm, xóa và resize.
- **Queue (FIFO)**: xử lý yêu cầu đặt vé và hỗ trợ BFS.
- **PriorityQueue (max-heap)**: ưu tiên các yêu cầu waitlist theo điểm ưu tiên.
- **MinHeap**: hàng đợi ưu tiên dùng trong Dijkstra.
- **Trie**: gợi ý mã sân bay theo tiền tố.

## Mô hình đồ thị và thuật toán tìm tuyến

Mạng bay là **đồ thị có hướng**: mỗi chuyến bay từ sân bay `A` đến `B` tạo cạnh `A -> B`; chiều ngược lại chỉ tồn tại nếu có chuyến bay riêng. `AirportNetworkModule` dùng danh sách kề: mỗi sân bay giữ danh sách các chuyến bay đi ra. Cách biểu diễn này phù hợp với đồ thị thưa và cho phép nhiều chuyến bay song song giữa cùng hai sân bay.

Danh sách kề cần bộ nhớ tỷ lệ với số đỉnh và cạnh (`O(V+E)`), trong khi ma trận kề cần `O(V²)` ô và khó biểu diễn nhiều chuyến bay giữa cùng một cặp sân bay nếu không bổ sung cấu trúc phụ. Mã sân bay IATA được ánh xạ sang `airport_id` nguyên trước khi truy cập danh sách kề.

`find_route(origin_id, destination_id, criterion)` chọn thuật toán theo tiêu chí:

| Tiêu chí | Thuật toán | Ý nghĩa |
|---|---|---|
| `cost` | Dijkstra + MinHeap | Tối thiểu tổng giá; trọng số phải không âm |
| `duration` | Dijkstra + MinHeap | Tối thiểu tổng thời gian bay; trọng số phải không âm |
| `segments` | BFS + Queue | Tối thiểu số chuyến/chặng, không phụ thuộc giá |

DFS không được dùng để tối ưu chi phí, thời gian hay số chặng vì nó không đảm bảo đường ngắn nhất. Nó chỉ phù hợp để kiểm tra khả năng tới đích hoặc tìm một đường bất kỳ. Kết quả đường đi được truy vết bằng các mảng cha lưu sân bay trước đó và chuyến bay tương ứng.

Dijkstra dùng chung cho chi phí và thời gian bằng cách chọn trường trọng số tương ứng. `parent_airport` và `parent_flight` lưu lại cạnh được chọn để dựng lại thứ tự chuyến bay từ đích về điểm xuất phát.

## Dữ liệu

- `airports.csv`: `airport_code`, `airport_name`, `airport_id`.
- `flights.csv`: mã chuyến bay, sân bay đi/đến, thời gian, giá và thông tin ghế.
- `users.csv`: tài khoản người dùng và vai trò.
- `bookings.csv`: các vé đã ghi nhận trong lịch sử.

Các module nạp CSV vào cấu trúc trong bộ nhớ khi khởi tạo. Những thay đổi nghiệp vụ phù hợp được ghi lại vào file CSV tương ứng.

## Kiểm thử và benchmark

Chạy unit tests:

```powershell
python -m unittest discover -s tests -v
```

`test.ipynb` tạo dữ liệu benchmark tổng hợp và so sánh các cấu trúc/thuật toán. Các kết quả nằm trong `data/benchmark/`; benchmark không thay thế kiểm thử chức năng trên dữ liệu nghiệp vụ.

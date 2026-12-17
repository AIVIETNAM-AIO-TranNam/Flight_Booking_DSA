# 15/11:
    Nam: đã tạo baseline cấu trúc file/thư mục dự án và một số hàm cơ bản
# 18/11:
    Nam: đề xuất ý tưởng giải quyết tình huống đổi chuyển bay với các tình huống sau:
        - 1, Do khách hành muốn đổi chuyến:
            + 1.1, Nếu yêu cầu đổi chuyến bay trước thời gian quy định (Ví dụ: Tối thiểu 12h trước thời gian chuyến bay khởi hành (cần viết hàm tính khoảng thời gian giữa 2 thời điểm (giờ - ngày - tháng - năm))):
                ++Mất phí đổi cố định (Change Fee): Tùy thuộc vào hạng vé bạn đã mua. (có 4 loại vé: promotional < economy < flexible < business)
                ++Bù thêm phần chênh lệch giá vé (Fare Difference):
	                • Nếu chuyến bay mới có giá cao hơn vé cũ, phải trả thêm phần tiền chênh lệch này.
	                • Nếu chuyến bay mới rẻ hơn, hãng hàng không sẽ không hoàn lại số tiền thừa cho bạn.
            + 1.2, Yêu cầu đổi chuyến trong khoảng thời gian cận giờ bay (Ví dụ: Dưới 12 tiếng trước giờ khởi hành)
                ++Phí đổi cận giờ (Last-minute Change Fee): Thường cao hơn đáng kể (hoặc tính theo tỷ lệ phần trăm cao hơn) so với đổi trước 12h, phụ thuộc vào từng hạng vé (promotional, economy, flexible, business).
                ++Bù chênh lệch giá vé (Fare Difference): Vẫn áp dụng nguyên tắc:
                    Chuyến mới cao hơn: Khách trả thêm tiền chênh lệch.
                    Chuyến mới rẻ hơn: Không hoàn lại tiền thừa.

            + 1.3, đổi chuyến sau khi chuyến bay đã khởi hành (No-show / Đổi vé quá giờ)
                ++Hạng vé promotional & economy: Vé bị tính là No-show, không hỗ trợ đổi và mất toàn bộ giá trị vé.
                ++Hạng vé flexible & business: Cho phép đổi sang chuyến bay tiếp theo trong ngày với phí phạt No-show cố định (thường là mức phí cao nhất) + tiền chênh lệch giá vé (nếu có).
        - 2, Do hãng hàng không đổi chuyến bay vì sự cố (...):
            + Đổi sang chuyến bay mới miễn phí (chuyến bay kế tiếp) (nếu khách hàng ACCEPT)
            + Được hoàn tiền toàn bộ vé: Nếu giờ bay mới không phù hợp với kế hoạch cá nhân (REFUSE)
            + Bảo lưu giá trị vé (KEEP FOR FUTURE)
# 19/11:
    Nam: đề xuất build 1 module về quản lí và liên kết các sân bay trong nước và quốc tế (giả sử mỗi nước có 1 sân bay). Để giải quyết 1 số tình huống sau: (ƯU TIÊN GIẢI QUYẾT)
        - Khách hàng muốn bay nhiều chuyến nối nhau vì ko có chuyến bay trực tiếp từ sân bay A đến C nên phải từ A->B rồi B->C(quá cảnh) => liên kết hệ thống các sân bay để có thể đặt vé B->C (in advance) từ sân bay A (giảm thời gian chờ)
        - Hãng hàng không thông báo đổi địa điểm hạ cánh TRƯỚC GIỜ BAY (vì lý do thời tiết xấu, an toàn do dọa đánh bom hoặc hệ thống quản lí máy bay ở sân bay muốn đến ban đầu đang bị quá tải, ko đủ không gian cho các máy bay khác đến trong thời gian dự kiến sắp tới)
# 25/11: 
    Nam: 
    - sửa hàm check số lượng ghế còn trống của 1 chuyến bay. Nếu còn chỗ trống thì mới tạo vé
    Bảo:
    - thêm phân loại số lượng ghế theo 4 mức vé đối với từng chuyến bay
    - thêm chuyến bay 2 chiều (cả đi lẫn về)
    Trọng: 
    - thêm số lượng vé đặt cho từng chuyến bay mà user lựa chọn
    Dương:
    - thêm phần đăng nhập lại cho user khi họ đăng nhập thông tin về username hoặc password sai

# 28/11:
    Hoàng Gia Bảo:
        - Cập nhật src/flight_manager.py:
            + Dùng HashTable ánh xạ mã sân bay viết tắt sang tên đầy đủ từ data/airports.csv.
            + Phân loại số lượng ghế trống và giá vé thành 4 mức (promotional, economy, flexible, business) trên từng chuyến bay.
            + Thêm hàm tìm kiếm chuyến bay 2 chiều (search_round_trip) có lọc điều kiện giờ bay về khi đặt khứ hồi trong ngày và hàm trừ ghế theo hạng vé (book_seat_by_class).
        - Cập nhật src/booking_engine.py:
            + Bổ sung tham số hạng vé (ticket_class) và loại chuyến (trip_type) khi đặt ghế.
            + Thêm hàm đặt vé khứ hồi 2 chiều (select_round_trip) đẩy đồng thời cả 2 chặng đi/về vào hàng đợi Queue.
            + Liên kết điểm ưu tiên theo 4 hạng vé (10/20/30/40) vào PriorityQueue cho danh sách chờ.
        - Cập nhật main.py:
            + Hiển thị chi tiết số ghế, giá của 4 mức vé và tên đầy đủ sân bay khi tra cứu.
            + Bổ sung menu tìm kiếm và đặt vé 2 chiều (áp dụng ưu đãi giảm 5% tổng giá vé khứ hồi và xuất 2 mã vé riêng).

# 30/11:
    Dương:
        - Cập nhật src/history_module.py:
            +Thêm hàm cancel_ticket (Để hủy vé đã đặt)
            +Thêm hàm is_seat_taken (Để kiểm tra xem số ghế trên 1 chuyến bay đã có người đặt chưa, nếu đã có người đặt, sẽ không cho người khác đặt ghế đó nữa)
            +Thêm hàm save_to_file : Dùng để ghi dữ liệu đặt vé
            +Thêm hàm load_from_file : Dùng để đọc dữ liệu đặt vé 
        -Cập nhật src/flight_manager.py:
            +Thêm hàm release_seat_by_class: Hoàn lại ghế trống đã đc hủy vào trong kho
        -Cập nhật main.py:
            +Đã thêm lựa chọn Try again nếu đăng nhập tk mk sai
            +Thêm lựa chọn hủy vé
        Tóm lại: Đã thêm tính năng hủy vé, không cho phép đặt vé(cùng chuyến, cùng số ghế )(2 tk khác nhau không thể đặt cùng 1 vé cùng 1 chuyến cùng 1 chỗ ngồi).

# 12/12:
    Hoàng Gia Bảo:
        - Cập nhật src/history_module.py:
            + Sửa lỗi I/O đọc lặp file trong add_booking_to_history, chuyển sang ghi nối tiếp (append) xuống data/bookings.csv.
            + Bổ sung kiểm tra độ dài chuỗi tách trong is_seat_taken để tránh IndexError.
        - Cập nhật src/booking_engine.py:
            + Tối ưu PriorityQueue Max-Heap phân cấp 4 hạng ghế (Business 40 -> Promotional 10) kết hợp khóa thứ tự FIFO (-_waitlist_seq) tránh lỗi so sánh dict khi đồng hạng.
            + Bổ sung hàm promote_from_waitlist(flight_id) để tự động lấy hành khách ưu tiên cao nhất khi có ghế trống.
        - Cập nhật src/user_manager.py:
            + Tối ưu HashTable với capacity=1009, chuẩn hóa input và hỗ trợ đọc users.csv linh hoạt (>= 3 cột).
# 15/12:
    Nam: 
    - find the shortest(ít chặng nhất)/cheapest route: DFS, BFS, dijkstra
    • Phát triển Mô-đun Đồ thị có hướng (Danh sách kề) & Thuật toán A*/Dijkstra cho nối chuyến:
        + thay đổi features (trong file flights.csv)(cần thay đổi các phần liên quan ở các file khác nữa): 
            ++ bỏ thời gian khởi hành, thời gian đến => thay bằng thời gian bay bao lâu?
        + sử dụng thuật toán dijkstra, bfs cho 3 tình huống (tối ưu về thời gian / chi phí / số chặng bay (theo lựa chọn của khách hàng))
    • Bổ sung CTDL Dual-Stack hỗ trợ Hoàn tác (Undo/Redo).
   ## ==> ko thêm các hàm và tính năng liên quan đến CTDL này (đơn giản hóa bài toán)

# YÊU CẦU CỦA THẦY:
- BÁO CÁO: 
    + Tính toán độ phức tạp thời gian 
    + Có phần thử nghiệm, vẽ đồ thị phân tích độ phức tạp thời gian đối với các lần chạy
- SlIDE:
    + Ít chữ, nhiều hình ảnh thể hiện quá trình thử nghiệm, làm việc thật
    + Các biểu đồ thể hiện cấu trúc, kiến trúc dự án


        promo = int(total_avail * 0.2)
        econ = int(total_avail * 0.4)
        flex = int(total_avail * 0.25)
        biz = total_avail - (promo + econ + flex)

        CLASSES = ("promotional", "economy", "flexible", "business")
   
# các việc cần phải làm (17/12 - 19/12) (thứ 5 - thứ 7)
   1, chạy test để đo độ phức tạp thời gian thực nghiệm (phải nhờ AI tạo thêm các file dữ liệu với nhiều dữ liệu hơn (tăng theo cấp 10, 100 so với hiện tại) (có lẽ nên test trên file .ipynb thay vì .py) & vẽ architecture, user flow  
   2, viết report (dùng latex)
   3, chuẩn bị slide
   4, photo final report
# chủ nhật (20/12): review lại và luyện tập thuyết trình cả nhóm (qua gg meet)

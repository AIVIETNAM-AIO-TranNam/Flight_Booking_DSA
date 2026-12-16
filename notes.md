# MỘT VÀI QUY TẮC:
folder dự án được share để mn cùng làm việc (colab), mọi thay đổi của 1 thành viên trên folder chung đều sẽ được update trên working area của các thành viên khác. 
Vì vậy nên mình thống nhất một số rule sau:

## 1, khi nào muốn sửa/thêm 1 hàm nào đó thì trước hết viết ở dạng comment đã nhé (thêm tên người sửa ở trước nữa) ---> sau khi thảo luận với các thành viên khác (peer review) thì mới sửa trực tiếp vào code
## 2, file 'discuss.md' để note những phần điều chỉnh mà mỗi thành viên đã làm (để các thành viên khác tiện theo dõi):
    ví dụ cú pháp:
        15/11:
            Nam: đã thêm phần điều chỉnh hàm .../file... (ở dạng comment)
## 3, Thảo luận về pipeline dự án (architecture): mn tạo 1 file drawio mới và thiết kế lại kiến trúc dự án mình nếu mn muốn có đề xuất khác / điều chỉnh nhé

# YÊU CẦU CỦA THẦY:
- BÁO CÁO: 
    + Tính toán độ phức tạp thời gian 
    + Có phần thử nghiệm, vẽ đồ thị phân tích độ phức tạp thời gian đối với các lần chạy
- SlIDE:
    + Ít chữ, nhiều hình ảnh thể hiện quá trình thử nghiệm, làm việc thật
    + Các biểu đồ thể hiện cấu trúc, kiến trúc dự án

# Nam: xây dựng "đồ thị có hướng" mạng lưới các sân bay (Như trong Toán rời rạc) => phục vụ việc đặt vé máy bay nhiều chặng, chuyến bay 2 chiều (khứ hồi):
    - dựa vào chi phí bay từ sân bay A đến B và từ B đến A trong thực tế --> normalize chi phí đó về những số nguyên nhỏ để đặt làm trọng số từng cung 


        promo = int(total_avail * 0.2)
        econ = int(total_avail * 0.4)
        flex = int(total_avail * 0.25)
        biz = total_avail - (promo + econ + flex)

        CLASSES = ("promotional", "economy", "flexible", "business")
        1, 2, 1, 3 
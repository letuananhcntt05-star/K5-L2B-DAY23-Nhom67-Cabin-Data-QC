# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603320
- **Họ và tên:** Nguyễn Thế Tùng
- **Nhóm:** Nhóm 67 · K5 L2B
- **GitHub:** entity-solo

## Phần việc và bằng chứng

- Thực hiện TODO-6, TODO-7 và OMS nâng cao trong `src/kiem_cabin.py`: kiểm tra mặt nạ dây an toàn, pose 17 điểm, ghế theo hông, thuộc tính dây và ghế trẻ em.
- Chạy lô luyện `CAB-L01` với phần code của mình: precision bắt buộc 95,2%, recall 76,9% (20/26); điểm script bắt buộc 33/40. Kết quả này là của nhánh riêng trước khi tích hợp phần các thành viên khác.
- Chạy lô `CAB-B01`, lưu cờ vào `ket-qua/report_CAB-B01.csv`; đối chiếu các cờ OMS với annotation và ảnh. Kiểm thử tự động: `python -m pytest tests -q`, 8/8 đạt.
- Bảng mã tham chiếu: `docs/ma-quy-tac.md`. Các cờ là câu hỏi để kiểm tra, không tự động khẳng định nhãn sai.

## Điều rút ra

Cờ `ghe_tre_khong_tre` không đủ để kết luận thiếu nhãn: ghế trẻ em có thể thực sự trống. Cần mở ảnh đối chiếu trước khi sửa; chẳng hạn ảnh 10 có ghế trống, còn ảnh 36 cần kiểm tra bổ sung nhãn trẻ.

Quy tắc tự động có thể bỏ lọt lỗi: kiểm tra thiếu mặt nạ dây dựa trên nhãn và các điều kiện về pose, không thay thế việc quan sát ảnh. Ngoài ra, box person chỉ bao vùng nhìn thấy trong ảnh 29 cần được đối chiếu với guideline box trước khi kết luận; `UNCERTAIN_SCOPE` chỉ giải quyết câu hỏi về phạm vi pose.

# Báo cáo cá nhân · Day 23

- MSSV: 2A202604035
- Họ và tên: Nguyễn Huy Thiên Hòa (GitHub: HoaNguyen1903)
- Tên nhóm: Nhóm 67 (K5 · L2B)

## Phần việc và bằng chứng

- Hoàn thiện **TODO-4** (`todo4_dms_ear`), **TODO-5** (`todo5_bai3_cau_truc`) và phần tuỳ chọn **(+) vị trí Bài 3** (`tuychon_bai3_vi_tri`) trong `src/kiem_cabin.py`:
  - `todo4_dms_ear`: tính EAR riêng cho `mattrai` (14–21) và `matphai` (22–29), lấy ngưỡng 45% trung vị EAR ở các frame `eye=open` của chính từng clip, gắn cờ đoạn ≥ 5 frame (`ear_vs_nhan`).
  - `todo5_bai3_cau_truc`: kiểm tra `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai` theo ảnh và gộp đoạn bằng `gop_frame()`.
  - `tuychon_bai3_vi_tri`: kiểm tra `diem_ngoai_hop`, `nhay_diem` (> 10% bề rộng mặt), `thu_tu_doc` (mức thấp).
- Kiểm tra biểu đồ EAR clip đeo kính `cab_9002` trong lô luyện (`python src/xem.py ear luyen/CAB-L01 cab_9002`) để xác nhận ngưỡng theo từng clip không cờ nhầm cả clip.

## Điều rút ra

- Người đeo kính có EAR lúc mở thấp hơn người bình thường; nếu dùng một ngưỡng cứng chung (như 0,2) sẽ cờ nhầm hàng loạt clip đeo kính. Việc hiệu chỉnh ngưỡng theo trung vị `eye=open` của từng clip giúp tách đúng các ca mắt nhắm thật hoặc điểm landmark sai (`ear_vs_nhan`).
- Khi `ear_vs_nhan` chỉ tụt ở một bên mắt trên người đeo kính, cần mở biểu đồ/ảnh kiểm tra xem do loá kính làm lệch điểm Bài 3 hay do nhãn `eye` sai trước khi sửa.

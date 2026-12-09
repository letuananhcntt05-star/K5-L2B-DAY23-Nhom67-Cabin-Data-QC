# Báo cáo cá nhân · Day 23

- MSSV: 2A202604036
- Họ và tên: Nguyen Minh Duc (GitHub: nmduc2504)
- Tên nhóm: Nhóm 67 (K5 · L2B)

## Phần việc và bằng chứng

- **TODO-3 (`todo3_dms_su_kien_vs_frame` trong `src/kiem_cabin.py`)**:
  - `gia_tri_khong_hop_le`: kiểm tra từng cột `eye`, `mouth`, `head`, `gaze` ngoài tập `GIA_TRI` (kể cả ô trống), gộp frame liền nhau bằng `gop_frame()`. Trên `lo/CAB-B01`, bắt được `cab_1004` đoạn `300-304` cột `gaze` bỏ trống.
  - `chong_lan`: kiểm tra hai sự kiện cùng loại có khoảng `[start, end]` giao nhau (`t >= s`). Trên `lo/CAB-B01`, bắt được `cab_1007` đoạn `156-185` (`eyes_closed` dòng 9 `150-185` chồng dòng 10 `156-194`).
  - `su_kien_vs_frame`: bỏ qua sự kiện đã sai ở bước cơ bản (`end < start` hoặc ngắn hơn `SO_FRAME_TOI_THIEU`); kiểm tra `eyes_closed` có frame `eye=open` (`cab_9004` `142-159`; `cab_1004` `92-109`, `cab_1007` `189-194`) và `yawn`/`phone` có < 1/2 frame khớp (`cab_9001` `156-213`; `cab_1001` `286-348`).
  - `frame_thieu_su_kien`: dùng `runs()` tìm đoạn liên tục `eye=closed` ≥ 16, `mouth=yawn` ≥ 30, `gaze=phone` ≥ 30 frame không có sự kiện cùng loại phủ ≥ 1/2 (`cab_9001` `56-113`, `cab_9002` `80-123`; `cab_1001` `226-288`, `cab_1003` `230-277`).
- **Phần cộng (`tuychon_dms_mar_kich_ban` trong `src/kiem_cabin.py`)**:
  - `mar_vs_nhan`: tính `mar()` từ môi trong (42/46, 44/48); cờ đoạn ≥ 10 frame có `MAR >= 0.55` nhưng `mouth != yawn` (`cab_1008` `125-175`).
  - `lech_kich_ban`: so sánh số lượng sự kiện từng loại với `su_kien_ky_vong` trong `kich_ban.csv` theo `scenario` từ `manifest.csv` (`cab_1003`, `cab_1005`, `cab_1007`).
- **Kết quả chấm thử trên `luyen/CAB-L01`** (`python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv`):
  - Trước TODO-3: 25 cờ, precision bắt buộc 94,1%, recall bắt buộc 61,5% (16/26).
  - Sau TODO-3 + (+) MAR/kịch bản: 31 cờ, precision bắt buộc **95,0%**, recall bắt buộc **73,1% (19/26)**, điểm script bắt buộc **33/40** (đạt 100% các lỗi TODO-3: `ngap_lech` 1/1, `nham_khong_su_kien` 1/1, `nhan_mat_sai` 1/1, 0 cờ nhầm mới).
- **Mở ảnh xác nhận trên `lo/CAB-B01`** bằng `python src/xem.py dms lo/CAB-B01 <clip> <frame>` (đã xem 7 frame: `cab_1001` f250 & f310, `cab_1003` f250, `cab_1004` f100 & f302, `cab_1007` f191, `cab_1008` f140 — gửi chi tiết cho `ptt07042005`).

## Điều rút ra

- **Cờ `mar_vs_nhan` trên `cab_1008` (`125-175`)**: script báo `MAR >= 0.55` liên tục 51 frame nhưng nhãn `mouth` lại là `talk`/`closed`. Khi mở `xem_cab_1008_f140.png`, miệng mở tròn lớn tương tự các ca `yawn` thật (`cab_1001` f250, MAR ~0,95–1,09), khác hẳn ca `talk` thật ở `cab_1005` (MAR 0,03–0,30). Đây là lỗi sót nhãn ngáp (`ngap_bo_sot`), cần sửa `mouth=yawn` và bổ sung sự kiện `yawn`, dù kịch bản `DMS-08` ban đầu chỉ kỳ vọng `phone=2`.
- **Tránh cờ chồng lên lỗi cơ bản**: ở `cab_9004` (`48-53`) và `cab_1005` (`141-146`), sự kiện `eyes_closed` dài 6 frame là một lần chớp mắt bình thường bị gán nhầm thành sự kiện (`su_kien_qua_ngan`), bên trong vẫn có frame `eye=open` thật. Nếu `su_kien_vs_frame` không bỏ qua các sự kiện đã vi phạm độ dài tối thiểu (`< SO_FRAME_TOI_THIEU`) thì sẽ sinh cờ nhầm; tương tự, `frame_thieu_su_kien` chuẩn hóa `(min, max)` cho sự kiện đảo đầu (`end < start`) để không báo trùng với `end_nho_hon_start`.

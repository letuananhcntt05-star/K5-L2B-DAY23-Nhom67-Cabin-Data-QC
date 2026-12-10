# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Lê Tuấn Anh (2A202604064, nhóm trưởng Nhóm 67)   Ngày: 2026-12-10   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Report: `ket-qua/report_CAB-B01.csv`, sinh bằng `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` ở commit cuối trên fork. Tổng **71 cờ**, trong đó 49 cờ mức cao.
Trên lô luyện CAB-L01 (`python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv`), phần bắt buộc đạt **precision 100%, recall 100% (26/26)**. Phần nâng cao đạt recall 5/5, precision 45,5%.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest (300 clip thật, 54 synthetic), 56 phiếu đồng ý, 354 dòng chia_tap, 110 người, ma trận phụ kiện × ánh sáng | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame, 11 sự kiện, 143.695 dòng điểm Bài 3 | 25 | 13 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn, 1.632 dòng pose | 17 | 10 |
| **Tổng** | | **71** | **49** |

Chi tiết theo quy tắc:
- Hồ sơ:
  - `phieu_khong_hop_le` 14 cờ: C021 đã rút, C045 bị tick sẵn, C026 thiếu tick `rut_lai`.
  - `thieu_phieu` 2, `phieu_sai_nguoi` 1.
  - `synth_trong_test` 3, `ro_ri_nguoi` 1, `o_thieu` 3.
  - Danh tính nâng cao 5 cờ: tên thật 2, toạ độ GPS 2, biển số 1.
- DMS:
  - Sự kiện: `end_nho_hon_start` 1, `su_kien_qua_ngan` 1, `su_kien_vs_frame` 3, `frame_thieu_su_kien` 2, `chong_lan` 1, `gia_tri_khong_hop_le` 1.
  - EAR: `ear_vs_nhan` 2.
  - Bài 3: `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai`, mỗi loại 1 cờ.
  - Nâng cao: `lech_kich_ban` 3, `mar_vs_nhan` 1, `nhay_diem` 4, `diem_ngoai_hop` 1, `thu_tu_doc` 1.
- OMS:
  - Bài 1: `trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh`, mỗi loại 1 cờ.
  - Bài 2: `thieu_mat_na`, `mat_na_trung`, `mat_na_phu_tay`, mỗi loại 1 cờ.
  - Bài 4: `thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr`, mỗi loại 1 cờ.
  - Nâng cao: `seat_theo_hong` 1, `belt_khong_can_cu` 1, `ghe_tre_lech` 1, `ghe_tre_khong_tre` 4.

## 2. Người xem gì
- **Đã mở ảnh, video hoặc bảng cho 37 issue** (`ket-qua/issue_list.csv`). Các issue này phủ 56/71 cờ: toàn bộ 17 cờ OMS, 10 cờ DMS và cả 29 cờ hồ sơ, vì một số issue hồ sơ gộp nhiều file của cùng một phiếu.
- **Cách chọn mẫu:**
  - Mở **toàn bộ 17 cờ OMS**, gồm cả 10 cờ mức cao. Lý do: OMS chỉ có 40 ảnh nên mở hết không tốn nhiều công.
  - DMS: mở ít nhất 1 cờ cho mỗi loại quy tắc bắt buộc. Thêm 2 ca nâng cao: `thu_tu_doc`, `mar_vs_nhan`.
  - Hồ sơ: soát bảng theo khoá dòng cho mỗi loại quy tắc.
- **Kết quả:** trong 37 issue đã mở có **33 lỗi thật và 4 ca hợp lệ**, nên precision ước lượng là **≈ 89%**. 4 ca hợp lệ là:
  - I-015, I-016, I-025: ghế trẻ em trống. Quy tắc `ghe_tre_khong_tre` mức thấp được thiết kế để người kiểm mở ảnh xem.
  - I-036: `thu_tu_doc` khi tài xế ngẩng đầu trước camera táp-lô.

  Tất cả cờ bắt buộc đã mở đều là lỗi thật.
- **Mẫu kiểm tay ngoài cờ:**
  - OMS: mở 5 ảnh không bị cờ (oms 1, 6, 14, 25, 35), gồm ghế trẻ có trẻ, trẻ ngồi không ghế trẻ, ảnh chỉ có đồ vật. Không thấy lỗi.
  - DMS: cả 8 clip đều có cờ, nên kiểm tay theo đoạn frame không bị cờ trong các clip đã mở. Không thấy lỗi mới.
  - Ước lượng lỗi lọt thấp với các loại lỗi script kiểm được. Mẫu nhỏ (5/23 ảnh OMS không bị cờ) nên chưa kết luận chắc.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được:**
  - Box hoặc polygon lỏng, lệch vài pixel.
  - Mặt nạ dây vẽ thiếu một đoạn nhưng vẫn có `part=diagonal`.
  - Nhãn `head`/`gaze` sai nhưng vẫn nằm trong `GIA_TRI`.
  - Người hoặc trẻ bị bỏ sót hoàn toàn khi không có child_seat làm mốc.
  - Điểm Bài 3 lệch ít hơn 10% bề rộng mặt.
  - Phiếu đồng ý giả mạo nhưng đủ tick.
  - Tên thật viết theo kiểu ngoài danh sách họ phổ biến.
- **Quy tắc còn báo nhầm nhiều:**
  - `ghe_tre_khong_tre`: 3/4 cờ là ghế trống. Đây là quy tắc mức thấp, giữ lại để người kiểm mở ảnh vì nó đã bắt được I-014 (thiếu nhãn trẻ thật).
  - `nhay_diem`: 4 cờ, chủ yếu ở biên đoạn có lỗi khác. Định nâng ngưỡng và bỏ frame giáp đoạn `dao_trai_phai`.
  - `thu_tu_doc`: báo nhầm khi tài xế ngẩng đầu. Định bỏ qua frame `head=up`.
- **Lỗi nhầm đã sửa:** checker danh tính cơ bản cờ nhầm ca "GPS tắt" (`cab_2019.mp4`). Nhóm đã thay nó bằng `tuychon_danh_tinh_nang_cao`. Kết quả trên lô luyện: precision bắt buộc tăng từ 96,3% lên 100%, recall giữ nguyên.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định: HOLD.** Chưa gửi khách. Phần hồ sơ có lỗi pháp lý chặn Release. Phần nhãn DMS/OMS trả về **Rework**.
- **Lý do (dẫn mã issue):**
  - Phiếu đồng ý:
    - I-030: P021 đã rút đồng ý nhưng còn 5 clip, phải xoá.
    - I-029: 2 clip thật không có phiếu.
    - I-031: C045 tick sẵn, C026 thiếu tick, tổng 9 clip.
    - I-032: phiếu sai người.
  - Lộ danh tính:
    - I-026: tên thật trong tên file.
    - I-027: toạ độ GPS.
    - I-028: biển số xe.
  - Chia tập:
    - I-033: synthetic nằm trong tập test.
    - I-034: rò rỉ người P002 giữa train và test.
  - Ma trận phủ: I-035, ô `khau_trang × nang_gat` có 0/10 clip thật.
  - Nhãn sai (lỗi thật):
    - OMS: I-001 → I-014.
    - DMS: I-017 → I-024 và I-037.
- **Việc phải xong trước khi gửi khách:**
  1. Data Ops xoá toàn bộ dữ liệu của P021 và ghi log. Tạm giữ clip của P035, P039, P045, P026 cho tới khi có phiếu hợp lệ. Sửa phiếu sai người của P002.
  2. Đổi tên file chứa tên thật. Xoá toạ độ và biển số khỏi `ghi_chu`.
  3. Chuyển `syn_0001`–`syn_0003` ra khỏi test. Gom 6 clip của P002 về cùng một tập. Lập kế hoạch thu bù 15 clip cho 3 ô ma trận thiếu.
  4. Annotator OMS/DMS sửa các issue `loi_that` theo cột `viec_can_lam`.
  5. Chạy lại `kiem_cabin.py` trên lô đã sửa. Chỉ Release khi không còn cờ mức cao chưa xử lý.

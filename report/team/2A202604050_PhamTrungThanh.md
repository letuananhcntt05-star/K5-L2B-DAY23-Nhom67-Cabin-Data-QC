# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202604050
- **Họ và tên:** Phạm Trung Thành (`ptt07042005`)
- **Tên nhóm:** Nhóm 67 (K5 · L2B)

## Phần việc và bằng chứng

1. **Quy tắc nâng cao `(+) Danh tính nâng cao` (`src/kiem_cabin.py`):**
   - Triển khai hàm `tuychon_danh_tinh_nang_cao(L)` với 3 mã quy tắc chuẩn trong `docs/ma-quy-tac.md`: `danh_tinh_ten_nang_cao`, `danh_tinh_gps_nang_cao`, `danh_tinh_bien_so`.
   - Bắt đủ **5/5 lỗi rò rỉ danh tính** trong `lo/CAB-B01/hoso/manifest.csv` gồm tên viết thường (`tran.thi.binh_dms03.mp4`), tên `Ho_Ten` (`Nguyen_Van_An_ngap.mp4`), toạ độ GPS trần không có chữ GPS (`cab_2078.mp4`), toạ độ kèm chữ GPS (`cab_2252.mp4`) và biển số xe (`cab_2276.mp4` · `30A-512.34`); đồng thời **không cờ nhầm** ca bẫy `cab_2019.mp4` (`ghi_chu="GPS tắt khi thu"`).
   - Trên lô luyện `luyen/CAB-L01`: bắt đủ 2/2 lỗi danh tính (`Le_Thi_Hoa_dms02.mp4`, `cab_2006.mp4`) và 0 cờ nhầm `cab_2019.mp4` (`GPS tắt`).

2. **Quy tắc nhờ trợ lý AI viết (`ket-qua/prompt_ai.md`):**
   - Xây dựng prompt đủ 4 phần (dữ liệu vào giả danh hoá, quy tắc chép từ guideline, định dạng đầu ra 7 cột, ràng buộc thư viện chuẩn và bảo mật không dán ảnh/video).
   - Kiểm chứng "thử trước khi tin" đạt **5/5 cờ** ở bộ 5 ca sai cố ý và **0/5 cờ** ở bộ 5 ca đúng đối chứng; ghi rõ 4 chỗ đã chỉnh sửa so với code AI sinh ban đầu và giới hạn của quy tắc.

3. **Xác nhận cờ và lập danh sách issue (`ket-qua/issue_list.csv` & `ket-qua/issue/`):**
   - Xác nhận **35 cờ** trên lô chấm `lo/CAB-B01` (`I-001` đến `I-035`: **16 OMS**, **8 DMS**, **11 Hồ sơ**), gồm **toàn bộ 12/12 cờ OMS mức `cao`** (Bài 1, Bài 2 mặt nạ dây, Bài 4 pose), phân biệt rõ **32 `loi_that`** và **3 `hop_le`** (`I-015`, `I-016` ghế trẻ em trống hợp lệ; `I-025` ghi chú `"GPS tắt khi thu"`).
   - Dùng `src/xem.py` mở trực quan và lưu **24 ảnh cắt bằng chứng** trong `ket-qua/issue/` cho toàn bộ các ca OMS/DMS, ghi rõ bảng · khoá dòng · cột cho toàn bộ các ca Hồ sơ.

4. **Kiểm chéo OMS (`entity-solo`):**
   - Đối chiếu quy ước hình học camera trần (`so_do_ghe.json`, S1 và S3 bên phải ảnh), quy tắc pose L = số lẻ = trái ảnh, và đảm bảo mọi cờ OMS mức `cao` từ TODO-6/TODO-7 đều khớp 1-1 với `ket-qua/issue_list.csv`.

## Điều rút ra

- **Cờ cần kiểm tay ("cờ đúng nhưng sửa khác chỗ"):** Qua việc mở ảnh xác nhận từng cờ trên `lo/CAB-B01`, tôi thấy rất rõ nguyên tắc **"báo cáo là câu hỏi, không phải kết luận"**:
  - Ở **OMS ảnh 33 (`I-007`, `ann=219`)**, máy gắn cờ `thieu_mat_na` (S5 `belt=fastened` nhưng không có mặt nạ dây chéo). Khi mở ảnh `I-007_oms_33_belt_che_nguc.png`, ngực và hai vai người ngồi S5 bị vật đen che hoàn toàn nên không nhìn thấy dây; cách xử lý đúng là **sửa `belt` từ `fastened` về `unknown`**, tuyệt đối không vẽ bịa mặt nạ dây.
  - Tương tự ở **OMS ảnh 38 (`I-008`, `ann=246`)**, máy gắn `thieu_mat_na` do người ngồi ghế S3 nghiêng đầu sang S4 và bị gán nhầm `seat=S4` trong khi mặt nạ `#247/#248` đã có sẵn ở S3 → xử lý đúng là **sửa `seat` về `S3`** theo vị trí hông.
  - Ở **DMS `cab_1003` (`I-020`, frame 154–171)**, máy gắn cờ `ear_vs_nhan` ở mắt trái; mở frame 160 thấy hai mắt vẫn mở rõ, chỉ có đốm loá kính bên trái làm sụp 8 điểm Bài 3 `mattrai` (14–21) → phải **giữ nguyên `eye=open` và đặt lại điểm Bài 3**, hoàn toàn khác với `cab_1004` (`I-021`) nhắm mắt thật cần sửa `eye=closed`.
- **Lỗi script có thể bỏ lọt và hướng xử lý:** Quy tắc regex trên metadata hồ sơ không thể phát hiện danh tính/biển số/màn hình GPS hiển thị trực tiếp trong khung hình video/ảnh hoặc tên viết liền không dấu phân tách nằm ngoài danh sách họ phổ biến. Do đó ngoài script tự động, cần lấy mẫu kiểm tay ngẫu nhiên trên các mục **không bị máy gắn cờ** (ước lượng lỗi bỏ lọt cho Ô 4) và kết hợp kiểm duyệt hình ảnh/OCR trước khi chuyển trạng thái lô sang `Release`.

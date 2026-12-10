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
   - Xác nhận **37 cờ** trên lô chấm `lo/CAB-B01` (`I-001` đến `I-037`: **16 OMS**, **10 DMS**, **11 Hồ sơ**), gồm **toàn bộ 10/10 cờ OMS mức `cao`** trong report tích hợp của nhóm (Bài 1, Bài 2 mặt nạ dây, Bài 4 pose) và mẫu các cờ mức `tb`/`thap`, phân biệt rõ **33 `loi_that`** và **4 `hop_le`** (`I-015`, `I-016` ghế trẻ em trống hợp lệ; `I-025` ghi chú `"GPS tắt khi thu"`; `I-036` mặt ngửa nhìn trần với camera táp-lô hợp lệ).
   - Dùng `src/xem.py` mở trực quan và lưu **26 ảnh cắt bằng chứng** trong `ket-qua/issue/` cho toàn bộ các ca OMS/DMS, ghi rõ bảng · khoá dòng · cột cho toàn bộ các ca Hồ sơ; đối chiếu khớp 100% `phan`, `doi_tuong`, `vi_tri` và `quy_tac_script` với bản tích hợp đầy đủ 5 thành viên (TODO-1..7 + 4 nhóm nâng cao).

4. **Kiểm chéo OMS (`entity-solo` — PR #2):**
   - Kiểm chéo toàn bộ code TODO-6, TODO-7 và OMS nâng cao trên nhánh `entity-solo/todo6-7-oms`: bắt đủ 4/4 lỗi OMS bắt buộc + 3/3 lỗi OMS điểm cộng trên `CAB-L01`, không cờ nhầm bẫy khoanh tay/trẻ em/`UNCERTAIN_SCOPE`, đọc đúng `so_do_ghe.json`, và đồng bộ khớp 1-1 mọi cờ OMS (`I-007` `belt_khong_can_cu`, `I-008` `seat_theo_hong`, `I-013` `ann=107`).

## Điều rút ra

- **Cờ cần kiểm tay (phân biệt lỗi thật, hợp lệ và sửa đúng chỗ):** Qua việc mở ảnh xác nhận từng cờ trên `lo/CAB-B01`, tôi thấy rất rõ nguyên tắc **"báo cáo là câu hỏi, không phải kết luận"**:
  - Ở **OMS ảnh 33 (`I-007`, `ann=219`, `belt_khong_can_cu`)**, ngực và hai vai người ngồi S5 bị vật đen che hoàn toàn nên không có căn cứ gán `belt=fastened` → xử lý đúng là **sửa `belt` về `unknown`** (tuyệt đối không vẽ bịa mặt nạ dây).
  - Ở **OMS ảnh 38 (`I-008`, `ann=246`, `seat_theo_hong`)**, người ngồi ghế S3 nghiêng đầu sang S4 khiến box bị gán nhầm `seat=S4` trong khi hông và mặt nạ dây `#247/#248` đã có sẵn ở S3 → xử lý đúng là **sửa `seat` về `S3`** theo vị trí hông.
  - Ở **DMS `cab_1003` (`I-020`, frame 154–171, `ear_vs_nhan`)**, máy gắn cờ EAR thấp ở mắt trái; mở frame 160 thấy hai mắt vẫn mở rõ, chỉ có đốm loá kính bên trái làm sụp 8 điểm Bài 3 `mattrai` (14–21) → phải **giữ nguyên `eye=open` và đặt lại điểm Bài 3**, hoàn toàn khác với `cab_1004` (`I-021`) nhắm mắt thật cần sửa `eye=closed`. Tương tự ở **`cab_1006` (`I-036`, `thu_tu_doc`)**, mở frame 150 thấy tài xế ngẩng đầu nhìn trần với camera táp-lô (`head=up`) nên mũi cao hơn mắt là **hợp lệ (`hop_le`)**.
- **Lỗi script có thể bỏ lọt và hướng xử lý:** Quy tắc regex trên metadata hồ sơ không thể phát hiện danh tính/biển số/màn hình GPS hiển thị trực tiếp trong khung hình video/ảnh hoặc tên viết liền không dấu phân tách nằm ngoài danh sách họ phổ biến. Do đó ngoài script tự động, cần lấy mẫu kiểm tay ngẫu nhiên trên các mục **không bị máy gắn cờ** (ước lượng lỗi bỏ lọt cho Ô 4) và kết hợp kiểm duyệt hình ảnh/OCR trước khi chuyển trạng thái lô sang `Release`.

# Nhờ trợ lý AI viết quy tắc QC — Danh tính nâng cao (Ô 2 · Day 23)

- **Nhóm:** Nhóm 67 (K5 · L2B)
- **Người thực hiện:** Phạm Trung Thành (`2A202604050` · `ptt07042005`)
- **Hàm triển khai:** `tuychon_danh_tinh_nang_cao(L)` trong `src/kiem_cabin.py`
- **Cam kết bảo mật:** Chỉ cung cấp schema cột, quy ước guideline và các dòng dữ liệu giả danh hoá. **Không dán ảnh mặt, video hay thông tin cá nhân thật vào trợ lý AI.**

---

## 1. Prompt đủ 4 phần gửi trợ lý AI

> **Phần 1 — Dữ liệu vào:**
> Viết hàm `tuychon_danh_tinh_nang_cao(L)` cho `src/kiem_cabin.py`. Đầu vào `L["manifest"]` là danh sách `dict` đọc từ `hoso/manifest.csv` với các cột: `file, person_id, scenario, camera, light, source, consent_id, ghi_chu`.
> Ví dụ 2 dòng đã giả danh hoá:
> - `cab_9001.mp4, P001, DMS-01, guong, ngay, real, C001, ""`
> - `cab_9002.mp4, P002, OMS-02, tran, dem_ir, real, C002, "GPS tắt khi thu"`
>
> **Phần 2 — Quy tắc (theo guideline Day 23 · Ô 2 & `docs/ma-quy-tac.md`):**
> Kiểm tra hai cột `file` và `ghi_chu` của từng dòng trong `manifest.csv` để phát hiện 3 dạng rò rỉ danh tính:
> 1. **Tên thật** (mã `danh_tinh_ten_nang_cao`): bắt cả dạng viết hoa `Ho_Ten` (ví dụ `Hoang_Minh_Tuan_dms01.mp4`) lẫn dạng chữ thường ghép từ họ phổ biến Việt Nam (`nguyen, tran, le, pham, hoang, huynh, phan, vu, vo, dang, bui, do, ho, ngo, duong, ly, dinh, truong, trinh, doan, mai, cao`) có dấu phân tách `.` / `_` / `-` (ví dụ `tran.thi.binh_dms03.mp4`). Khi kiểm cột `file`, bỏ phần mở rộng tệp trước khi khớp.
> 2. **Toạ độ GPS** (mã `danh_tinh_gps_nang_cao`): bắt cặp số thực `vĩ_độ, kinh_độ` (có từ 3 chữ số thập phân trở lên, `-90 <= lat <= 90`, `-180 <= lon <= 180`), bất kể có hay không có chữ `GPS` và có hay không có khoảng trắng sau dấu phẩy (ví dụ `21.0131, 105.7768` hoặc `GPS 21.0285,105.8542`). **Không cờ** các ghi chú chỉ nhắc chữ `GPS` mà không có số toạ độ như `"GPS tắt"` hoặc `"GPS tắt khi thu"`.
> 3. **Biển số xe Việt Nam** (mã `danh_tinh_bien_so`): bắt mẫu dạng `\b\d{2}[A-Z]{1,2}\d?-(?:\d{3}\.\d{2}|\d{4,5})\b` (ví dụ `30A-512.34`, `51G-678.90`, `29B1-12345`), không bắt nhầm mã kịch bản (`DMS-01`, `OMS-02`) hay ngày tháng (`2026-12-01`).
>
> **Phần 3 — Kết quả ra:**
> Khi khớp quy tắc nào, gọi hàm có sẵn `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` để ghi dòng vào `report.csv`:
> - `phan = "hoso"`
> - `doi_tuong = r["file"]`
> - `vi_tri = "file"` nếu khớp trong cột `file`, hoặc `"ghi_chu"` nếu khớp trong cột `ghi_chu`
> - `quy_tac` = một trong 3 mã `danh_tinh_ten_nang_cao`, `danh_tinh_gps_nang_cao`, `danh_tinh_bien_so`
> - `muc = "cao"`, `bai = "Ô 2"`, `chi_tiet` nêu rõ chuỗi nghi lộ danh tính.
>
> **Phần 4 — Ràng buộc:**
> Chỉ dùng thư viện chuẩn Python (`os`, `re`); code ngắn gọn, mỗi quy tắc con dưới 15 dòng; không đọc ảnh hay video; không sửa các hàm khác trong `src/kiem_cabin.py`.

---

## 2. Thử trước khi tin (5 ca SAI cố ý + 5 ca ĐÚNG đối chứng)

Chạy kiểm thử trực tiếp hàm `tuychon_danh_tinh_nang_cao(L)` trên 10 dòng dữ liệu tổng hợp giả danh hoá trước khi áp dụng lên lô chấm:

### A. 5 ca SAI cố ý (kỳ vọng: 5/5 cờ)

| STT | `file` | `ghi_chu` | Cờ kỳ vọng (`vi_tri` · `quy_tac`) | Kết quả thực tế |
| ---: | :--- | :--- | :--- | :--- |
| 1 | `Hoang_Minh_Tuan_dms01.mp4` | *(trống)* | `file` · `danh_tinh_ten_nang_cao` | **Đạt** (bắt `Hoang_Minh_Tuan`) |
| 2 | `pham.van.cuong_oms02.mp4` | *(trống)* | `file` · `danh_tinh_ten_nang_cao` | **Đạt** (bắt `pham.van.cuong`) |
| 3 | `cab_9101.mp4` | `GPS 21.0285,105.8542 bai thu` | `ghi_chu` · `danh_tinh_gps_nang_cao` | **Đạt** (bắt `21.0285,105.8542`) |
| 4 | `cab_9102.mp4` | `vi tri 10.7769, 106.7009` | `ghi_chu` · `danh_tinh_gps_nang_cao` | **Đạt** (bắt `10.7769, 106.7009`) |
| 5 | `cab_9103.mp4` | `xe 51G-678.90, cua phai` | `ghi_chu` · `danh_tinh_bien_so` | **Đạt** (bắt `51G-678.90`) |

- **Tổng kết bộ 5 ca sai:** **5/5 cờ** (đúng `vi_tri`, đúng mã `quy_tac`, không thừa/thiếu).

### B. 5 ca ĐÚNG đối chứng (kỳ vọng: 0/5 cờ)

| STT | `file` | `ghi_chu` | Lý do hợp lệ (không được cờ) | Kết quả thực tế |
| ---: | :--- | :--- | :--- | :--- |
| 1 | `cab_9201.mp4` | `GPS tắt khi thu` | Có chữ `GPS` nhưng không có số toạ độ, không lộ vị trí | **Đạt (0 cờ)** |
| 2 | `cab_9202.mp4` | *(trống)* | Tên mã chuẩn theo quy ước `cab_xxxx.mp4` | **Đạt (0 cờ)** |
| 3 | `syn_0099.png` | `nhiệt độ 25.5, độ ẩm 80.2` | Dữ liệu synthetic, có số thập phân thường (1 chữ số) không phải GPS | **Đạt (0 cờ)** |
| 4 | `cab_9203.mp4` | `kịch bản DMS-01, phiếu gửi sau` | Có mã kịch bản dạng chữ-số `DMS-01`, không phải biển số xe | **Đạt (0 cờ)** |
| 5 | `cab_9204.mp4` | `hồ sơ ngày 2026-12-01, do trời mưa` | Có ngày tháng `2026-12-01` và từ tiếng Việt `hồ`, `do` tách bằng dấu cách | **Đạt (0 cờ)** |

- **Tổng kết bộ 5 ca đúng:** **0/5 cờ** (0 cờ nhầm).

---

## 3. Kết quả thử trên dữ liệu lô luyện và lô chấm

- **Trên lô luyện `luyen/CAB-L01` (141 dòng manifest):**
  - Bắt đúng **2/2 lỗi danh tính**: `Le_Thi_Hoa_dms02.mp4` (`danh_tinh_ten_nang_cao`) và `cab_2006.mp4` (`danh_tinh_gps_nang_cao`).
  - **Không cờ nhầm** ca bẫy `cab_2019.mp4` (`ghi_chu="GPS tắt"`) — giải quyết cờ nhầm duy nhất của hàm cơ bản `hoso_danh_tinh_co_ban`.
- **Trên lô chấm `lo/CAB-B01` (354 dòng manifest):**
  - Bắt đúng **5 cờ danh tính thật** (gồm 3 ca mới mà hàm cơ bản bỏ lọt):
    1. `Nguyen_Van_An_ngap.mp4` · `file` · `danh_tinh_ten_nang_cao`
    2. `tran.thi.binh_dms03.mp4` · `file` · `danh_tinh_ten_nang_cao` *(hàm cơ bản bỏ lọt)*
    3. `cab_2078.mp4` · `ghi_chu` (`bãi thử 21.0131, 105.7768`) · `danh_tinh_gps_nang_cao` *(hàm cơ bản bỏ lọt)*
    4. `cab_2252.mp4` · `ghi_chu` (`GPS 21.0285,105.8542 bãi thử`) · `danh_tinh_gps_nang_cao`
    5. `cab_2276.mp4` · `ghi_chu` (`xe 30A-512.34, cửa trái`) · `danh_tinh_bien_so` *(hàm cơ bản bỏ lọt)*
  - **Không cờ nhầm** `cab_2019.mp4` (`ghi_chu="GPS tắt khi thu"`).

---

## 4. Chỗ đã phải kiểm và chỉnh lại so với code AI viết ban đầu

1. **Bỏ đuôi mở rộng tệp (`os.path.splitext(f)[0]`) trước khi khớp tên:** Bản nháp đầu của AI chạy regex trực tiếp trên toàn bộ tên tệp, có nguy cơ khớp nhầm phần đuôi `.png`/`.jpg` ngay sau một từ trùng họ ngắn (ví dụ `le.png` hoặc `do.jpg`).
2. **Tách rõ cột `vi_tri` thành `"file"` hoặc `"ghi_chu"`:** Bản đầu ghép cứng `r["file"] + " " + r["ghi_chu"]` và luôn ghi `vi_tri="file+ghi_chu"` giống hàm cơ bản; đã tách kiểm từng cột riêng để report chỉ chính xác cột cần sửa và khớp chặt chuẩn `docs/ma-quy-tac.md`.
3. **Ràng buộc chặt mẫu GPS (≥3 chữ số thập phân + kiểm tra miền `lat`/`lon`):** Bản đầu chỉ dùng `\d+\.\d+,\s*\d+\.\d+`, dễ báo nhầm các cặp số đo thông thường hoặc tọa độ vô lý (như `120.5, 300.2`).
4. **Chặn cờ nhầm trên từ đồng âm với họ ngắn (`ho`, `do`, `ly`, `mai`, `cao`):** Khi kiểm thử mở rộng với chuỗi kiểu snake\_case như `ho_so_cab.mp4` và `ly_do_khac`, regex ban đầu bắt nhầm vì cho phép họ ngắn đi với dấu gạch dưới `_`. Đã tách nhóm họ ngắn chỉ bắt khi dùng dấu chấm và đủ 3 âm tiết (ví dụ `ho.thi.mai`) hoặc viết hoa `Ho_Thi_Mai`, giúp 0 cờ nhầm trên toàn bộ tập kiểm thử đối chứng.

---

## 5. Giới hạn đã biết của quy tắc

- **Tên không thuộc danh sách họ phổ biến hoặc viết liền không phân tách:** Ví dụ tên nước ngoài viết thường (`john.doe`) hoặc tên Việt viết liền (`tranthibinh_dms03.mp4`) không kích hoạt quy tắc họ phổ biến.
- **Tên có dấu tiếng Việt tách bằng khoảng trắng trong `ghi_chu`:** Ví dụ `"tài xế Trần Thị Bình"` chưa được nhận diện nếu không dùng `[._-]` hoặc mẫu không dấu `Ho_Ten`.
- **Biển số viết không dấu gạch ngang hoặc viết lệch chuẩn** (ví dụ `30A51234` hay `30A 512 34`) hoặc **thông tin danh tính in trực tiếp trong ảnh/video** (khuôn mặt thật, tem đăng kiểm, bảng tên trên táp-lô) không thể phát hiện bằng regex metadata mà cần kiểm duyệt hình ảnh / OCR ở bước hậu kiểm.

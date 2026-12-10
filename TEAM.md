# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: Nhóm 67
- Level/lớp: K5 · L2B
- URL fork public: https://github.com/letuananhcntt05-star/K5-L2B-DAY23-Nhom67-Cabin-Data-QC

| MSSV | Họ và tên (GitHub) | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202604064 | Lê Tuấn Anh (letuananhcntt05-star, **nhóm trưởng**) | Setup, tích hợp `main()`, TODO-1 (phiếu đồng ý), TODO-2 (chia tập + ma trận phủ), soát fork, chốt Ô 4 | nmduc2504 |
| 2A202604036 | Nguyen Minh Duc (nmduc2504) | TODO-3 (sự kiện ↔ nhãn frame, giá trị lạ, sự kiện chồng) + (+) MAR/kịch bản | HoaNguyen1903 |
| 2A202604035 | Nguyễn Huy Thiên Hòa (HoaNguyen1903) | TODO-4 (EAR theo từng clip) + TODO-5 (Bài 3 cấu trúc) + (+) vị trí Bài 3 | nmduc2504 |
| 2A202603320 | Nguyễn Thế Tùng (entity-solo) | TODO-6 (Bài 2 mặt nạ dây) + TODO-7 (Bài 4 pose) + (+) OMS nâng cao | ptt07042005 |
| 2A202604050 | Phạm Trung Thành (ptt07042005) | `ket-qua/issue_list.csv` (≥20 cờ, đủ OMS mức cao), `ket-qua/prompt_ai.md`, (+) danh tính nâng cao | entity-solo |

> Mỗi thành viên tự điền MSSV + họ tên ở bảng trên, viết `report/team/<MSSV>_<HoTen>.md` theo `mau/bao_cao_ca_nhan.md`
> và nộp Ô 5 (`local/tu_cham_<MSSV>.csv`) riêng trên LMS.

## Việc chung

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | letuananhcntt05-star | `src/kiem_cabin.py` chạy được trên Windows (UTF-8), `main()` bỏ checker thiếu phiếu cơ bản |
| Hồ sơ: TODO-1, TODO-2 | letuananhcntt05-star | Lô luyện: hồ sơ bắt 11/11 lỗi bắt buộc, 0 cờ nhầm do TODO-1/2 |
| Đối chiếu cờ DMS, OMS và hồ sơ | ptt07042005 (chính), cả nhóm mở cờ phần mình | `ket-qua/issue_list.csv`, `ket-qua/issue/` |
| Tổng hợp Ô 4 và quyết định lô | letuananhcntt05-star | `report/team/group_report.md` |
| Soát fork và hồ sơ nộp | letuananhcntt05-star | `ket-qua/report_CAB-B01.csv` tái tạo từ commit cuối |

## Chi tiết từng phần

### letuananhcntt05-star — nhóm trưởng (ĐÃ XONG)
- [x] TODO-1 `todo1_hoso_phieu`: chỉ xét `source=real`; `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` (thiếu tick / tick sẵn / đã rút).
- [x] TODO-2 `todo2_hoso_chia_tap_ma_tran`: `synth_trong_test`, `ro_ri_nguoi` (doi_tuong = person_id), `o_thieu` theo `<phu_kien>|<light>`.
- [x] Bỏ `hoso_thieu_phieu_co_ban` khỏi `main()`; sửa lỗi in tiếng Việt trên console Windows.
- [x] Merge code từng bạn, chạy lại lô luyện + grader sau mỗi lần merge, ghi số precision/recall vào bảng tiến độ.
- [x] Cuối cùng: `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`, điền Ô 4, soát `git status`.

### nmduc2504 — DMS sự kiện (TODO-3)
- `su_kien_vs_frame`: trong `eyes_closed` có frame `eye=open`; `yawn`/`phone` có < 1/2 frame `mouth=yawn`/`gaze=phone`.
- `frame_thieu_su_kien`: đoạn `eye=closed` ≥16, `mouth=yawn` ≥30, `gaze=phone` ≥30 frame không có sự kiện cùng loại phủ ≥1/2.
- `gia_tri_khong_hop_le`: nhãn frame ngoài `GIA_TRI` (kể cả ô trống); `chong_lan`: hai sự kiện cùng loại chồng nhau.
- (+) `tuychon_dms_mar_kich_ban`: `mar_vs_nhan`, `lech_kich_ban`.
- Mở ≥5 cờ DMS bằng `python src/xem.py dms <lo> <clip> <frame>`, gửi kết quả cho ptt07042005.

### HoaNguyen1903 — EAR + Bài 3 (TODO-4, TODO-5)
- TODO-4 `ear_vs_nhan`: ngưỡng theo **từng clip** = 45% trung vị EAR các frame `eye=open`; mỗi mắt xét riêng; đoạn ≥5 frame.
- TODO-5: `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai` (mattrai 14–21 bên trái ảnh, longmaytrai 0–4); gộp frame bằng `gop_frame()`.
- (+) `tuychon_bai3_vi_tri`: `diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc` (mức thấp).
- Kiểm clip đeo kính trong lô luyện (`python src/xem.py ear luyen/CAB-L01 cab_9002`) để chắc không cờ nhầm cả clip.

### entity-solo — OMS (TODO-6, TODO-7)
- TODO-6: `thieu_mat_na` (belt=fastened mà ghế không có mask `part=diagonal`), `mat_na_phu_tay` (cổ tay 10/11 Visible nằm trong mask), `mat_na_trung` (>30% diện tích mask nhỏ hơn) — dùng PIL `ImageDraw.polygon` + numpy.
- TODO-7: `thieu_pose`, `pose_occ_out`, `pose_thieu_scope` (<6 điểm Visible, còn mốc đầu 1–5, scope ≠ UNCERTAIN_SCOPE), `pose_dao_lr` (chỉ vai 6/7 và hông 12/13, KHÔNG kiểm cổ tay).
- (+) `tuychon_oms_nang_cao`: `seat_theo_hong`, `belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre`.
- Nhớ: camera trần, S1 và S3 nằm **bên phải ảnh** — lấy vùng ghế từ `so_do_ghe.json`.

### ptt07042005 — Issue list + prompt AI
- `ket-qua/issue_list.csv` từ `mau/issue_list.csv` (xoá 2 dòng ví dụ): ≥20 cờ đã xác nhận, **tất cả cờ OMS mức `cao`** + mẫu hồ sơ/DMS. Mỗi dòng đủ vị trí, bằng chứng (ảnh cắt trong `ket-qua/issue/` hoặc toạ độ), điều khoản guideline, quyết định `loi_that`/`hop_le`, người xử lý, việc cần làm.
- Cờ hồ sơ: ghi tên bảng + khoá dòng + cột (ví dụ `phieu_dong_y.csv · C021 · trang_thai`).
- `ket-qua/prompt_ai.md` theo `mau/prompt_ai.md`: prompt 4 phần, 5 ca sai, 5 ca đúng, kết quả thử.
- (+) `tuychon_danh_tinh_nang_cao`: `danh_tinh_ten_nang_cao`, `danh_tinh_gps_nang_cao`, `danh_tinh_bien_so`; không cờ "GPS tắt".

## Quy trình làm việc

1. Mỗi người tạo nhánh riêng: `git checkout -b <github>/<todo>` (ví dụ `nmduc2504/todo3`). Chỉ sửa **hàm của mình** trong `src/kiem_cabin.py` để tránh conflict.
2. Trước khi push: `python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv` rồi `python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv`; dán precision/recall vào mô tả PR.
3. Mở PR vào `main`, người kiểm chéo duyệt, nhóm trưởng merge.
4. Không sửa dữ liệu trong `lo/`, `luyen/`; không commit `local/` hay `tu_cham_*.csv`.

## Tiến độ lô luyện (bắt buộc)

| Mốc | Số cờ | Precision | Recall | Ghi chú |
| --- | ---: | ---: | ---: | --- |
| Bản gốc | 30 | ~27% | ~31% | README |
| + TODO-1, TODO-2 | 25 | 94,1% | 61,5% (16/26) | hồ sơ 11/11; còn thiếu DMS/OMS |
| + TODO-3 … 7 (+ nâng cao) | 50 | 96,3% | 100% (26/26) | đủ 7 TODO; điểm cộng recall 5/5, precision 45,5%; CAB-B01: 74 cờ |
| Bỏ `hoso_danh_tinh_co_ban` (cờ nhầm "GPS tắt") | 47 | 100% | 100% (26/26) | bản nộp cuối; CAB-B01: 71 cờ, quyết định lô HOLD |

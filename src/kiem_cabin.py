"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics, sys
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    O_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue                                   # synthetic: không có người thật, không cần phiếu
        f, cid = r["file"], r["consent_id"].strip()
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật không có consent_id (ghi_chu: {r['ghi_chu'] or '-'})")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"] != r["person_id"]:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid} thuộc {p['person_id']}, clip của {r['person_id']}")
            continue
        ly_do = []
        thieu = [k for k in O_TICK if p.get(k, "").strip() != "1"]
        if thieu:
            ly_do.append("thiếu tick " + ",".join(thieu))
        if p.get("nguoi_tick", "").strip() != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p.get('nguoi_tick')} (tick sẵn)")
        if p.get("trang_thai", "").strip() == "da_rut":
            ly_do.append(f"đã rút ngày {p.get('ngay_rut') or '?'}")
        if ly_do:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"{cid}: " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    nguon = {r["file"]: r for r in L["manifest"]}
    # a1) synthetic trong test
    for f, split in L["chia_tap"].items():
        r = nguon.get(f)
        if r and r["source"] != "real" and split == "test":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3", "dữ liệu synthetic nằm trong tập test")
    # a2) một người có clip ở cả train và test (chỉ xét dữ liệu thật)
    tap_cua = defaultdict(lambda: defaultdict(list))
    for f, split in L["chia_tap"].items():
        r = nguon.get(f)
        if r and r["source"] == "real":
            tap_cua[r["person_id"]][split].append(f)
    for pid, tap in sorted(tap_cua.items()):
        if "train" in tap and "test" in tap:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"train: {';'.join(sorted(tap['train']))} | test: {';'.join(sorted(tap['test']))}")
    # b) ma trận phủ theo clip thật
    mt = L["muc_tieu"]
    dem = Counter()
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        pk = L["nguoi"].get(r["person_id"], {}).get("phu_kien")
        if pk:
            dem[(pk, r["light"])] += 1
    for pk in mt["hang"]:
        for light in mt["cot"]:
            n = dem[(pk, light)]
            if n < mt["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1",
                     f"{pk} × {light}: {n} clip thật < mục tiêu {mt['muc_tieu_moi_o']}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    yeu_cau = {
        "eyes_closed": ("eye", "closed"),
        "yawn": ("mouth", "yawn"),
        "phone": ("gaze", "phone"),
    }

    for clip, rows in sorted(L["frames"].items()):
        by_frame = {int(r["frame"]): r for r in rows}

        # 1) Nhãn từng frame ngoài GIA_TRI (kể cả ô trống)
        for col, hop_le in GIA_TRI.items():
            hop_le_set = set(hop_le)
            bad = [int(r["frame"]) for r in rows if r.get(col, "").strip() not in hop_le_set]
            for s, t in gop_frame(bad):
                vals = sorted({by_frame[f].get(col, "") or "<trống>" for f in range(s, t + 1) if f in by_frame})
                flag("dms", clip, f"{s}-{t}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"cột {col} ngoài GIA_TRI: {', '.join(vals)}")

        # 2) Hai sự kiện cùng loại chồng nhau
        theo_loai = defaultdict(list)
        for e in L["events"].get(clip, []):
            s, t = int(e["start"]), int(e["end"])
            if t >= s:
                theo_loai[e["event"]].append((s, t, e["row"]))
        for ten, ds in sorted(theo_loai.items()):
            ds.sort()
            for i in range(len(ds)):
                s1, t1, r1 = ds[i]
                for j in range(i + 1, len(ds)):
                    s2, t2, r2 = ds[j]
                    if s2 > t1:
                        break
                    ov_s, ov_e = max(s1, s2), min(t1, t2)
                    flag("dms", clip, f"{ov_s}-{ov_e}", "chong_lan", "cao", "DMS",
                         f"hai sự kiện {ten} chồng nhau: dòng {r1} ({s1}-{t1}) và dòng {r2} ({s2}-{t2})")

        # 3) Sự kiện -> nhãn frame
        for e in L["events"].get(clip, []):
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s or t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            sub = [by_frame[f] for f in range(s, t + 1) if f in by_frame]
            if not sub:
                continue
            if ten == "eyes_closed":
                open_frames = [int(r["frame"]) for r in sub if r["eye"] == "open"]
                if open_frames:
                    flag("dms", clip, f"{open_frames[0]}-{open_frames[-1]}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed ({s}-{t}) có {len(open_frames)} frame eye=open")
            elif ten in yeu_cau:
                col, val = yeu_cau[ten]
                khop_n = sum(1 for r in sub if r[col] == val)
                if 2 * khop_n < len(sub):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: {ten} ({s}-{t}) chỉ có {khop_n}/{len(sub)} frame {col}={val}")

        # 4) Nhãn frame -> sự kiện (thiếu sự kiện)
        for ten, (col, val) in yeu_cau.items():
            min_len = SO_FRAME_TOI_THIEU[ten]
            evs_cung_loai = [
                (min(int(e["start"]), int(e["end"])), max(int(e["start"]), int(e["end"])))
                for e in L["events"].get(clip, []) if e["event"] == ten
            ]
            for i0, i1 in runs([r[col] == val for r in rows]):
                run_frames = [int(rows[i]["frame"]) for i in range(i0, i1 + 1)]
                if len(run_frames) < min_len:
                    continue
                co_phu = any(2 * sum(1 for f in run_frames if s <= f <= t) >= len(run_frames)
                             for s, t in evs_cung_loai)
                if not co_phu:
                    flag("dms", clip, f"{run_frames[0]}-{run_frames[-1]}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{col}={val} liên tục {len(run_frames)} frame thiếu sự kiện {ten} phủ >= 1/2")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frames in L["frames"].items():
        ear_open = {"mattrai": [], "matphai": []}
        ear_by_f = {}
        for r in frames:
            f = int(r["frame"])
            d = diem_dung_duoc(L, clip, f)
            el, er = ear_mat(d, "mattrai"), ear_mat(d, "matphai")
            ear_by_f[f] = (el, er)
            if r["eye"] == "open":
                if el is not None:
                    ear_open["mattrai"].append(el)
                if er is not None:
                    ear_open["matphai"].append(er)
        med_l = statistics.median(ear_open["mattrai"]) if ear_open["mattrai"] else None
        med_r = statistics.median(ear_open["matphai"]) if ear_open["matphai"] else None
        bad = []
        for r in frames:
            f = int(r["frame"])
            el, er = ear_by_f[f]
            is_low = (r["eye"] == "open" and (
                (med_l is not None and el is not None and el < 0.45 * med_l) or
                (med_r is not None and er is not None and er < 0.45 * med_r)
            ))
            bad.append(is_low)
        for i0, i1 in runs(bad):
            if i1 - i0 + 1 >= 5:
                fs, ft = int(frames[i0]["frame"]), int(frames[i1]["frame"])
                flag("dms", clip, f"{fs}-{ft}", "ear_vs_nhan", "tb", "DMS × Bài 3",
                     f"eye=open nhưng EAR < 45% trung vị ({ft - fs + 1} frame)")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    loi = defaultdict(list)
    for (clip, frame), rows in L["diem"].items():
        by_grp = defaultdict(list)
        present_pids = set()
        occ_out = False
        xs_by_pid = {}
        for p in rows:
            pid = int(p["point_id"])
            by_grp[p["group"]].append(pid)
            present_pids.add(pid)
            if p["occluded"] == "1" and p["outside"] == "1":
                occ_out = True
            if p["x"] != "" and p["outside"] == "0":
                xs_by_pid[pid] = float(p["x"])
        if any(len(pids) != len(set(pids)) for pids in by_grp.values()):
            loi[(clip, "trung_point_id")].append(frame)
        if any(all(pid not in present_pids for pid in ps) for ps in SKELETON.values()):
            loi[(clip, "thieu_skeleton")].append(frame)
        if occ_out:
            loi[(clip, "occ_va_out")].append(frame)
        dao = False
        for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            xt = [xs_by_pid[pid] for pid in SKELETON[trai] if pid in xs_by_pid]
            xp = [xs_by_pid[pid] for pid in SKELETON[phai] if pid in xs_by_pid]
            if xt and xp and (sum(xt) / len(xt)) >= (sum(xp) / len(xp)):
                dao = True
                break
        if dao:
            loi[(clip, "dao_trai_phai")].append(frame)
    for (clip, qt), frames in sorted(loi.items()):
        for s, e in gop_frame(frames):
            flag("dms", clip, f"{s}-{e}", qt, "cao", "Bài 3", f"{qt} tại frame {s}-{e}")

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    from PIL import Image, ImageDraw
    import numpy as np

    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}

    def mat_na(ann):
        """Vẽ tất cả polygon của một annotation seatbelt thành mặt nạ nhị phân."""
        w, h = kich_thuoc[ann["image_id"]]
        im = Image.new("1", (w, h), 0)
        dr = ImageDraw.Draw(im)
        for poly in ann.get("segmentation") or []:
            if len(poly) >= 6:
                dr.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)], fill=1)
        return np.asarray(im, dtype=bool)

    def nhin_thay(r):
        return bool(r) and r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"

    def toa_do(r):
        return (float(r["x"]), float(r["y"])) if nhin_thay(r) else None

    def ghe_theo_hong(pts):
        a, b = toa_do(pts.get(12)), toa_do(pts.get(13))
        if not a or not b:
            return None
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        for ghe, (x1, y1, x2, y2) in L["vung_ghe"].items():
            if x1 <= mx <= x2 and y1 <= my <= y2:
                return ghe
        return None

    for img, anns in L["anh"].items():
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        day = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        if not day:
            continue
        masks = {a["id"]: mat_na(a) for a in day}

        for p in nguoi:
            at = p.get("attributes", {})
            seat, pts = at.get("seat"), L["pose"].get(p["id"], {})
            co_day = any(b.get("attributes", {}).get("seat") == seat
                         and b.get("attributes", {}).get("part") == "diagonal" for b in day)
            if at.get("belt") == "fastened" and seat:
                # Chỉ kết luận thiếu mặt nạ khi nhìn thấy hai vai (belt đáng tin)
                # và hông không chỉ sang ghế khác (khi đó lỗi là seat, không phải mặt nạ).
                du_can_cu = nhin_thay(pts.get(6)) and nhin_thay(pts.get(7))
                hong = ghe_theo_hong(pts)
                if not co_day and du_can_cu and hong in (None, seat):
                    flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                         f"ghế {seat}: belt=fastened nhưng thiếu mặt nạ dây chéo")
            if not seat:
                continue
            for b in day:
                bat = b.get("attributes", {})
                if bat.get("part") != "diagonal" or bat.get("seat") != seat:
                    continue
                m = masks[b["id"]]
                phu = False
                for wp in (10, 11):
                    td = toa_do(pts.get(wp))
                    if not td:
                        continue
                    x, y = int(round(td[0])), int(round(td[1]))
                    if 0 <= y < m.shape[0] and 0 <= x < m.shape[1] and m[y, x]:
                        flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"mặt nạ dây chéo {b['id']} phủ cổ tay {wp} của ann {p['id']}")
                        phu = True
                        break
                if phu:
                    break

        for i in range(len(day)):
            for j in range(i + 1, len(day)):
                a, b = day[i], day[j]
                ma, mb = masks[a["id"]], masks[b["id"]]
                nho = int(min(ma.sum(), mb.sum()))
                if not nho:
                    continue
                chung = int(np.logical_and(ma, mb).sum())
                if chung / nho > 0.30:
                    flag("oms", img, f"ann={a['id']};{b['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"hai mặt nạ trùng {chung / nho:.0%} diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]

    def nhin_thay(r):
        return bool(r) and r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"

    def x_cua(pts, k):
        r = pts.get(k)
        return float(r["x"]) if r and r["x"] != "" else None

    for img, anns in L["anh"].items():
        for p in anns:
            if ten[p["category_id"]] != "person":
                continue
            pts = L["pose"].get(p["id"], {})
            if not pts:
                flag("oms", img, f"ann={p['id']}", "thieu_pose", "cao", "Bài 4",
                     "person không có dòng pose nào")
                continue
            occ_out = [k for k, r in pts.items() if r["occluded"] == "1" and r["outside"] == "1"]
            if occ_out:
                flag("oms", img, f"ann={p['id']}", "pose_occ_out", "cao", "Bài 4",
                     "điểm vừa Occluded vừa Outside: " + ",".join(map(str, sorted(occ_out))))
            visible = [k for k, r in pts.items() if nhin_thay(r)]
            scope = {r["scope"] for r in pts.values()}
            if (len(visible) < NGUONG_POSE_VISIBLE
                    and any(k in MOC_DAU for k in visible)
                    and "UNCERTAIN_SCOPE" not in scope):
                flag("oms", img, f"ann={p['id']}", "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {len(visible)} điểm Visible, thiếu UNCERTAIN_SCOPE")
            x6, x7, x12, x13 = (x_cua(pts, k) for k in (6, 7, 12, 13))
            loi_lr = []
            if x6 is not None and x7 is not None and not x7 < x6:
                loi_lr.append(f"vai: x(7)={x7:.1f} >= x(6)={x6:.1f}")
            if x12 is not None and x13 is not None and not x13 < x12:
                loi_lr.append(f"hông: x(13)={x13:.1f} >= x(12)={x12:.1f}")
            if loi_lr:
                flag("oms", img, f"ann={p['id']}", "pose_dao_lr", "cao", "Bài 4",
                     "đảo L/R theo ảnh (" + "; ".join(loi_lr) + ")")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    ho = "nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|ngo|duong|dinh|truong|trinh|doan"
    ho_ngan = "ho|do|ly|mai|cao"
    bt_ten_hoa = re.compile(r"(?<![A-Za-z0-9])[A-Z][a-z]{1,15}(?:[._-][A-Z][a-z]{1,15})+(?![A-Za-z0-9])")
    bt_ten_ho = re.compile(
        rf"(?<![A-Za-z0-9])(?:(?:{ho})(?:[._-][a-z]{{2,15}}){{1,3}}|(?:{ho_ngan})(?:\.[a-z]{{2,15}}){{2,3}})(?![A-Za-z0-9])",
        re.I,
    )
    bt_gps = re.compile(r"(?<![\d.])(-?\d{1,2}\.\d{3,})\s*,\s*(-?\d{1,3}\.\d{3,})(?![\d.])")
    bt_bs = re.compile(r"\b\d{2}[A-Z]{1,2}\d?-(?:\d{3}\.\d{2}|\d{4,5})\b")

    for r in L["manifest"]:
        f = r["file"]
        for cot, text in (("file", os.path.splitext(f)[0]), ("ghi_chu", r["ghi_chu"])):
            if not text:
                continue
            m_ten = bt_ten_hoa.search(text) or bt_ten_ho.search(text)
            if m_ten:
                flag("hoso", f, cot, "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                     f"nghi lộ tên thật trong {cot}: {m_ten.group(0)}")
            for m_gps in bt_gps.finditer(text):
                lat, lon = float(m_gps.group(1)), float(m_gps.group(2))
                if -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0:
                    flag("hoso", f, cot, "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                         f"nghi lộ toạ độ GPS trong {cot}: {m_gps.group(0)}")
                    break
            m_bs = bt_bs.search(text)
            if m_bs:
                flag("hoso", f, cot, "danh_tinh_bien_so", "cao", "Ô 2",
                     f"nghi lộ biển số trong {cot}: {m_bs.group(0)}")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    nguong_mar = 0.55
    scen_cua = {os.path.splitext(r["file"])[0]: r["scenario"] for r in L["manifest"]}

    for clip, rows in sorted(L["frames"].items()):
        # 1) MAR cao >= 10 frame liên tiếp mà mouth != yawn
        mar_cao = []
        for r in rows:
            m = mar(diem_dung_duoc(L, clip, int(r["frame"])))
            mar_cao.append(m is not None and m >= nguong_mar and r["mouth"] != "yawn")
        for i0, i1 in runs(mar_cao):
            if i1 - i0 + 1 >= 10:
                f0, f1 = int(rows[i0]["frame"]), int(rows[i1]["frame"])
                nhans = sorted({rows[i]["mouth"] or "<trống>" for i in range(i0, i1 + 1)})
                flag("dms", clip, f"{f0}-{f1}", "mar_vs_nhan", "tb", "DMS+",
                     f"MAR >= {nguong_mar} liên tục {i1 - i0 + 1} frame nhưng mouth={','.join(nhans)}")

        # 2) Lệch số sự kiện so với kịch bản
        scen = scen_cua.get(clip)
        if not scen or scen not in L["kich_ban"]:
            continue
        kv_str = L["kich_ban"][scen].get("su_kien_ky_vong", "").strip()
        ky_vong = Counter()
        if kv_str and kv_str != "-":
            for muc in kv_str.split(";"):
                ten, so = muc.split("=")
                if int(so) > 0:
                    ky_vong[ten.strip()] += int(so)
        thuc_te = Counter(e["event"] for e in L["events"].get(clip, []))
        if thuc_te != ky_vong:
            flag("dms", clip, "", "lech_kich_ban", "tb", "DMS+",
                 f"{scen} kỳ vọng {dict(ky_vong) or 'không sự kiện'}, thực tế {dict(thuc_te) or 'không sự kiện'}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]

    def nhin_thay(r):
        return bool(r) and r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"

    def toa_do(r):
        return (float(r["x"]), float(r["y"])) if nhin_thay(r) else None

    for img, anns in L["anh"].items():
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        tre = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        dem_ghe = Counter(a.get("attributes", {}).get("seat") for a in nguoi)
        co_tre_trong_anh = any(a.get("attributes", {}).get("age") == "child" for a in nguoi)
        for p in nguoi:
            at = p.get("attributes", {})
            seat, pts = at.get("seat"), L["pose"].get(p["id"], {})
            # Ghế theo hông: bỏ qua trẻ (đã có quy tắc child_seat) và ghế đang trùng người
            # (đã có trung_ghe); chỉ báo khi hông chỉ sang một ghế khác.
            if at.get("age") != "child" and seat and dem_ghe.get(seat) == 1:
                a, b = toa_do(pts.get(12)), toa_do(pts.get(13))
                if a and b:
                    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                    hong = next((s for s, (x1, y1, x2, y2) in L["vung_ghe"].items()
                                 if x1 <= mx <= x2 and y1 <= my <= y2), None)
                    if hong and hong != seat:
                        flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1",
                             f"box seat={seat}, hông ở {hong}")
            # Không có pose thì đã có thieu_pose; chỉ báo belt khi có pose nhưng vai bị che.
            if at.get("belt") == "fastened" and pts and not (nhin_thay(pts.get(6)) and nhin_thay(pts.get(7))):
                flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1",
                     "belt=fastened nhưng hai vai không Visible")

        lech = set()
        for cs in tre:
            cseat = cs.get("attributes", {}).get("seat")
            x1, y1, w, h = cs["bbox"]
            for p in nguoi:
                pat = p.get("attributes", {})
                if pat.get("age") != "child" or pat.get("seat") == cseat:
                    continue
                bx, by, bw, bh = p["bbox"]
                cx, cy = bx + bw / 2, by + bh / 2
                if x1 <= cx <= x1 + w and y1 <= cy <= y1 + h:
                    lech.add(cs["id"])
                    flag("oms", img, f"ann={p['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"trẻ nằm trong box ghế trẻ em {cs['id']} ({cseat}) nhưng seat={pat.get('seat')}")

        for cs in tre:
            cseat = cs.get("attributes", {}).get("seat")
            co_tre = any(p.get("attributes", {}).get("age") == "child"
                         and p.get("attributes", {}).get("seat") == cseat for p in nguoi)
            if not co_tre and not co_tre_trong_anh and cs["id"] not in lech:
                flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"ghế trẻ em {cseat} không có nhãn trẻ (mở ảnh: trống hay thiếu nhãn)")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    loi = defaultdict(list)
    for clip, frames in L["frames"].items():
        prev_pts, prev_f = None, None
        for r in frames:
            f = int(r["frame"])
            x1, y1, x2, y2 = float(r["face_x1"]), float(r["face_y1"]), float(r["face_x2"]), float(r["face_y2"])
            fw = max(x2 - x1, 1.0)
            pts = diem_dung_duoc(L, clip, f)
            if any(px < x1 - 2 or px > x2 + 2 or py < y1 - 2 or py > y2 + 2 for px, py in pts.values()):
                loi[(clip, "diem_ngoai_hop", "tb")].append(f)
            if prev_pts is not None and f - prev_f == 1:
                for sk_pts in SKELETON.values():
                    sh = [math.hypot(pts[p][0] - prev_pts[p][0], pts[p][1] - prev_pts[p][1])
                          for p in sk_pts if p in pts and p in prev_pts]
                    if sh and (sum(sh) / len(sh)) > 0.10 * fw:
                        loi[(clip, "nhay_diem", "tb")].append(f)
                        break
            ym = [pts[p][1] for p in SKELETON["mattrai"] + SKELETON["matphai"] if p in pts]
            yn = [pts[p][1] for p in SKELETON["songmui"] if p in pts]
            yk = [pts[p][1] for p in SKELETON["moingoai"] if p in pts]
            if ym and yn and yk:
                my_e, my_n, my_m = sum(ym) / len(ym), sum(yn) / len(yn), sum(yk) / len(yk)
                if my_e >= my_n or my_n >= my_m:
                    loi[(clip, "thu_tu_doc", "thap")].append(f)
            prev_pts, prev_f = pts, f
    for (clip, qt, muc), fs in sorted(loi.items()):
        for s, e in gop_frame(fs):
            flag("dms", clip, f"{s}-{e}", qt, muc, "Bài 3+", f"{qt} tại frame {s}-{e}")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")       # console Windows (cp1258) không in được tiếng Việt
    except (AttributeError, ValueError):
        pass
    L = nap_lo(a.lo)
    # TODO-1 thay hoso_thieu_phieu_co_ban; tuychon_danh_tinh_nang_cao thay hoso_danh_tinh_co_ban (tránh cờ nhầm "GPS tắt")
    for fn in (dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()

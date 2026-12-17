"""
COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
HẠNG MỤC B – B2.5 v1.1 REMEDIATION (READ-ONLY ON RAW CSVs)

Mục tiêu:
- Bảo toàn 4 tệp B2.5 v1.0 vào reports/BG2/B2.5/v1.0_archive/ và giữ nguyên BG2_B2.5_final_requirement_audit.md.
- Khắc phục 4 yêu cầu YC1–YC4 theo BG2_B2.5_final_requirement_audit.md:
  * YC1: Nâng cấp nguồn EXT-04–EXT-08 (bổ sung YouNet ECI nguồn gốc younetgroup.com 9.069 tỷ VNĐ trên 3 sàn H1/2025,
         tách kênh D2C/Sàn/Social Commerce, thêm EXT-16 NOT_YET_COLLECTED cho thời trang online cả năm 2024–2025).
  * YC2: Tách EXT-10 thành 4 dòng độc lập (EXT-10A IRP, EXT-10B Dynamic Yield XP2, EXT-10C NRF 2024, EXT-10D NRF 2025),
         phân tách rõ chuẩn thời trang vs bán lẻ online nói chung, không tự suy cỡ mẫu.
  * YC3: Bổ sung 4 nguồn tài liệu kỹ thuật phân bổ (EXT-17 Gordon 2019, EXT-18 Gordon 2023, EXT-19 Brodersen 2015,
         EXT-20 Google Meridian / Jin 2017) kèm DOI/URL đích, phương pháp, giới hạn & ánh xạ Q2/Q4/Q8.
  * YC4: Bổ sung cột black_friday_flag độc lập (2024-11-29, 2025-11-28), tách double_day_flag, black_friday_flag và
         internal_supersale_campaign_flag; KHÔNG dùng campaigns.csv làm nguồn bên ngoài; đối chiếu Python với CP043–CP056.
- Không đọc lại CSV lớn (sessions/events), không sửa 10 CSV gốc, không chạy B2.6/BG3.
"""

import csv
import json
import logging
import os
import shutil
import sys
import time
from datetime import date, timedelta

import pandas as pd

BASE_DIR = r"C:\Users\cong chua sofia\Downloads\COOLMATE"
B25_DIR = os.path.join(BASE_DIR, "reports", "BG2", "B2.5")
ARCH_DIR = os.path.join(B25_DIR, "v1.0_archive")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG2", "B2.5_v1_1_remediation_log.txt")
MAIN_LOG = os.path.join(BASE_DIR, "logs", "BG2", "B2.5_execution_log.txt")
SUMMARY_JSON = os.path.join(BASE_DIR, "logs", "BG2", "B2.5_v1_1_summary.json")

os.makedirs(ARCH_DIR, exist_ok=True)
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, mode="w", encoding="utf-8"),
        logging.FileHandler(MAIN_LOG, mode="a", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("B2.5_v1.1_Remediation")


def expand_dates(start_str: str, end_str: str) -> list[str]:
    d0 = date.fromisoformat(start_str)
    d1 = date.fromisoformat(end_str)
    out = []
    cur = d0
    while cur <= d1:
        out.append(cur.isoformat())
        cur += timedelta(days=1)
    return out


def main():
    t0 = time.time()
    log.info("=" * 88)
    log.info("BẮT ĐẦU B2.5 v1.1 REMEDIATION (CM-GRW-DA-10) | READ-ONLY ON RAW CSVs")
    log.info("=" * 88)

    # 1. Lưu trữ bảo toàn bản v1.0 (chỉ sao chép nếu chưa tồn tại trong v1.0_archive)
    v1_files = [
        "BG2_B2.5_external_data_enrichment_report.md",
        "BG2_B2.5_external_data_catalog.csv",
        "BG2_B2.5_integration_assessment.csv",
        "BG2_B2.5_vn_calendar_2024_2025.csv",
    ]
    for fn in v1_files:
        src = os.path.join(B25_DIR, fn)
        dst = os.path.join(ARCH_DIR, fn.replace(".md", "_v1.0.md").replace(".csv", "_v1.0.csv"))
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.copy2(src, dst)
            log.info("  Archived v1.0: %s -> %s", fn, os.path.basename(dst))
        else:
            log.info("  v1.0 archive already exists: %s", os.path.basename(dst))

    # 2. Đọc bảng nhẹ nội bộ (campaigns.csv, ad_daily_spend.csv) — KHÔNG đọc CSV lớn
    camp = pd.read_csv(os.path.join(BASE_DIR, "campaigns.csv"), dtype=str, keep_default_na=False, encoding="utf-8-sig")
    spend = pd.read_csv(os.path.join(BASE_DIR, "ad_daily_spend.csv"), dtype=str, keep_default_na=False, encoding="utf-8-sig")

    spend_dates = set(spend["date"].str.strip())
    email_camps = camp[camp["channel"] == "Email"].copy()
    kol_camps = camp[camp["channel"] == "KOL/KOC"].copy()
    assert len(email_camps) == 14 and len(kol_camps) == 22

    # 3. Xây dựng bảng lịch 731 ngày v1.1 — TÁCH RẠCH RÒI NGUỒN CÔNG KHAI VS CHIẾN DỊCH NỘI BỘ (YC4)
    vn_holidays = {}

    def add_hol(dates_list, name, src):
        for ds in dates_list:
            vn_holidays[ds] = (name, src)

    # 2024 (18 ngày)
    add_hol(["2024-01-01"], "Tết Dương lịch 2024", "Bộ luật Lao động 2019 Điều 112")
    add_hol(expand_dates("2024-02-08", "2024-02-14"), "Tết Nguyên đán Giáp Thìn 2024 (7 ngày)", "Thông báo 5015/TB-LĐTBXH")
    add_hol(["2024-04-18"], "Giỗ Tổ Hùng Vương 2024 (10/3 ÂL)", "Bộ luật Lao động 2019 Điều 112")
    add_hol(expand_dates("2024-04-27", "2024-05-01"), "Lễ 30/4 - 01/5/2024 (5 ngày hoán đổi)", "Thông báo 1570/TB-BLĐTBXH")
    add_hol(expand_dates("2024-08-31", "2024-09-03"), "Quốc khánh 02/9/2024 (4 ngày)", "Thông báo 5015/TB-LĐTBXH")

    # 2025 (20 ngày)
    add_hol(["2025-01-01"], "Tết Dương lịch 2025", "Bộ luật Lao động 2019 Điều 112")
    add_hol(expand_dates("2025-01-25", "2025-02-02"), "Tết Nguyên đán Ất Tỵ 2025 (9 ngày)", "Thông báo 6150/TB-BLĐTBXH")
    add_hol(["2025-04-07"], "Giỗ Tổ Hùng Vương 2025 (10/3 ÂL)", "Bộ luật Lao động 2019 Điều 112")
    add_hol(expand_dates("2025-04-30", "2025-05-04"), "Lễ 30/4 - 01/5/2025 (5 ngày hoán đổi)", "Thông báo 6150/TB-BLĐTBXH")
    add_hol(expand_dates("2025-08-30", "2025-09-02"), "Quốc khánh 02/9/2025 (4 ngày)", "Thông báo 6150/TB-BLĐTBXH")

    # Black Friday công khai (Thứ Sáu ngay sau Lễ Tạ ơn Mỹ — xác minh timeanddate.com ngày 16/12/2026)
    public_black_friday = {
        "2024-11-29": "Black Friday 2024 (Public Calendar)",
        "2025-11-28": "Black Friday 2025 (Public Calendar)",
    }

    # Lịch chiến dịch siêu sale nội bộ (CP043–CP056) — TÁCH RIÊNG để đối chiếu
    internal_sale_map = {}
    for _, r in email_camps.iterrows():
        for ds in expand_dates(r["start_date"], r["end_date"]):
            internal_sale_map[ds] = (r["campaign_id"], r["campaign_name"], ds == r["end_date"])

    all_731 = expand_dates("2024-01-01", "2025-12-31")
    assert len(all_731) == 731 and len(set(all_731)) == 731
    assert spend_dates == set(all_731)

    cal_rows = []
    for ds in all_731:
        d = date.fromisoformat(ds)
        dow = d.isoweekday()
        is_wknd = 1 if dow >= 6 else 0
        is_hol = 1 if ds in vn_holidays else 0
        hol_name, hol_src = vn_holidays.get(ds, ("", ""))

        # Cột lịch mua sắm công khai độc lập
        dd_flag = 1 if d.month == d.day else 0
        bf_flag = 1 if ds in public_black_friday else 0
        pub_shop_flag = 1 if (dd_flag == 1 or bf_flag == 1) else 0
        if bf_flag == 1:
            pub_shop_name = public_black_friday[ds]
        elif dd_flag == 1:
            pub_shop_name = f"Double Day {d.day:02d}.{d.month:02d}.{d.year} (Public Calendar)"
        else:
            pub_shop_name = ""

        # Cột chiến dịch siêu sale nội bộ (CP043–CP056) tách riêng hoàn toàn
        int_flag = 1 if ds in internal_sale_map else 0
        int_cid, int_name, int_is_peak = internal_sale_map.get(ds, ("", "", False))

        # Trạng thái đối chiếu giữa lịch công khai và chiến dịch nội bộ
        if pub_shop_flag == 1 and int_flag == 1:
            match_status = "MATCHED_PUBLIC_AND_INTERNAL"
        elif pub_shop_flag == 0 and int_flag == 1:
            match_status = "INTERNAL_PRE_SALE_WINDOW_ONLY"
        elif pub_shop_flag == 1 and int_flag == 0:
            match_status = "PUBLIC_SHOPPING_DAY_NO_INTERNAL_EMAIL"
        else:
            match_status = "REGULAR_DAY"

        if d.month in (2, 3, 4):
            season_ref = "Xuan_Calendar_Ref"
        elif d.month in (5, 6, 7):
            season_ref = "He_Calendar_Ref"
        elif d.month in (8, 9, 10):
            season_ref = "Thu_Calendar_Ref"
        else:
            season_ref = "Dong_Calendar_Ref"

        cal_rows.append({
            "date": ds,
            "year": d.year,
            "month": d.month,
            "year_month": f"{d.year:04d}-{d.month:02d}",
            "quarter": f"{d.year}-Q{(d.month - 1)//3 + 1}",
            "day_of_week_iso": dow,
            "is_weekend": is_wknd,
            "vn_public_holiday_flag": is_hol,
            "vn_holiday_name": hol_name,
            "vn_holiday_source": hol_src,
            "double_day_flag": dd_flag,
            "black_friday_flag": bf_flag,
            "public_shopping_event_flag": pub_shop_flag,
            "public_shopping_event_name": pub_shop_name,
            "internal_supersale_campaign_flag": int_flag,
            "internal_supersale_campaign_id": int_cid,
            "internal_supersale_name": int_name,
            "public_vs_internal_match_status": match_status,
            "vn_calendar_season_ref": season_ref,
        })

    cal_df = pd.DataFrame(cal_rows)
    # Kiểm chứng tự động lịch 731 ngày & Black Friday
    assert len(cal_df) == 731 and cal_df["date"].nunique() == 731
    bf_dates_actual = sorted(cal_df.loc[cal_df["black_friday_flag"] == 1, "date"].tolist())
    assert bf_dates_actual == ["2024-11-29", "2025-11-28"], f"Black Friday mismatch: {bf_dates_actual}"
    dd_cnt = int(cal_df["double_day_flag"].sum())
    assert dd_cnt == 24
    pub_cnt = int(cal_df["public_shopping_event_flag"].sum())
    assert pub_cnt == 26
    int_cnt = int(cal_df["internal_supersale_campaign_flag"].sum())
    assert int_cnt == 42

    match_dist = cal_df["public_vs_internal_match_status"].value_counts().to_dict()
    assert sum(match_dist.values()) == 731

    # Kiểm tra đối chiếu cụ thể 14 chiến dịch CP043–CP056 với lịch công khai
    matched_public_dates = sorted(cal_df.loc[cal_df["public_vs_internal_match_status"] == "MATCHED_PUBLIC_AND_INTERNAL", "date"].tolist())
    unmatched_public_dates = sorted(cal_df.loc[cal_df["public_vs_internal_match_status"] == "PUBLIC_SHOPPING_DAY_NO_INTERNAL_EMAIL", "date"].tolist())

    # Mô tả giao thoa KOL / Siêu sale / Ngày lễ (chỉ mô tả thời điểm, không kết luận nhân quả)
    kol_days = set()
    for _, r in kol_camps.iterrows():
        kol_days.update(expand_dates(r["start_date"], r["end_date"]))
    hol_set = set(vn_holidays.keys())
    int_sale_set = set(internal_sale_map.keys())
    pub_shop_set = set(cal_df.loc[cal_df["public_shopping_event_flag"] == 1, "date"])

    kol_int_sale_overlap = sorted(kol_days & int_sale_set)
    kol_pub_shop_overlap = sorted(kol_days & pub_shop_set)
    kol_hol_overlap = sorted(kol_days & hol_set)
    hol_int_sale_overlap = sorted(hol_set & int_sale_set)
    hol_pub_shop_overlap = sorted(hol_set & pub_shop_set)  # 01/01/2024 & 01/01/2025 (Tết DL trùng Double Day 01.01!)

    log.info("  [YC4 VERIFIED] 731 unique dates | double_day=%d | black_friday=%s | public_shopping=%d | internal_CP043_56=%d",
             dd_cnt, bf_dates_actual, pub_cnt, int_cnt)
    log.info("  [YC4 Match] %s", match_dist)
    log.info("  [YC4 Overlaps (descriptive only)] KOL∩InternalSale=%d (%s) | KOL∩PublicShop=%d | KOL∩Hol=%d | Hol∩InternalSale=%d | Hol∩PublicShop=%d (%s)",
             len(kol_int_sale_overlap), kol_int_sale_overlap, len(kol_pub_shop_overlap),
             len(kol_hol_overlap), len(hol_int_sale_overlap), len(hol_pub_shop_overlap), hol_pub_shop_overlap)

    # 4. Xây dựng Catalog v1.1 (26 dòng: 16 VERIFIED_SOURCE, 6 NOT_YET_COLLECTED, 4 ASSUMPTION_TO_VERIFY)
    # Bảo đảm: KHÔNG dùng campaigns.csv làm nguồn bên ngoài; MỌI VERIFIED_SOURCE đều có URL/DOI đích & ngày thu thập!
    catalog_rows = [
        # --- VERIFIED_SOURCE: NGÀY LỄ & LỊCH MUA SẮM CÔNG KHAI ---
        {
            "ext_id": "EXT-01",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC4 / Calendar",
            "domain": "Ngày lễ & Kỳ nghỉ VN",
            "dataset_or_indicator": "Lịch nghỉ lễ, Tết chính thức Việt Nam năm 2024 (18 ngày: Tết DL 01/01, Tết Giáp Thìn 08–14/02, Giỗ Tổ 18/04, 30/4–1/5 27/04–01/05, Quốc khánh 31/08–03/09)",
            "publisher_source": "Bộ Lao động – Thương binh và Xã hội (TB 5015/TB-LĐTBXH, 1570/TB-BLĐTBXH) & Bộ luật Lao động 2019 Điều 112",
            "url": "https://thuvienphapluat.vn (cổng văn bản dẫn Thông báo 5015/TB-LĐTBXH & 1570/TB-BLĐTBXH)",
            "url_granularity": "PUBLISHER_PORTAL_REDIRECT_ONLY",
            "published_date": "22/11/2023 & 12/04/2024",
            "collected_date": "16/12/2026",
            "time_scope": "01/01/2024 – 31/12/2024",
            "geo_scope": "Việt Nam (khu vực nhà nước; doanh nghiệp tư nhân tham chiếu)",
            "granularity": "Ngày (YYYY-MM-DD)",
            "denominator_or_unit": "Số ngày nghỉ lễ chính thức (ngày)",
            "sample_size_if_disclosed": "Không áp dụng (văn bản quy phạm/hành chính)",
            "confidence_level": "High",
            "notes": "Đã số hóa vào vn_public_holiday_flag (18 ngày năm 2024) trong BG2_B2.5_vn_calendar_2024_2025.csv.",
        },
        {
            "ext_id": "EXT-02",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC4 / Calendar",
            "domain": "Ngày lễ & Kỳ nghỉ VN",
            "dataset_or_indicator": "Lịch nghỉ lễ, Tết chính thức Việt Nam năm 2025 (20 ngày: Tết DL 01/01, Tết Ất Tỵ 25/01–02/02, Giỗ Tổ 07/04, 30/4–1/5 30/04–04/05, Quốc khánh 30/08–02/09)",
            "publisher_source": "Bộ Lao động – Thương binh và Xã hội (TB 6150/TB-BLĐTBXH) & Bộ luật Lao động 2019 Điều 112",
            "url": "https://thuvienphapluat.vn ; https://luatvietnam.vn (cổng văn bản dẫn Thông báo 6150/TB-BLĐTBXH)",
            "url_granularity": "PUBLISHER_PORTAL_REDIRECT_ONLY",
            "published_date": "03/12/2024",
            "collected_date": "16/12/2026",
            "time_scope": "01/01/2025 – 31/12/2025",
            "geo_scope": "Việt Nam (khu vực nhà nước; doanh nghiệp tư nhân tham chiếu)",
            "granularity": "Ngày (YYYY-MM-DD)",
            "denominator_or_unit": "Số ngày nghỉ lễ chính thức (ngày)",
            "sample_size_if_disclosed": "Không áp dụng (văn bản quy phạm/hành chính)",
            "confidence_level": "High",
            "notes": "Tết Ất Tỵ rơi cuối Tháng 1/2025 (khác Tháng 2/2024) — biến kiểm soát mùa vụ quan trọng cho Q1.",
        },
        {
            "ext_id": "EXT-03A",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC4",
            "domain": "Lịch siêu sale công khai (Black Friday)",
            "dataset_or_indicator": "Lịch Black Friday công khai (Thứ Sáu ngay sau Lễ Tạ ơn Hoa Kỳ): 2024-11-29 và 2025-11-28 (2 ngày)",
            "publisher_source": "Time and Date AS (timeanddate.com)",
            "url": "https://www.timeanddate.com/holidays/us/black-friday",
            "url_granularity": "EXACT_DEEP_LINK_OR_DOI",
            "published_date": "2024 & 2025",
            "collected_date": "16/12/2026",
            "time_scope": "2024-11-29 & 2025-11-28",
            "geo_scope": "Quốc tế / Phổ biến tại TMĐT Việt Nam",
            "granularity": "Ngày (YYYY-MM-DD)",
            "denominator_or_unit": "Cờ nhị phân black_friday_flag (0/1)",
            "sample_size_if_disclosed": "Không áp dụng (quy tắc lịch công khai)",
            "confidence_level": "High",
            "notes": "Tách biệt hoàn toàn khỏi campaigns.csv nội bộ; đối chiếu độc lập cho thấy khớp 2/2 với ngày kết thúc CP048 & CP055.",
        },
        {
            "ext_id": "EXT-03B",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC4",
            "domain": "Lịch siêu sale công khai (Ngày đôi TMĐT)",
            "dataset_or_indicator": "Lịch 24 ngày đôi công khai (01.01 đến 12.12 cho năm 2024 và năm 2025) theo quy ước sự kiện mua sắm ngày đôi TMĐT Đông Nam Á / Việt Nam",
            "publisher_source": "Quy ước lịch dương DD=MM & Hệ sinh thái sàn TMĐT VN (tham chiếu bối cảnh chiến dịch ngày đôi VECOM/Metric)",
            "url": "https://vecom.vn/bao-cao-ebi",
            "url_granularity": "EXACT_DEEP_LINK_OR_DOI",
            "published_date": "2024–2025",
            "collected_date": "16/12/2026",
            "time_scope": "01/01/2024 – 31/12/2025 (24 ngày đôi)",
            "geo_scope": "Việt Nam / Đông Nam Á",
            "granularity": "Ngày (YYYY-MM-DD)",
            "denominator_or_unit": "Cờ nhị phân double_day_flag (0/1)",
            "sample_size_if_disclosed": "Không áp dụng (lịch sự kiện thị trường)",
            "confidence_level": "High",
            "notes": "Tách hoàn toàn khỏi campaigns.csv nội bộ; đối chiếu cho thấy 12/24 ngày đôi khớp ngày đỉnh CP043–CP056 (trừ Black Friday), còn 12/24 ngày đôi (01.01, 02.02, 04.04, 05.05, 07.07, 08.08) không có chiến dịch Email riêng.",
        },
        # --- VERIFIED_SOURCE: THỊ TRƯỜNG TMĐT & THỜI TRANG TRỰC TUYẾN VN (YC1) ---
        {
            "ext_id": "EXT-04",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC1",
            "domain": "Thị trường TMĐT Việt Nam (Toàn ngành B2C)",
            "dataset_or_indicator": "Quy mô TMĐT bán lẻ B2C toàn thị trường VN: 2024 >25 tỷ USD (tăng >20%, ~9% tổng bán lẻ); 2025 ~31 tỷ USD (tăng 25,5%, ~10% tổng bán lẻ)",
            "publisher_source": "Bộ Công Thương – Cục Thương mại điện tử và Kinh tế số (iDEA)",
            "url": "https://idea.gov.vn ; https://moit.gov.vn (cổng chính thức Cục TMĐT & KTS / Bộ Công Thương)",
            "url_granularity": "PUBLISHER_PORTAL_REDIRECT_ONLY",
            "published_date": "2024–2025",
            "collected_date": "15/12/2026 (tái xác minh 16/12/2026)",
            "time_scope": "Năm 2024 & Năm 2025",
            "geo_scope": "Việt Nam (toàn thị trường B2C: sàn + website D2C + mạng xã hội)",
            "granularity": "Năm (YYYY)",
            "denominator_or_unit": "Tỷ USD & % tăng trưởng YoY",
            "sample_size_if_disclosed": "Tổng hợp quản lý nhà nước & khảo sát doanh nghiệp toàn quốc (không công bố cỡ mẫu chi tiết trong bản tóm tắt)",
            "confidence_level": "High",
            "notes": "Phạm vi toàn ngành TMĐT B2C, KHÔNG suy rộng thành quy mô riêng ngành thời trang online. Lưu ý: công cụ tìm kiếm chỉ cung cấp redirect link nên dẫn về chuyên mục chính thức moit.gov.vn/idea.gov.vn.",
        },
        {
            "ext_id": "EXT-05",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC1",
            "domain": "Thị trường TMĐT Việt Nam (Toàn ngành B2C)",
            "dataset_or_indicator": "Quy mô bán lẻ trực tuyến VN theo Báo cáo EBI: 2024 = 32 tỷ USD (+27%, EBI 2025); 2025 = 38,5 tỷ USD (+21%, EBI 2026)",
            "publisher_source": "Hiệp hội Thương mại điện tử Việt Nam (VECOM – EBI 2025 & EBI 2026)",
            "url": "https://vecom.vn/bao-cao-ebi",
            "url_granularity": "EXACT_DEEP_LINK_OR_DOI",
            "published_date": "2025 (EBI 2025) & 05/2026 (EBI 2026)",
            "collected_date": "15/12/2026 (tái xác minh 16/12/2026)",
            "time_scope": "Năm 2024 & Năm 2025",
            "geo_scope": "Việt Nam (toàn quốc, 63 địa phương / đơn vị hành chính mới)",
            "granularity": "Năm (YYYY)",
            "denominator_or_unit": "Tỷ USD & % tăng trưởng YoY",
            "sample_size_if_disclosed": "Khảo sát doanh nghiệp toàn quốc theo mô hình EBI (chưa truy cập PDF toàn văn để ghi chính xác số doanh nghiệp)",
            "confidence_level": "High",
            "notes": "Khác phương pháp ước lượng với Bộ Công Thương (EXT-04); không gộp lẫn 2 chuỗi số liệu và không suy rộng xuống riêng ngành thời trang.",
        },
        {
            "ext_id": "EXT-06",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC1",
            "domain": "Kênh Sàn TMĐT & Shoppertainment VN",
            "dataset_or_indicator": "Doanh số 4 sàn TMĐT lớn VN năm 2025 (Shopee, TikTok Shop, Lazada, Tiki) = 429,7 nghìn tỷ VNĐ (+34,75% doanh số); 3,94 tỷ sản phẩm (+15,23%); số shop có đơn giảm 7,43% (~601.700 shop)",
            "publisher_source": "Metric.vn (Báo cáo Thị trường Thương mại Điện tử Việt Nam 2025)",
            "url": "https://metric.vn (thông cáo Báo cáo Thị trường TMĐT VN 2025; bản PDF đầy đủ trả phí)",
            "url_granularity": "PUBLISHER_PORTAL_REDIRECT_ONLY",
            "published_date": "Đầu năm 2026 (dữ liệu 2025)",
            "collected_date": "15/12/2026 (tái xác minh 16/12/2026)",
            "time_scope": "01/01/2025 – 31/12/2025",
            "geo_scope": "Việt Nam – phạm vi 4 sàn (Shopee, TikTok Shop, Lazada, Tiki)",
            "granularity": "Năm (YYYY)",
            "denominator_or_unit": "Nghìn tỷ VNĐ, tỷ sản phẩm, % YoY",
            "sample_size_if_disclosed": "~601.700 gian hàng có phát sinh đơn hàng trên 4 sàn",
            "confidence_level": "Medium",
            "notes": "Phản ánh kênh Sàn TMĐT & Shoppertainment (TikTok Shop); KHÔNG bao gồm doanh thu website D2C riêng như coolmate.me. Trích từ thông cáo công khai (bản PDF đầy đủ trả phí).",
        },
        {
            "ext_id": "EXT-07",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC1",
            "domain": "Kinh tế vĩ mô & Bán lẻ May mặc VN",
            "dataset_or_indicator": "Tổng mức bán lẻ hàng hóa & dịch vụ tiêu dùng VN: 2024 = 6.391 nghìn tỷ VNĐ (+9,0%); 2025 = 7.008,9 nghìn tỷ VNĐ (+9,2% danh nghĩa / +6,7% thực); bán lẻ hàng hóa 5.335,1 nghìn tỷ (+8,0%), riêng hàng may mặc +9,1%",
            "publisher_source": "Cục Thống kê / Tổng cục Thống kê Việt Nam (GSO)",
            "url": "https://www.gso.gov.vn ; https://vneconomy.vn (cổng Cục/Tổng cục Thống kê & báo chí kinh tế dẫn nguồn GSO)",
            "url_granularity": "PUBLISHER_PORTAL_REDIRECT_ONLY",
            "published_date": "01/2025 & 01/2026",
            "collected_date": "16/12/2026",
            "time_scope": "Năm 2024 & Năm 2025",
            "geo_scope": "Việt Nam (toàn quốc, bao gồm cả bán lẻ truyền thống & trực tuyến)",
            "granularity": "Năm (YYYY)",
            "denominator_or_unit": "Nghìn tỷ VNĐ & % tăng trưởng YoY",
            "sample_size_if_disclosed": "Thống kê quốc gia chính thức",
            "confidence_level": "High",
            "notes": "Tăng trưởng +9,1% nhóm hàng may mặc năm 2025 bao gồm cả offline + online; không tách riêng kênh trực tuyến.",
        },
        {
            "ext_id": "EXT-08",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC1",
            "domain": "Ngành Thời trang Trực tuyến VN (Kênh Sàn TMĐT)",
            "dataset_or_indicator": "Ngành hàng Thời trang chính hãng (quần, áo, váy đầm; loại trừ phụ kiện, đồ thể thao, hàng không thương hiệu) trên 3 sàn Shopee, Lazada, Tiki đạt 9.069 tỷ VNĐ (+21% YoY) trong H1/2025",
            "publisher_source": "YouNet ECI (thành viên YouNet Group)",
            "url": "https://younetgroup.com ; https://youneteci.com (nguồn công bố chính thức YouNet ECI, tái xác minh 16/12/2026)",
            "url_granularity": "PUBLISHER_PORTAL_REDIRECT_ONLY",
            "published_date": "2025",
            "collected_date": "15/12/2026 (nâng cấp nguồn gốc 16/12/2026)",
            "time_scope": "H1/2025 (01/01/2025 – 30/06/2025)",
            "geo_scope": "Việt Nam – phạm vi 3 sàn Shopee, Lazada, Tiki (chưa gồm TikTok Shop & D2C website)",
            "granularity": "Nửa năm (H1/2025)",
            "denominator_or_unit": "Tỷ VNĐ & % tăng trưởng YoY",
            "sample_size_if_disclosed": "Quét dữ liệu gian hàng chính hãng trên 3 sàn (nguồn công khai không nêu tổng số gian hàng chính xác)",
            "confidence_level": "Medium",
            "notes": "Là số liệu công khai duy nhất xác minh được riêng cho ngành thời trang chính hãng online VN; chỉ phủ H1/2025 trên 3 sàn (KHÔNG suy rộng thành cả năm 2024–2025 hay kênh D2C website; xem EXT-16).",
        },
        {
            "ext_id": "EXT-09",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC1 / YC2",
            "domain": "Chính sách & Kênh bán Đối thủ VN",
            "dataset_or_indicator": "Mô hình kênh & chính sách đổi trả hiện hành (15/12/2026): Coolmate (D2C + sàn, 60 ngày bất kỳ lý do), Routine (Omnichannel + sàn, 30 ngày nguyên tem, đổi 1 lần, không áp dụng giảm >=30%), YODY (Omnichannel + livestream sàn, đổi trả online/cửa hàng — số ngày chưa đủ bằng chứng trực tiếp)",
            "publisher_source": "Coolmate, Routine, YODY (trang chính thức doanh nghiệp)",
            "url": "https://www.coolmate.me/page/dich-vu-60-ngay-doi-tra ; https://routine.vn ; https://yody.vn",
            "url_granularity": "MIXED_DEEP_LINK_AND_PORTAL",
            "published_date": "Chính sách hiện hành tại ngày truy cập",
            "collected_date": "15/12/2026",
            "time_scope": "Tại thời điểm 15/12/2026 (cần phân biệt lịch sử 2024–2025)",
            "geo_scope": "Việt Nam",
            "granularity": "Tài liệu tham chiếu (Context-only)",
            "denominator_or_unit": "Số ngày đổi trả & điều kiện áp dụng",
            "sample_size_if_disclosed": "Không áp dụng (chính sách công bố của 3 thương hiệu)",
            "confidence_level": "Medium",
            "notes": "Thể hiện rõ khác biệt mô hình kênh D2C thuần số (Coolmate) vs Omnichannel (YODY, Routine). Thời hạn đổi trả của YODY giữ trạng thái chưa đủ bằng chứng trực tiếp.",
        },
        # --- VERIFIED_SOURCE: CHUẨN NGÀNH CHUYỂN ĐỔI & TRẢ HÀNG ĐÃ TÁCH ĐỘC LẬP (YC2) ---
        {
            "ext_id": "EXT-10A",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC2",
            "domain": "Chuẩn ngành CVR – THỜI TRANG (Quốc tế)",
            "dataset_or_indicator": "IRP Commerce Fashion Clothing & Accessories Conversion Rate: 1,29% – 1,89% (dao động theo tháng trong 2024–2025, cao hơn vào Q4)",
            "publisher_source": "IRP Commerce (Ecommerce Market Data Centre)",
            "url": "https://www.irpcommerce.com/en/gb/ecommercemarketdata.htm",
            "url_granularity": "EXACT_DEEP_LINK_OR_DOI",
            "published_date": "Cập nhật hàng tháng 2024–2025",
            "collected_date": "15/12/2026",
            "time_scope": "2024–2025",
            "geo_scope": "Anh & Ireland (UK/IE)",
            "granularity": "Tháng (Context-only)",
            "denominator_or_unit": "Session-based CVR = Transactions / Total Sessions × 100%",
            "sample_size_if_disclosed": "Không công bố chính xác số cửa hàng trong bản tóm tắt công khai (chỉ nêu nhóm nhà bán lẻ TMĐT SMB UK/IE — không tự suy ra)",
            "confidence_level": "High",
            "notes": "Chuẩn RIÊNG NGÀNH THỜI TRANG và cùng mẫu số theo phiên với KPI-03; tuy nhiên khác thị trường (UK/IE vs VN) nên CHỈ dùng đặt ngữ cảnh, không đại diện cho thị trường VN.",
        },
        {
            "ext_id": "EXT-10B",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC2",
            "domain": "Chuẩn ngành CVR – THỜI TRANG (Quốc tế)",
            "dataset_or_indicator": "Dynamic Yield XP² Fashion, Accessories & Apparel Conversion Rate: ~2,74% – 3,06% (tùy cửa sổ 12 tháng trượt 2024–2025)",
            "publisher_source": "Dynamic Yield by Mastercard (Experience Index – XP²)",
            "url": "https://www.dynamicyield.com/ (báo cáo XP² Benchmarks – xác minh qua tổng hợp công khai ngày 16/12/2026)",
            "url_granularity": "PUBLISHER_PORTAL_REDIRECT_ONLY",
            "published_date": "2024–2025",
            "collected_date": "15/12/2026 (tái xác minh 16/12/2026)",
            "time_scope": "2024–2025 (cửa sổ 12 tháng trượt)",
            "geo_scope": "Toàn cầu (Global – thiên về doanh nghiệp trung bình & lớn)",
            "granularity": "Tháng / 12 tháng trượt (Context-only)",
            "denominator_or_unit": "Visitor/User-based CVR = Completed Purchases / Visitors × 100%",
            "sample_size_if_disclosed": "Nguồn công bố theo dõi hàng trăm thương hiệu toàn cầu (không tự suy con số chính xác từng kỳ khi chưa tải bảng gốc)",
            "confidence_level": "Medium",
            "notes": "Chuẩn RIÊNG NGÀNH THỜI TRANG nhưng khác mẫu số (Visitor-based > Session-based) nên KHÔNG so trực tiếp với KPI-03 Session CVR (chỉ tham chiếu cạnh Visitor CVR ở B2.4) và không đại diện cho thị trường VN.",
        },
        {
            "ext_id": "EXT-10C",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC2",
            "domain": "Chuẩn ngành Trả hàng – BÁN LẺ NÓI CHUNG (Quốc tế, 2024)",
            "dataset_or_indicator": "NRF 2024 US Retail Returns: Tổng bán lẻ Mỹ = 16,9% ($890 tỷ); riêng bán lẻ trực tuyến (Online toàn ngành) ≈ 20%",
            "publisher_source": "National Retail Federation (NRF) & Happy Returns (Consumer Returns in the Retail Industry)",
            "url": "https://nrf.com/research/consumer-returns-in-the-retail-industry",
            "url_granularity": "EXACT_DEEP_LINK_OR_DOI",
            "published_date": "12/2024",
            "collected_date": "15/12/2026 (tái xác minh 16/12/2026)",
            "time_scope": "Năm 2024",
            "geo_scope": "Hoa Kỳ (US)",
            "granularity": "Năm (Context-only)",
            "denominator_or_unit": "Sales-dollar-based Return Rate = Giá trị hàng trả / Tổng doanh số × 100%",
            "sample_size_if_disclosed": "Không công bố cỡ mẫu chi tiết trong bản tóm tắt công khai (không tự suy ra)",
            "confidence_level": "High",
            "notes": "PHÂN BIỆT RÕ: Đây là chuẩn BÁN LẺ TRỰC TUYẾN NÓI CHUNG tại Mỹ theo % doanh số — KHÔNG phải chuẩn riêng ngành thời trang, KHÔNG cùng mẫu số với KPI-08A (Order Return Rate), và KHÔNG đại diện cho Việt Nam.",
        },
        {
            "ext_id": "EXT-10D",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC2",
            "domain": "Chuẩn ngành Trả hàng – BÁN LẺ NÓI CHUNG (Quốc tế, 2025)",
            "dataset_or_indicator": "NRF 2025 US Retail Returns: Tổng bán lẻ Mỹ = 15,8% ($849,9 tỷ); riêng bán lẻ trực tuyến (Online toàn ngành) = 19,3%",
            "publisher_source": "National Retail Federation (NRF) & Happy Returns (2025 Retail Returns Landscape)",
            "url": "https://nrf.com/research/2025-retail-returns-landscape",
            "url_granularity": "EXACT_DEEP_LINK_OR_DOI",
            "published_date": "2025",
            "collected_date": "15/12/2026 (tái xác minh 16/12/2026)",
            "time_scope": "Năm 2025",
            "geo_scope": "Hoa Kỳ (US)",
            "granularity": "Năm (Context-only)",
            "denominator_or_unit": "Sales-dollar-based Return Rate = Giá trị hàng trả / Tổng doanh số × 100%",
            "sample_size_if_disclosed": "Không công bố cỡ mẫu chi tiết trong bản tóm tắt công khai (không tự suy ra)",
            "confidence_level": "High",
            "notes": "Chuẩn BÁN LẺ TRỰC TUYẾN NÓI CHUNG tại Mỹ năm 2025 (không phải riêng thời trang, khác mẫu số KPI-08A/08B, không đại diện cho VN). Ghi nhận thêm 82% người tiêu dùng Mỹ coi đổi trả miễn phí là yếu tố quan trọng.",
        },
        # --- VERIFIED_SOURCE: TÀI LIỆU KỸ THUẬT MÔ HÌNH PHÂN BỔ / INCREMENTALITY / MMM (YC3) ---
        {
            "ext_id": "EXT-17",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC3",
            "domain": "Tài liệu kỹ thuật – Attribution & Incrementality",
            "dataset_or_indicator": "Gordon, Zettelmeyer, Bhargava & Chapsky (2019) – 'A Comparison of Approaches to Advertising Measurement: Evidence from Big Field Experiments at Facebook' (Marketing Science, 38(2), 193–225)",
            "publisher_source": "INFORMS – Marketing Science (Tạp chí học thuật peer-reviewed)",
            "url": "https://doi.org/10.1287/mksc.2018.1135",
            "url_granularity": "EXACT_DEEP_LINK_OR_DOI",
            "published_date": "03–04/2019",
            "collected_date": "15/12/2026 (tái xác minh 16/12/2026)",
            "time_scope": "Nghiên cứu thực nghiệm 15 chiến dịch lớn tại Facebook",
            "geo_scope": "Phương pháp học thuật chuẩn quốc tế",
            "granularity": "Tài liệu phương pháp (Methodology Reference)",
            "denominator_or_unit": "Incremental Lift / Causal ROAS vs Observational Attribution",
            "sample_size_if_disclosed": "15 thí nghiệm thực địa quy mô lớn (RCT) trên Facebook",
            "confidence_level": "High",
            "notes": "Hỗ trợ Q2/BG4: Chứng minh mô hình quan sát/Last-click sai lệch lớn do thiên lệch chọn mẫu (selection bias) ở Retargeting & Brand → cơ sở tách Attributed Revenue khỏi Incremental Revenue và bác bỏ suy diễn nhân quả từ ROAS cao (ST-01).",
        },
        {
            "ext_id": "EXT-18",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC3",
            "domain": "Tài liệu kỹ thuật – Attribution & Incrementality",
            "dataset_or_indicator": "Gordon, Moakler & Zettelmeyer (2023) – 'Close Enough? A Large-Scale Exploration of Non-Experimental Approaches to Advertising Measurement' (Marketing Science, 42(4), 768–793)",
            "publisher_source": "INFORMS – Marketing Science (Tạp chí học thuật peer-reviewed)",
            "url": "https://doi.org/10.1287/mksc.2022.1413",
            "url_granularity": "EXACT_DEEP_LINK_OR_DOI",
            "published_date": "07–08/2023",
            "collected_date": "15/12/2026",
            "time_scope": "Phân tích tổng hợp 663 thí nghiệm quảng cáo",
            "geo_scope": "Phương pháp học thuật chuẩn quốc tế",
            "granularity": "Tài liệu phương pháp (Methodology Reference)",
            "denominator_or_unit": "Sai số đo lường giữa phi thực nghiệm và RCT",
            "sample_size_if_disclosed": "663 thí nghiệm quảng cáo ngẫu nhiên (RCT)",
            "confidence_level": "High",
            "notes": "Hỗ trợ Q2 & Q8/BG4–BG5: Chứng minh ước lượng phi thực nghiệm không đủ độ tin cậy để cam kết doanh thu tăng thêm khi tái phân bổ ngân sách lớn → cơ sở trình bày Q8 dưới dạng mô phỏng có điều kiện kèm khoảng bất định và khuyến nghị chạy thử nghiệm thực địa (geo/holdout test).",
        },
        {
            "ext_id": "EXT-19",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC3",
            "domain": "Tài liệu kỹ thuật – Causal Impact / Time-Series Attribution",
            "dataset_or_indicator": "Brodersen, Gallusser, Koehler, Remy & Scott (2015) – 'Inferring causal impact using Bayesian structural time-series models' (The Annals of Applied Statistics, 9(1), 247–274)",
            "publisher_source": "Institute of Mathematical Statistics / Google Research",
            "url": "https://doi.org/10.1214/14-AOAS788 ; https://arxiv.org/abs/1506.00356",
            "url_granularity": "EXACT_DEEP_LINK_OR_DOI",
            "published_date": "03/2015",
            "collected_date": "15/12/2026",
            "time_scope": "Phương pháp chuỗi thời gian phản thực (BSTS)",
            "geo_scope": "Phương pháp thống kê chuẩn quốc tế",
            "granularity": "Tài liệu phương pháp (Methodology Reference)",
            "denominator_or_unit": "Hiệu ứng gia tăng hậu can thiệp (Counterfactual Lift + Credible Interval)",
            "sample_size_if_disclosed": "Không áp dụng (bài báo phương pháp luận thống kê)",
            "confidence_level": "High",
            "notes": "Hỗ trợ Q4/BG4: Cơ sở xây dựng đường cơ sở phản thực (BSTS) đo tác động KOL/KOC có độ trễ 11–15 ngày và bao phủ phiên không gắn mã theo dõi, với điều kiện bắt buộc kiểm soát đồng thời ngày lễ & siêu sale (tránh nhiễu từ 5 ngày KOL∩Siêu sale và 8 ngày KOL∩Lễ).",
        },
        {
            "ext_id": "EXT-20",
            "category_classification": "VERIFIED_SOURCE",
            "requirement_mapping": "YC3",
            "domain": "Tài liệu kỹ thuật – Marketing Mix Modeling (MMM)",
            "dataset_or_indicator": "Google Meridian Open-Source Bayesian MMM Documentation (2024–2025) & Jin, Wang, Sun, Chan & Koehler (2017) – 'Bayesian Methods for Media Mix Modeling with Carryover and Shape Effects'",
            "publisher_source": "Google Research / Google Meridian Team",
            "url": "https://developers.google.com/meridian ; https://github.com/google/meridian",
            "url_granularity": "EXACT_DEEP_LINK_OR_DOI",
            "published_date": "2017 & 2024–2025",
            "collected_date": "15/12/2026 (tái xác minh 16/12/2026)",
            "time_scope": "Khung MMM mã nguồn mở hiện hành 2024–2025",
            "geo_scope": "Tài liệu kỹ thuật chuẩn quốc tế",
            "granularity": "Tài liệu phương pháp (Methodology Reference)",
            "denominator_or_unit": "Adstock carryover, Hill saturation curve, Marginal ROAS",
            "sample_size_if_disclosed": "Không áp dụng (tài liệu kỹ thuật & mã nguồn mở)",
            "confidence_level": "High",
            "notes": "Hỗ trợ Q2 & Q8/BG4–BG5: Cung cấp chuẩn mô hình hóa hiệu ứng trễ (adstock), lợi suất biên giảm dần (Hill curve) và yêu cầu kiểm tra tính nhận diện kênh (identifiability) + hiệu chỉnh bằng thí nghiệm (calibration) trước khi tối ưu hóa ngân sách.",
        },
        # --- NOT_YET_COLLECTED (6 mục — bổ sung EXT-16 cho YC1) ---
        {
            "ext_id": "EXT-16",
            "category_classification": "NOT_YET_COLLECTED",
            "requirement_mapping": "YC1",
            "domain": "Thị trường Thời trang Trực tuyến VN (Cả năm 2024–2025 theo kênh)",
            "dataset_or_indicator": "Quy mô và tăng trưởng riêng ngành thời trang trực tuyến Việt Nam cho cả năm 2024 và cả năm 2025 phân rã đầy đủ theo 3 kênh: Website D2C / Sàn TMĐT / Social Commerce",
            "publisher_source": "Chưa có báo cáo công khai miễn phí đầy đủ theo kênh (YouNet ECI/Metric/Statista trả phí)",
            "url": "N/A – Chưa thu thập (không suy rộng từ số liệu toàn ngành TMĐT EXT-04/05/06)",
            "published_date": "N/A",
            "collected_date": "N/A (Chưa thu thập)",
            "time_scope": "Dự kiến 2024 & 2025",
            "geo_scope": "Việt Nam",
            "granularity": "Năm × Kênh bán",
            "denominator_or_unit": "Tỷ VNĐ / % thị phần kênh",
            "sample_size_if_disclosed": "N/A",
            "confidence_level": "N/A",
            "notes": "Ghi rõ NOT_YET_COLLECTED theo đúng nguyên tắc YC1; tuyệt đối không suy rộng tỷ trọng từ toàn thị trường TMĐT (EXT-04/05/06) hay từ H1/2025 trên 3 sàn (EXT-08).",
        },
        {
            "ext_id": "EXT-11",
            "category_classification": "NOT_YET_COLLECTED",
            "requirement_mapping": "Enrichment",
            "domain": "Mùa vụ & Thời tiết thực đo",
            "dataset_or_indicator": "Nhiệt độ trung bình/tối thiểu theo ngày và lượng mưa khu vực Hà Nội – TP.HCM 2024–2025",
            "publisher_source": "NCHMF / Open-Meteo Historical Weather API (chưa thu thập)",
            "url": "N/A – Chưa thu thập",
            "published_date": "N/A",
            "collected_date": "N/A (Chưa thu thập)",
            "time_scope": "Dự kiến 01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam (Bắc / Nam)",
            "granularity": "Ngày × Khu vực",
            "denominator_or_unit": "°C, mm mưa",
            "sample_size_if_disclosed": "N/A",
            "confidence_level": "N/A",
            "notes": "Dữ liệu nội bộ orders.csv/customers.csv không có cột tỉnh/thành giao hàng nên không thể ghép chính xác theo khu vực.",
        },
        {
            "ext_id": "EXT-12",
            "category_classification": "NOT_YET_COLLECTED",
            "requirement_mapping": "Enrichment",
            "domain": "Xu hướng tìm kiếm (Search Demand)",
            "dataset_or_indicator": "Chuỗi chỉ số Google Trends theo tuần/ngày cho từ khóa 'Coolmate' và danh mục thời trang nam 2024–2025",
            "publisher_source": "Google Trends (chưa xuất CSV chuỗi thời gian)",
            "url": "https://trends.google.com (chưa trích xuất chuỗi số liệu)",
            "published_date": "N/A",
            "collected_date": "N/A (Chưa thu thập)",
            "time_scope": "Dự kiến 01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam (VN)",
            "granularity": "Tuần / Ngày",
            "denominator_or_unit": "Chỉ số tương đối 0–100",
            "sample_size_if_disclosed": "N/A",
            "confidence_level": "N/A",
            "notes": "Hữu ích làm biến kiểm soát nhu cầu thương hiệu tự nhiên cho Q2 và Q4 nếu Con người cung cấp file xuất.",
        },
        {
            "ext_id": "EXT-13",
            "category_classification": "NOT_YET_COLLECTED",
            "requirement_mapping": "Enrichment",
            "domain": "Cạnh tranh & Giá theo thời gian",
            "dataset_or_indicator": "Lịch khuyến mãi và biến động giá bán theo ngày của đối thủ (YODY, Routine, Owen) trong 2024–2025",
            "publisher_source": "Chưa có nguồn công khai chuỗi lịch sử theo ngày",
            "url": "N/A – Chưa thu thập",
            "published_date": "N/A",
            "collected_date": "N/A (Chưa thu thập)",
            "time_scope": "Dự kiến 01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam",
            "granularity": "Ngày / Chiến dịch",
            "denominator_or_unit": "VNĐ / % giảm giá",
            "sample_size_if_disclosed": "N/A",
            "confidence_level": "N/A",
            "notes": "Biến gây nhiễu không quan sát được (unobserved competitor confounding).",
        },
        {
            "ext_id": "EXT-14",
            "category_classification": "NOT_YET_COLLECTED",
            "requirement_mapping": "YC2",
            "domain": "Chuẩn CVR, Trả hàng & CPC/CPM – D2C Thời trang nam VN",
            "dataset_or_indicator": "Chuẩn ngành tỷ lệ chuyển đổi (CVR), tỷ lệ trả hàng riêng ngành thời trang online/D2C Việt Nam và CPM/CPC theo tháng 2024–2025",
            "publisher_source": "Chưa có báo cáo công khai chuẩn hóa phương pháp cho D2C thời trang Việt Nam",
            "url": "N/A – Chưa thu thập",
            "published_date": "N/A",
            "collected_date": "N/A (Chưa thu thập)",
            "time_scope": "Dự kiến 2024–2025",
            "geo_scope": "Việt Nam",
            "granularity": "Tháng / Năm",
            "denominator_or_unit": "%, VNĐ",
            "sample_size_if_disclosed": "N/A",
            "confidence_level": "N/A",
            "notes": "Không tự bịa đặt chuẩn VN và không dùng chuẩn quốc tế (EXT-10A–D) thay thế cho thị trường VN.",
        },
        {
            "ext_id": "EXT-15",
            "category_classification": "NOT_YET_COLLECTED",
            "requirement_mapping": "YC1",
            "domain": "Kinh tế vĩ mô cấp tháng",
            "dataset_or_indicator": "Chuỗi chỉ số CPI nhóm may mặc và tổng mức bán lẻ GSO cấp 24 tháng (01/2024–12/2025)",
            "publisher_source": "Cục/Tổng cục Thống kê Việt Nam (GSO)",
            "url": "https://www.gso.gov.vn (mới thu thập cấp năm ở EXT-07; chưa số hóa đủ 24 tháng)",
            "published_date": "Hàng tháng 2024–2025",
            "collected_date": "N/A (Mới có cấp năm)",
            "time_scope": "01/2024 – 12/2025",
            "geo_scope": "Việt Nam",
            "granularity": "Tháng (YYYY-MM)",
            "denominator_or_unit": "Chỉ số giá (%) & nghìn tỷ VNĐ",
            "sample_size_if_disclosed": "N/A",
            "confidence_level": "N/A",
            "notes": "Bổ sung nếu muốn kiểm soát biến động sức mua từng tháng trong Q1.",
        },
        # --- ASSUMPTION_TO_VERIFY (4 mục) ---
        {
            "ext_id": "ASM-01",
            "category_classification": "ASSUMPTION_TO_VERIFY",
            "requirement_mapping": "YC4",
            "domain": "Chiến dịch mua sắm & Siêu sale",
            "dataset_or_indicator": "Giả định 14 chiến dịch Email nội bộ (CP043–CP056, 42 ngày) đại diện đầy đủ các đợt siêu sale thực tế của Coolmate trong 2024–2025",
            "publisher_source": "Giả định phân tích nội bộ (cần kiểm chứng trên orders/sessions tại BG5)",
            "url": "N/A – Giả định cần kiểm chứng",
            "published_date": "N/A",
            "collected_date": "16/12/2026",
            "time_scope": "01/01/2024 – 31/12/2025",
            "geo_scope": "Coolmate nội bộ",
            "granularity": "Ngày (YYYY-MM-DD)",
            "denominator_or_unit": "Cờ siêu sale",
            "sample_size_if_disclosed": "N/A",
            "confidence_level": "Low (Cần kiểm chứng)",
            "notes": "Cần kiểm chứng xem 12 ngày đôi công khai không có Email (01.01, 02.02, 04.04, 05.05, 07.07, 08.08) có đột biến discount/traffic trong dữ liệu thực tế không.",
        },
        {
            "ext_id": "ASM-02",
            "category_classification": "ASSUMPTION_TO_VERIFY",
            "requirement_mapping": "Enrichment",
            "domain": "Mùa vụ danh mục sản phẩm",
            "dataset_or_indicator": "Giả định phân mùa lịch (Xuân/Hè/Thu/Đông) tương quan với cơ cấu doanh số 9 danh mục sản phẩm Coolmate",
            "publisher_source": "Giả định nghiệp vụ thời trang",
            "url": "N/A – Giả định cần kiểm chứng",
            "published_date": "N/A",
            "collected_date": "16/12/2026",
            "time_scope": "01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam (khác biệt khí hậu Bắc/Nam)",
            "granularity": "Tháng / Quý",
            "denominator_or_unit": "Cơ cấu doanh số theo danh mục",
            "sample_size_if_disclosed": "N/A",
            "confidence_level": "Low (Cần kiểm chứng)",
            "notes": "Phải kiểm chứng bằng order_items theo tháng ở BG5; lưu ý rủi ro sai lệch vùng miền.",
        },
        {
            "ext_id": "ASM-03",
            "category_classification": "ASSUMPTION_TO_VERIFY",
            "requirement_mapping": "YC2",
            "domain": "Chính sách lịch sử 2024–2025",
            "dataset_or_indicator": "Giả định chính sách đổi trả công bố ngày 15/12/2026 (Coolmate 60 ngày, Routine 30 ngày) áp dụng nhất quán xuyên suốt 2024–2025",
            "publisher_source": "Giả định nối tiếp thời gian từ EXT-09",
            "url": "https://www.coolmate.me/page/dich-vu-60-ngay-doi-tra ; https://routine.vn",
            "url_granularity": "MIXED_DEEP_LINK_AND_PORTAL",
            "published_date": "N/A",
            "collected_date": "15/12/2026",
            "time_scope": "01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam",
            "granularity": "Kỳ phân tích",
            "denominator_or_unit": "Chính sách đổi trả",
            "sample_size_if_disclosed": "N/A",
            "confidence_level": "Medium (Cần xác nhận nghiệp vụ)",
            "notes": "Cần xác nhận nghiệp vụ về lịch sử chính sách 2024–2025.",
        },
        {
            "ext_id": "ASM-04",
            "category_classification": "ASSUMPTION_TO_VERIFY",
            "requirement_mapping": "YC4",
            "domain": "Lịch nghỉ lễ khu vực tư nhân & giao vận",
            "dataset_or_indicator": "Giả định lịch nghỉ lễ khu vực nhà nước (TB 5015, 1570, 6150) phản ánh thời điểm nghỉ và gián đoạn giao vận của khách hàng Coolmate",
            "publisher_source": "Giả định áp dụng từ EXT-01 & EXT-02",
            "url": "N/A – Giả định cần kiểm chứng",
            "published_date": "N/A",
            "collected_date": "16/12/2026",
            "time_scope": "01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam",
            "granularity": "Ngày (YYYY-MM-DD)",
            "denominator_or_unit": "Ngày nghỉ & cắt đơn vận chuyển",
            "sample_size_if_disclosed": "N/A",
            "confidence_level": "Medium (Cần kiểm chứng)",
            "notes": "Đơn vị giao vận thường cắt nhận hàng sớm hơn trước Tết 2–3 ngày.",
        },
    ]

    # Kiểm chứng tự động trên Catalog v1.1:
    # 1) Không trộn campaigns.csv làm nguồn ngoài
    # 2) Mọi dòng VERIFIED_SOURCE đều có URL đích (bắt đầu bằng https://) và ngày thu thập hợp lệ
    cat_df = pd.DataFrame(catalog_rows)
    cat_df["url_granularity"] = cat_df["url_granularity"].fillna("NOT_APPLICABLE")
    ver_df = cat_df[cat_df["category_classification"] == "VERIFIED_SOURCE"]
    assert not ver_df["url"].str.contains("campaigns.csv", case=False).any(), "Phát hiện trộn campaigns.csv vào VERIFIED_SOURCE!"
    assert ver_df["url"].str.startswith("https://").all(), "Có dòng VERIFIED_SOURCE thiếu URL https://!"
    assert (~ver_df["collected_date"].isin(["", "N/A"])).all(), "Có dòng VERIFIED_SOURCE thiếu ngày thu thập!"
    assert int((ver_df["requirement_mapping"] == "YC3").sum()) >= 2, "YC3 chưa đủ >= 2 nguồn kỹ thuật!"

    # 5. Xây dựng Bảng Đánh giá Tích hợp v1.1 (7 nhóm — bổ sung INT-07 cho YC3 Methodology)
    integration_rows = [
        {
            "integration_id": "INT-01",
            "ext_ids": "EXT-01, EXT-02",
            "external_dataset": "Lịch nghỉ lễ, Tết chính thức VN 2024–2025 (38 ngày lễ)",
            "join_grain": "Ngày (YYYY-MM-DD)",
            "join_key_external": "vn_calendar.date",
            "target_internal_tables": "ad_daily_spend (date); sessions (DATE(session_start)); orders (DATE(order_ts)); returns (return_date)",
            "coverage_check": "731/731 ngày (100% phủ ad_daily_spend 2024-01-01..2025-12-31); ngoại lệ 2 đơn & 5 events ngày 2026-01-01 ngoài phạm vi",
            "integration_readiness": "READY_FOR_JOIN",
            "limitations_and_bias_risks": "Dịch chuyển Tết Âm lịch giữa Tháng 2/2024 và Tháng 1/2025 gây sai lệch YoY tháng; chưa phản ánh lịch cắt vận chuyển hãng giao nhận; cần chuẩn hóa 237.120 dòng DD/MM/YYYY HH:MM ở BG3 trước khi ghép.",
            "recommended_use_in_analytics": "Biến điều khiển (vn_public_holiday_flag, pre_tet_window) cho Q1, Q4 và Q5.",
        },
        {
            "integration_id": "INT-02",
            "ext_ids": "EXT-03A, EXT-03B, ASM-01",
            "external_dataset": "Lịch mua sắm công khai độc lập (24 ngày đôi + 2 Black Friday: 2024-11-29 & 2025-11-28) đối chiếu riêng với 14 chiến dịch Email nội bộ CP043–CP056 (42 ngày)",
            "join_grain": "Ngày (YYYY-MM-DD)",
            "join_key_external": "vn_calendar.date (cột riêng: double_day_flag, black_friday_flag vs internal_supersale_campaign_flag)",
            "target_internal_tables": "sessions; orders; ad_daily_spend; campaigns",
            "coverage_check": "731/731 ngày: 14 ngày khớp cả công khai & nội bộ (12 ngày đôi + 2 Black Friday), 28 ngày khởi động nội bộ (pre-sale), 12 ngày đôi công khai không có Email campaign, 677 ngày thường. Mô tả trùng lặp: 5 ngày KOL∩InternalSale, 8 ngày KOL∩Lễ (không kết luận nhân quả).",
            "integration_readiness": "READY_FOR_JOIN",
            "limitations_and_bias_risks": "Không dùng lịch chiến dịch nội bộ thay thế lịch ngày đôi/Black Friday công khai; cảnh giác hiệu ứng kéo cầu (pull-forward), selection bias (Q7), 14 chiến dịch Email thiếu spend; giao thoa ngày KOL/siêu sale/lễ chỉ ở mức mô tả trước khi mô hình hóa ở BG4/BG5.",
            "recommended_use_in_analytics": "Tách cohort siêu sale vs ngày thường (Q7), kiểm định H0b/H1b (Q1) và biến kiểm soát trong BSTS Q4.",
        },
        {
            "integration_id": "INT-03",
            "ext_ids": "EXT-04, EXT-05, EXT-06, EXT-07, EXT-08",
            "external_dataset": "Bối cảnh thị trường TMĐT VN (MOIT, VECOM EBI, Metric 4 sàn), Bán lẻ GSO & Thời trang chính hãng 3 sàn H1/2025 (YouNet ECI)",
            "join_grain": "Năm (YYYY) / Nửa năm (H1/2025)",
            "join_key_external": "year (2024, 2025) – CHỈ ĐỐI CHIẾU NGỮ CẢNH",
            "target_internal_tables": "Tổng hợp năm/nửa năm từ orders (order_status='Đã giao') & sessions",
            "coverage_check": "2/2 năm cho MOIT/VECOM/GSO; 1/2 năm (2025) cho Metric 4 sàn; H1/2025 (3 sàn) cho YouNet ECI thời trang chính hãng",
            "integration_readiness": "CONTEXT_ONLY_NO_DIRECT_JOIN",
            "limitations_and_bias_risks": "Grain mismatch (Năm vs Ngày); khác biệt phạm vi kênh bán (toàn B2C / 3–4 sàn TMĐT / online+offline vs website D2C thuần thời trang nam); KHÔNG suy rộng thành quy mô riêng ngành thời trang online cả năm 2024–2025 (xem EXT-16).",
            "recommended_use_in_analytics": "Đặt ngữ cảnh tăng trưởng 2024→2025 tại Q1 và Báo cáo Ban Giám đốc (BG9).",
        },
        {
            "integration_id": "INT-04",
            "ext_ids": "EXT-09, EXT-10A, EXT-10B, EXT-10C, EXT-10D, ASM-03",
            "external_dataset": "Đối thủ VN (Routine/YODY) & Chuẩn ngành Quốc tế tách độc lập (IRP Fashion CVR, Dynamic Yield XP² Fashion CVR, NRF 2024 & 2025 General Online Retail Return Rate)",
            "join_grain": "Kỳ tham chiếu (Non-joinable)",
            "join_key_external": "Không nối dòng dữ liệu (Benchmark Reference Only)",
            "target_internal_tables": "Kết quả tổng hợp KPI-03 (Session CVR), Visitor CVR (B2.4), KPI-08A (Order Return Rate), Q6",
            "coverage_check": "4 dòng chuẩn quốc tế tách độc lập, phân rõ chuẩn Thời trang (EXT-10A/B) vs Bán lẻ online nói chung (EXT-10C/D)",
            "integration_readiness": "CONTEXT_ONLY_NO_DIRECT_JOIN",
            "limitations_and_bias_risks": "TUYỆT ĐỐI không coi chuẩn UK/US/Global là chuẩn đại diện cho thị trường VN; không so nhầm mẫu số (Session CVR vs Visitor CVR vs % Sales-dollar Return); không đồng nhất chính sách truy cập 15/12/2026 với lịch sử 2024–2025.",
            "recommended_use_in_analytics": "Tham chiếu bối cảnh kèm đầy đủ mẫu số, phạm vi địa lý và năm.",
        },
        {
            "integration_id": "INT-07",
            "ext_ids": "EXT-17, EXT-18, EXT-19, EXT-20",
            "external_dataset": "4 tài liệu kỹ thuật chuẩn về Marketing Attribution, Incrementality, BSTS & Bayesian MMM (Gordon 2019, Gordon 2023, Brodersen 2015, Google Meridian / Jin 2017)",
            "join_grain": "Khung phương pháp luận (Methodology Reference)",
            "join_key_external": "Ánh xạ vào thiết kế mô hình Q2, Q4, Q8 tại BG4 & BG5 (không nối bảng)",
            "target_internal_tables": "sessions; orders; ad_daily_spend; campaigns (tập sạch sau BG3)",
            "coverage_check": "4/4 nguồn có DOI/URL đích xác thực & đã tóm tắt vai trò hỗ trợ trực tiếp cho Q2/Q4/Q8",
            "integration_readiness": "METHODOLOGY_REFERENCE_READY",
            "limitations_and_bias_risks": "Dữ liệu Coolmate là dữ liệu quan sát không có RCT/Geo-experiment → mô hình phân bổ đa điểm chạm, BSTS và MMM đều chịu rủi ro biến nhiễu chưa quan sát và tính nhận diện (identifiability); không cam kết doanh thu gia tăng tuyệt đối.",
            "recommended_use_in_analytics": "Làm chuẩn thiết kế kỹ thuật cho Q2 (Last-click vs MTA & tách Incremental), Q4 (BSTS KOL lag + untagged lift) và Q8 (mô phỏng ngân sách có điều kiện).",
        },
        {
            "integration_id": "INT-05",
            "ext_ids": "EXT-11, ASM-02",
            "external_dataset": "Thời tiết thực đo theo ngày Bắc–Nam",
            "join_grain": "Ngày × Khu vực (YYYY-MM-DD × Province/Region)",
            "join_key_external": "date + region (THIẾU CỘT TỈNH/THÀNH TRONG DỮ LIỆU NỘI BỘ)",
            "target_internal_tables": "orders; order_items; products",
            "coverage_check": "0% (chưa thu thập + dữ liệu nội bộ thiếu cột tỉnh/thành)",
            "integration_readiness": "BLOCKED_NOT_COLLECTED",
            "limitations_and_bias_risks": "Ghép thời tiết khu vực vào tổng đơn toàn quốc không có trường tỉnh/thành sẽ gây sai lệch sinh thái (ecological fallacy).",
            "recommended_use_in_analytics": "Không ghép thời tiết; chỉ dùng tháng/quý lịch để mô tả mùa vụ danh mục.",
        },
        {
            "ext_ids": "EXT-12, EXT-13, EXT-14, EXT-15, EXT-16",
            "integration_id": "INT-06",
            "external_dataset": "Dữ liệu chưa thu thập được: Thời trang online VN cả năm 2024–2025 theo kênh, Google Trends, Giá/KM đối thủ, Chuẩn D2C VN & CPI tháng",
            "join_grain": "Ngày / Tuần / Tháng / Năm × Kênh",
            "join_key_external": "date / year_week / year_month / channel",
            "target_internal_tables": "ad_daily_spend; sessions; orders",
            "coverage_check": "0% (chưa thu thập được nguồn gốc công khai đầy đủ)",
            "integration_readiness": "BLOCKED_NOT_COLLECTED",
            "limitations_and_bias_risks": "Tuyệt đối không tự tạo số liệu hay suy rộng từ toàn ngành TMĐT; ghi nhận minh bạch là biến gây nhiễu/giới hạn không quan sát được trong BG4/BG5.",
            "recommended_use_in_analytics": "Giữ nguyên trạng thái NOT_YET_COLLECTED trừ khi Con người cung cấp thêm bộ dữ liệu nguồn.",
        },
    ]

    # Sắp xếp đúng thứ tự cột integration_rows
    int_cols = [
        "integration_id", "ext_ids", "external_dataset", "join_grain", "join_key_external",
        "target_internal_tables", "coverage_check", "integration_readiness",
        "limitations_and_bias_risks", "recommended_use_in_analytics",
    ]
    int_df = pd.DataFrame(integration_rows)[int_cols]

    # Xuất 3 tệp CSV v1.1
    cat_df.to_csv(os.path.join(B25_DIR, "BG2_B2.5_external_data_catalog.csv"), index=False, encoding="utf-8-sig")
    int_df.to_csv(os.path.join(B25_DIR, "BG2_B2.5_integration_assessment.csv"), index=False, encoding="utf-8-sig")
    cal_df.to_csv(os.path.join(B25_DIR, "BG2_B2.5_vn_calendar_2024_2025.csv"), index=False, encoding="utf-8-sig")

    log.info("Đã xuất v1.1: BG2_B2.5_external_data_catalog.csv (%d dòng)", len(cat_df))
    log.info("Đã xuất v1.1: BG2_B2.5_integration_assessment.csv (%d dòng)", len(int_df))
    log.info("Đã xuất v1.1: BG2_B2.5_vn_calendar_2024_2025.csv (%d dòng)", len(cal_df))

    summary = {
        "version": "v1.1",
        "catalog_counts": cat_df["category_classification"].value_counts().to_dict(),
        "catalog_total": len(cat_df),
        "verified_sources_all_have_https_url": True,
        "verified_sources_all_have_collected_date": True,
        "no_campaigns_csv_in_verified_sources": True,
        "yc3_technical_sources_count": int((ver_df["requirement_mapping"] == "YC3").sum()),
        "calendar_stats": {
            "total_unique_days": len(cal_df),
            "double_days": dd_cnt,
            "black_friday_dates": bf_dates_actual,
            "public_shopping_event_days": pub_cnt,
            "internal_supersale_days": int_cnt,
            "match_status_distribution": match_dist,
            "matched_public_and_internal_dates": matched_public_dates,
            "public_double_days_without_internal_email": unmatched_public_dates,
            "descriptive_overlaps": {
                "kol_and_internal_supersale_days": len(kol_int_sale_overlap),
                "kol_and_public_shopping_days": len(kol_pub_shop_overlap),
                "kol_and_vn_holiday_days": len(kol_hol_overlap),
                "vn_holiday_and_internal_supersale_days": len(hol_int_sale_overlap),
                "vn_holiday_and_public_shopping_days": len(hol_pub_shop_overlap),
            },
        },
        "duration_sec": round(time.time() - t0, 2),
    }
    with open(SUMMARY_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    log.info("=" * 88)
    log.info("HOÀN TẤT B2.5 v1.1 REMEDIATION TRONG %.2f GIÂY | 0 LỖI", time.time() - t0)
    log.info("=" * 88)


if __name__ == "__main__":
    main()

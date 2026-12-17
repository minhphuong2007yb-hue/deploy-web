"""
COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
HẠNG MỤC B – B2.5: EXTERNAL DATA ENRICHMENT (READ-ONLY, LIGHTWEIGHT)

Mục tiêu:
- Không đọc lại các CSV lớn (sessions 201MB, events 130MB); chỉ dùng bảng nhỏ (campaigns, ad_daily_spend, products)
  và kết quả tóm tắt BG2 đã kiểm chứng (B1, B2.3, B2.4) để kiểm tra khớp ngày/tháng/năm.
- Tạo 3 tệp CSV cốt lõi tại reports/BG2/B2.5/:
  1. BG2_B2.5_external_data_catalog.csv (phân loại 3 nhóm: VERIFIED_SOURCE, NOT_YET_COLLECTED, ASSUMPTION_TO_VERIFY)
  2. BG2_B2.5_integration_assessment.csv (đánh giá khả năng ghép theo ngày/tháng/năm, giới hạn & nguy cơ sai lệch)
  3. BG2_B2.5_vn_calendar_2024_2025.csv (bảng lịch tham chiếu 731 ngày: ngày lễ chính thức VN & siêu sale 2024–2025)
- Kiểm chứng tính toàn vẹn số ngày (366 + 365 = 731), khớp 100% 14 chiến dịch Email siêu sale (42 ngày) và 731 ngày ad_daily_spend.
- Không sửa 10 CSV gốc, không ghi đè BG2 trước đó, không chạy B2.6/BG3.
"""

import csv
import json
import logging
import os
import sys
import time
from datetime import date, timedelta

import pandas as pd

BASE_DIR = r"C:\Users\cong chua sofia\Downloads\COOLMATE"
OUT_DIR = os.path.join(BASE_DIR, "reports", "BG2", "B2.5")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG2", "B2.5_execution_log.txt")
SUMMARY_JSON = os.path.join(BASE_DIR, "logs", "BG2", "B2.5_enrichment_summary.json")

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, mode="w", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("B2.5_External_Data_Enrichment")


def expand_date_range(start_str: str, end_str: str) -> list[str]:
    d0 = date.fromisoformat(start_str)
    d1 = date.fromisoformat(end_str)
    res = []
    cur = d0
    while cur <= d1:
        res.append(cur.isoformat())
        cur += timedelta(days=1)
    return res


def main():
    t0 = time.time()
    log.info("=" * 88)
    log.info("BẮT ĐẦU B2.5 – EXTERNAL DATA ENRICHMENT (CM-GRW-DA-10) | READ-ONLY & LIGHTWEIGHT")
    log.info("=" * 88)

    # 1. Đọc các bảng nhỏ nội bộ & JSON BG2 hiện có (KHÔNG đọc sessions.csv / events.csv)
    camp = pd.read_csv(os.path.join(BASE_DIR, "campaigns.csv"), dtype=str, keep_default_na=False, encoding="utf-8-sig")
    spend = pd.read_csv(os.path.join(BASE_DIR, "ad_daily_spend.csv"), dtype=str, keep_default_na=False, encoding="utf-8-sig")
    prod = pd.read_csv(os.path.join(BASE_DIR, "products.csv"), dtype=str, keep_default_na=False, encoding="utf-8-sig")

    with open(os.path.join(BASE_DIR, "logs", "BG2", "B2.3_reconciliation_summary.json"), "r", encoding="utf-8") as f:
        b23_sum = json.load(f)
    with open(os.path.join(BASE_DIR, "logs", "BG2", "B2.4_journey_summary.json"), "r", encoding="utf-8") as f:
        b24_sum = json.load(f)

    spend_dates = set(spend["date"].str.strip())
    email_camps = camp[camp["channel"] == "Email"].copy()
    kol_camps = camp[camp["channel"] == "KOL/KOC"].copy()
    prod_categories = sorted(prod["category"].unique().tolist())

    log.info("  Internal lightweight checks: campaigns=%d (Email=%d, KOL=%d), ad_daily_spend_dates=%d, product_categories=%d",
             len(camp), len(email_camps), len(kol_camps), len(spend_dates), len(prod_categories))

    # 2. Xây dựng bảng lịch tham chiếu 731 ngày (2024-01-01 đến 2025-12-31)
    # Nguồn chính thức ngày lễ VN: Bộ LĐ-TB&XH Thông báo 5015/TB-LĐTBXH, 1570/TB-BLĐTBXH (2024), 6150/TB-BLĐTBXH (2025) & Bộ luật Lao động 2019 Điều 112
    vn_holidays = {}

    def add_holiday(dates_list, name, src):
        for ds in dates_list:
            vn_holidays[ds] = (name, src)

    # 2024 (18 ngày nghỉ lễ/Tết chính thức theo thông báo khu vực nhà nước)
    add_holiday(["2024-01-01"], "Tết Dương lịch 2024", "Bộ luật Lao động 2019 Điều 112")
    add_holiday(expand_date_range("2024-02-08", "2024-02-14"), "Tết Nguyên đán Giáp Thìn 2024 (7 ngày)", "Thông báo 5015/TB-LĐTBXH")
    add_holiday(["2024-04-18"], "Giỗ Tổ Hùng Vương 2024 (10/3 ÂL)", "Bộ luật Lao động 2019 Điều 112")
    add_holiday(expand_date_range("2024-04-27", "2024-05-01"), "Lễ 30/4 - 01/5/2024 (5 ngày hoán đổi)", "Thông báo 1570/TB-BLĐTBXH")
    add_holiday(expand_date_range("2024-08-31", "2024-09-03"), "Quốc khánh 02/9/2024 (4 ngày)", "Thông báo 5015/TB-LĐTBXH")

    # 2025 (20 ngày nghỉ lễ/Tết chính thức theo thông báo khu vực nhà nước)
    add_holiday(["2025-01-01"], "Tết Dương lịch 2025", "Bộ luật Lao động 2019 Điều 112")
    add_holiday(expand_date_range("2025-01-25", "2025-02-02"), "Tết Nguyên đán Ất Tỵ 2025 (9 ngày)", "Thông báo 6150/TB-BLĐTBXH")
    add_holiday(["2025-04-07"], "Giỗ Tổ Hùng Vương 2025 (10/3 ÂL)", "Bộ luật Lao động 2019 Điều 112")
    add_holiday(expand_date_range("2025-04-30", "2025-05-04"), "Lễ 30/4 - 01/5/2025 (5 ngày hoán đổi)", "Thông báo 6150/TB-BLĐTBXH")
    add_holiday(expand_date_range("2025-08-30", "2025-09-02"), "Quốc khánh 02/9/2025 (4 ngày)", "Thông báo 6150/TB-BLĐTBXH")

    # Ánh xạ 14 chiến dịch Email siêu sale nội bộ (CP043-CP056) từ campaigns.csv
    internal_sale_map = {}
    for _, row in email_camps.iterrows():
        for ds in expand_date_range(row["start_date"], row["end_date"]):
            internal_sale_map[ds] = (row["campaign_id"], row["campaign_name"])

    # Ngày đôi phổ biến TMĐT (01.01 .. 12.12) để phân biệt ngày đôi chung thị trường vs siêu sale nội bộ
    all_731_dates = expand_date_range("2024-01-01", "2025-12-31")
    assert len(all_731_dates) == 731, f"Expected 731 days, got {len(all_731_dates)}"
    assert spend_dates == set(all_731_dates), f"ad_daily_spend dates mismatch: {len(spend_dates)}"

    calendar_rows = []
    for ds in all_731_dates:
        d = date.fromisoformat(ds)
        dow = d.isoweekday()  # 1=Mon .. 7=Sun
        is_wknd = 1 if dow >= 6 else 0
        is_hol = 1 if ds in vn_holidays else 0
        hol_name, hol_src = vn_holidays.get(ds, ("", ""))
        is_sale = 1 if ds in internal_sale_map else 0
        sale_cid, sale_name = internal_sale_map.get(ds, ("", ""))
        is_double = 1 if d.month == d.day else 0
        # Mùa lịch tham chiếu (không thay thế dữ liệu thời tiết thực đo)
        if d.month in (2, 3, 4):
            cal_season = "Xuan_Calendar_Ref"
        elif d.month in (5, 6, 7):
            cal_season = "He_Calendar_Ref"
        elif d.month in (8, 9, 10):
            cal_season = "Thu_Calendar_Ref"
        else:
            cal_season = "Dong_Calendar_Ref"

        calendar_rows.append({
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
            "internal_supersale_campaign_flag": is_sale,
            "internal_supersale_campaign_id": sale_cid,
            "internal_supersale_name": sale_name,
            "general_double_day_flag": is_double,
            "vn_calendar_season_ref": cal_season,
        })

    cal_df = pd.DataFrame(calendar_rows)
    hol_2024 = int(cal_df[(cal_df["year"] == 2024) & (cal_df["vn_public_holiday_flag"] == 1)].shape[0])
    hol_2025 = int(cal_df[(cal_df["year"] == 2025) & (cal_df["vn_public_holiday_flag"] == 1)].shape[0])
    sale_2024 = int(cal_df[(cal_df["year"] == 2024) & (cal_df["internal_supersale_campaign_flag"] == 1)].shape[0])
    sale_2025 = int(cal_df[(cal_df["year"] == 2025) & (cal_df["internal_supersale_campaign_flag"] == 1)].shape[0])
    hol_sale_overlap = int(cal_df[(cal_df["vn_public_holiday_flag"] == 1) & (cal_df["internal_supersale_campaign_flag"] == 1)].shape[0])
    # Kiểm tra trùng giao giữa lịch KOL (22 chiến dịch) với ngày lễ và siêu sale
    kol_days_set = set()
    for _, row in kol_camps.iterrows():
        kol_days_set.update(expand_date_range(row["start_date"], row["end_date"]))
    kol_overlap_sale = len(kol_days_set & set(internal_sale_map.keys()))
    kol_overlap_hol = len(kol_days_set & set(vn_holidays.keys()))

    assert hol_2024 == 18 and hol_2025 == 20
    assert sale_2024 == 21 and sale_2025 == 21

    log.info("  Calendar 731 days VERIFIED: VN holidays 2024=%d, 2025=%d (total=%d) | Internal supersale 2024=%d, 2025=%d (total=%d) | Hol∩Sale=%d | KOL∩Sale=%d, KOL∩Hol=%d",
             hol_2024, hol_2025, hol_2024 + hol_2025, sale_2024, sale_2025, sale_2024 + sale_2025, hol_sale_overlap, kol_overlap_sale, kol_overlap_hol)

    # 3. Xây dựng Bảng Danh mục Nguồn Dữ liệu Bên ngoài (BG2_B2.5_external_data_catalog.csv)
    catalog_rows = [
        # --- NHÓM 1: VERIFIED_SOURCE (Dữ liệu có nguồn xác thực) ---
        {
            "ext_id": "EXT-01",
            "category_classification": "VERIFIED_SOURCE",
            "domain": "Ngày lễ & Kỳ nghỉ VN",
            "dataset_or_indicator": "Lịch nghỉ lễ, Tết chính thức Việt Nam năm 2024 (18 ngày: Tết DL, Tết Giáp Thìn 08–14/02, Giỗ Tổ 18/04, 30/4–1/5 27/04–01/05, Quốc khánh 31/08–03/09)",
            "publisher_source": "Bộ Lao động – Thương binh và Xã hội (Thông báo 5015/TB-LĐTBXH, 1570/TB-BLĐTBXH) & Bộ luật Lao động 2019",
            "url": "https://thuvienphapluat.vn (dẫn nguyên văn Thông báo 5015/TB-LĐTBXH & 1570/TB-BLĐTBXH)",
            "published_date": "22/11/2023 & 12/04/2024",
            "collected_date": "16/12/2026",
            "time_scope": "01/01/2024 – 31/12/2024",
            "geo_scope": "Việt Nam (áp dụng khu vực nhà nước; doanh nghiệp tư nhân tham chiếu)",
            "granularity": "Ngày (YYYY-MM-DD)",
            "confidence_level": "High",
            "notes": "Đã số hóa thành 731-day calendar (BG2_B2.5_vn_calendar_2024_2025.csv). Lưu ý doanh nghiệp tư nhân có thể chọn phương án nghỉ Tết khác 1–2 ngày.",
        },
        {
            "ext_id": "EXT-02",
            "category_classification": "VERIFIED_SOURCE",
            "domain": "Ngày lễ & Kỳ nghỉ VN",
            "dataset_or_indicator": "Lịch nghỉ lễ, Tết chính thức Việt Nam năm 2025 (20 ngày: Tết DL, Tết Ất Tỵ 25/01–02/02, Giỗ Tổ 07/04, 30/4–1/5 30/04–04/05, Quốc khánh 30/08–02/09)",
            "publisher_source": "Bộ Lao động – Thương binh và Xã hội (Thông báo 6150/TB-BLĐTBXH) & Bộ luật Lao động 2019",
            "url": "https://thuvienphapluat.vn ; https://luatvietnam.vn (dẫn nguyên văn Thông báo 6150/TB-BLĐTBXH)",
            "published_date": "03/12/2024",
            "collected_date": "16/12/2026",
            "time_scope": "01/01/2025 – 31/12/2025",
            "geo_scope": "Việt Nam (áp dụng khu vực nhà nước; doanh nghiệp tư nhân tham chiếu)",
            "granularity": "Ngày (YYYY-MM-DD)",
            "confidence_level": "High",
            "notes": "Tết Ất Tỵ rơi sớm hơn (25/01–02/02/2025) so với Giáp Thìn (08–14/02/2024) → gây dịch chuyển mùa vụ tháng 1 vs tháng 2 giữa 2024 và 2025.",
        },
        {
            "ext_id": "EXT-03",
            "category_classification": "VERIFIED_SOURCE",
            "domain": "Chiến dịch mua sắm & Siêu sale",
            "dataset_or_indicator": "Lịch 14 đợt siêu sale nội bộ đối chiếu ngày đôi TMĐT & Black Friday (03.03, 06.06, 09.09, 10.10, 11.11, Black Friday 29/11/2024 & 28/11/2025, 12.12 — tổng 42 ngày)",
            "publisher_source": "Đối chiếu campaigns.csv nội bộ (CP043–CP056) với lịch ngày đôi TMĐT & Black Friday quốc tế",
            "url": "Internal: campaigns.csv (CP043–CP056)",
            "published_date": "2024–2025",
            "collected_date": "16/12/2026",
            "time_scope": "01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam / Coolmate nội bộ",
            "granularity": "Ngày (YYYY-MM-DD)",
            "confidence_level": "High",
            "notes": "Khớp 100% 42 ngày (21 ngày/năm) trên lịch 731 ngày; phân tách rõ với các ngày đôi thị trường khác (01.01, 02.02, 04.04, 05.05, 07.07, 08.08) không có Email campaign riêng.",
        },
        {
            "ext_id": "EXT-04",
            "category_classification": "VERIFIED_SOURCE",
            "domain": "Thị trường TMĐT Việt Nam",
            "dataset_or_indicator": "Quy mô TMĐT bán lẻ B2C Việt Nam 2024 (>25 tỷ USD, tăng >20%) & 2025 (~31 tỷ USD, tăng 25,5%)",
            "publisher_source": "Bộ Công Thương – Cục TMĐT và Kinh tế số (iDEA)",
            "url": "https://moit.gov.vn",
            "published_date": "2024–2025",
            "collected_date": "15/12/2026",
            "time_scope": "Năm 2024 & Năm 2025",
            "geo_scope": "Việt Nam (toàn thị trường B2C)",
            "granularity": "Năm (YYYY)",
            "confidence_level": "High",
            "notes": "Số liệu vĩ mô đặt bối cảnh tăng trưởng Q1; không dùng để nối trực tiếp vào bảng đơn hàng cấp ngày.",
        },
        {
            "ext_id": "EXT-05",
            "category_classification": "VERIFIED_SOURCE",
            "domain": "Thị trường TMĐT Việt Nam",
            "dataset_or_indicator": "Ước tính quy mô bán lẻ trực tuyến Việt Nam: 2024 = 32 tỷ USD (+27%), 2025 = 38,5 tỷ USD (+21%)",
            "publisher_source": "Hiệp hội Thương mại điện tử Việt Nam (VECOM – EBI 2025 cho năm 2024 & EBI 2026 cho năm 2025)",
            "url": "https://vecom.vn/bao-cao-ebi",
            "published_date": "2025 & 2026",
            "collected_date": "15/12/2026",
            "time_scope": "Năm 2024 & Năm 2025",
            "geo_scope": "Việt Nam (mô hình khảo sát EBI)",
            "granularity": "Năm (YYYY)",
            "confidence_level": "High",
            "notes": "Khác phương pháp ước lượng với Bộ Công Thương; không gộp lẫn 2 chuỗi số liệu.",
        },
        {
            "ext_id": "EXT-06",
            "category_classification": "VERIFIED_SOURCE",
            "domain": "Thị trường TMĐT Việt Nam",
            "dataset_or_indicator": "Doanh số 4 sàn TMĐT lớn Việt Nam 2025 = 429,7 nghìn tỷ VNĐ (+34,75% doanh số, +15,23% sản lượng)",
            "publisher_source": "Metric (Báo cáo Thị trường TMĐT Việt Nam 2025)",
            "url": "https://metric.vn",
            "published_date": "Đầu năm 2026 (dữ liệu 2025)",
            "collected_date": "15/12/2026",
            "time_scope": "01/01/2025 – 31/12/2025",
            "geo_scope": "Việt Nam – phạm vi 4 sàn (Shopee, TikTok Shop, Lazada, Tiki)",
            "granularity": "Năm (YYYY)",
            "confidence_level": "Medium",
            "notes": "KHÔNG bao gồm website D2C riêng như coolmate.me; trích từ thông cáo công khai (chưa có PDF trả phí).",
        },
        {
            "ext_id": "EXT-07",
            "category_classification": "VERIFIED_SOURCE",
            "domain": "Kinh tế vĩ mô & Bán lẻ VN",
            "dataset_or_indicator": "Tổng mức bán lẻ hàng hóa & dịch vụ tiêu dùng VN: 2024 = 6.391 nghìn tỷ VNĐ (+9,0%); 2025 = 7.008,9 nghìn tỷ VNĐ (+9,2% danh nghĩa / +6,7% thực; riêng hàng may mặc +9,1%)",
            "publisher_source": "Tổng cục Thống kê / Cục Thống kê Việt Nam (GSO) qua báo chí kinh tế chính thống",
            "url": "https://thoibaotaichinhvietnam.vn ; https://vneconomy.vn ; https://congthuong.vn (dẫn nguồn GSO)",
            "published_date": "01/2025 & 01/2026",
            "collected_date": "16/12/2026",
            "time_scope": "Năm 2024 & Năm 2025",
            "geo_scope": "Việt Nam (cả nước, gồm online & offline)",
            "granularity": "Năm (YYYY)",
            "confidence_level": "High",
            "notes": "Bối cảnh sức mua nội địa, giảm VAT 10%→8% và tăng lương cơ sở từ 01/07/2024; chưa thu thập chuỗi chỉ số bán lẻ theo từng tháng.",
        },
        {
            "ext_id": "EXT-08",
            "category_classification": "VERIFIED_SOURCE",
            "domain": "Ngành Thời trang Trực tuyến VN",
            "dataset_or_indicator": "Thời trang chính hãng trên sàn TMĐT VN H1/2025 đạt >9.000 tỷ VNĐ (+21% YoY)",
            "publisher_source": "YouNet ECI (trích dẫn công khai qua báo chí kinh tế VN)",
            "url": "https://doanhnhanvn.vn",
            "published_date": "2025",
            "collected_date": "15/12/2026",
            "time_scope": "H1/2025",
            "geo_scope": "Việt Nam – sàn TMĐT",
            "granularity": "Nửa năm (H1/2025)",
            "confidence_level": "Medium",
            "notes": "Nguồn thứ cấp; phạm vi sàn TMĐT, không đại diện trực tiếp cho D2C website.",
        },
        {
            "ext_id": "EXT-09",
            "category_classification": "VERIFIED_SOURCE",
            "domain": "Chính sách & Cạnh tranh",
            "dataset_or_indicator": "Chính sách đổi trả công bố hiện hành: Coolmate (60 ngày bất kỳ lý do), Routine (30 ngày nguyên tem, đổi 1 lần, không áp dụng giảm >=30%), YODY (đổi trả online/cửa hàng & thử đồ — chưa xác minh trực tiếp số ngày)",
            "publisher_source": "Coolmate, Routine, YODY (trang chính thức)",
            "url": "https://www.coolmate.me/page/dich-vu-60-ngay-doi-tra ; https://routine.vn ; https://yody.vn",
            "published_date": "Chính sách hiện hành tại ngày truy cập",
            "collected_date": "15/12/2026",
            "time_scope": "Tại thời điểm 15/12/2026 (cần phân biệt lịch sử 2024–2025)",
            "geo_scope": "Việt Nam",
            "granularity": "Tài liệu tham chiếu (Context-only)",
            "confidence_level": "Medium",
            "notes": "Bắt buộc phân biệt chính sách hiện tại (15/12/2026) với lịch sử 2024–2025; thời hạn đổi trả cụ thể của YODY giữ trạng thái chưa đủ bằng chứng trực tiếp.",
        },
        {
            "ext_id": "EXT-10",
            "category_classification": "VERIFIED_SOURCE",
            "domain": "Chuẩn ngành Quốc tế (Context-only)",
            "dataset_or_indicator": "CVR & Return benchmarks: IRP Commerce Fashion CVR 1,29%–1,89% (UK/IE, session-based); Dynamic Yield XP² 2,81%–3,06% (Global, user-based); NRF US Online Return Rate ~20% (2024) & 19,3% (2025, sales-dollar-based)",
            "publisher_source": "IRP Commerce; Dynamic Yield (Mastercard); National Retail Federation (NRF) & Happy Returns",
            "url": "https://www.irpcommerce.com/en/gb/ecommercemarketdata.htm ; https://www.dynamicyield.com/ ; https://nrf.com/research/2025-retail-returns-landscape",
            "published_date": "2024 & 2025",
            "collected_date": "15/12/2026",
            "time_scope": "Năm 2024 & Năm 2025",
            "geo_scope": "Quốc tế (UK/IE, Toàn cầu, Hoa Kỳ)",
            "granularity": "Tháng/Năm (Context-only)",
            "confidence_level": "High",
            "notes": "TUYỆT ĐỐI không coi chuẩn UK/US là chuẩn đại diện cho Coolmate VN; chú ý khác biệt mẫu số (session vs user vs sales-dollar).",
        },
        # --- NHÓM 2: NOT_YET_COLLECTED (Dữ liệu chưa thu thập được) ---
        {
            "ext_id": "EXT-11",
            "category_classification": "NOT_YET_COLLECTED",
            "domain": "Mùa vụ & Thời tiết thực đo",
            "dataset_or_indicator": "Nhiệt độ trung bình/tối thiểu theo ngày và lượng mưa khu vực Hà Nội – TP.HCM 2024–2025 (đợt không khí lạnh miền Bắc, nắng nóng đỉnh điểm)",
            "publisher_source": "Trung tâm Dự báo KTTV Quốc gia (NCHMF) / Open-Meteo Historical Weather API (chưa thu thập)",
            "url": "N/A – Chưa thu thập (môi trường sandbox không có API thời tiết tự động)",
            "published_date": "N/A",
            "collected_date": "N/A (Chưa thu thập)",
            "time_scope": "Dự kiến 01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam (Bắc / Nam)",
            "granularity": "Ngày (YYYY-MM-DD)",
            "confidence_level": "N/A",
            "notes": "Lưu ý: Dữ liệu nội bộ orders.csv/customers.csv KHÔNG có trường tỉnh/thành giao hàng (region/province) nên dù thu thập thời tiết theo miền cũng không thể ghép chính xác theo khu vực khách hàng!",
        },
        {
            "ext_id": "EXT-12",
            "category_classification": "NOT_YET_COLLECTED",
            "domain": "Xu hướng tìm kiếm (Search Demand)",
            "dataset_or_indicator": "Chỉ số quan tâm tìm kiếm hàng tuần/ngày Google Trends cho từ khóa 'Coolmate' và nhóm từ khóa 'áo thun nam', 'quần short nam', 'quần jean nam'",
            "publisher_source": "Google Trends (chưa xuất tệp CSV lịch sử 2024–2025)",
            "url": "https://trends.google.com (chưa truy xuất dữ liệu chuỗi thời gian)",
            "published_date": "N/A",
            "collected_date": "N/A (Chưa thu thập)",
            "time_scope": "Dự kiến 01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam (VN)",
            "granularity": "Tuần / Ngày",
            "confidence_level": "N/A",
            "notes": "Rất hữu ích làm biến kiểm soát nhu cầu thương hiệu tự nhiên cho Q2 (Google Brand) và Q4 (KOL/KOC lift), nhưng hiện chưa có file dữ liệu thực.",
        },
        {
            "ext_id": "EXT-13",
            "category_classification": "NOT_YET_COLLECTED",
            "domain": "Cạnh tranh & Giá theo thời gian",
            "dataset_or_indicator": "Lịch chiến dịch khuyến mãi, biến động giá bán và mức giảm giá theo ngày của đối thủ (YODY, Routine, Owen) trong 2024–2025",
            "publisher_source": "Chưa có nguồn công khai đầy đủ chuỗi lịch sử 2024–2025",
            "url": "N/A – Chưa thu thập",
            "published_date": "N/A",
            "collected_date": "N/A (Chưa thu thập)",
            "time_scope": "Dự kiến 01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam",
            "granularity": "Ngày / Chiến dịch",
            "confidence_level": "N/A",
            "notes": "Biến gây nhiễu không quan sát được (unobserved competitor confounding) khi đánh giá biến động CVR và hiệu quả khuyến mãi.",
        },
        {
            "ext_id": "EXT-14",
            "category_classification": "NOT_YET_COLLECTED",
            "domain": "Chuẩn chi phí quảng cáo & Trả hàng D2C VN",
            "dataset_or_indicator": "Chuẩn ngành CPM/CPC theo tháng tại Việt Nam (Facebook, TikTok, Google 2024–2025) & Chuẩn CVR/Return Rate riêng cho D2C thời trang nam Việt Nam",
            "publisher_source": "Chưa có báo cáo công khai chuẩn hóa phương pháp cho thị trường VN",
            "url": "N/A – Chưa thu thập",
            "published_date": "N/A",
            "collected_date": "N/A (Chưa thu thập)",
            "time_scope": "Dự kiến 2024–2025",
            "geo_scope": "Việt Nam",
            "granularity": "Tháng / Năm",
            "confidence_level": "N/A",
            "notes": "Không tự bịa đặt ngưỡng CPC/CPM hoặc tỷ lệ trả hàng chuẩn Việt Nam; sử dụng chính dữ liệu lịch sử 2024–2025 của Coolmate làm đường cơ sở nội bộ.",
        },
        {
            "ext_id": "EXT-15",
            "category_classification": "NOT_YET_COLLECTED",
            "domain": "Kinh tế vĩ mô cấp tháng",
            "dataset_or_indicator": "Chuỗi chỉ số CPI nhóm may mặc-mũ nón-giày dép và tổng mức bán lẻ hàng hóa theo từng tháng (24 tháng 01/2024–12/2025)",
            "publisher_source": "Tổng cục Thống kê Việt Nam (GSO – Báo cáo tình hình KT-XH hàng tháng)",
            "url": "https://www.gso.gov.vn (mới thu thập tổng hợp năm ở EXT-07; chưa số hóa đủ 24 điểm tháng)",
            "published_date": "Hàng tháng 2024–2025",
            "collected_date": "N/A (Mới có cấp năm)",
            "time_scope": "01/2024 – 12/2025",
            "geo_scope": "Việt Nam",
            "granularity": "Tháng (YYYY-MM)",
            "confidence_level": "N/A",
            "notes": "Cần thu thập thêm nếu muốn tách yếu tố lạm phát/sức mua vĩ mô theo tháng trong Q1.",
        },
        # --- NHÓM 3: ASSUMPTION_TO_VERIFY (Giả định cần kiểm chứng) ---
        {
            "ext_id": "ASM-01",
            "category_classification": "ASSUMPTION_TO_VERIFY",
            "domain": "Chiến dịch mua sắm & Siêu sale",
            "dataset_or_indicator": "Giả định 14 chiến dịch Email (CP043–CP056, 42 ngày) đại diện đầy đủ các đợt siêu sale của Coolmate trong 2024–2025",
            "publisher_source": "Giả định phân tích nội bộ từ campaigns.csv",
            "url": "Internal: campaigns.csv",
            "published_date": "N/A",
            "collected_date": "16/12/2026",
            "time_scope": "01/01/2024 – 31/12/2025",
            "geo_scope": "Coolmate nội bộ",
            "granularity": "Ngày (YYYY-MM-DD)",
            "confidence_level": "Low (Cần kiểm chứng)",
            "notes": "Cần kiểm chứng trên dữ liệu orders/sessions thực tế tại BG4/BG5 xem các ngày đôi khác (01.01, 02.02, 04.04, 05.05, 07.07, 08.08) hoặc ngày lễ có đột biến discount/traffic hay không.",
        },
        {
            "ext_id": "ASM-02",
            "category_classification": "ASSUMPTION_TO_VERIFY",
            "domain": "Mùa vụ danh mục sản phẩm",
            "dataset_or_indicator": "Giả định phân mùa lịch (Xuân/Hè/Thu/Đông) tương quan với cơ cấu doanh số 9 danh mục sản phẩm (ví dụ: áo khoác/jeans tăng Q4–Q1, áo thun/short tăng Q2–Q3)",
            "publisher_source": "Giả định nghiệp vụ thời trang (chưa có dữ liệu thời tiết & tỉnh/thành)",
            "url": "Internal: products.csv (9 danh mục, 64 SKU)",
            "published_date": "N/A",
            "collected_date": "16/12/2026",
            "time_scope": "01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam (khác biệt khí hậu Bắc vs Nam)",
            "granularity": "Tháng / Quý",
            "confidence_level": "Low (Cần kiểm chứng)",
            "notes": "Rủi ro sai lệch vùng miền (miền Nam chỉ có 2 mùa mưa/khô); phải kiểm chứng bằng dữ liệu order_items theo tháng ở BG5 thay vì mặc định.",
        },
        {
            "ext_id": "ASM-03",
            "category_classification": "ASSUMPTION_TO_VERIFY",
            "domain": "Chính sách lịch sử 2024–2025",
            "dataset_or_indicator": "Giả định chính sách đổi trả 60 ngày của Coolmate và 30 ngày của Routine truy cập ngày 15/12/2026 được áp dụng ổn định xuyên suốt 2024–2025",
            "publisher_source": "Giả định nối tiếp thời gian từ EXT-09",
            "url": "https://www.coolmate.me/page/dich-vu-60-ngay-doi-tra ; https://routine.vn",
            "published_date": "N/A",
            "collected_date": "15/12/2026",
            "time_scope": "01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam",
            "granularity": "Kỳ phân tích",
            "confidence_level": "Medium (Cần xác nhận nghiệp vụ)",
            "notes": "Trong dữ liệu nội bộ, lag trả hàng thực tế là 0–19 ngày (<60 ngày) và freeship 299k khớp 100% 65.165 đơn; nhưng vẫn cần xác nhận nghiệp vụ về chính sách lịch sử đổi trả.",
        },
        {
            "ext_id": "ASM-04",
            "category_classification": "ASSUMPTION_TO_VERIFY",
            "domain": "Lịch nghỉ lễ khu vực tư nhân",
            "dataset_or_indicator": "Giả định lịch nghỉ lễ khu vực nhà nước (Thông báo 5015, 1570, 6150) phản ánh đúng thời điểm nghỉ và gián đoạn giao vận của đa số khách hàng Coolmate",
            "publisher_source": "Giả định áp dụng từ EXT-01 & EXT-02",
            "url": "Xem EXT-01 & EXT-02",
            "published_date": "N/A",
            "collected_date": "16/12/2026",
            "time_scope": "01/01/2024 – 31/12/2025",
            "geo_scope": "Việt Nam",
            "granularity": "Ngày (YYYY-MM-DD)",
            "confidence_level": "Medium (Cần kiểm chứng)",
            "notes": "Đơn vị giao vận (GHN, GHTK, Viettel Post) thường ngừng lấy/giao hàng sớm hơn trước Tết 2–3 ngày; hành vi mua sắm có thể giảm mạnh trước ngày nghỉ chính thức.",
        },
    ]

    # 4. Xây dựng Bảng Đánh giá Khả năng Tích hợp (BG2_B2.5_integration_assessment.csv)
    integration_rows = [
        {
            "integration_id": "INT-01",
            "ext_ids": "EXT-01, EXT-02",
            "external_dataset": "Lịch nghỉ lễ, Tết chính thức VN 2024–2025 (38 ngày lễ)",
            "join_grain": "Ngày (YYYY-MM-DD)",
            "join_key_external": "vn_calendar.date",
            "target_internal_tables": "ad_daily_spend (date); sessions (DATE(session_start)); orders (DATE(order_ts)); returns (return_date)",
            "coverage_check": "731/731 ngày (100% phủ ad_daily_spend 2024-01-01..2025-12-31); ngoại lệ 2 đơn & 5 events ngày 2026-01-01 nằm ngoài phạm vi",
            "integration_readiness": "READY_FOR_JOIN",
            "limitations_and_bias_risks": "Lịch nghỉ Tết Âm lịch dịch chuyển giữa Tháng 2/2024 và Tháng 1/2025 gây sai lệch nếu so sánh YoY theo từng tháng dương lịch đơn thuần; không phản ánh lịch cắt vận chuyển thực tế của hãng giao nhận; khối tư nhân có thể nghỉ khác 1–2 ngày.",
            "recommended_use_in_analytics": "Dùng làm biến điều khiển (holiday_flag, pre_tet_window) trong Q1, Q4 (BSTS baseline) và Q5 sau khi BG3 chuẩn hóa định dạng DD/MM/YYYY HH:MM của sessions.",
        },
        {
            "integration_id": "INT-02",
            "ext_ids": "EXT-03, ASM-01",
            "external_dataset": "Lịch 14 đợt siêu sale nội bộ (42 ngày) & Cờ ngày đôi TMĐT chung (24 ngày)",
            "join_grain": "Ngày (YYYY-MM-DD)",
            "join_key_external": "vn_calendar.date (đối chiếu campaigns.start_date..end_date)",
            "target_internal_tables": "sessions; orders; ad_daily_spend; campaigns",
            "coverage_check": "42/42 ngày siêu sale nội bộ khớp 100% CP043–CP056 (0 ngày trùng lịch lễ chính thức; có giao với lịch KOL trên một số ngày cần kiểm soát nhiễu)",
            "integration_readiness": "READY_FOR_JOIN",
            "limitations_and_bias_risks": "Nguy cơ thiên lệch lựa chọn (selection bias) & hiệu ứng kéo cầu (demand pull-forward) trước/sau siêu sale; 14 chiến dịch Email không có dữ liệu ad_daily_spend; cần tách rõ ngày siêu sale nội bộ với ngày đôi không chạy chiến dịch; kiểm soát chồng lấn giữa ngày KOL/KOC và ngày siêu sale trong Q4.",
            "recommended_use_in_analytics": "Bắt buộc dùng để tách cohort khách siêu sale vs ngày thường (Q7), kiểm định H0b/H1b (Q1) và kiểm soát đồng thời trong mô hình Q4/Q8.",
        },
        {
            "integration_id": "INT-03",
            "ext_ids": "EXT-04, EXT-05, EXT-06, EXT-07",
            "external_dataset": "Tăng trưởng TMĐT VN (MOIT, VECOM, Metric) & Tổng mức bán lẻ GSO 2024–2025",
            "join_grain": "Năm (YYYY)",
            "join_key_external": "year (2024, 2025) – CHỈ ĐỐI CHIẾU NGỮ CẢNH",
            "target_internal_tables": "Tổng hợp năm từ orders (order_status='Đã giao') & sessions",
            "coverage_check": "2/2 năm (2024, 2025) cho MOIT/VECOM/GSO; 1/2 năm (2025) cho Metric 4 sàn",
            "integration_readiness": "CONTEXT_ONLY_NO_DIRECT_JOIN",
            "limitations_and_bias_risks": "Sai lệch độ hạt (grain mismatch: năm vs ngày); khác biệt phạm vi lớn (toàn thị trường B2C / 4 sàn TMĐT vs website D2C thuần thời trang nam); KHÔNG ĐƯỢC chia tỷ lệ thị phần hay nội suy xuống cấp tháng/ngày.",
            "recommended_use_in_analytics": "Chỉ dùng làm khung tham chiếu bối cảnh vĩ mô khi diễn giải tốc độ tăng trưởng 2024→2025 của Coolmate tại Q1 và Báo cáo Ban Giám đốc (BG9).",
        },
        {
            "integration_id": "INT-04",
            "ext_ids": "EXT-08, EXT-09, EXT-10, ASM-03",
            "external_dataset": "Ngành thời trang TMĐT (YouNet ECI), Đối thủ (Routine/YODY) & Chuẩn quốc tế (IRP, Dynamic Yield, NRF)",
            "join_grain": "Ngữ cảnh / Kỳ tham chiếu (Non-joinable)",
            "join_key_external": "Không có khóa ghép trực tiếp (Qualitative / Benchmark Reference)",
            "target_internal_tables": "Kết quả tổng hợp KPI-03 (CVR), KPI-08A (Order Return Rate), Q6 (Return Reasons)",
            "coverage_check": "Đối chiếu ngữ cảnh sau tính toán KPI; không nối dòng dữ liệu",
            "integration_readiness": "CONTEXT_ONLY_NO_DIRECT_JOIN",
            "limitations_and_bias_risks": "Rủi ro nghiêm trọng nếu so sánh nhầm mẫu số (Session CVR vs User CVR vs % Sales-dollar Return) hoặc nhầm phạm vi địa lý (UK/US vs VN) hoặc đồng nhất chính sách truy cập 15/12/2026 với lịch sử 2024–2025.",
            "recommended_use_in_analytics": "Chỉ đặt cạnh KPI Coolmate dưới dạng tham chiếu có ghi chú đầy đủ mẫu số, năm và phạm vi địa lý.",
        },
        {
            "integration_id": "INT-05",
            "ext_ids": "EXT-11, ASM-02",
            "external_dataset": "Thời tiết thực đo theo ngày (nhiệt độ/lượng mưa Bắc–Nam)",
            "join_grain": "Ngày × Khu vực (YYYY-MM-DD × Province/Region)",
            "join_key_external": "date + region (THIẾU CỘT REGION TRONG DỮ LIỆU NỘI BỘ)",
            "target_internal_tables": "orders; order_items; products (9 danh mục)",
            "coverage_check": "0% (chưa thu thập dữ liệu thời tiết + dữ liệu nội bộ không có cột địa lý/tỉnh thành)",
            "integration_readiness": "BLOCKED_NOT_COLLECTED",
            "limitations_and_bias_risks": "Kể cả khi thu thập được thời tiết Hà Nội/TP.HCM theo ngày, việc ghép vào tổng đơn toàn quốc không có trường tỉnh/thành sẽ gây sai lệch sinh thái (ecological fallacy) do khí hậu hai miền đối lập.",
            "recommended_use_in_analytics": "Không ghép thời tiết ở giai đoạn hiện tại; chỉ dùng yếu tố tháng/quý lịch (vn_calendar_season_ref) để mô tả mùa vụ danh mục sản phẩm.",
        },
        {
            "integration_id": "INT-06",
            "ext_ids": "EXT-12, EXT-13, EXT-14, EXT-15",
            "external_dataset": "Google Trends, Giá/KM đối thủ, Chuẩn CPM/CPC VN & CPI/Bán lẻ GSO theo tháng",
            "join_grain": "Ngày / Tuần / Tháng (YYYY-MM-DD hoặc YYYY-MM)",
            "join_key_external": "date / year_week / year_month",
            "target_internal_tables": "ad_daily_spend; sessions; orders",
            "coverage_check": "0% (chưa thu thập được chuỗi dữ liệu gốc)",
            "integration_readiness": "BLOCKED_NOT_COLLECTED",
            "limitations_and_bias_risks": "Thiếu biến kiểm soát nhu cầu tự nhiên (Google Trends) và hoạt động đối thủ là yếu tố gây nhiễu không quan sát được (unobserved confounding) cho Q2, Q4 và Q8; tuyệt đối không tự tạo số liệu thay thế.",
            "recommended_use_in_analytics": "Ghi nhận chính thức trong danh mục giới hạn & biến gây nhiễu của BG4/BG5; đề xuất thu thập bổ sung Google Trends & CPI tháng nếu Con người ưu tiên nâng cao độ chính xác Q1/Q4.",
        },
    ]

    # Xuất 3 tệp CSV
    def save_csv(rows, fn):
        p = os.path.join(OUT_DIR, fn)
        pd.DataFrame(rows).to_csv(p, index=False, encoding="utf-8-sig")
        log.info("Đã xuất: %s (%d dòng)", p, len(rows))

    save_csv(catalog_rows, "BG2_B2.5_external_data_catalog.csv")
    save_csv(integration_rows, "BG2_B2.5_integration_assessment.csv")
    save_csv(calendar_rows, "BG2_B2.5_vn_calendar_2024_2025.csv")

    # Kiểm chứng phân loại 3 nhóm & số đếm
    cat_counts = pd.DataFrame(catalog_rows)["category_classification"].value_counts().to_dict()
    int_counts = pd.DataFrame(integration_rows)["integration_readiness"].value_counts().to_dict()

    summary = {
        "calendar_stats": {
            "total_days": len(calendar_rows),
            "days_2024": int((cal_df["year"] == 2024).sum()),
            "days_2025": int((cal_df["year"] == 2025).sum()),
            "vn_holidays_2024": hol_2024,
            "vn_holidays_2025": hol_2025,
            "vn_holidays_total": hol_2024 + hol_2025,
            "internal_supersale_days_2024": sale_2024,
            "internal_supersale_days_2025": sale_2025,
            "internal_supersale_days_total": sale_2024 + sale_2025,
            "general_double_days_total": int(cal_df["general_double_day_flag"].sum()),
            "holiday_supersale_overlap_days": hol_sale_overlap,
            "kol_window_overlap_supersale_days": kol_overlap_sale,
            "kol_window_overlap_holiday_days": kol_overlap_hol,
            "ad_daily_spend_date_coverage_100pct": (spend_dates == set(all_731_dates)),
        },
        "catalog_counts": cat_counts,
        "integration_readiness_counts": int_counts,
        "internal_categories_count": len(prod_categories),
        "internal_categories": prod_categories,
        "duration_sec": round(time.time() - t0, 2),
    }
    with open(SUMMARY_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    log.info("  Catalog classification counts: %s", cat_counts)
    log.info("  Integration readiness counts : %s", int_counts)
    log.info("=" * 88)
    log.info("HOÀN TẤT B2.5 EXTERNAL DATA ENRICHMENT TRONG %.2f GIÂY | 0 LỖI", time.time() - t0)
    log.info("=" * 88)


if __name__ == "__main__":
    main()

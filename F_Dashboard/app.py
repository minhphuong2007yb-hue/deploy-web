import sys
from pathlib import Path
import streamlit as st

DASH_DIR = Path(__file__).resolve().parent
if str(DASH_DIR) not in sys.path:
    sys.path.insert(0, str(DASH_DIR))

from data_loader import load_all_dashboard_data
from attribution_dashboard.view import render_attribution_dashboard
from funnel_dashboard.view import render_funnel_dashboard
from returns_dashboard.view import render_returns_dashboard

st.set_page_config(
    page_title="Coolmate Analytics Dashboard (BG6 v1.0)",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Light white/green custom polish
st.markdown(
    """
    <style>
    .stApp { background-color: #FFFFFF; color: #0F172A; }
    [data-testid="stSidebar"] { background-color: #F0FDF4; border-right: 1px solid #BBF7D0; }
    [data-testid="stMetric"] {
        background-color: #F8FAFC;
        border: 1px solid #DCFCE7;
        border-left: 4px solid #15803D;
        border-radius: 8px;
        padding: 12px 14px;
    }
    h1, h2, h3 { color: #14532D; }
    </style>
    """,
    unsafe_allow_html=True,
)


def main() -> None:
    data = load_all_dashboard_data()

    with st.sidebar:
        st.title("🌿 COOLMATE ANALYTICS")
        st.caption("Hồ sơ dự án: `CM-GRW-DA-10` | `BG6 v1.0`")
        st.markdown("---")
        page = st.radio(
            "Chọn Dashboard:",
            [
                "1. Attribution & KOL/KOC",
                "2. Funnel & Mobile Checkout",
                "3. Returns, Size v2 & Cohort",
            ],
            index=0,
        )
        st.markdown("---")
        st.markdown(
            "**Quy tắc Quản trị Dữ liệu:**\n"
            "- Kỳ phân tích: `01/01/2024 – 31/12/2025`\n"
            "- Nguồn: `BG4 v1.0` & `BG5 v1.0` (`APPROVED`)\n"
            "- Hợp đồng nối: `CR-05 Pre-Agg` (`0` fan-out)\n"
            "- **`KPI-08B` & `KPI-21`**: `BLOCKED`\n"
            "- **`KPI-08C`**: `PROXY`\n"
            "- **`KPI-20` & `Q8`**: `CONDITIONAL`"
        )
        st.warning(
            "**Disclaimer:** `orders.total_validated` là giá trị tính theo công thức "
            "`subtotal - discount + shipping_fee`, chưa xác minh thực thu COD/cổng thanh toán."
        )

    if page.startswith("1."):
        render_attribution_dashboard(data)
    elif page.startswith("2."):
        render_funnel_dashboard(data)
    else:
        render_returns_dashboard(data)


if __name__ == "__main__":
    main()

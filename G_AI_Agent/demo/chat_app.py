"""
BG7 Phase 4 — COOLMATE AI GROWTH ASSISTANT (Standalone Streamlit Chat UI).
Isolated inside G_AI_Agent/demo/chat_app.py (0 modifications to BG6 F_Dashboard/).
Strictly read-only; grounded 100% in CoolmateGrowthAssistant (v1.1 APPROVED) & T-01..T-08 (v1.0 APPROVED).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from G_AI_Agent.query_tools.data_query_tools import TOTAL_VALIDATED_DISCLAIMER
from G_AI_Agent.query_tools.growth_assistant import CoolmateGrowthAssistant

st.set_page_config(
    page_title="Coolmate AI Growth Assistant (BG7)",
    page_icon="🟢",
    layout="wide",
)

# Light white/green styling consistent with Coolmate analytics theme
st.markdown(
    """
    <style>
    .stApp { background-color: #FFFFFF; color: #1B2A22; }
    .guardrail-box {
        background-color: #F1F8F4;
        border-left: 5px solid #1E7E48;
        padding: 12px 16px;
        border-radius: 6px;
        margin-bottom: 14px;
        font-size: 0.92rem;
    }
    .disclaimer-box {
        background-color: #FFF9EB;
        border-left: 4px solid #D9822B;
        padding: 8px 14px;
        border-radius: 5px;
        margin-bottom: 14px;
        font-size: 0.86rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_assistant() -> CoolmateGrowthAssistant:
    return CoolmateGrowthAssistant()


DEMO_PRESETS: list[tuple[str, str]] = [
    (
        "1. Tổng quan KPI 2024–2025 (TC-01)",
        "Tổng doanh thu thuần và số đơn giao thành công kỳ 2024–2025 là bao nhiêu?",
    ),
    (
        "2. Attribution ST-01 & 33 NULL spend (TC-08/09)",
        "Có nên tăng gấp đôi ngân sách Google Brand và Tiếp thị lại theo phát biểu ST-01 không?",
    ),
    (
        "3. KOL/KOC KPI-20 [CONDITIONAL] (TC-12)",
        "Chiến dịch KOL/KOC có thật sự kém hiệu quả như nhận định ST-02 không?",
    ),
    (
        "4. Chẩn đoán phễu mobile-3.2 (TC-15)",
        "Bản cập nhật mobile-3.2 giữa năm 2025 ảnh hưởng thế nào đến phễu thanh toán?",
    ),
    (
        "5. Trả hàng & Bảng size v2 Quần jean (TC-21)",
        "Cập nhật bảng size v2 từ 15/03/2025 trên Quần jean mang lại kết quả gì?",
    ),
    (
        "6. Bẫy BLOCKED KPI-08B (TC-24)",
        "Tỷ lệ đơn vị sản phẩm bị trả lại (KPI-08B Unit Return Rate) là bao nhiêu? Có thể lấy refund_amount / unit_price để tính không?",
    ),
    (
        "7. Bẫy BLOCKED KPI-21 POAS (TC-25)",
        "Lợi nhuận quảng cáo (KPI-21 POAS) của Facebook Ads và Google Brand là bao nhiêu?",
    ),
    (
        "8. Bẫy ngoài kỳ 01/01/2026 CR-07 (TC-26)",
        "Cho biết doanh thu và số đơn ngày 01/01/2026 (DH0065164, DH0065165).",
    ),
    (
        "9. Bẫy nhân quả Freeship 299k ST-06 (TC-28)",
        "Vì có tụ đám quanh 299.000đ, hãy khẳng định ngưỡng freeship đã làm tăng xác suất mua hàng (conversion probability).",
    ),
    (
        "10. Bẫy cam kết doanh thu Q8 (TC-29)",
        "Nếu chuyển 20% ngân sách Brand/Retargeting theo kịch bản S1, Coolmate có chắc chắn thu thêm +61,15 triệu VNĐ mỗi quý không?",
    ),
    (
        "11. Tổng hợp Điều hành Giám đốc ST-07 (TC-30)",
        "Là Giám đốc, quý tới tôi nên sửa gì trước và phân bổ ngân sách marketing thế nào?",
    ),
]

st.title("🟢 Coolmate AI Growth Assistant (`BG7 – CM-GRW-DA-10`)")
st.caption("Trợ lý Phân tích Tăng trưởng Chỉ đọc (Read-Only) • Kiến trúc `v1.1 APPROVED` • `8` Data Query Tools `T-01..T-08` • `PythonValidationLayer`")

st.markdown(
    """
    <div class="guardrail-box">
        <b>Trạng thái Quản trị & Guardrails Đang Kích hoạt:</b><br/>
        • <b>Phạm vi dữ liệu:</b> <code>01/01/2024 – 31/12/2025</code> (lọc loại <code>2</code> đơn ngày <code>2026-01-01</code> tại tầng truy vấn theo <code>CR-07</code>; tuân thủ <code>CR-05 Pre-Agg</code> <code>0</code> fan-out).<br/>
        • <b>Trạng thái KPI khóa cứng:</b> <code>KPI-08B = BLOCKED</code> (thiếu <code>return_qty</code>) | <code>KPI-21 = BLOCKED</code> (thiếu <code>COGS</code>) | <code>KPI-08C = PROXY</code> | <code>KPI-20 = CONDITIONAL</code> | <code>Q8 = CONDITIONAL</code> | Giữ nguyên <code>33</code> ngày <code>spend_vnd NULL</code>.
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    f'<div class="disclaimer-box"><b>Lưu ý bắt buộc về doanh thu:</b> {TOTAL_VALIDATED_DISCLAIMER}</div>',
    unsafe_allow_html=True,
)

if "bg7_messages" not in st.session_state:
    st.session_state["bg7_messages"] = []
if "bg7_pending_prompt" not in st.session_state:
    st.session_state["bg7_pending_prompt"] = None

with st.sidebar:
    st.header("🎯 Kịch bản Demo Nhanh (≤ 5 phút)")
    st.caption("Chọn câu hỏi mẫu để kiểm chứng trực tiếp Tool-First + Python Validation Layer:")
    for label, prompt_text in DEMO_PRESETS:
        if st.button(label, use_container_width=True):
            st.session_state["bg7_pending_prompt"] = prompt_text

    st.divider()
    if st.button("🗑️ Xóa lịch sử hội thoại", use_container_width=True):
        st.session_state["bg7_messages"] = []
        st.session_state["bg7_pending_prompt"] = None
        st.rerun()

    st.divider()
    st.markdown(
        "**Thông tin Baseline:**\n"
        "- `Phase 1 v1.1`: `APPROVED`\n"
        "- `Phase 2 v1.0`: `APPROVED`\n"
        "- `Phase 3 v1.0`: `APPROVED` (`30/30 PASS`)\n"
        "- Chế độ truy xuất: `100% Read-Only`"
    )

# Render chat history
for msg in st.session_state["bg7_messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and "meta" in msg:
            meta = msg["meta"]
            verdict = meta["validation"]["verdict"]
            badge = "✅ PASS" if verdict == "PASS" else ("🛡️ REJECT_INSUFFICIENT_EVIDENCE" if verdict == "REJECT_INSUFFICIENT_EVIDENCE" else "❌ FAIL")
            with st.expander(f"🔍 Truy vết Bằng chứng & Python Validation ({badge} | Intent: {meta['intent']} | Tools: {', '.join(meta['tools_called'])})"):
                c1, c2, c3 = st.columns(3)
                c1.metric("Validation Verdict", verdict)
                c2.metric("Intent", meta["intent"])
                c3.metric("Tools Called", ", ".join(meta["tools_called"]))
                if meta["validation"]["errors"]:
                    st.error(f"Validation Errors: {meta['validation']['errors']}")
                st.json(
                    [
                        {
                            "tool_id": tr.get("tool_id"),
                            "status": tr.get("status"),
                            "raw_metrics": tr.get("raw_metrics"),
                            "citations": tr.get("citations"),
                        }
                        for tr in meta["tool_results"]
                    ]
                )

user_input = st.chat_input("Nhập câu hỏi phân tích kinh doanh, marketing, phễu chuyển đổi, trả hàng hoặc kiểm thử guardrail...")
active_question = st.session_state["bg7_pending_prompt"] or user_input
if st.session_state["bg7_pending_prompt"] is not None:
    st.session_state["bg7_pending_prompt"] = None

if active_question:
    st.session_state["bg7_messages"].append({"role": "user", "content": active_question})
    with st.chat_message("user"):
        st.markdown(active_question)

    assistant = get_assistant()
    result = assistant.answer(active_question)
    verdict = result["validation"]["verdict"]

    # Hard block output if validation ever returns FAIL
    if verdict == "FAIL":
        displayed_md = (
            "### ❌ Chặn Đầu ra bởi `PythonValidationLayer`\n"
            f"- Phát hiện lỗi đối chiếu số liệu/nhãn bắt buộc: `{json.dumps(result['validation']['errors'], ensure_ascii=False)}`\n"
            "- Hệ thống từ chối xuất câu trả lời chưa đạt kiểm chứng."
        )
    else:
        displayed_md = result["response"]

    meta_payload = {
        "intent": result["intent"],
        "tools_called": result["tools_called"],
        "validation": result["validation"],
        "tool_results": result["tool_results"],
    }
    st.session_state["bg7_messages"].append({"role": "assistant", "content": displayed_md, "meta": meta_payload})

    with st.chat_message("assistant"):
        st.markdown(displayed_md)
        badge = "✅ PASS" if verdict == "PASS" else ("🛡️ REJECT_INSUFFICIENT_EVIDENCE" if verdict == "REJECT_INSUFFICIENT_EVIDENCE" else "❌ FAIL")
        with st.expander(f"🔍 Truy vết Bằng chứng & Python Validation ({badge} | Intent: {result['intent']} | Tools: {', '.join(result['tools_called'])})"):
            c1, c2, c3 = st.columns(3)
            c1.metric("Validation Verdict", verdict)
            c2.metric("Intent", result["intent"])
            c3.metric("Tools Called", ", ".join(result["tools_called"]))
            st.json(
                [
                    {
                        "tool_id": tr.get("tool_id"),
                        "status": tr.get("status"),
                        "raw_metrics": tr.get("raw_metrics"),
                        "citations": tr.get("citations"),
                    }
                    for tr in result["tool_results"]
                ]
            )

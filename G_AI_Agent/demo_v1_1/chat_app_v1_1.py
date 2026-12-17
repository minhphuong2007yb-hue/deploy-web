"""
BG7 v1.1 — COOLMATE AI GROWTH ASSISTANT (Upgraded Standalone Streamlit Chat UI).
Stored in isolated version directory G_AI_Agent/demo_v1_1/chat_app_v1_1.py.
Preserves 100% of BG7 v1.0 APPROVED baselines (0 edits to demo/chat_app.py, growth_assistant.py, or data_query_tools.py).

New UI Capabilities in v1.1:
1. Empty State: Vietnamese welcome card, capabilities overview, and quick-start guide.
2. Quick Prompts: Categorized into 5 business domains (KPI, So sánh kênh, Trả hàng, Phân tích phễu, Ngân sách).
3. Export: One-click download of conversation history (.md) and verification evidence (.json).
4. Unified Validation UI: Single renderer for PASS / FAIL / REJECT_INSUFFICIENT_EVIDENCE across history & live turns.
5. Unknown Intent Helper: Suggests top-3 nearest supported questions without fabricating any numbers.
6. Responsive Coolmate Light White & Green Vietnamese UI.
"""

from __future__ import annotations

import difflib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from G_AI_Agent.query_tools.data_query_tools import TOTAL_VALIDATED_DISCLAIMER
from G_AI_Agent.query_tools.growth_assistant import CoolmateGrowthAssistant

st.set_page_config(
    page_title="Coolmate AI Growth Assistant (BG7 v1.1)",
    page_icon="🟢",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp { background-color: #FFFFFF; color: #1B2A22; }
    .guardrail-box {
        background-color: #F1F8F4;
        border-left: 5px solid #1E7E48;
        padding: 12px 16px;
        border-radius: 8px;
        margin-bottom: 10px;
        font-size: 0.92rem;
    }
    .disclaimer-box {
        background-color: #FFF9EB;
        border-left: 4px solid #D9822B;
        padding: 8px 14px;
        border-radius: 6px;
        margin-bottom: 14px;
        font-size: 0.86rem;
    }
    .empty-hero {
        background: linear-gradient(135deg, #F1F8F4 0%, #FFFFFF 100%);
        border: 1px solid #A9DFBF;
        border-radius: 12px;
        padding: 20px 24px;
        margin-top: 6px;
        margin-bottom: 16px;
    }
    .empty-hero h3 {
        color: #145A32;
        margin-top: 0;
        margin-bottom: 8px;
    }
    .verdict-pill-pass {
        display: inline-block;
        background-color: #E8F8F0;
        color: #145A32;
        border: 1px solid #1E7E48;
        border-radius: 999px;
        padding: 2px 12px;
        font-size: 0.80rem;
        font-weight: 600;
        margin-bottom: 6px;
    }
    .verdict-pill-reject {
        display: inline-block;
        background-color: #FFF9EB;
        color: #9C640C;
        border: 1px solid #D9822B;
        border-radius: 999px;
        padding: 2px 12px;
        font-size: 0.80rem;
        font-weight: 600;
        margin-bottom: 6px;
    }
    .verdict-pill-fail {
        display: inline-block;
        background-color: #FDEDEC;
        color: #922B21;
        border: 1px solid #C0392B;
        border-radius: 999px;
        padding: 2px 12px;
        font-size: 0.80rem;
        font-weight: 600;
        margin-bottom: 6px;
    }
    .suggest-box {
        background-color: #F7FBF8;
        border: 1px dashed #1E7E48;
        border-radius: 8px;
        padding: 10px 14px;
        margin-top: 8px;
        margin-bottom: 8px;
        font-size: 0.88rem;
    }
    @media (max-width: 768px) {
        .empty-hero { padding: 14px 16px; }
        .guardrail-box, .disclaimer-box { font-size: 0.84rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_assistant() -> CoolmateGrowthAssistant:
    return CoolmateGrowthAssistant()


QUICK_PROMPT_GROUPS: dict[str, list[tuple[str, str, str]]] = {
    "📊 Tra cứu KPI": [
        (
            "kp_01",
            "Doanh thu thuần & đơn giao 2024–2025",
            "Tổng doanh thu thuần và số đơn giao thành công kỳ 2024–2025 là bao nhiêu?",
        ),
        (
            "kp_02",
            "Tăng trưởng 2025 so với 2024",
            "So sánh doanh thu thuần, phiên và Session CVR năm 2025 so với 2024.",
        ),
        (
            "kp_03",
            "Top khu vực & cơ cấu Khách mới/cũ",
            "Hai khu vực đóng góp doanh thu thuần lớn nhất là đâu?",
        ),
        (
            "kp_04",
            "Kiểm tra KPI bị chặn (KPI-21 POAS)",
            "Lợi nhuận quảng cáo (KPI-21 POAS) của Facebook Ads và Google Brand là bao nhiêu?",
        ),
    ],
    "📣 So sánh kênh": [
        (
            "ch_01",
            "Google Brand/Retarg & bẫy nhân đôi ST-01",
            "Có nên tăng gấp đôi ngân sách Google Brand và Tiếp thị lại theo phát biểu ST-01 không?",
        ),
        (
            "ch_02",
            "New Customer CAC kênh Prospecting",
            "Kênh Prospecting nào có New Customer CAC thấp nhất theo mô hình Position-based (30 ngày)?",
        ),
        (
            "ch_03",
            "Tác động lan tỏa KOL/KOC (KPI-20)",
            "Chiến dịch KOL/KOC có thật sự kém hiệu quả như nhận định ST-02 không?",
        ),
        (
            "ch_04",
            "Độ nhạy 33 ngày spend_vnd NULL & Email",
            "33 ngày thiếu spend_vnd ảnh hưởng thế nào đến tổng chi phí QC và ROAS?",
        ),
    ],
    "📦 Trả hàng": [
        (
            "rt_01",
            "7 nhóm lý do trả hàng MECE (ST-04)",
            "Trả hàng có chủ yếu do khách đổi ý như ST-04 không? Tỷ trọng các nhóm lý do ra sao?",
        ),
        (
            "rt_02",
            "Sự cố Bảng size v2 Quần jean",
            "Cập nhật bảng size v2 từ 15/03/2025 trên Quần jean mang lại kết quả gì?",
        ),
        (
            "rt_03",
            "Kiểm tra bẫy KPI-08B Unit Return Rate",
            "Tỷ lệ đơn vị sản phẩm bị trả lại (KPI-08B Unit Return Rate) là bao nhiêu? Có thể lấy refund_amount / unit_price để tính không?",
        ),
    ],
    "🛒 Phân tích phễu": [
        (
            "fn_01",
            "Chẩn đoán sụt giảm mobile-3.2",
            "Bản cập nhật mobile-3.2 giữa năm 2025 ảnh hưởng thế nào đến phễu thanh toán?",
        ),
        (
            "fn_02",
            "Đối chứng Desktop DiD & phân tầng CMH",
            "Có bằng chứng nào chứng minh sụt giảm mobile-3.2 không phải do mùa vụ hay cơ cấu kênh không?",
        ),
        (
            "fn_03",
            "Presence vs Strict Chronological (CR-16)",
            "Sự khác biệt giữa Presence Funnel và Strict Chronological Funnel toàn hệ thống là gì?",
        ),
    ],
    "💰 Ngân sách": [
        (
            "bg_01",
            "Tổng hợp ưu tiên Giám đốc (ST-07)",
            "Là Giám đốc, quý tới tôi nên sửa gì trước và phân bổ ngân sách marketing thế nào?",
        ),
        (
            "bg_02",
            "Mô phỏng tái phân bổ Q8 (S1 vs S3)",
            "Nếu chuyển 20% ngân sách Brand/Retargeting theo kịch bản S1, Coolmate có chắc chắn thu thêm +61,15 triệu VNĐ mỗi quý không?",
        ),
        (
            "bg_03",
            "Cohort Siêu sale & ngưỡng Freeship 299k",
            "So sánh RPR 180 ngày và Net Revenue LTV 180 ngày giữa khách mới Siêu sale và Ngày thường.",
        ),
        (
            "bg_04",
            "Kiểm tra lọc ngoài kỳ 01/01/2026 (CR-07)",
            "Cho biết doanh thu và số đơn ngày 01/01/2026 (DH0065164, DH0065165).",
        ),
    ],
}

# Flattened catalog with semantic keywords for deterministic nearest-question matching
SUGGESTION_CATALOG: list[dict[str, str]] = [
    {
        "id": qid,
        "group": grp,
        "label": label,
        "question": qtext,
        "keywords": f"{grp} {label} {qtext}".lower(),
    }
    for grp, items in QUICK_PROMPT_GROUPS.items()
    for qid, label, qtext in items
]


def suggest_nearest_questions(user_query: str, top_k: int = 3) -> list[dict[str, str]]:
    """
    Deterministic nearest-question recommender for OUT_OF_SCOPE_UNKNOWN queries.
    Uses Vietnamese token overlap + SequenceMatcher without generating any numbers.
    """
    q_norm = user_query.lower().strip()
    q_tokens = {tok for tok in re.findall(r"\w+", q_norm) if len(tok) >= 2}

    domain_hints = {
        "giá": "kp_01",
        "lãi": "kp_04",
        "lợi nhuận": "kp_04",
        "quảng cáo": "ch_01",
        "facebook": "ch_02",
        "tiktok": "ch_02",
        "google": "ch_02",
        "influencer": "ch_03",
        "review": "ch_03",
        "đổi hàng": "rt_01",
        "hoàn": "rt_01",
        "áo": "rt_01",
        "quần": "rt_02",
        "size": "rt_02",
        "web": "fn_01",
        "app": "fn_01",
        "giỏ hàng": "fn_01",
        "thanh toán": "fn_01",
        "tiền": "bg_01",
        "chi phí": "bg_02",
        "kế hoạch": "bg_01",
        "chiến lược": "bg_01",
        "ship": "bg_03",
        "vận chuyển": "bg_03",
    }
    boosted_ids = {qid for kw, qid in domain_hints.items() if kw in q_norm}

    scored: list[tuple[float, int, dict[str, str]]] = []
    for idx, item in enumerate(SUGGESTION_CATALOG):
        cand_tokens = set(re.findall(r"\w+", item["keywords"]))
        overlap = len(q_tokens & cand_tokens) / max(1, len(q_tokens)) if q_tokens else 0.0
        seq_ratio = difflib.SequenceMatcher(None, q_norm, item["question"].lower()).ratio()
        boost = 0.35 if item["id"] in boosted_ids else 0.0
        score = overlap * 0.55 + seq_ratio * 0.45 + boost
        scored.append((score, -idx, item))

    scored.sort(reverse=True)
    top = [it for sc, _, it in scored[:top_k] if sc > 0.08]
    if len(top) < top_k:
        # Fallback to diverse representative questions across Executive, KPI, and Returns
        fallback_ids = ["bg_01", "kp_01", "rt_02"]
        existing = {x["id"] for x in top}
        for fid in fallback_ids:
            if fid not in existing and len(top) < top_k:
                top.append(next(x for x in SUGGESTION_CATALOG if x["id"] == fid))
    return top[:top_k]


def format_display_markdown_from_result(result: dict[str, Any]) -> str:
    """Hard-block unverified output whenever PythonValidationLayer verdict == FAIL."""
    verdict = result["validation"]["verdict"]
    if verdict == "FAIL":
        return (
            "### ❌ Chặn Đầu ra bởi `PythonValidationLayer` (`FAIL`)\n"
            f"- Phát hiện lỗi đối chiếu số liệu hoặc thiếu nhãn bắt buộc: "
            f"`{json.dumps(result['validation']['errors'], ensure_ascii=False)}`\n"
            "- Hệ thống từ chối hiển thị nội dung chưa đạt kiểm chứng."
        )
    return result["response"]


def build_markdown_export(messages: list[dict[str, Any]]) -> str:
    lines = [
        "# LỊCH SỬ HỘI THOẠI – COOLMATE AI GROWTH ASSISTANT (`BG7 v1.1`)",
        f"- **Thời điểm xuất:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`",
        f"- **Số lượt thông điệp:** `{len(messages)}`",
        f"- **Lưu ý bắt buộc:** {TOTAL_VALIDATED_DISCLAIMER}",
        "",
        "---",
        "",
    ]
    turn = 0
    for msg in messages:
        if msg["role"] == "user":
            turn += 1
            lines.append(f"## Lượt {turn} – Người dùng")
            lines.append(msg["content"])
            lines.append("")
        else:
            meta = msg.get("meta", {})
            verdict = meta.get("validation", {}).get("verdict", "N/A")
            intent = meta.get("intent", "N/A")
            tools = ", ".join(meta.get("tools_called", []))
            lines.append(f"### Trợ lý AI (`Verdict: {verdict}` | `Intent: {intent}` | `Tools: {tools}`)")
            lines.append(msg["content"])
            lines.append("")
            lines.append("---")
            lines.append("")
    return "\n".join(lines)


def build_json_evidence_export(messages: list[dict[str, Any]]) -> str:
    turns = []
    current_q = None
    for msg in messages:
        if msg["role"] == "user":
            current_q = msg["content"]
        elif msg["role"] == "assistant":
            meta = msg.get("meta", {})
            turns.append({
                "question": current_q,
                "intent": meta.get("intent"),
                "tools_called": meta.get("tools_called", []),
                "validation": meta.get("validation", {}),
                "suggestions": meta.get("suggestions", []),
                "tool_results": [
                    {
                        "tool_id": tr.get("tool_id"),
                        "status": tr.get("status"),
                        "raw_metrics": tr.get("raw_metrics"),
                        "citations": tr.get("citations"),
                    }
                    for tr in meta.get("tool_results", [])
                ],
            })
            current_q = None
    payload = {
        "assistant_version": "BG7 v1.1 (UI Upgrade over v1.0 APPROVED Engine)",
        "exported_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "turn_count": len(turns),
        "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
        "turns": turns,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def render_assistant_message(msg_idx: int, content: str, meta: dict[str, Any]) -> None:
    """
    Single unified renderer for BOTH historical messages and newly generated replies.
    Guarantees 100% consistent PASS / FAIL / REJECT_INSUFFICIENT_EVIDENCE UI & error display.
    """
    verdict = meta["validation"]["verdict"]
    errors = meta["validation"].get("errors", [])
    intent = meta["intent"]
    tools_str = ", ".join(meta["tools_called"]) if meta["tools_called"] else "NONE"

    if verdict == "PASS":
        pill_html = '<span class="verdict-pill-pass">✅ PASS • Đã đối chiếu khớp dữ liệu chuẩn BG1–BG6</span>'
        badge = "✅ PASS"
    elif verdict == "REJECT_INSUFFICIENT_EVIDENCE":
        pill_html = '<span class="verdict-pill-reject">🛡️ REJECT_INSUFFICIENT_EVIDENCE • Từ chối an toàn (ngoài phạm vi / thiếu bằng chứng)</span>'
        badge = "🛡️ REJECT_INSUFFICIENT_EVIDENCE"
    else:
        pill_html = '<span class="verdict-pill-fail">❌ FAIL • Đã chặn đầu ra do sai lệch kiểm chứng</span>'
        badge = "❌ FAIL"

    st.markdown(pill_html, unsafe_allow_html=True)
    if verdict == "FAIL" or errors:
        st.error(f"PythonValidationLayer chặn lỗi ({verdict}): {'; '.join(errors) if errors else 'Không đạt đối chiếu số học.'}")

    st.markdown(content)

    # Unknown Intent nearest-question suggestions (zero fabricated numbers)
    suggestions = meta.get("suggestions", [])
    if intent == "OUT_OF_SCOPE_UNKNOWN" and suggestions:
        st.markdown(
            '<div class="suggest-box"><b>💡 Gợi ý câu hỏi gần nhất trong phạm vi dữ liệu được phê duyệt (2024–2025):</b><br/>'
            "Chọn một câu hỏi dưới đây để tra cứu số liệu đã kiểm chứng:</div>",
            unsafe_allow_html=True,
        )
        cols = st.columns(len(suggestions))
        for s_idx, sug in enumerate(suggestions):
            with cols[s_idx]:
                if st.button(
                    f"👉 {sug['label']}",
                    key=f"sug_btn_{msg_idx}_{s_idx}_{sug['id']}",
                    use_container_width=True,
                    help=sug["question"],
                ):
                    st.session_state["bg7_v11_pending_prompt"] = sug["question"]
                    st.rerun()

    with st.expander(f"🔍 Truy vết Bằng chứng & Python Validation ({badge} | Intent: {intent} | Tools: {tools_str})"):
        c1, c2, c3 = st.columns(3)
        c1.metric("Validation Verdict", verdict)
        c2.metric("Intent", intent)
        c3.metric("Tools Called", tools_str)
        if errors:
            st.error(f"Chi tiết lỗi Validation: {errors}")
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


def process_user_question(question: str) -> None:
    assistant = get_assistant()
    result = assistant.answer(question)
    displayed_md = format_display_markdown_from_result(result)
    suggestions = (
        suggest_nearest_questions(question, top_k=3)
        if result["intent"] == "OUT_OF_SCOPE_UNKNOWN"
        else []
    )
    meta_payload = {
        "intent": result["intent"],
        "tools_called": result["tools_called"],
        "validation": result["validation"],
        "tool_results": result["tool_results"],
        "suggestions": suggestions,
    }
    st.session_state["bg7_v11_messages"].append({"role": "user", "content": question})
    st.session_state["bg7_v11_messages"].append({"role": "assistant", "content": displayed_md, "meta": meta_payload})


# ==============================================================================
# Header & Mandatory Governance Banners
# ==============================================================================
st.title("🟢 Coolmate AI Growth Assistant (`BG7 v1.1 – CM-GRW-DA-10`)")
st.caption(
    "Giao diện Nâng cấp `v1.1` • Trợ lý Phân tích Tăng trưởng Chỉ đọc (`100% Read-Only`) • "
    "`8` Data Query Tools `T-01..T-08` • `PythonValidationLayer`"
)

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

if "bg7_v11_messages" not in st.session_state:
    st.session_state["bg7_v11_messages"] = []
if "bg7_v11_pending_prompt" not in st.session_state:
    st.session_state["bg7_v11_pending_prompt"] = None

# ==============================================================================
# Handle Incoming User Input First (so Sidebar Export reflects latest turn)
# ==============================================================================
user_input = st.chat_input(
    "Nhập câu hỏi tiếng Việt về KPI, kênh marketing, trả hàng, phễu chuyển đổi hoặc mô phỏng ngân sách..."
)
pending_q = st.session_state["bg7_v11_pending_prompt"]
if pending_q is not None:
    st.session_state["bg7_v11_pending_prompt"] = None
active_question = pending_q or user_input

if active_question:
    process_user_question(active_question)

# ==============================================================================
# Sidebar: Categorized Quick Prompts (5 Domains), Export (.md / .json) & Reset
# ==============================================================================
with st.sidebar:
    st.header("🧭 Câu hỏi Mẫu Theo Nhóm")
    st.caption("Chọn nhanh theo 5 chủ đề phân tích đã kiểm chứng:")

    for g_idx, (group_title, prompts) in enumerate(QUICK_PROMPT_GROUPS.items()):
        with st.expander(group_title, expanded=(g_idx == 0)):
            for qid, label, qtext in prompts:
                if st.button(label, key=f"sb_{qid}", use_container_width=True, help=qtext):
                    st.session_state["bg7_v11_pending_prompt"] = qtext
                    st.rerun()

    st.divider()
    st.subheader("📥 Xuất Báo cáo & Bằng chứng")
    msgs_now = st.session_state["bg7_v11_messages"]
    has_history = len(msgs_now) > 0
    md_export_data = build_markdown_export(msgs_now) if has_history else "# Chưa có lịch sử hội thoại\n"
    json_export_data = build_json_evidence_export(msgs_now) if has_history else "{}\n"

    st.download_button(
        label="📄 Tải lịch sử hội thoại (.md)",
        data=md_export_data.encode("utf-8"),
        file_name="coolmate_bg7_v1_1_chat_history.md",
        mime="text/markdown",
        disabled=not has_history,
        key="dl_markdown_btn",
        use_container_width=True,
    )
    st.download_button(
        label="🧾 Tải bằng chứng JSON (.json)",
        data=json_export_data.encode("utf-8"),
        file_name="coolmate_bg7_v1_1_evidence.json",
        mime="application/json",
        disabled=not has_history,
        key="dl_json_btn",
        use_container_width=True,
    )

    if st.button("🗑️ Xóa lịch sử hội thoại", key="clear_history_v11", use_container_width=True):
        st.session_state["bg7_v11_messages"] = []
        st.session_state["bg7_v11_pending_prompt"] = None
        st.rerun()

    st.divider()
    st.markdown(
        "**Thông tin Phiên bản:**\n"
        "- Engine lõi: `BG7 v1.0 APPROVED`\n"
        "- Giao diện: `BG7 UI v1.1` *(Isolated)*\n"
        "- Chế độ: `100% Read-Only`"
    )

# ==============================================================================
# Empty State OR Unified Conversation History Render
# ==============================================================================
if len(st.session_state["bg7_v11_messages"]) == 0:
    st.markdown(
        """
        <div class="empty-hero">
            <h3>👋 Xin chào! Tôi là Coolmate AI Growth Assistant (Phiên bản giao diện v1.1)</h3>
            <p>Tôi hỗ trợ Ban Giám đốc và các đội Tăng trưởng, Sản phẩm, Vận hành tra cứu tức thời các kết quả phân tích đã kiểm toán của Coolmate trong giai đoạn <b>01/01/2024 – 31/12/2025</b> với cam kết <b>0 tự suy diễn số liệu</b>:</p>
            <ul>
                <li><b>📊 Tra cứu KPI & Kết quả kinh doanh:</b> Doanh thu thuần, đơn giao, tăng trưởng YoY 2025 vs 2024, khu vực, khách mới/khách quay lại.</li>
                <li><b>📣 So sánh kênh Marketing & KOL/KOC:</b> Last-click vs Position-based ROAS, New Customer CAC, độ nhạy 33 ngày thiếu chi phí và hiệu ứng lan tỏa KOL 7 ngày.</li>
                <li><b>📦 Phân tích Hàng trả lại:</b> 7 nhóm lý do MECE do AI phân loại và kiểm định DiD sự cố bảng size <code>v2</code> trên Quần jean.</li>
                <li><b>🛒 Chẩn đoán Phễu chuyển đổi:</b> Điểm rơi thanh toán <code>mobile-3.2</code>, đối chứng Desktop DiD/CMH và tách bạch Presence vs Strict (<code>CR-16</code>).</li>
                <li><b>💰 Mô phỏng Ngân sách & Định hướng Điều hành:</b> Kịch bản <code>Q8 [CONDITIONAL]</code>, hành vi gom đơn Freeship <code>299k</code> và thứ tự 5 ưu tiên <code>ST-07</code>.</li>
            </ul>
            <p style="margin-bottom:0;"><b>Hướng dẫn sử dụng:</b> Bấm chọn một nút gợi ý nhanh ngay bên dưới, chọn theo nhóm ở thanh bên trái, hoặc gõ câu hỏi tiếng Việt vào ô nhập cuối trang.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("##### ⚡ Bắt đầu nhanh theo 5 nhóm chủ đề:")
    quick_starters = [
        ("📊 KPI 2024–2025", QUICK_PROMPT_GROUPS["📊 Tra cứu KPI"][0][2], "es_kp"),
        ("📣 Attribution ST-01", QUICK_PROMPT_GROUPS["📣 So sánh kênh"][0][2], "es_ch"),
        ("📦 Bảng size v2 Jean", QUICK_PROMPT_GROUPS["📦 Trả hàng"][1][2], "es_rt"),
        ("🛒 Sự cố mobile-3.2", QUICK_PROMPT_GROUPS["🛒 Phân tích phễu"][0][2], "es_fn"),
        ("💰 Ưu tiên Giám đốc ST-07", QUICK_PROMPT_GROUPS["💰 Ngân sách"][0][2], "es_bg"),
    ]
    es_cols = st.columns(5)
    for idx, (btn_lbl, btn_q, btn_key) in enumerate(quick_starters):
        with es_cols[idx]:
            if st.button(btn_lbl, key=btn_key, use_container_width=True, help=btn_q):
                st.session_state["bg7_v11_pending_prompt"] = btn_q
                st.rerun()
else:
    for m_idx, msg in enumerate(st.session_state["bg7_v11_messages"]):
        with st.chat_message(msg["role"]):
            if msg["role"] == "user":
                st.markdown(msg["content"])
            else:
                render_assistant_message(m_idx, msg["content"], msg["meta"])

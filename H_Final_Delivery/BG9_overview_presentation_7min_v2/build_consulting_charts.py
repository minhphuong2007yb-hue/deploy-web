"""
Generate 3 bespoke 300-DPI Executive Consulting Charts (pure Vietnamese labels, zero clutter,
Navy #142D4E / Teal #18A999 / Soft Orange #F2A65A palette) for Slide 4 (Key Findings)
using 100% BG4-BG5 APPROVED numbers (zero analytics rerun).
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = Path(__file__).resolve().parent / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#142D4E"
TEAL = "#18A999"
WARN = "#F2A65A"
WARN_DARK = "#C86D1F"
MUTED = "#64748B"
LIGHT_BG = "#F8FAFC"
GRID = "#E2E8F0"

plt.rcParams["font.sans-serif"] = ["Arial", "Segoe UI", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def _clean_axes(ax) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.spines["bottom"].set_linewidth(1.2)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=0, labelsize=12, colors=NAVY)


def chart_1_jeans_size() -> Path:
    """BG4 APPROVED DiD Jeans Size Chart v2 (CM027-030: 1.63% -> 23.86%) vs v1 (CM031-032: 1.32% -> 1.15%)."""
    fig, ax = plt.subplots(figsize=(4.4, 3.3), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    groups = ["Trước 15/03/2025", "Sau 15/03/2025"]
    v1_vals = [1.32, 1.15]
    v2_vals = [1.63, 23.86]

    x = np.arange(len(groups))
    w = 0.32

    b1 = ax.bar(x - w / 2 - 0.02, v1_vals, width=w, color="#CBD5E1", label="Size v1 (Đối chứng)", zorder=3)
    b2 = ax.bar(x + w / 2 + 0.02, v2_vals, width=w, color=WARN, label="Size v2 (CM027–030)", zorder=3)

    ax.set_ylim(0, 29.5)
    ax.set_yticks([])
    ax.set_xticks(x)
    ax.set_xticklabels(groups, fontweight="bold", fontsize=11.5, color=NAVY)
    _clean_axes(ax)

    for rect in b1:
        h = rect.get_height()
        ax.text(
            rect.get_x() + rect.get_width() / 2, h + 0.7,
            f"{h:.2f}%".replace(".", ","),
            ha="center", va="bottom", fontsize=11, fontweight="bold", color=MUTED,
        )
    for idx, rect in enumerate(b2):
        h = rect.get_height()
        col = WARN_DARK if idx == 1 else NAVY
        fs = 14.5 if idx == 1 else 11.5
        ax.text(
            rect.get_x() + rect.get_width() / 2, h + 0.7,
            f"{h:.2f}%".replace(".", ","),
            ha="center", va="bottom", fontsize=fs, fontweight="bold", color=col,
        )

    # Legend top-left
    ax.legend(
        frameon=False, loc="upper left", fontsize=10,
        labelcolor=NAVY, handlelength=1.2, handletextpad=0.5,
    )

    plt.tight_layout(pad=0.6)
    out = OUT_DIR / "chart_f1_jeans_size.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def chart_2_mobile_funnel() -> Path:
    """BG4/BG5 APPROVED Checkout -> Payment Presence CVR: mobile-3.1 (54.10%), mobile-3.2 (34.63%), mobile-3.3 (55.35%)."""
    fig, ax = plt.subplots(figsize=(4.4, 3.3), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    versions = ["mobile-3.1", "mobile-3.2\n(Sự cố)", "mobile-3.3\n(Đã vá)"]
    vals = [54.10, 34.63, 55.35]
    colors = [NAVY, WARN, TEAL]

    x = np.arange(len(versions))
    bars = ax.bar(x, vals, width=0.48, color=colors, zorder=3)

    ax.set_ylim(0, 69)
    ax.set_yticks([])
    ax.set_xticks(x)
    ax.set_xticklabels(versions, fontweight="bold", fontsize=11, color=NAVY)
    _clean_axes(ax)

    # Reference dashed baseline at 54.10%
    ax.axhline(54.10, color="#94A3B8", linestyle="--", linewidth=1.1, zorder=2)

    for idx, rect in enumerate(bars):
        h = rect.get_height()
        col = WARN_DARK if idx == 1 else (TEAL if idx == 2 else NAVY)
        fs = 14.0 if idx == 1 else 12.0
        ax.text(
            rect.get_x() + rect.get_width() / 2, h + 1.4,
            f"{h:.2f}%".replace(".", ","),
            ha="center", va="bottom", fontsize=fs, fontweight="bold", color=col,
        )

    plt.tight_layout(pad=0.6)
    out = OUT_DIR / "chart_f2_mobile_funnel.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def chart_3_marketing_mix() -> Path:
    """BG4/BG5 APPROVED New vs Returning Revenue Share (%) by Paid Channel (Last-click)."""
    fig, ax = plt.subplots(figsize=(4.4, 3.3), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    channels = ["Google Thương hiệu", "Tiếp thị lại", "Google Từ khóa chung"]
    # Returning share APPROVED: Brand 66.17%, Retargeting 60.07%, Generic 6.34%
    old_share = np.array([66.17, 60.07, 6.34])
    new_share = 100.0 - old_share

    y = np.arange(len(channels))
    h = 0.46

    ax.barh(y, new_share, height=h, color=TEAL, label="Khách mới (%)", zorder=3)
    ax.barh(y, old_share, left=new_share, height=h, color=NAVY, label="Khách cũ (%)", zorder=3)

    ax.set_xlim(0, 104)
    ax.set_xticks([])
    ax.set_yticks(y)
    ax.set_yticklabels(channels, fontweight="bold", fontsize=10.8, color=NAVY)
    ax.invert_yaxis()
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="both", length=0)

    for idx in range(len(channels)):
        if new_share[idx] >= 25:
            ax.text(
                new_share[idx] / 2, y[idx],
                f"{new_share[idx]:.1f}%".replace(".", ","),
                ha="center", va="center", fontsize=11.5, fontweight="bold", color="#FFFFFF",
            )
        if old_share[idx] >= 25:
            ax.text(
                new_share[idx] + old_share[idx] / 2, y[idx],
                f"{old_share[idx]:.1f}%".replace(".", ","),
                ha="center", va="center", fontsize=11.5, fontweight="bold", color="#FFFFFF",
            )

    ax.legend(
        frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.15),
        ncol=2, fontsize=10.2, labelcolor=NAVY, handlelength=1.2,
    )

    plt.tight_layout(pad=0.6)
    out = OUT_DIR / "chart_f3_marketing_mix.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


if __name__ == "__main__":
    p1 = chart_1_jeans_size()
    p2 = chart_2_mobile_funnel()
    p3 = chart_3_marketing_mix()
    print(json.dumps({
        "ok": True,
        "charts": [p1.name, p2.name, p3.name],
    }))

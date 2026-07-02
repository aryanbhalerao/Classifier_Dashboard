"""Server-side data visualizations rendered with Seaborn / matplotlib.

Each function returns PNG bytes so the React frontend can display them as
``<img>`` elements. There are three charts:

    * result-distribution  -> result PASS/INSPECT/FAIL breakdown (pie)
    * faults-by-type       -> faulty Nuts vs Fasteners (bar)
    * fault-trend          -> fault % over time (line)
"""
from __future__ import annotations

import io

import matplotlib

matplotlib.use("Agg")  # headless backend, no GUI required
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

sns.set_theme(style="whitegrid")

RESULT_ORDER = ["PASS", "INSPECT", "FAIL"]
RESULT_PALETTE = {"PASS": "#2e7d32", "INSPECT": "#ef6c00", "FAIL": "#c62828"}


def _to_png(fig) -> bytes:
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def result_distribution_chart(df: pd.DataFrame) -> bytes:
    """Pie chart of PASS / INSPECT / FAIL counts (Seaborn palette)."""
    counts = df["Result"].value_counts().reindex(RESULT_ORDER, fill_value=0)
    colors = sns.color_palette([RESULT_PALETTE[r] for r in RESULT_ORDER])

    fig, ax = plt.subplots(figsize=(5, 4))
    present = counts[counts > 0]
    if present.empty:
        ax.text(0.5, 0.5, "No data", ha="center", va="center")
        ax.axis("off")
    else:
        present_colors = [RESULT_PALETTE[r] for r in present.index]
        ax.pie(
            present.values,
            labels=list(present.index),
            colors=present_colors,
            autopct="%1.1f%%",
            startangle=90,
            wedgeprops={"edgecolor": "white", "linewidth": 1.5},
        )
        ax.axis("equal")
    ax.set_title("Result Distribution", fontsize=13, fontweight="bold")
    return _to_png(fig)


def faults_by_type_chart(df: pd.DataFrame) -> bytes:
    """Bar chart of faulty (non-PASS) components per type."""
    types = ["Nuts", "Fasteners"]
    faulty = df[df["Result"] != "PASS"]
    values = [int((faulty["Type"] == t).sum()) for t in types]
    plot_df = pd.DataFrame({"Type": types, "Faulty": values})

    fig, ax = plt.subplots(figsize=(5, 4))
    sns.barplot(
        data=plot_df, x="Type", y="Faulty", hue="Type",
        palette="rocket", legend=False, ax=ax,
    )
    ax.set_title("Faulty Components by Type", fontsize=13, fontweight="bold")
    ax.set_xlabel("Component Type")
    ax.set_ylabel("Number of Faulty Parts")
    for i, v in enumerate(values):
        ax.text(i, v, str(v), ha="center", va="bottom", fontweight="bold")
    return _to_png(fig)


def fault_trend_chart(df: pd.DataFrame) -> bytes:
    """Line chart of fault percentage over time."""
    fig, ax = plt.subplots(figsize=(8, 4))
    plot_df = df.dropna(subset=["ParsedTime"]).sort_values("ParsedTime")

    if plot_df.empty:
        ax.text(0.5, 0.5, "No data", ha="center", va="center")
        ax.axis("off")
    else:
        sns.lineplot(
            data=plot_df, x="ParsedTime", y="Fault",
            marker="o", color="#1565c0", ax=ax,
        )
        ax.set_ylim(0, 100)
        fig.autofmt_xdate()
    ax.set_title("Fault % Over Time", fontsize=13, fontweight="bold")
    ax.set_xlabel("Timestamp")
    ax.set_ylabel("Fault Percentage")
    return _to_png(fig)


CHART_BUILDERS = {
    "result-distribution": result_distribution_chart,
    "faults-by-type": faults_by_type_chart,
    "fault-trend": fault_trend_chart,
}

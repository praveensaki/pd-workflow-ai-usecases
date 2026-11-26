"""Workflow map (Mermaid and PNG) and use-case charts."""

from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
import pandas as pd  # noqa: E402

from .data import split_ids  # noqa: E402

BOX = "#1F3864"
SHORTLIST = "#C55A11"
OTHER = "#8FA9C9"


def edges(steps: pd.DataFrame) -> list[tuple[str, str]]:
    """Directed edges (from, to) taken from the outputs_to column."""
    result = []
    for _, row in steps.iterrows():
        for target in split_ids(row["outputs_to"]):
            result.append((row["step_id"], target))
    return result


def mermaid(steps: pd.DataFrame, ucs: pd.DataFrame) -> str:
    """Mermaid flowchart that GitHub renders directly in Markdown."""
    order = list(steps["step_id"])
    lines = ["```mermaid", "flowchart LR"]
    for _, row in steps.iterrows():
        n = len(ucs[ucs["step_id"] == row["step_id"]])
        lines.append(f'    {row["step_id"]}["{row["step_id"]}: {row["step"]}<br/><i>{n} AI use case(s)</i>"]')
    for src, dst in edges(steps):
        arrow = "-->" if order.index(dst) > order.index(src) else "-.->|feedback|"
        lines.append(f"    {src} {arrow} {dst}")
    lines.append("```")
    return "\n".join(lines)


def workflow_png(steps: pd.DataFrame, ucs: pd.DataFrame, path: str | Path) -> None:
    """Left-to-right workflow map: forward flows above, feedback loops below."""
    order = list(steps["step_id"])
    x = {sid: i * 2.4 for i, sid in enumerate(order)}
    fig, ax = plt.subplots(figsize=(16, 5.2))
    w, h = 2.0, 1.2
    for _, row in steps.iterrows():
        sid = row["step_id"]
        ax.add_patch(FancyBboxPatch((x[sid] - w / 2, -h / 2), w, h,
                                    boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc=BOX, ec=BOX))
        label = "\n".join(textwrap.wrap(row["step"], 17))
        ax.text(x[sid], 0.3, f"{sid}", color="white", ha="center", va="center",
                fontsize=9, fontweight="bold")
        ax.text(x[sid], -0.08, label, color="white", ha="center", va="center", fontsize=8.5)
        n = len(ucs[ucs["step_id"] == sid])
        ax.text(x[sid], -h / 2 - 0.18, f"{n} AI use case{'s' if n != 1 else ''}",
                ha="center", va="top", fontsize=8, color="#444444")
    for src, dst in edges(steps):
        i, j = order.index(src), order.index(dst)
        if j == i + 1:
            ax.add_patch(FancyArrowPatch((x[src] + w / 2, 0), (x[dst] - w / 2, 0),
                                         arrowstyle="-|>", mutation_scale=14, color="#333333"))
        elif j > i:
            ax.add_patch(FancyArrowPatch((x[src], h / 2), (x[dst], h / 2),
                                         connectionstyle=f"arc3,rad=-{0.12 + 0.05 * (j - i)}",
                                         arrowstyle="-|>", mutation_scale=12, color="#333333", lw=0.9))
        else:
            ax.add_patch(FancyArrowPatch((x[src], -h / 2 - 0.5), (x[dst], -h / 2 - 0.5),
                                         connectionstyle=f"arc3,rad=-{0.06 + 0.025 * (i - j)}",
                                         arrowstyle="-|>", mutation_scale=12, color=SHORTLIST,
                                         lw=0.9, linestyle="--"))
    ax.set_xlim(-1.3, x[order[-1]] + 1.3)
    ax.set_ylim(-3.6, 3.4)
    ax.axis("off")
    ax.set_title("Product development workflow for a wheel loader attachment "
                 "(solid: forward flow, dashed: feedback loop)", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def matrix_png(ranked: pd.DataFrame, short_ids: set[str], path: str | Path) -> None:
    """Value vs feasibility; marker size grows with risk."""
    fig, ax = plt.subplots(figsize=(8.5, 6.5))
    plot_order = ranked.assign(_s=ranked["uc_id"].isin(short_ids)).sort_values("_s")
    for _, r in plot_order.iterrows():
        colour = SHORTLIST if r["uc_id"] in short_ids else OTHER
        ax.scatter(r["feasibility"], r["value"], s=60 + 90 * (r["risk"] - 1),
                   color=colour, alpha=0.85, edgecolor="white", linewidth=1)
    for (fx, vy), group in ranked.groupby(["feasibility", "value"]):
        ax.annotate(", ".join(group["uc_id"]), (fx, vy), xytext=(8, 5),
                    textcoords="offset points", fontsize=8.5)
    ax.axhline(3, color="#BBBBBB", lw=0.8, ls=":")
    ax.axvline(3, color="#BBBBBB", lw=0.8, ls=":")
    ax.set_xlim(1.8, 4.6)
    ax.set_ylim(2.2, 4.8)
    ax.set_xlabel("Feasibility (1-5)")
    ax.set_ylabel("Expected value (1-5)")
    ax.set_title("AI use cases: value vs feasibility (larger marker = higher risk)")
    ax.scatter([], [], color=SHORTLIST, label="Shortlisted")
    ax.scatter([], [], color=OTHER, label="Not shortlisted")
    ax.legend(loc="lower right", frameon=False)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def ranking_png(ranked: pd.DataFrame, short_ids: set[str], path: str | Path) -> None:
    data = ranked.iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 6.5))
    colours = [SHORTLIST if u in short_ids else OTHER for u in data["uc_id"]]
    ax.barh([f'{u}  {n}' for u, n in zip(data["uc_id"], data["use_case"])],
            data["priority"], color=colours)
    for i, v in enumerate(data["priority"]):
        ax.text(v + 0.8, i, f"{v:.0f}", va="center", fontsize=8)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Priority score (0-100)")
    ax.set_title("AI use cases ranked by priority")
    ax.tick_params(axis="y", labelsize=8.5)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)

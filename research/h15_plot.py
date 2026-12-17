"""Plot held-out window coverage on a common scale."""
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

from research.h15 import ROOT, load


def main():
    windows = load(ROOT / "windows.csv")
    groups = list(dict.fromkeys(row["group"] for row in windows))
    days = sorted({int(row["day"]) for row in windows})
    fig, axes = plt.subplots(1, 3, figsize=(13, 5), sharey=True, layout="constrained")
    for ax, (method, label) in zip(axes, (
            ("bstar_ml", "B-star model"),
            ("feedback", "Original feedback"),
            ("severity", "Miss-size feedback"))):
        by_window = {(row["group"], int(row["day"])): row for row in windows
                     if row["method"] == method}
        matrix = np.full((len(groups), len(days)), np.nan)
        for i, group in enumerate(groups):
            for j, day in enumerate(days):
                row = by_window.get((group, day))
                if row is not None:
                    matrix[i, j] = float(row["coverage"])
        ax.set_facecolor("#e2e8f0")
        pixels = ax.imshow(matrix, vmin=.3, vmax=1., cmap="viridis", aspect="auto")
        ax.set_title(label)
        ax.set_xticks(range(len(days)), days, rotation=45)
        ax.set_yticks(range(len(groups)), groups)
        ax.set_xlabel("2025 window day")
        for i, group in enumerate(groups):
            for j, day in enumerate(days):
                value = matrix[i, j]
                if value < .8:
                    ax.text(j, i, f"{value:.0%}", ha="center", va="center",
                            color="white" if value < .65 else "black", fontsize=7)
                row = by_window.get((group, day))
                if row is not None and int(row["n"]) < 10:
                    ax.scatter(j, i, marker="x", color="black", s=13)
    scale = fig.colorbar(pixels, ax=axes, shrink=.85, label="Coverage", format=PercentFormatter(1))
    scale.ax.axhline(.9, color="white", linewidth=1)
    fig.suptitle("Forecast window coverage across ten unused debris groups")
    fig.savefig(ROOT / "coverage.png", dpi=180)
    fig.savefig(ROOT / "coverage.svg")


if __name__ == "__main__":
    main()

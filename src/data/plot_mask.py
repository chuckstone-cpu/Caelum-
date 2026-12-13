"""Stage 2 check: picture of the mask (where the gaps are).

    python src/data/plot_mask.py

Rows = stations, columns = days. Colour = fraction of that day's 24 hours that
were observed (white = full day of data, black = whole day missing).
Matplotlib only draws the picture; the numbers are computed by hand below.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
NPZ = ROOT / "data" / "processed" / "delhi_pm25.npz"
OUT = ROOT / "report" / "figures" / "mask_heatmap.png"


def daily_coverage(M):
    """Collapse hours into days: coverage[i, d] = observed hours in day d / 24."""
    N, T = M.shape
    D = T // 24
    cov = np.zeros((N, D))
    for i in range(N):
        for d in range(D):
            observed = 0
            for h in range(24):
                if M[i, d * 24 + h]:
                    observed += 1
            cov[i, d] = observed / 24
    return cov


def main():
    z = np.load(NPZ)
    M, ids = z["M"], z["station_ids"]
    cov = daily_coverage(M)
    fig, ax = plt.subplots(figsize=(14, 7))
    im = ax.imshow(cov, aspect="auto", cmap="gray", vmin=0, vmax=1, interpolation="nearest")
    ax.set_yticks(range(len(ids)), ids, fontsize=7)
    ticks = list(range(0, cov.shape[1], 61))
    ax.set_xticks(ticks, [f"day {d}" for d in ticks], fontsize=8)
    ax.set_xlabel(f"days from {z['t_start']}")
    ax.set_title(f"Delhi PM2.5 mask: {M.shape[0]} stations x {M.shape[1]} hours, "
                 f"{M.mean() * 100:.1f}% observed (black = missing)")
    fig.colorbar(im, ax=ax, label="fraction of the day observed")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT, dpi=130)
    print(f"saved {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

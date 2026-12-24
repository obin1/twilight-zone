from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
import xarray as xr

# Paths relative to the repository root
REPO = Path(__file__).resolve().parents[1]
C90 = REPO / "discover_data" / "c90"
FILE = "CFv2_ctrl_c90.gcc_kpp.20181005_2100z.nc4"
OUT = REPO / "figs" / "FigureS3.pdf"

ds_control = xr.open_dataset(C90 / "c90_control" / "holding" / FILE)
ds_twilight = xr.open_dataset(C90 / "c90_twilight" / "holding" / FILE)

cos_sza = ds_control["Met_SUNCOSmid"].isel(time=0)  # same in both runs
steps_strict = ds_control["KppTotSteps"].isel(time=0).sum("lev")  # sum over model levels in each column
steps_relaxed = ds_twilight["KppTotSteps"].isel(time=0).sum("lev")
max_count = 100 * np.ceil(float(max(steps_strict.max(), steps_relaxed.max())) / 100)

# Twilight band edges, colored by their value on Figure 1a's colorbar (magma, -1 to 1)
sza_cmap = plt.get_cmap("magma")
band = [(98, "--"), (82, ":")]  # (SZA in degrees, line style), in increasing cos(SZA)
band_cos = [np.cos(np.deg2rad(sza)) for sza, _ in band]
band_colors = [sza_cmap((c + 1) / 2) for c in band_cos]

# KPP internal steps in the twilight zone for each run
in_twilight = (cos_sza > band_cos[0]) & (cos_sza < band_cos[1])
for name, steps in [("Strict", steps_strict), ("Relaxed", steps_relaxed)]:
    print(f"{name:8s} total {float(steps.sum()):,.0f} steps, twilight zone {float(steps.where(in_twilight).sum()):,.0f} steps")
print(f"Relaxed/strict: total {float(steps_relaxed.sum() / steps_strict.sum()):.3f}, "
      f"twilight zone {float(steps_relaxed.where(in_twilight).sum() / steps_strict.where(in_twilight).sum()):.3f}")

# Same axes size as Figure 1c (4.25 x 2.34 in)
ax_w, ax_h = 4.253, 2.341  # inches
left, right, bottom, top = 0.75, 0.2, 0.55, 0.3
fig_w, fig_h = left + ax_w + right, bottom + ax_h + top
fig = plt.figure(figsize=(fig_w, fig_h))
ax = fig.add_axes([left / fig_w, bottom / fig_h, ax_w / fig_w, ax_h / fig_h])

# lightly shade the twilight zone in magma's color at cos(90°) = 0
ax.axvspan(band_cos[0], band_cos[1], color=sza_cmap(0.5), alpha=0.15, lw=0, zorder=0)
hex_kw = dict(gridsize=100, extent=(-1, 1, 0, max_count), mincnt=1, norm=LogNorm(vmin=1, vmax=500))
hb_strict = ax.hexbin(cos_sza.values.ravel(), steps_strict.values.ravel(), cmap="viridis", **hex_kw)
hb_relaxed = ax.hexbin(cos_sza.values.ravel(), steps_relaxed.values.ravel(), cmap="Reds", alpha=0.6, **hex_kw)
for (sza, ls), c, color in zip(band, band_cos, band_colors):
    ax.axvline(c, color=color, linestyle=ls, linewidth=1.5, label=f"cos({sza}°)")

ax.set_xlim(-1, 1)
ax.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])
ax.set_ylim(0, max_count)
ax.set_xlabel("Cosine of solar zenith angle")
ax.set_ylabel("Column KPP internal steps")
ax.legend(loc="upper left", frameon=False, fontsize=8)
# two small colorbars in the empty upper right, one per run
for k, (hb, name) in enumerate([(hb_strict, "Strict tolerances"), (hb_relaxed, "Twilight tolerances")]):
    cax = ax.inset_axes([0.67, 0.82 - 0.30 * k, 0.30, 0.045])
    cb = plt.colorbar(hb, cax=cax, orientation="horizontal")
    cb.set_label(f"{name} [columns]", fontsize=7, labelpad=4)
    cb.ax.xaxis.set_label_position("top")
    cb.ax.tick_params(labelsize=7)

OUT.parent.mkdir(exist_ok=True)
fig.savefig(OUT, dpi=300, bbox_inches="tight")
print(f"Saved {OUT}")

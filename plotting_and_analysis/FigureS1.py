from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
import xarray as xr

# Paths relative to the repository root
REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "discover_data" / "c90" / "c90_control" / "holding" / "CFv2_ctrl_c90.gcc_kpp.20180930_2130z.nc4"

ds = xr.open_dataset(DATA)
cos_sza = ds["Met_SUNCOSmid"].isel(time=0)
col_steps = ds["KppTotSteps"].isel(time=0).sum("lev")  # sum over model levels in each column

# cos(SZA) of the grid cell to the east (longitude wraps around at the dateline)
east = cos_sza.roll(lon=-1, roll_coords=False)
rising = (east > cos_sza).values   # ties (the two pole rows, where every lon is the same point) go in neither
setting = (east < cos_sza).values
night = (cos_sza < 0).values

x, y = cos_sza.values, col_steps.values
max_count = 100 * np.ceil(float(col_steps.max()) / 100)

# Twilight band edges, colored by their value on Figure 1a's colorbar (magma, -1 to 1)
sza_cmap = plt.get_cmap("magma")
band = [(98, "--"), (82, ":")]
band_cos = [np.cos(np.deg2rad(sza)) for sza, _ in band]
band_colors = [sza_cmap((c + 1) / 2) for c in band_cos]

# Shared color scale so the two panels are directly comparable
hex_kw = dict(gridsize=100, extent=(-1, 1, 0, max_count), mincnt=1, cmap="viridis",
              norm=LogNorm(vmin=1, vmax=600))

# Each panel is the same size as Figure 1c (4.25 x 2.34 in); (a) stacked above (b), shared colorbar below
ax_w, ax_h = 4.253, 2.341  # inches
left, right, top, gap, xlab, cb_h, cb_lab = 0.75, 0.3, 0.3, 0.3, 0.55, 0.12, 0.45
fig_w = left + ax_w + right
fig_h = top + 2 * ax_h + gap + xlab + cb_h + cb_lab
fig = plt.figure(figsize=(fig_w, fig_h))
y_b = cb_lab + cb_h + xlab  # bottom of (b), in inches
axs = [fig.add_axes([left / fig_w, (y_b + ax_h + gap) / fig_h, ax_w / fig_w, ax_h / fig_h])]
axs.append(fig.add_axes([left / fig_w, y_b / fig_h, ax_w / fig_w, ax_h / fig_h], sharex=axs[0]))
axs[0].tick_params(labelbottom=False)
cax = fig.add_axes([left / fig_w, cb_lab / fig_h, ax_w / fig_w, cb_h / fig_h])
panels = [(axs[0], rising, "Sunrise"), (axs[1], setting, "Sunset")]
for (ax, mask, title), letter in zip(panels, "ab"):
    # lightly shade the twilight zone in magma's color at cos(90°) = 0
    ax.axvspan(band_cos[0], band_cos[1], color=sza_cmap(0.5), alpha=0.15, lw=0, zorder=0)
    hb = ax.hexbin(x[mask], y[mask], **hex_kw)
    for (sza, ls), c, color in zip(band, band_cos, band_colors):
        ax.axvline(c, color=color, linestyle=ls, linewidth=1.5, label=f"cos({sza}°)")
    ax.set_xlim(-1, 1)
    ax.set_ylim(0, max_count)
    ax.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    ax.set_ylabel("Column KPP internal steps")
    ax.text(0, 1.02, f"({letter}) {title}", transform=ax.transAxes, ha="left", va="bottom")
axs[1].set_xlabel("Cosine of solar zenith angle")
axs[0].legend(loc="upper right", frameon=False)


def time_arrow(ax, x_start, x_end, label):
    """Arrow along the x-axis in the direction time moves, with a label above it."""
    y_arrow = 0.55 * max_count
    ax.annotate("", xy=(x_end, y_arrow), xytext=(x_start, y_arrow),
                arrowprops=dict(arrowstyle="->", color="black", lw=1.2))
    ax.text((x_start + x_end) / 2, y_arrow + 0.03 * max_count, label, ha="center", va="bottom", fontsize=10)


# Sunrise: cos(SZA) increases with time (left to right); before sunrise is cos < 0, after is cos > 0
time_arrow(axs[0], -0.9, -0.12, "before sunrise")
time_arrow(axs[0], 0.12, 0.9, "after sunrise")
# Sunset: cos(SZA) decreases with time (right to left); before sunset is cos > 0, after is cos < 0
time_arrow(axs[1], 0.9, 0.12, "before sunset")
time_arrow(axs[1], -0.2, -0.9, "after sunset")

fig.colorbar(hb, cax=cax, orientation="horizontal", label="Number of grid columns")

plt.savefig(REPO / "figs" / "FigureS1.pdf")

plt.show()

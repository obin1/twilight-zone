"""
Figure 1: cosine of solar zenith angle (a) and column-summed KPP internal steps (b)
at a snapshot of a GEOS-CF (CFv2, c90) control simulation, and (c) the density of
grid columns in (cos SZA, column steps) space for the same snapshot, and (d) total
KPP internal steps per CPU.

Data: discover_data/c90/c90_control/holding/CFv2_ctrl_c90.gcc_kpp.<YYYYMMDD_HHMM>z.nc4
Output: figs/Figure1.pdf
"""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
import cartopy.crs as ccrs
import xarray as xr
from cmcrameri import cm as cmc

# Paths relative to the repository root
REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "discover_data" / "c90" / "c90_control" / "holding" / "CFv2_ctrl_c90.gcc_kpp.20180930_2130z.nc4"
OUT = REPO / "figs" / "Figure1.pdf"

ds = xr.open_dataset(DATA)
cos_sza = ds["Met_SUNCOSmid"].isel(time=0)
col_steps = ds["KppTotSteps"].isel(time=0).sum("lev")  # sum over model levels in each column
cpu_steps = ds["KppCPUSteps"].isel(time=0).sum("lev")  # stored on a single level; sum just extracts it
timestamp = np.datetime_as_string(ds["time"].values[0], unit="m").replace("T", " ")


def map_panel(ax, field, cmap, vmin, vmax, label, ticks=None):
    mesh = ax.pcolormesh(ds["lon"], ds["lat"], field, cmap=cmap, vmin=vmin, vmax=vmax,
                         shading="nearest", transform=ccrs.PlateCarree(), rasterized=True)
    ax.coastlines(linewidth=0.6)
    ax.set_global()
    cax = ax.inset_axes([0, -0.13, 1, 0.07])  # colorbar directly below, same width as the map
    plt.colorbar(mesh, cax=cax, orientation="horizontal", label=label, ticks=ticks)


fig = plt.figure(figsize=(10, 6.2))
gs = fig.add_gridspec(2, 2, left=0.05, right=0.98, top=0.93, bottom=0.1, hspace=0.42, wspace=0.15)
proj = ccrs.PlateCarree()
ax_a = fig.add_subplot(gs[0, 0], projection=proj)
ax_b = fig.add_subplot(gs[0, 1], projection=proj)
ax_c = fig.add_subplot(gs[1, 0])
ax_d = fig.add_subplot(gs[1, 1], projection=proj)

# (a) cosine of solar zenith angle
sza_cmap = plt.get_cmap("magma")
map_panel(ax_a, cos_sza, sza_cmap, -1.0, 1.0, "Cosine of solar zenith angle",
          ticks=[-1.0, -0.5, 0.0, 0.5, 1.0])

# (b) column KPP internal steps
max_count = 100 * np.ceil(float(col_steps.max()) / 100)
map_panel(ax_b, col_steps, "cividis", 0, max_count, "Column KPP total internal steps")

# (c) column steps vs cosine of SZA, colored by number of grid columns
hb = ax_c.hexbin(cos_sza.values.ravel(), col_steps.values.ravel(), gridsize=100,
                 extent=(-1, 1, 0, max_count), norm=LogNorm(), mincnt=1, cmap="viridis")
# Twilight band edges, colored by their value on (a)'s colorbar (which spans -1 to 1)
band = [(98, "--"), (82, ":")]  # (SZA in degrees, line style), in increasing cos(SZA)
band_cos = [np.cos(np.deg2rad(sza)) for sza, _ in band]
band_colors = [sza_cmap((c + 1) / 2) for c in band_cos]
# lightly shade the twilight zone in (c), in magma's color at cos(90°) = 0
ax_c.axvspan(band_cos[0], band_cos[1], color=sza_cmap(0.5), alpha=0.15, lw=0, zorder=0)

# KPP internal steps inside vs. outside the twilight zone (cos(98°) < cos(SZA) < cos(82°))
in_twilight = (cos_sza > band_cos[0]) & (cos_sza < band_cos[1])
steps_total = float(col_steps.sum())
steps_twilight = float(col_steps.where(in_twilight).sum())
steps_outside = steps_total - steps_twilight
cols_twilight = int(in_twilight.sum())
print(f"Twilight zone: {steps_twilight:,.0f} steps ({100 * steps_twilight / steps_total:.1f}%) "
      f"in {cols_twilight:,} of {in_twilight.size:,} columns ({100 * cols_twilight / in_twilight.size:.1f}%)")
print(f"Outside:       {steps_outside:,.0f} steps ({100 * steps_outside / steps_total:.1f}%) "
      f"in {in_twilight.size - cols_twilight:,} columns ({100 * (1 - cols_twilight / in_twilight.size):.1f}%)")
for (sza, ls), c, color in zip(band, band_cos, band_colors):
    ax_c.axvline(c, color=color, linestyle=ls, linewidth=1.5, label=f"cos({sza}°)")
ax_c.set_xlim(-1, 1)
ax_c.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])
ax_c.set_ylim(0, max_count)
ax_c.set_xlabel("Cosine of solar zenith angle")
ax_c.set_ylabel("Column KPP internal steps")
ax_c.legend(loc="upper left", frameon=False)

# (d) total KPP internal steps per CPU
max_cpu = 1000 * np.ceil(float(cpu_steps.max()) / 1000)
map_panel(ax_d, cpu_steps, cmc.batlow, 0, max_cpu, "KPP total internal steps per CPU")
band_contours = ax_d.contour(ds["lon"], ds["lat"], cos_sza, levels=band_cos, colors=band_colors,
             linestyles=[ls for _, ls in band], linewidths=1.5, transform=ccrs.PlateCarree())
# Label each curve over Antarctica, just above its southernmost point
for (sza, _), color, segs in zip(band, band_colors, band_contours.allsegs):
    pts = np.vstack([np.asarray(seg).reshape(-1, 2) for seg in segs])  # (lon, lat) points on this curve
    lon_min, lat_min = pts[np.argmin(pts[:, 1])]
    ax_d.text(lon_min, lat_min + 2, f"cos({sza}°)", color=color, fontsize=7, ha="center", va="bottom",
              transform=ccrs.PlateCarree(),
              bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1))

for ax, letter in zip([ax_a, ax_b, ax_c, ax_d], "abcd"):
    ax.text(0, 1.02, f"({letter})", transform=ax.transAxes, ha="left", va="bottom")

# Match (c)'s x-extent to the map in (a); its top lines up with the map in (d) and its x-axis label
# with (d)'s colorbar label. Small colorbar inside the empty upper right of (c).
fig.canvas.draw()  # resolve cartopy's fixed-aspect axes positions
pos_a, pos_d = ax_a.get_position(), ax_d.get_position()
cb_y0 = pos_d.y0 - 0.13 * pos_d.height  # bottom of the map colorbars
c_bottom = cb_y0 + 0.01  # tick labels and x-axis label of (c) fill the space beside (d)'s colorbar
ax_c.set_position([pos_a.x0, c_bottom, pos_a.width, pos_d.y1 - c_bottom])
cax_c = ax_c.inset_axes([0.64, 0.76, 0.33, 0.05])
cbar_c = plt.colorbar(hb, cax=cax_c, orientation="horizontal")
cbar_c.set_label("Number of grid columns", fontsize=8, labelpad=2)
cbar_c.ax.tick_params(labelsize=8)
cbar_c.ax.xaxis.set_label_position("top")

# fig.suptitle(f"GEOS-CF c90, {timestamp} UTC", y=0.99)
OUT.parent.mkdir(exist_ok=True)
fig.savefig(OUT, dpi=300, bbox_inches="tight")
print(f"Saved {OUT}")

# make figure S1: where the terminator is approaching vs when it's leaving
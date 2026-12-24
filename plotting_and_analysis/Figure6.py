import textwrap
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import xarray as xr
from cmcrameri import cm as cmc

# Paths relative to the repository root
REPO = Path(__file__).resolve().parents[1]
C90 = REPO / "discover_data" / "c90"
FILE = "CFv2_ctrl_c90.gcc_kpp.20181005_2100z.nc4"

ds_control = xr.open_dataset(C90 / "c90_control" / "holding" / FILE)
ds_twilight = xr.open_dataset(C90 / "c90_twilight" / "holding" / FILE)

# variable: (label, unit, scale from file units); 1 DU = 2.687e16 molec cm-2 and columns are in 1e15 molec cm-2
units = {"TotCol_O3": ("Column O$_3$", "Dobson Units", 1e15 / 2.687e16),
         "TotCol_NO2": ("Column NO$_2$", "10$^{15}$ molec cm$^{-2}$", 1),
         "KppCPUSteps": ("CPU  steps", "", 1)}

fig, axs = plt.subplots(len(units), 3, figsize=(15, 2.4 * len(units)),
                        subplot_kw={"projection": ccrs.PlateCarree()}, constrained_layout=True)
fig.get_layout_engine().set(h_pad=0.02, hspace=0.0)  # pull the rows closer together

for i, (var, (label, unit, scale)) in enumerate(units.items()):
    strict = ds_control[var].isel(time=0) * scale
    relaxed = ds_twilight[var].isel(time=0) * scale
    if "lev" in strict.dims:  # KppCPUSteps is stored on a single level; the sum extracts it
        strict, relaxed = strict.sum("lev"), relaxed.sum("lev")
    rel_diff = (relaxed - strict) / strict * 100

    # strict and relaxed share one color scale spanning the full range of both
    vmin = float(min(strict.min(), relaxed.min()))
    vmax = float(max(strict.max(), relaxed.max()))
    for j, field in enumerate([strict, relaxed]):
        mesh = axs[i, j].pcolormesh(field["lon"], field["lat"], field, cmap=cmc.batlow, vmin=vmin, vmax=vmax,
                                    shading="nearest", transform=ccrs.PlateCarree(), rasterized=True)
    cbar = plt.colorbar(mesh, ax=axs[i, 0:2], shrink=0.9)  # one colorbar for both
    cbar.set_label(unit, fontsize=14)  # the variable name is the row label
    cbar.ax.tick_params(labelsize=12)

    # relative difference on a symmetric scale spanning the largest difference
    lim = float(np.nanmax(np.abs(rel_diff)))
    abs_diff = np.abs(relaxed - strict)
    print(f"{var}: max |difference| = {float(abs_diff.max()):.3g} {unit}, "
          f"99th percentile = {float(np.nanpercentile(abs_diff, 99)):.3g} {unit}")
    print(f"{var}: max |relative difference| = {lim:.3g}%, "
          f"99th percentile = {np.nanpercentile(np.abs(rel_diff), 99):.3g}%")
    mesh = axs[i, 2].pcolormesh(rel_diff["lon"], rel_diff["lat"], rel_diff, cmap="seismic", vmin=-lim, vmax=lim,
                                shading="nearest", transform=ccrs.PlateCarree(), rasterized=True)
    cbar = plt.colorbar(mesh, ax=axs[i, 2], shrink=0.9)
    cbar.set_label("Relative difference [%]", fontsize=12)
    cbar.ax.tick_params(labelsize=12)

for ax in axs.flat:
    ax.coastlines(linewidth=0.5)
    ax.set_global()

# column labels
axs[0, 0].set_title("Strict tolerances", fontsize=18)
axs[0, 1].set_title("Relaxed twilight tolerances", fontsize=18)
axs[0, 2].set_title("(Relaxed − strict) / strict", fontsize=18)

# row labels: variable name to the left of each row
for i, (label, _, _) in enumerate(units.values()):
    axs[i, 0].text(-0.04, 0.5, textwrap.fill(label, 14), transform=axs[i, 0].transAxes, rotation=90,
                   ha="right", va="center", fontsize=16)
fig.suptitle(f"GEOS-CF c90, {str(ds_control.time.values[0])[:16]} UTC")
plt.savefig(REPO / "figs/Figure6.pdf")

plt.show()
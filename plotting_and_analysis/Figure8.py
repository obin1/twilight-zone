from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import xarray as xr
from cmcrameri import cm as cmc

# Paths relative to the repository root
REPO = Path(__file__).resolve().parents[1]
C360 = REPO / "discover_data" / "c360"
CHM = "chm_inst_1hr_glo_L1440x721_v72.20240908_2100z.nc4"  # instantaneous species on model levels
XGC = "xgc_tavg_1hr_glo_L1440x721_slv.20240908_2030z.nc4"  # 1-hour average (20-21z) column diagnostics

# columns from xgc, plus surface O3 (lev 72) from chm
ds_control = xr.open_dataset(C360 / "aist_c360_control" / "holding" / f"aist_c360_control.{XGC}").isel(time=0)
ds_twilight = xr.open_dataset(C360 / "aist_c360_twilight" / "holding" / f"aist_c360_twilight.{XGC}").isel(time=0)
chm_control = xr.open_dataset(C360 / "aist_c360_control" / "holding" / f"aist_c360_control.{CHM}").isel(time=0, lev=-1)
chm_twilight = xr.open_dataset(C360 / "aist_c360_twilight" / "holding" / f"aist_c360_twilight.{CHM}").isel(time=0, lev=-1)
ds_control["O3"] = chm_control["O3"].drop_vars(["time", "lev"])
ds_twilight["O3"] = chm_twilight["O3"].drop_vars(["time", "lev"])

# variable: (label, unit, scale from file units); O3 is in mol/mol, columns are in 1e15 molec cm-2
units = {"O3": ("Surface O$_3$", "ppb", 1e9),
         "TropCol_NO2": ("Trop. column NO$_2$", "10$^{15}$ molec cm$^{-2}$", 1),
         "TropCol_HCHO": ("Trop. column HCHO", "10$^{15}$ molec cm$^{-2}$", 1),
        #  "TropCol_ISOP": ("Trop. column isoprene", "10$^{15}$ molec cm$^{-2}$", 1),
         "TotCol_BrO": ("Total column BrO", "10$^{13}$ molec cm$^{-2}$", 1e2)}

fig, axs = plt.subplots(len(units), 3, figsize=(15, 2.4 * len(units)),
                        subplot_kw={"projection": ccrs.PlateCarree()}, constrained_layout=True)
fig.get_layout_engine().set(h_pad=0.02, hspace=0.0)  # pull the rows closer together

for i, (var, (label, unit, scale)) in enumerate(units.items()):
    strict = ds_control[var] * scale
    relaxed = ds_twilight[var] * scale
    rel_diff = (relaxed - strict) / strict * 100

    # strict and relaxed share one color scale, bounded by the 1st and 99th percentiles of both
    vmin, vmax = np.nanpercentile(np.concatenate([strict.values.ravel(), relaxed.values.ravel()]), [1, 99])
    for j, field in enumerate([strict, relaxed]):
        mesh = axs[i, j].pcolormesh(field["lon"], field["lat"], field, cmap=cmc.batlow, vmin=vmin, vmax=vmax,
                                    shading="nearest", transform=ccrs.PlateCarree(), rasterized=True)
    cbar = plt.colorbar(mesh, ax=axs[i, 0:2], shrink=0.9, extend="both")  # one colorbar for both
    cbar.set_label(unit, fontsize=14)  # the variable name is the row label
    cbar.ax.tick_params(labelsize=12)

    # relative difference on a symmetric scale bounded by the 99th percentile of |relative difference|
    lim = float(np.nanpercentile(np.abs(rel_diff), 99))
    abs_diff = np.abs(relaxed - strict)
    print(f"{var}: max |difference| = {float(abs_diff.max()):.3g} {unit}, "
          f"99th percentile = {float(np.nanpercentile(abs_diff, 99)):.3g} {unit}")
    print(f"{var}: max |relative difference| = {float(np.nanmax(np.abs(rel_diff))):.3g}%, "
          f"99th percentile = {lim:.3g}%")
    mesh = axs[i, 2].pcolormesh(rel_diff["lon"], rel_diff["lat"], rel_diff, cmap="seismic", vmin=-lim, vmax=lim,
                                shading="nearest", transform=ccrs.PlateCarree(), rasterized=True)
    cbar = plt.colorbar(mesh, ax=axs[i, 2], shrink=0.9, extend="both")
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
    axs[i, 0].text(-0.04, 0.5, label, transform=axs[i, 0].transAxes, rotation=90,
                   ha="right", va="center", fontsize=14)
fig.suptitle(f"GEOS-CF c360, {str(chm_control.time.values)[:16]} UTC")
plt.savefig(REPO / "figs/Figure8.pdf", bbox_inches="tight")  # keep the row labels in the PDF

plt.show()

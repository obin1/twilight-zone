import re
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.path as mpath
import cartopy.crs as ccrs
import xarray as xr
from cmcrameri import cm as cmc

# Paths relative to the repository root
REPO = Path(__file__).resolve().parents[1]
C360 = REPO / "discover_data" / "c360"
FILES = {
    "chm": "chm_inst_1hr_glo_L1440x721_v72.20240908_2100z.nc4",
    "mls": "mls_inst_1hr_glo_L1440x721_p28.20240908_2100z.nc4",
    "xgc": "xgc_tavg_1hr_glo_L1440x721_slv.20240908_2030z.nc4",
}

# ds_control = xr.open_dataset(C360 / "aist_c360_control" / "holding" / f"aist_c360_control.{FILES['chm']}")
# ds_twilight = xr.open_dataset(C360 / "aist_c360_twilight" / "holding" / f"aist_c360_twilight.{FILES['chm']}")
ds_control = xr.open_dataset(C360 / "aist_c360_control" / "holding" / f"aist_c360_control.{FILES['mls']}")
ds_twilight = xr.open_dataset(C360 / "aist_c360_twilight" / "holding" / f"aist_c360_twilight.{FILES['mls']}")


units = {"O3": ("ppm", 1e6), # "NOy": ("ppb", 1e9),
         "Cly": ("ppb", 1e9), "Bry": ("ppt", 1e12),
         "IO": ("ppt", 1e12)}  # species: (unit, scale from mol/mol)
pressure = 46.4  # hPa, one of the mls pressure levels


def label(species):
    """Species name with subscripts: digits (O3 -> O$_3$) and the family suffix y (Cly -> Cl$_y$)."""
    name = re.sub(r"(\d+)", r"$_{\1}$", species)
    return name[:-1] + "$_y$" if name.endswith("y") else name

lat_max = -45  # northern edge of the Antarctic view

fig, axs = plt.subplots(len(units), 3, figsize=(12, 3.3 * len(units)),
                        subplot_kw={"projection": ccrs.SouthPolarStereo()}, constrained_layout=True)
fig.get_layout_engine().set(h_pad=0.02, hspace=0.0)  # pull the rows closer together

for i, (species, (unit, scale)) in enumerate(units.items()):
    strict = ds_control[species].isel(time=0).sel(lev=pressure, method="nearest").sel(lat=slice(-90, lat_max)) * scale
    relaxed = ds_twilight[species].isel(time=0).sel(lev=pressure, method="nearest").sel(lat=slice(-90, lat_max)) * scale
    rel_diff = (relaxed - strict) / strict * 100

    # strict and relaxed share one color scale
    # vmin, vmax = np.nanpercentile(strict, [1, 99])
    vmin = float(min(strict.min(), relaxed.min()))
    vmax = float(max(strict.max(), relaxed.max()))
    for j, field in enumerate([strict, relaxed]):
        mesh = axs[i, j].pcolormesh(field["lon"], field["lat"], field, cmap=cmc.batlow, vmin=vmin, vmax=vmax,
                                    shading="nearest", transform=ccrs.PlateCarree(), rasterized=True)
    cbar = plt.colorbar(mesh, ax=axs[i, 0:2], shrink=0.75)  # one colorbar for both
    cbar.set_label(f"{label(species)} [{unit}]", fontsize=16)
    cbar.ax.tick_params(labelsize=12)

    # relative difference on a symmetric scale spanning the largest difference
    lim = float(np.nanmax(np.abs(rel_diff)))  # full range, no clipping
    print(f"{species}: max |relative difference| = {lim:.3g}%, "
          f"99th percentile = {np.nanpercentile(np.abs(rel_diff), 99):.3g}%")
    mesh = axs[i, 2].pcolormesh(rel_diff["lon"], rel_diff["lat"], rel_diff, cmap="seismic", vmin=-lim, vmax=lim,
                                shading="nearest", transform=ccrs.PlateCarree(), rasterized=True)
    cbar = plt.colorbar(mesh, ax=axs[i, 2], shrink=0.75)
    cbar.set_label("Relative difference [%]", fontsize=16)
    cbar.ax.tick_params(labelsize=12)

# circular map boundary around the South Pole
theta = np.linspace(0, 2 * np.pi, 100)
circle = mpath.Path(np.vstack([np.sin(theta), np.cos(theta)]).T * 0.5 + 0.5)
for ax in axs.flat:
    ax.set_extent([-180, 180, -90, lat_max], crs=ccrs.PlateCarree())
    ax.set_boundary(circle, transform=ax.transAxes)
    ax.coastlines(linewidth=0.5)

# column labels
axs[0, 0].set_title("Strict tolerances", fontsize=18)
axs[0, 1].set_title("Relaxed twilight tolerances", fontsize=18)
axs[0, 2].set_title("(Relaxed − strict) / strict", fontsize=18)

# row labels: species name to the left of each row
for i, species in enumerate(units):
    axs[i, 0].text(-0.08, 0.5, label(species), transform=axs[i, 0].transAxes, rotation=90,
                   ha="right", va="center", fontsize=18)
fig.suptitle(f"{float(strict['lev']):.1f} hPa, south of {abs(lat_max)}°S, "
             f"{str(ds_control.time.values[0])[:16]} UTC")
plt.savefig(REPO / "figs/Figure7.pdf")

plt.show()



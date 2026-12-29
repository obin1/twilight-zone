from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

# Paths relative to the repository root
REPO = Path(__file__).resolve().parents[1]
TS = REPO / "discover_data" / "c360_4month_timeseries"

# List of files, ordered from high pressure (bottom) to low pressure (top)
# filelist = [
#     # TS / "daily_mean_relative_difference.202409_202412.001hPa.csv",
#     # TS / "daily_mean_relative_difference.202409_202412.010hPa.csv",
#     # TS / "daily_mean_relative_difference.202409_202412.050hPa.csv",
#     TS / "daily_mean_relative_difference.202409_202412.100hPa.csv",
#     TS / "daily_mean_relative_difference.202409_202412.500hPa.csv",
#     # TS / "daily_mean_relative_difference.202409_202412.750hPa.csv",
#     TS / "daily_mean_relative_difference.202409_202412.950hPa.csv"
# ]

# make a pressure dict for pressure label to filename mapping
pressure_dict = {
    "1 hPa": TS / "daily_mean_relative_difference.202409_202412.001hPa.csv",
    "10 hPa": TS / "daily_mean_relative_difference.202409_202412.010hPa.csv",
    "50 hPa": TS / "daily_mean_relative_difference.202409_202412.050hPa.csv",
    # "100 hPa": TS / "daily_mean_relative_difference.202409_202412.100hPa.csv",
    "500 hPa": TS / "daily_mean_relative_difference.202409_202412.500hPa.csv",
    # "750 hPa": TS / "daily_mean_relative_difference.202409_202412.750hPa.csv",
    "950 hPa": TS / "daily_mean_relative_difference.202409_202412.950hPa.csv"
}

concentration_cols = ["O3", "Iy", "IO", "Bry", "BrO", "NOy", "NOx"]
markers = ["o", "s", "^", "v", "D", "P", "X"]  # one marker per species
# one color per species (tab:blue is kept free for the speedup axis)
colors = ["darkgreen", "tab:red", "tab:orange", "indigo", "mediumpurple", "tab:brown", "tan"]

fig, axes = plt.subplots(nrows=len(pressure_dict), ncols=1, figsize=(12, 3*len(pressure_dict)), sharex=True)

for i, (label, fname) in enumerate(pressure_dict.items()):
    df = pd.read_csv(fname, parse_dates=["datetime"])
    ax1 = axes[i]
    for col, marker, color in zip(concentration_cols, markers, colors):
        ax1.plot(df["datetime"], df[col], label=col, color=color, marker=marker, markersize=4, markevery=7)  # a marker every 7 days
    # ax1.set_ylabel(f"{label}\nMean Conc Diff (%)", fontsize=15)
    ax1.set_ylabel(f"{label}", fontsize=15)
    # superlabel for 
    # Twin axis for KppTime
    ax2 = ax1.twinx()
    ax2.plot(df["datetime"], df["KppTime"], color="tab:blue", linestyle="--", label="Speedup")
    ax2.set_ylabel("KPP time speedup (%)", color="tab:blue", fontsize=15)
    # axis label, ticks and spine match the line color
    ax2.tick_params(axis="y", colors="tab:blue")
    ax2.spines["right"].set_color("tab:blue")
    ax2.set_ylim(bottom=0)
    # Only add legend to the top subplot; combine the species lines and the KppTime line
    if i == 0:
        handles1, labels1 = ax1.get_legend_handles_labels()
        handles2, labels2 = ax2.get_legend_handles_labels()
        # inside the 1 hPa panel, in the empty space on the left
        ax2.legend(handles1 + handles2, labels1 + labels2, loc="center left", ncol=2)

axes[-1].set_xlabel("Date", fontsize=20)
# fig.suptitle("Daily Mean Relative Difference also KppTime", y=1.02)
# add super ylabel for concentration on the left side, padded to not overlap with sublabels
fig.text(-0.01, 0.55, 'Mean Concentration Difference (%)', 
         va='center', rotation='vertical', fontsize=20,
            )

fig.tight_layout()
plt.savefig(REPO / "figs" / "Figure9.pdf", bbox_inches="tight")
plt.show()
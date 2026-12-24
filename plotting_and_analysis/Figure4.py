import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

csv_fp = '../kpp_standalone_data/standalone_output/experiment4_results.csv'
df = pd.read_csv(csv_fp)

x = df['RELAXED_RTOL_VALUE'].values*100 # convert to percentage
y1 = df['RelaxedTotSteps'].values
y2 = df['Overall_RRMS'].values*100  # now in percentage

fig, ax1 = plt.subplots(figsize=(8,5))
color1 = 'tab:blue'
ax1.set_xlabel('RTOL Relative Tolerance (%)', fontsize=16, labelpad=-10)
ax1.set_ylabel('Total Integrator Steps', color=color1, fontsize=16)
ax1.plot(x, y1, color=color1, marker='o', label='Total Integrator Steps')
# set ylims to be between 0 and 1.1 times the max of y1
ax1.set_ylim(0, 1.1*np.max(y1))
ax1.tick_params(axis='y', labelcolor=color1, labelsize=13)
# ax1.set_xscale('log')
ax1.tick_params(axis='x', which='both', 
                top=True, rotation=45)
ax1.set_xticks(x)
# move first x tick label left a bit
labels = ax1.get_xticklabels()
for i in range(len(labels)):
    labels[i].set_y(-0.01)
    if i>3:
        # make label size larger 
        labels[i].set_fontsize(12)
labels[0].set_y(+0.03)
labels[1].set_y(-0.01)
labels[2].set_y(-0.02)
labels[3].set_y(-0.03)
labels[4].set_y(-0.02)
labels[0] = "0.2    "
labels[1] = "     0.5"
labels[2] = "         2.0"
labels[3] = "         5.0"


ax1.set_xticklabels(labels)

# set dashed black lines at x= 0.5 and y=y1[1]
ax1.axvline(x=0.5, color='black', linestyle='--',linewidth=0.7)
ax1.axhline(y=y1[1], color='tab:blue', linestyle='--',linewidth=0.7)

# add text box at (0.6, y1[1]+5000) with arrow pointing to (0.5, y1[1])
ax1.annotate('Default RTOL = 0.5%\nTotal Steps = {}'.format(y1[1]), xy=(0.5, y1[1]), xytext=(3.0, y1[1]+11000),
            arrowprops=dict(facecolor='black', arrowstyle='->'),
            fontsize=12, color='black',
            bbox=dict(boxstyle="round,pad=0.3", edgecolor='black', facecolor='white', alpha=0.8)    
            )

# add a similar text box to the chosen RTOL of 20.0%, with two arrows pointing from its corner (20.0, y1[6]) and (20.0, y2[6])
ax1.annotate('Chosen RTOL = 20.0%\nTotal Steps = {}'.format(y1[6], y2[6]), 
            xy=(20.0, y1[6]), xytext=(17.0, y1[6]-12000),
            arrowprops=dict(facecolor='black', arrowstyle='->'),
            fontsize=12, color='black',
            bbox=dict(boxstyle="round,pad=0.3", edgecolor='black', facecolor='white', alpha=0.8)    
            )

            


# set x axis to log scale
ax2 = ax1.twinx()
color2 = 'tab:red'
ax2.set_ylabel('Relative RMSE (%)', color=color2, fontsize=16)
ax2.plot(x, y2, color=color2, marker='s', label='Relative RMSE (%)')
ax2.tick_params(axis='y', labelcolor=color2, labelsize=13)
# set yticks font size



fig.tight_layout()
# plt.show()
plt.savefig('../figs/Figure4.pdf')



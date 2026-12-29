# originally GlobalMap.py

import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.patheffects as PathEffects
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import contextily as ctx
import os
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]
import ChemicalCase




# Create a figure and axis
fig = plt.figure(figsize=(10, 6))
ax = fig.add_subplot(1, 1, 1, projection=ccrs.PlateCarree())
ax.set_frame_on(False)

# Set the extent to the whole world
ax.set_global()

# Add satellite imagery
# ax.stock_img()
ctx.add_basemap(ax,source=ctx.providers.Esri.WorldImagery,crs=ccrs.PlateCarree(),attribution=False)

# Plot approximate c90 and c360 locations?
plot_c90 = True
plot_c360 = False

# Add the 16 location names
loc_names = ['Atlantic Ocean', 'Indian Ocean', 'Pacific Ocean', 'Graciosa', 'Kennaook', 
             'El Djouf', 'Amazon', 'Borneo', 'Congo', 'Ozarks', 
             'Beijing', 'Kinshasa', 'Los Angeles', 'Paris', 
             'Utqiagvik', 'McMurdo']
# loc_names oceans only
# loc_names = ['Atlantic Ocean', 'Indian Ocean', 'Pacific Ocean', 'Graciosa', 'Kennaook']
# loc names oceans dust and rainforest
# loc_names = ['Atlantic Ocean', 'Indian Ocean', 'Pacific Ocean', 'Graciosa', 'Kennaook', 
#              'El Djouf', 'Amazon', 'Borneo', 'Congo', 'Ozarks']
# loc names all but the poles
# loc_names = ['Atlantic Ocean', 'Indian Ocean', 'Pacific Ocean', 'Graciosa', 'Kennaook',
#              'El Djouf', 'Amazon', 'Borneo', 'Congo', 'Ozarks',
#              'Beijing', 'Kinshasa', 'Los Angeles', 'Paris']


# Set location name fontsizes
loc_name_fontsize = [8]*len(loc_names)
# Set all oceans to a smaller font size of 6
loc_name_fontsize[0] = 6.5
if len(loc_name_fontsize) >= 3: loc_name_fontsize[1:3] = [7]*2
# set Los Angeles to a smaller font size
if len(loc_name_fontsize) >= 13: loc_name_fontsize[12] = 7.5

# Specify the offsets for the inset locations
inset_offsets_x = [0]*len(loc_names)
inset_offsets_y = [0]*len(loc_names)
# Move Los Angeles down and to the left (here's a map and a pen the place you pointed at)
if len(loc_name_fontsize) >= 13: 
    inset_offsets_x[12] = -0.20
    inset_offsets_y[12] = -0.10

# Move Pacific Ocean down and to the left
if len(loc_name_fontsize) >= 3: 
    inset_offsets_x[2] = -0.19
    inset_offsets_y[2] = -0.26

# Move the Amazon down and to the left
if len(loc_name_fontsize) >= 7: 
    inset_offsets_x[6] = -0.21
    inset_offsets_y[6] = -0.24

# Move Utqiagvik down and to the right
if len(loc_name_fontsize) >= 15: 
    inset_offsets_x[14] = 0.025
    inset_offsets_y[14] = -0.12

# Move McMurdo Station down and to the left
if len(loc_name_fontsize) >= 16: 
    inset_offsets_x[15] = -0.20
    inset_offsets_y[15] = -0.05

# Move Kennaook down and to the left
if len(loc_name_fontsize) >= 5: 
    inset_offsets_x[4] = -0.25
    inset_offsets_y[4] = -0.17

# Move Indian Ocean down and to the left
if len(loc_name_fontsize) >= 2: 
    inset_offsets_x[1] = -0.22
    inset_offsets_y[1] = -0.265

# Move Kinsasha down and to the left
if len(loc_name_fontsize) >= 12: 
    inset_offsets_x[11] = -0.17
    inset_offsets_y[11] = -0.27

# Move the Congo down and to the right
if len(loc_name_fontsize) >= 9: 
    inset_offsets_x[8] = 0.07
    inset_offsets_y[8] = -0.12

# Move El Djouf down and to the right slightly
if len(loc_name_fontsize) >= 6: 
    inset_offsets_x[5] = 0.02
    inset_offsets_y[5] = -0.07

# Move Atlantic Ocean down and to the left
if len(loc_name_fontsize) >= 1: 
    inset_offsets_x[0] = -0.07
    inset_offsets_y[0] = -0.25

# Move Beijing up and to the left
if len(loc_name_fontsize) >= 11: 
    inset_offsets_x[10] = -0.04
    inset_offsets_y[10] = 0.05

# Move Graciosa up and to the left
if len(loc_name_fontsize) >= 4: 
    inset_offsets_x[3] = -0.1
    inset_offsets_y[3] = 0.06

# Move Borneo to the right
if len(loc_name_fontsize) >= 8: 
    inset_offsets_x[7] = 0.01

# Move Paris slightly up and to the right
if len(loc_name_fontsize) >= 14: 
    inset_offsets_x[13] = 0.03
    inset_offsets_y[13] = 0.01

# Move Ozarks up slightly and to the left
if len(loc_name_fontsize) >= 10:
    inset_offsets_x[9] = -0.04
    inset_offsets_y[9] = 0.03



loc_colors = [[0.2154516905067, 0.295, 0.5078367867510504],  # Atlantic Ocean
              [0.2154516905067, 0.295, 0.5078367867510504],  # Indian Ocean
              [0.2154516905067, 0.295, 0.5078367867510504],  # Pacific Ocean
              [0.2154516905067, 0.295, 0.5078367867510504],  # Graciosa
              [0.2154516905067, 0.295, 0.5078367867510504],  # Kennaook
              [0.78, 0.51, 0.1892045842],  # El Djouf
              [0.12071162840208301, 0.4357915995132193, 0.2463679091477368],  # Amazon
              [0.12071162840208301, 0.4357915995132193, 0.2463679091477368],  # Borneo
              [0.12071162840208301, 0.4357915995132193, 0.2463679091477368],  # Congo
              [0.12071162840208301, 0.4357915995132193, 0.2463679091477368],  # Ozarks
              [0.7, 0.7, 0.65],  # Beijing
              [0.7, 0.7, 0.65],  # Kinshasa
              [0.7, 0.7, 0.65],  # Los Angeles
              [0.7, 0.7, 0.65],  # Paris
              [0.5184891135337089, 0.7194769933793438, 0.7518803726887796],  # Utqiagvik
              [0.5632111255041908, 0.758620966612444, 0.7764634182455044]]  # McMurdo Station
file_names_notwilight = [name.replace(" ","").replace("Station","").replace("Kennaook","CapeGrim")+"_L1_20180701_2100.txt" for name in loc_names]
file_names_twilight = [name.replace(" ","").replace("Station","").replace("Kennaook","CapeGrim")+"Twilight_L1_20180701_2100.txt" for name in loc_names]
file_names_combined = [None]*(len(file_names_notwilight)+len(file_names_twilight))
file_names_combined[::2] = file_names_notwilight
file_names_combined[1::2] = file_names_twilight

# Directory to search
samples_directory = str(REPO / 'kpp_standalone_data' / 'samples') + '/'

# Initialize an empty list for file names
file_names = []

# Make the actual list of file names
for file_name in file_names_combined:
    if os.path.isfile(os.path.join(samples_directory, file_name)):
        file_names.append(file_name)

# Initialize a list of ChemicalCase objects
cases_c90 = []
for sample in file_names:
    cases_c90.append(ChemicalCase.ChemicalCase(samples_directory + sample))

# Make a stand-in for the c360 cases using googled locations
class Location:
    def __init__(self, longitude, latitude):
        self.longitude = longitude
        self.latitude = latitude

cases_c360 = [
    Location(-42.0767, 35.7051),  # AtlanticOcean
    Location(87.2, -23.0),             # IndianOcean
    Location(-121.1251, 0.5169),       # PacificOcean
    Location(-28.0069, 39.0525),      # Graciosa
    Location(143.7813, -40.6495),     # Kennaook
    Location(-6.1243, 21.081),       # ElDjouf
    Location(-62.2159, -3.4653),      # Amazon
    # Location(114.0, 0.0),             # Borneo
    Location(113.0236, -0.4646),             # Borneo old
    Location(17.2140, 2.4633),       # Congo
    # Location(-91.259, 37.502),        # Ozarks
    Location(-91.7172, 37.3469),      # Ozarks
    # Location(116.4074, 39.9042),      # Beijing
    Location(116.4074+0.2, 39.9042),      # Beijing
    Location(15.3105, -4.3033),       # Kinshasa
    Location(-118.243, 34.0522),      # LosAngeles
    Location(2.3514, 48.8575),        # Paris
    Location(-156.7886, 71.2906),     # Utqiagvik
    # Location(166.667, -77.8500)      # McMurdo these are the right
    Location(167.5310, -77.3473)      # McMurdo this is wrong
]

# Plot the locations as a square encompassing 2 degrees
inset_side_degrees = 2
inset_side_plot = 0.2
for i in range(len(cases_c90)):
    # Calculate the lower left corner of the square
    # lower_left = [cases_c90[i].longitude - inset_side_degrees/2, cases_c90[i].latitude - inset_side_degrees/2]
    lower_left = [cases_c360[i].longitude - inset_side_degrees/2, 
                  cases_c360[i].latitude - inset_side_degrees/2]

    # Calculate the position and size of the inset
    # left = (cases_c90[i].longitude+180)/360 + inset_offsets_x[i]
    # bottom = (cases_c90[i].latitude+90)/180 + inset_offsets_y[i]
    left = (cases_c360[i].longitude+180)/360 + inset_offsets_x[i]
    bottom = (cases_c360[i].latitude+90)/180 + inset_offsets_y[i]

    # # Add the inset
    inset = ax.inset_axes([left, bottom, inset_side_plot, inset_side_plot], projection=ccrs.PlateCarree())



    # inset.set_extent([cases_c90[i].longitude-inset_side_degrees/2, cases_c90[i].longitude+inset_side_degrees/2, 
    #                   cases_c90[i].latitude-inset_side_degrees/2, cases_c90[i].latitude+inset_side_degrees/2])
    inset.set_extent([cases_c360[i].longitude-inset_side_degrees/2, cases_c360[i].longitude+inset_side_degrees/2, 
                      cases_c360[i].latitude-inset_side_degrees/2, cases_c360[i].latitude+inset_side_degrees/2])
    # Add the location name
    # Add the location name
    txt = inset.annotate(loc_names[i], xy=(0.02, 0.98), color=loc_colors[i],
                     horizontalalignment='left', verticalalignment='top',
                     fontsize=loc_name_fontsize[i], # fontweight='bold',
                     path_effects=[PathEffects.withStroke(linewidth=0.5, foreground='black')],
                     xycoords='axes fraction',
                     bbox=dict(facecolor='white', edgecolor='none', boxstyle='round,pad=0.1'))
                      
    # inset.add_feature(cfeature.COASTLINE)
    # inset.add_feature(cfeature.BORDERS)
    # inset.add_feature(cfeature.LAND)
    # inset.add_feature(cfeature.OCEAN)
    # inset.add_feature(cfeature.LAKES)
    # inset.add_feature(cfeature.RIVERS)
    # inset.add_feature(cfeature.STATES)
    # inset.add_feature(cartopy.feature.NaturalEarthFeature('cultural', 'admin_1_states_provinces_lines', '50m', edgecolor='lightgray', facecolor='none'))

    #ctx.add_basemap(inset,source=ctx.providers.Stamen.TonerLite,crs=dat.crs.to_string())
    # ctx.add_basemap(inset,source=ctx.providers.HikeBike.HillShading,crs=ccrs.PlateCarree,attribution=False)
    #ctx.add_basemap(inset,source=ctx.providers.CartoDB.Positron,crs=dat.crs.to_string())
    # ctx.add_basemap(inset,source=ctx.providers.OpenStreetMap.Mapnik,crs=ccrs.PlateCarree(),attribution=False)
    # ctx.add_basemap(inset,source=ctx.providers.Esri.WorldTerrain,crs=ccrs.PlateCarree(),attribution=False)
    ctx.add_basemap(inset,source=ctx.providers.Esri.WorldImagery,crs=ccrs.PlateCarree(),attribution=False)



    # Color the border of the inset
    for spine in inset.spines.values():
        spine.set_edgecolor(loc_colors[i])

    # Indicate the location of the inset on the main map
    ax.indicate_inset_zoom(inset, edgecolor=loc_colors[i],alpha=0.9)
    
    # add the approximate c90 square
    if plot_c90:
        c90_res = 1
        inset.add_patch(mpatches.Rectangle((cases_c90[i].longitude - c90_res / 2, 
                                            cases_c90[i].latitude - c90_res / 2), 
                                            c90_res, c90_res, edgecolor=loc_colors[i], 
                                            facecolor='none', linewidth=0.3, 
                                            transform=ccrs.PlateCarree()))
    # add the approximate c360 square
    if plot_c360:
        c360_res = 0.25
        inset.add_patch(mpatches.Rectangle((cases_c360[i].longitude - c360_res / 2, 
                                            cases_c360[i].latitude - c360_res / 2), 
                                            c360_res, c360_res, edgecolor='red', 
                                            facecolor=loc_colors[i], alpha=0.3,
                                            linewidth=1.0, 
                                            transform=ccrs.PlateCarree()))   
    # Add black borders around the inset on the main map
    patch = ax.add_patch(mpatches.Rectangle((lower_left[0]-0.3,lower_left[1]-0.3), inset_side_degrees + 0.6, inset_side_degrees + 0.6, edgecolor="black", 
                                   facecolor='none', linewidth=0.3, transform=ccrs.PlateCarree()))
    patch = ax.add_patch(mpatches.Rectangle((lower_left[0]+0.3,lower_left[1]+0.3), inset_side_degrees - 0.6, inset_side_degrees - 0.6, edgecolor="black", 
                                   facecolor='none', linewidth=0.3, transform=ccrs.PlateCarree()))




plt.draw() 



# plt.savefig('figs/GlobalMap_oceans.png', dpi=300, bbox_inches='tight')
# plt.savefig('figs/GlobalMap_oceans_dust_rainforest.png', dpi=300, bbox_inches='tight')
# plt.savefig('figs/GlobalMap_all.png', dpi=300, bbox_inches='tight')
plt.savefig(REPO / 'figs' / 'Figure2.pdf', dpi=300, bbox_inches='tight')
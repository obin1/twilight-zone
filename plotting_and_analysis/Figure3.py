#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Jul 26 13:59:32 2023

@author: psturm
"""

import numpy as np
import networkx as nx
import pandas as pd
from networkx.algorithms import bipartite
import random as rd
import matplotlib.pyplot as plt
from ChemicalCase import ChemicalCase



# df = pd.read_csv("GCv14_Edgelist.csv")
df = pd.read_csv("../kpp_standalone_data/gckpp_EdgeList.csv")


# Create DiGraph
B = nx.DiGraph()

# Add edges 
B.add_edges_from([(df["from"][i],df["to"][i]) for i in range(0,len(df["to"]))])

nodelist = np.array(B.nodes)
nodebool = np.full(len(nodelist), True)

for r in range(1,914):
    Rstring = 'R'+str(r)
    Rloc = np.where(nodelist == Rstring)[0][0]
    nodebool[Rloc] = False
    

nodelist[nodebool]

    
G = bipartite.projected_graph(B, nodelist[nodebool], multigraph=True)
nx.write_edgelist(G, "GC_unipartite_edgelist.csv",  delimiter=',', data=False, encoding='utf-8')

# Create subgraph(s) of stiff species
stiff_species = ["INO", "I2", "OIO", "I2O2", "I2O4", "Br", 
                 "I2O3", "IONO", "I", "OH", "CO2", "OClO", 
                 "Cl", "BrNO2", "H", "NO3", "NO", "HOBr", 
                 "IO", "HO2", "Br2", "BrSALA", "ICl", "MO2", 
                 "BrO", "ClOO", "HI", "Cl2O2", "R4N1", "IONO2"]
stiff_species_iodine = ["INO", "I2", "OIO", "I2O2", "I2O4", 
                        "I2O3", "IONO", "I", "IO", "HI", 
                        "ICl", "IONO2"]
stiff_species_chlorine = ["OClO", "Cl", "ICl", 
                          "ClOO", "Cl2O2"]
stiff_species_bromine = ["Br", "BrNO2", "HOBr",
                         "Br2", "BrSALA", "BrO"]
stiff_species_noOHHO2NO = stiff_species.copy()
stiff_species_noOHHO2NO.remove("OH")
stiff_species_noOHHO2NO.remove("HO2")
stiff_species_noOHHO2NO.remove("NO")
# stiff_species_noOHHO2NO.remove("CO2")
# stiff_species_noOHHO2NO.remove("MO2")
# stiff_species_noOHHO2NO.remove("R4N1")
stiff_subgraph = G.subgraph(stiff_species)
stiff_subgraph_noOHHO2NO = G.subgraph(stiff_species_noOHHO2NO)

# calculate conductance between iodine species and the rest of the graph
stiff_set_iodine = set(stiff_species_iodine)
nonstiff_set_iodine = set(G.nodes()) - stiff_set_iodine
nx.conductance(G,stiff_set_iodine,nonstiff_set_iodine)

# calculate conductance between chlorine species and the rest of the graph
stiff_set_chlorine = set(stiff_species_chlorine)
nonstiff_set_chlorine = set(G.nodes()) - stiff_set_chlorine
nx.conductance(G,stiff_set_chlorine,nonstiff_set_chlorine)

# calculate conductance between bromine species and the rest of the graph
stiff_set_bromine = set(stiff_species_bromine)
nonstiff_set_bromine = set(G.nodes()) - stiff_set_bromine
nx.conductance(G,stiff_set_bromine,nonstiff_set_bromine)

# make sets of stiff species and the complement in G
stiff_set = set(stiff_species)
stiff_set_noOHHO2NO = set(stiff_species_noOHHO2NO)
nonstiff_set = set(G.nodes()) - stiff_set
nonstiff_set_noOHHO2NO = set(G.nodes()) - stiff_set_noOHHO2NO
nx.conductance(G,stiff_set_noOHHO2NO,nonstiff_set_noOHHO2NO)

# make nodesize proportional to position in stiff_species list
node_sizes = []
for species in stiff_species:
    index = stiff_species.index(species)
    size = 350 + (len(stiff_species) - index) * 15  # larger index -> smaller size
    node_sizes.append(size)

# visualize subgraph with networkx
pos = nx.forceatlas2_layout(stiff_subgraph, strong_gravity=True,gravity=8.0,scaling_ratio=2.0, seed=42, max_iter=5000) # 34 nice too
# Adjust species positions slightly
# pos["BrO"] = (pos["BrO"][0], pos["BrO"][1]-0.1)
# pos["INO"] = (pos["INO"][0]-0.1, pos["INO"][1]-0.1)
# pos["Br"] = (pos["Br"][0]-0.1, pos["Br"][1])
# pos["CO2"] = (pos["CO2"][0]-0.03, pos["CO2"][1]-0.03)
# pos["IONO2"] = (pos["IONO2"][0]-0.05, pos["IONO2"][1]+0.03)
pos["OClO"] = (pos["OClO"][0]+1.5, pos["OClO"][1]+1.0)
pos["Br2"] = (pos["Br2"][0]-0, pos["Br2"][1]-1.0)
# # move HO2 down
# pos["HO2"] = (pos["HO2"][0], pos["HO2"][1]-0.2)
# node opacity lower but text full opacity
nx.draw(stiff_subgraph, with_labels=True, font_size=7, pos=pos,
                    nodelist=stiff_species,
                     node_size=node_sizes, node_color='tab:blue', 
                     arrows=True, edge_color='grey', width=0.2,
                        alpha=0.6, arrowsize=10,
                     connectionstyle='arc3,rad=0.2')
# draw just OH, NO, HO2 nodes grey
nx.draw_networkx_nodes(stiff_subgraph, pos, nodelist=["OH", "NO", "HO2"], 
                       node_color='lightgrey',
                          node_size=[node_sizes[stiff_species.index("OH")],
                                     node_sizes[stiff_species.index("NO")],
                                     node_sizes[stiff_species.index("HO2")]])
# draw labels with full opacity
nx.draw_networkx_labels(stiff_subgraph, pos, font_size=7, font_color='black')
# add text listing species names, with OH, NO, HO2 in grey, all others in blue
# make this a list on the left side numbered 1 to 30
# start on the upper left corner and move down
# find location of upper left corner
upper_left_x = min([pos[species][0] for species in stiff_species]) - 5.0
upper_left_y = max([pos[species][1] for species in stiff_species])

# find yspan of domain so we can space text accordingly
yspan = max([pos[species][1] for species in stiff_species]) - min([pos[species][1] for species in stiff_species])   + 1.0

for i, species in enumerate(stiff_species):
    if species in ["OH", "NO", "HO2"]:
        color = 'grey'
    else:
        color = 'tab:blue'
    plt.text(upper_left_x, upper_left_y - i*(yspan/len(stiff_species)), f"{i+1}. {species}", fontsize=10, color=color)




# Adjust left margin to a reasonable value (e.g., 0.15) and use bbox_inches='tight' to prevent text cutoff
plt.subplots_adjust(left=0.15)
plt.savefig("../figs/Figure3.pdf", bbox_inches='tight')

# plt.savefig("GC_stiff_subgraph.png", bbox_inches='tight', dpi=300)
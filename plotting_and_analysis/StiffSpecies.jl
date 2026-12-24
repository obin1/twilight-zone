using Plots
using DelimitedFiles
using CSV
using DataFrames
using StatsBase
using MultivariateStats

# file    = DataFrame(CSV.File("TwilightSpeciesErrors.csv"))
file = DataFrame(CSV.File(joinpath(@__DIR__, "..", "kpp_standalone_data", "standalone_output", "TwilightSpeciesErrors_Exp2.csv")))

# # only keep level 56 and 48
# file = filter(row -> row[:Level] == 56 || row[:Level] == 48, file)




# Convert all AbstractString columns to Float64
for col in names(file)[2:end]
    if eltype(file[!, col]) <: AbstractString
        # Regex handling of Fortran omitting the E symbol in scientific notation
        file[!, col] = parse.(Float64, replace.(replace.(file[!, col], r"([0-9])-"=>s"\1e-"), r"([0-9])\+"=>s"\1e+"))
    end
end
sort!(file, :NStp, rev=true)
NStp    = file[!,:NStp]
cosSZA  = file[!,:cosSZA]
plot(cosSZA, NStp, seriestype=:scatter)

    
# SumScaledErr
SumScaledErr = Matrix(file[:,6:end])


# Normalize each row of SumScaledErr by its sum
SumScaledErrNorm = SumScaledErr ./ sum(SumScaledErr, dims=2)

# For each row of SumScaledErr, rank its columns from 1 to 287 using competerank
SumScaledErrRanked = mapslices(competerank, SumScaledErr; dims=2)
# SumScaledErrRanked = mapslices(sortperm, SumScaledErr; dims=2)

AvgRank  = mean(SumScaledErrRanked, dims=1)
StdRank  = std(SumScaledErrRanked, dims=1)

# Find top n species with highest relative error
top_n = 30
top_idx_norm = sortperm(vec(mean(SumScaledErrNorm, dims=1)), rev=true)
top_species_norm = names(file[:,6:end])[top_idx_norm][1:top_n] # <- THIS IS THE LIST OF STIFF SPECIES USED IN THE PAPER 

# Find top n species with highest AvgRank
top_n = 50
top_idx = sortperm(vec(AvgRank), rev=true)[1:top_n]
top_species = names(file[:,6:end])[top_idx]

function plot_error_bars(AvgErr,StdErr;title="Mean and standard deviation of error rankings")

    # # create a color array for the bars
    # bar_colors = fill("blue", size(AvgErr, 2))

    # # change the color of the bars corresponding to top30 to red
    # bar_colors[top_idx] .= "red"
    alpha_values = 0.3 .* ones(size(AvgErr, 2))
    alpha_values[top_idx] .= 0.9

    p = bar([], [], label="mean", ylabel="Mean Error Ranking")  # Initialize the plot
    for i in 2:size(AvgErr, 2)
        bar!([i], [AvgErr[i]], yerr=[StdErr[i]],
            label="mean", alpha=alpha_values[i], ylabel="Mean Error Ranking",legend=false)
    end
    
    title!(title)  # Add the title after the loop
end

# SumScaledErr for all casespall = plot_error_bars(SumScaledErr,title="all cases")
# pall = plot_error_bars(Matrix(SumScaledErr),title="all cases")

# # SumScaledErr for cases excluding the first level
# SumScaledErr_rest = filter(row -> row[:Level] != 1, file)[:,6:end]
# pexcl1 = plot_error_bars(Matrix(SumScaledErr_rest),title="all levels besides 1")

# # SumScaledErr for only cases from the first level
# SumScaledErr_L1 = filter(row -> row[:Level] == 1, file)[:,6:end]
# p1 = plot_error_bars(Matrix(SumScaledErr_L1),title="level 1")

# # SumScaledErr for only cases from level 10
# SumScaledErr_L10 = filter(row -> row[:Level] == 10, file)[:,6:end]
# p10 = plot_error_bars(Matrix(SumScaledErr_L10),title="level 10")

# # SumScaledErr for only cases from level 23
# SumScaledErr_L23 = filter(row -> row[:Level] == 23, file)[:,6:end]
# p23 = plot_error_bars(Matrix(SumScaledErr_L23),title="level 23")

# # SumScaledErr for only cases from level 35
# SumScaledErr_L35 = filter(row -> row[:Level] == 35, file)[:,6:end]
# p35 = plot_error_bars(Matrix(SumScaledErr_L35),title="level 35")

# # SumScaledErr for only cases from level 48
# SumScaledErr_L48 = filter(row -> row[:Level] == 48, file)[:,6:end]
# p48 = plot_error_bars(Matrix(SumScaledErr_L48),title="level 48")

# # SumScaledErr for cases from the 56th level
# SumScaledErr_L56 = filter(row -> row[:Level] == 56, file)[:,6:end]
# p56 = plot_error_bars(Matrix(SumScaledErr_L56),title="level 56")

# AvgRank for all cases
pall = plot_error_bars(AvgRank,StdRank,title="all cases")

# AvgRank for cases excluding the first level
row_indices_excl1 = findall(row -> row[:Level] != 1, eachrow(file)) # Get the indices of the rows where Level is not equal to 1
AvgRank_excl1 = mean(SumScaledErrRanked[row_indices_excl1, :], dims=1) # find AvgRank and StdRank for the rows where Level is not equal to 1
StdRank_excl1 = std(SumScaledErrRanked[row_indices_excl1, :], dims=1)
pexcl1 = plot_error_bars(AvgRank_excl1,StdRank_excl1,title="all levels besides 1")

# AvgRank for only cases from Level 1
row_indices_L1 = findall(row -> row[:Level] == 1, eachrow(file)) # Get the indices of the rows where Level is equal to 1
AvgRank_L1 = mean(SumScaledErrRanked[row_indices_L1, :], dims=1) # find AvgRank and StdRank for the rows where Level is equal to 1
StdRank_L1 = std(SumScaledErrRanked[row_indices_L1, :], dims=1)
p1 = plot_error_bars(AvgRank_L1,StdRank_L1,title="level 1")

# AvgRank for only cases from Level 10
row_indices_L10 = findall(row -> row[:Level] == 10, eachrow(file)) # Get the indices of the rows where Level is equal to 10
AvgRank_L10 = mean(SumScaledErrRanked[row_indices_L10, :], dims=1) # find AvgRank and StdRank for the rows where Level is equal to 10
StdRank_L10 = std(SumScaledErrRanked[row_indices_L10, :], dims=1)
p10 = plot_error_bars(AvgRank_L10,StdRank_L10,title="level 10")

# AvgRank for only cases from Level 23
row_indices_L23 = findall(row -> row[:Level] == 23, eachrow(file)) # Get the indices of the rows where Level is equal to 23
AvgRank_L23 = mean(SumScaledErrRanked[row_indices_L23, :], dims=1) # find AvgRank and StdRank for the rows where Level is equal to 23
StdRank_L23 = std(SumScaledErrRanked[row_indices_L23, :], dims=1)
p23 = plot_error_bars(AvgRank_L23,StdRank_L23,title="level 23")

# AvgRank for only cases from Level 35
row_indices_L35 = findall(row -> row[:Level] == 35, eachrow(file)) # Get the indices of the rows where Level is equal to 35
AvgRank_L35 = mean(SumScaledErrRanked[row_indices_L35, :], dims=1) # find AvgRank and StdRank for the rows where Level is equal to 35
StdRank_L35 = std(SumScaledErrRanked[row_indices_L35, :], dims=1)
p35 = plot_error_bars(AvgRank_L35,StdRank_L35,title="level 35")

# AvgRank for only cases from Level 48
row_indices_L48 = findall(row -> row[:Level] == 48, eachrow(file)) # Get the indices of the rows where Level is equal to 48
AvgRank_L48 = mean(SumScaledErrRanked[row_indices_L48, :], dims=1) # find AvgRank and StdRank for the rows where Level is equal to 48
StdRank_L48 = std(SumScaledErrRanked[row_indices_L48, :], dims=1)
p48 = plot_error_bars(AvgRank_L48,StdRank_L48,title="level 48")

# AvgRank for only cases from Level 56
row_indices_L56 = findall(row -> row[:Level] == 56, eachrow(file)) # Get the indices of the rows where Level is equal to 56
AvgRank_L56 = mean(SumScaledErrRanked[row_indices_L56, :], dims=1) # find AvgRank and StdRank for the rows where Level is equal to 56
StdRank_L56 = std(SumScaledErrRanked[row_indices_L56, :], dims=1)
p56 = plot_error_bars(AvgRank_L56,StdRank_L56,title="level 56")




# Combine all plots into a single plot with multiple subplots
plot(pall, pexcl1, layout=(2,1))
savefig("error_bars1.pdf")
plot(p1, p10, layout=(2,1))
savefig("error_bars2.pdf")
plot(p23, p35, layout=(2,1))
savefig("error_bars3.pdf")
plot(p48, p56, layout=(2,1))
savefig("error_bars4.pdf")


# Scatterplot of NStp to sum(SumScaledErr, dims=2)
scatter(NStp, sum(SumScaledErr, dims=2), xlabel="NStp", ylabel="sum(SumScaledErr, dims=2)", legend=false)
savefig("NStp_vs_SumScaledErr.pdf")


# Heatmap of Correlation matrix: SumScaledErrNorm
heatmap(cor(SumScaledErrNorm),title="Correlation matrix of species normalized error")
savefig("correlation_SumScaledErrNorm.pdf")

# Heatmap of all cases: SumScaledErrNorm
heatmap(SumScaledErrNorm,xlabel="species",ylabel="case",title="Case-normalized error")
savefig("heatmap_SumScaledErrNorm.pdf")

# Heatmap of Correlation matrix: SumScaledErrRanked
heatmap(cor(SumScaledErrRanked),title="Correlation matrix of ranked error")
savefig("correlation_SumScaledErrRanked.pdf")

# Heatmap of all cases: SumScaledErrRanked
heatmap(SumScaledErrRanked,xlabel="species",ylabel="case",title="Ranked error")
savefig("heatmap_SumScaledErrRanked.pdf")

# find which species are in top_species_norm but not in top_species
missing_species = setdiff(top_species_norm, top_species)

M = fit(PCA, SumScaledErrRanked'; maxoutdim=3)
L = projection(M)
top_idx_pca = sortperm(L[:,3])[1:top_n]
top_species_pca = names(file[:,6:end])[top_idx_pca]
# make markers red and larger for top_idx_norm
marker_colors = fill("blue", size(L, 1))
marker_colors[top_idx_norm] .= "red"
marker_size = fill(6, size(L, 1))
marker_size[top_idx_norm] .= 10
scatter(L[:,1], L[:,2], L[:,3], 
        xlabel="PC1", ylabel="PC2", zlabel="PC3", 
        markersize = 2, legend=false, markercolor=marker_colors)


using PlotlyJS, CSV, DataFrames, Colors
df = DataFrame(L,:auto)
# add marker colors to df
df.marker_colors = marker_colors
df.marker_size = marker_size
PlotlyJS.plot(
    df,
    x=:x1, y=:x2, z=:x3, color=:marker_colors,
    type="scatter3d", mode="markers", marker_size=:marker_size
)

proj = projection(M)
# get a list of the most important species for each principle component
for i = 1:size(proj)[2]
    println("top weighted species in PC$i")
    println(names(file[:,6:end])[sortperm((proj[:,i]),rev=true)[1:20]])
end

projected_cases = predict(M,SumScaledErrNorm')
file.PC1 = projected_cases[1,:]
file.PC2 = projected_cases[2,:]
file.PC3 = projected_cases[3,:]
# make a colorbar of the levels to plot in the scatter plot

# Create a new column "Location" that contains the location of the case
file.Location = map(x -> split(x, "Twilight")[1][9:end], file.FileName)
# Remove Amazon, Borneo, Congo from the file dataframe
file_norainforest = filter(row -> row[:Location] != "Amazon", file)
file_norainforest = filter(row -> row[:Location] != "Borneo", file_norainforest)
file_norainforest = filter(row -> row[:Location] != "Congo", file_norainforest)
# Remove all cities from the dataframe: Beijing, Kinshasa, LosAngeles, Paris
file_nocities = filter(row -> row[:Location] != "Beijing", file)
file_nocities = filter(row -> row[:Location] != "Kinshasa", file_nocities)
file_nocities = filter(row -> row[:Location] != "LosAngeles", file_nocities)
file_nocities = filter(row -> row[:Location] != "Paris", file_nocities)

# Create a function to plot every point corresponding to a given file.Location in a certain color


PlotlyJS.plot(
    file,
    x=:PC1, y=:PC2, z=:PC3,
    marker = attr(color=:Level, size=3, colorscale="Viridis",colorbar=attr(title="Level")),
    type="scatter3d", mode="markers"
)

function plot_location(file)
    # Create a color palette
    palette = distinguishable_colors(length(unique(file.Location)))

    # Create a dictionary to map locations to colors
    unique_locations = unique(file.Location)
    color_map = Dict(loc => color for (loc, color) in zip(unique_locations, palette))

    # Map each location in the file to a color
    colors = [color_map[loc] for loc in file.Location]

    # Create the plot
    plot = PlotlyJS.plot(
        file,
        x=:PC1, y=:PC2, z=:PC3,
        marker=attr(color=colors, size=3),
        type="scatter3d", mode="markers"
    )
    return plot
end
plot_location(file)

palette = distinguishable_colors(length(unique(file.Location)))

# Create a dictionary to map locations to colors
unique_locations = unique(file.Location)
color_map = Dict(loc => color for (loc, color) in zip(unique_locations, palette))

function plot_color_map(color_map)
    # Get the locations and colors from the color map
    locations = collect(keys(color_map))
    colors = collect(values(color_map))

    # Create a bar plot with the colors
    bar(locations, ones(length(locations)), color=colors, legend=false)

    # Hide the y-axis
    yaxis!([], ticks=nothing)

    # Show the xticks as location names
    xticks!((1:length(locations), locations), rotation=45)
end

plot_color_map(color_map)

# save that color_map
# savefig("colormap.png")
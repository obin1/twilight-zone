using Plots
using StatsPlots

# Define x-axis labels
x_labels = ["c48", 
            "c90", 
            # "c180", 
            "c360"]

# Do VMBarrier2 Mean Inclusive time in component GEOSCHEMCHEM divided by --Run GCM time

# STRICT / CONTROL
strict_tol_vmb = [1196.37,   # c48 vmbarrier2 mean inclusive
                #   1464.01,   # OLD c90 vmbarrier2 mean inclusive
                  1446.60,   # c90 vmbarrier2 mean inclusive
                #   1403.88 ]  # OLD c360 vmbarrier2 mean inclusive
                  5234.83+5189.32]  # c360 agcm_barrier mean inclusive, aist_c360_ctrl_replay.50265470.log+aist_c360_ctrl_replay.50251812.log
strict_tol_gcm = [2672.754,  # c48 run/gcm inclusive
                #   2925.164,  # OLD c90 run/gcm inclusive
                  3127.218,  # c90 run/gcm inclusive
                #   3804.875]  # OLD c360 run/gcm inclusive
                  18906.401+18868.310]  # c360 run/gcm inclusive

                  # RELAX / TWILIGHT
relax_tol_vmb  = [684.29,    # c48 vmbarrier2 mean inclusive
                #   836.68,    # OLD c90 vmbarrier2 mean inclusive
                  873.46,    # c90 vmbarrier2 mean inclusive
                #   581.77]    # OLD c360 vmbarrier2 mean inclusive
                  2160.35+2181.54]    # c360 agcm_barrier mean inclusive, aist_c360_twilight_replay.50215563.log+aist_c360_twilight_replay.50203669.log
relax_tol_gcm  = [2152.959,  # c48 run/gcm inclusive    
                #   2138.994,  # OLD c90 run/gcm inclusive
                  2196.672,  # c90 run/gcm inclusive
                #   2856.167]  # OLD c360 run/gcm inclusive
                  15202.119+15300.452]  # c360 run/gcm inclusive

plot(x_labels, strict_tol_vmb./strict_tol_gcm*100,
                xlabel="Resolution", 
                ylabel="Wall time percentage [%]", 
                label = "Strict Tol VM Barrier Proportion",
                marker=:square)
plot!(x_labels, relax_tol_vmb./relax_tol_gcm*100,
                xlabel="Resolution", 
                ylabel="Wall time percentage [%]", 
                label = "Relaxed Tol VM Barrier Proportion",
                marker=:square)
plot!(x_labels, relax_tol_gcm./strict_tol_gcm*100,
                xlabel="Resolution",
                ylabel="Wall time percentage [%]",
                label = "GCM Wall Time Relaxed to Strict Tol",
                marker=:square)



groupedbar([strict_tol_gcm relax_tol_gcm]./strict_tol_gcm*100,
        bar_position = :dodge,
        color = [:blue :skyblue],
        bar_width=0.7,
        xticks=(1:3, x_labels),
        xrotation=45)



# Split VM Barrier vs Chemistry for the c360 case so we can color c360 transport
# differently (grey) while keeping VM barrier bars darkgoldenrod for c48/c90.
# NaN for positions where a series shouldn't draw a bar,  groupedbar skips it
vmb_vm_strict = [strict_tol_vmb[1], strict_tol_vmb[2], NaN]
vmb_vm_relax  = [relax_tol_vmb[1],  relax_tol_vmb[2],  NaN]
chem_strict   = [NaN, NaN, strict_tol_vmb[3]]
chem_relax    = [NaN, NaN, relax_tol_vmb[3]]

# VM Barrier bars (first two resolutions)
groupedbar!([vmb_vm_strict vmb_vm_relax]./strict_tol_gcm*100,
        bar_position = :dodge,
        color = [:darkgoldenrod2 :lightgoldenrod1],
        bar_width=0.7,
        xticks=(1:3, x_labels))

# Transport bars for c360 (third resolution) in transport colours (dark/light grey)
groupedbar!([chem_strict chem_relax]./strict_tol_gcm*100,
  bar_position = :dodge,
  color = [:dimgrey :lightgrey],
  bar_width=0.7,
  xticks=(1:3, x_labels))

plot!(xlabel="Resolution", xtickfontsize=10,
        ylabel="Percentage of walltime [%]", ytickfontsize=10,
        legend=:topleft,
        title = "Wall time reduction",
        marker=:square,
        grid=false)
# draw an arrow from the top of the strict bar to the top of the relax bar for each Resolution

# Add the overall savings arrows to the plot
quiver!([1.02, 2.02 ,3.02], strict_tol_gcm./strict_tol_gcm*100, 
        quiver=(.3*ones(length(strict_tol_gcm)), 
        (relax_tol_gcm-strict_tol_gcm)./strict_tol_gcm*100 .+ 1 ), color=:blue, legend=false)
# Annotate the time savings
annotate!([(1.03, relax_tol_gcm[1]/strict_tol_gcm[1]*100, 
            text(string(round(Int, (strict_tol_gcm[1]-relax_tol_gcm[1])/strict_tol_gcm[1]*100))*"%", 
            :left, :bottom, :black, :blue, 10)),
            (2.03, relax_tol_gcm[2]/strict_tol_gcm[2]*100,
            text(string(round(Int, (strict_tol_gcm[2]-relax_tol_gcm[2])/strict_tol_gcm[2]*100))*"%",
            :left, :bottom, :black, :blue, 10)),
            (3.03, relax_tol_gcm[3]/strict_tol_gcm[3]*100,
            text(string(round(Int, (strict_tol_gcm[3]-relax_tol_gcm[3])/strict_tol_gcm[3]*100))*"%",
            :left, :bottom, :black, :blue, 10))])

# Add the VM Barrier savings arrows to the plot
quiver!([1.02, 2.02 ,3.02], strict_tol_vmb./strict_tol_gcm*100, 
        quiver=(.3*ones(length(strict_tol_vmb)), 
        (relax_tol_vmb-strict_tol_vmb)./strict_tol_gcm*100 .+ 1 ), color=:darkgoldenrod, legend=false)
# Annotate the time savings
annotate!([(1.03, relax_tol_vmb[1]/strict_tol_gcm[1]*100, 
            text(string(round(Int, (strict_tol_vmb[1]-relax_tol_vmb[1])/strict_tol_gcm[1]*100))*"%", 
            :left, :bottom, :black, :darkgoldenrod, 10)),
            (2.03, relax_tol_vmb[2]/strict_tol_gcm[2]*100,
            text(string(round(Int, (strict_tol_vmb[2]-relax_tol_vmb[2])/strict_tol_gcm[2]*100))*"%",
            :left, :bottom, :black, :darkgoldenrod, 10)),
            (3.03, relax_tol_vmb[3]/strict_tol_gcm[3]*100,
            text(string(round(Int, (strict_tol_vmb[3]-relax_tol_vmb[3])/strict_tol_gcm[3]*100))*"%",
            :left, :bottom, :black, :dimgrey, 10))])

# Add chemistry arrow for c360 (green) — only the third resolution has chemistry VM values
chem_strict_y = chem_strict ./ strict_tol_gcm .* 100
chem_relax_y  = chem_relax  ./ strict_tol_gcm .* 100
# Plot a single dark grey quiver for the c360 transport change
quiver!([3.02], [chem_strict_y[3]],
  quiver=([0.3], [(chem_relax_y[3]-chem_strict_y[3]) .+ 1]),
  color=:dimgrey, legend=false)

# Make a custom legend with ["GCM wall time", "VM Barrier wall time"] for dark blue and darkgoldenrod2
# Keep the original two labels and add a green 'GEOS-Chem' label under VM Barrier only
annotate!([
  (3.12, 105, text("GCM total", :left, :bottom, :black, :blue, 5)),
  (3.12, 100, text("Post-chem Barrier", :left, :bottom, :black, :darkgoldenrod2, 5)),
  (3.12, 95,  text("Pre-transport Barrier", :left, :bottom, :black, :dimgrey, 5))
])

savefig(joinpath(@__DIR__, "..", "figs", "Figure5.pdf"))  # figs/ at the repository root
# savefig("process_barrier_resolutions_bar.png",dpi=300)   

# annotate!(1, 100, text("VM Barrier", :left, :bottom, :black, :darkgoldenrod2), rotation = 90)

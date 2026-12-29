# twilight-zone

This repository contains the code and data to reproduce the figures and KPP Standalone experiments in:

> Sturm et al., *Chemistry in the twilight zone: a species-level assessment of numerical stiffness to address a computational bottleneck in global atmospheric composition forecasts*, submitted to JAMES.

The complete directory tree, including the large model output and KPP Standalone samples that aren't tracked on GitHub, is archived on Zenodo: https://doi.org/10.5281/zenodo.25672933

## Directory structure

```
twilight-zone/
├── kpp_standalone/          KPP Standalone box model (Fortran) used for the stiffness and RTOL experiments
│   ├── compressor.F90       experiment driver (Experiments 1–4)
│   ├── gckpp_*.F90          KPP-generated GEOS-Chem 14.0.2 fullchem mechanism and Rosenbrock integrator
│   ├── initialize.F90       reads KPP Standalone Interface samples
│   ├── fullchem.eqn, gckpp.kpp   mechanism definition used to generate gckpp_*.F90
│   ├── filelist_exp*.txt    lists of samples for each experiment
│   └── Makefile
├── kpp_standalone_data/
│   ├── samples/             grid-cell samples from the KPP Standalone Interface
│   ├── gckpp_EdgeList.csv   species–reaction graph of GEOS-Chem v14.0 (Li et al., 2025)
│   └── standalone_output/   outputs of compressor.F90
├── discover_data/           GEOS-CF output and run logs from simulations on NASA Discover 
│   ├── c48/                 c48 run logs (timing)
│   ├── c90/                 c90 5-day control and twilight runs
│   ├── c360/                c360 10-day replay control and twilight runs
│   └── c360_4month_timeseries/   daily mean relative differences, Sep–Dec 2024
├── plotting_and_analysis/   one script per figure, plus StiffSpecies.jl
└── figs/                    generated figures and a few supplementary figures
```

## KPP and GEOS-Chem developments

**Developed in this work and since integrated into standard GEOS-Chem:**

- **KPP Standalone Interface and Box Model.** The 3D-to-standalone interface `KPP Standalone Interface` archives the full chemical state of chosen grid cells in 3D GEOS-Chem, GCHP and GEOS-CF runs; the box model `KPP Standalone` replicates their chemistry offline. Both were developed for this work and are included in the code base of GEOS-Chem 14.5.1 and later. The local version within `kpp_standalone/` is the research version used for the experiments in this paper.
- **Very large ATOL (10²⁵ molec cm⁻³) for production/loss diagnostic species.** Removes dummy species from the integrator's error estimate, which saved 4.87% of internal solver steps in experiments. Default from GEOS-Chem 14.5.0 onward.

**From prior work:**

- **Species–reaction edge list (`kpp_standalone_data/gckpp_EdgeList.csv`).** Generated with the KPP-graph branch first described in Li et al. (2025). These updates were formalised in Rodriguez et al. (2026) and released in KPP 3.4.0 as the `#GRAPH edgelist` option, which generates the edge list for any mechanism.

**Specific to this study (i.e. in `kpp_standalone/`, not in standard GEOS-Chem):**

- **Species-resolved truncation error.** `ros_ScaledSpcError` in `gckpp_Integrator.F90` computes each species' scaled error at every internal step. We added the diagnostic `SumScaledErr` and write it per sample (Experiment 2) to rank the stiffest species for each chemistry operator splitting timestep.
- **Species-specific relative tolerances.** Setting `RELAX_RTOL_CASE = 1` in `compressor.F90` assigns RTOL for the 27 stiff species (the 30 ranked species minus OH, NO, HO₂) to `RELAXED_RTOL_VALUE`, leaving all others at 0.5% (the default).
- **Experiment driver.** `compressor.F90` Experiments 1–4 (in GC codebase, this is now `kpp_standalone.F90`)
  1. Runs a single sample and write the final concentrations.
  2. Calculates species-resolved errors for the expensive twilight-zone samples.
  3. Compares a default and a relaxed tolerance run.
  4. Runs an RTOL sweep for the 27 stiffest species as determined from Experiment 2.
- **Twilight-zone tolerances in 3D GEOS-CF runs:** RTOL = 20% for the 27 stiff species when a grid cell is in the twilight zone.

## Reproducing the results

### 1. Build the KPP Standalone with `make`

```
cd kpp_standalone
make
```

Choose `Experiment = …` near line 74 of `compressor.F90` and rebuild with `make`. The outputs are written to `kpp_standalone_data/standalone_output/`.

### 2. Stiff species list (Figure 3)

1. Set `Experiment = 2` in `compressor.F90`, rebuild with `make`, then run `./gckpp.exe`. This runs the 4,770 twilight-zone samples at the default RTOL. For samples with ≥10 internal steps, it writes the per-species summed scaled error to `TwilightSpeciesErrors_Exp2.csv`.
2. Run `julia plotting_and_analysis/StiffSpecies.jl`. It normalizes the species error in each sample, averages across samples, and prints the top 30 species over all samples (`top_species_norm`).

### 3. RTOL sweep (Figure 4)

Set `Experiment = 4`, rebuild with `make`, then run `./gckpp.exe`. This experiment runs a range of RTOL values (0.2%–90%) for the 27 stiff species  against the control (default strict RTOL) over the twilight-zone samples. The total internal steps and relative RMSE are written to `experiment4_results.csv`.

### 4. Figures

Run each script from inside `plotting_and_analysis/`:

| Figure | Script | Input |
|---|---|---|
| 1 | `Figure1.py` | `discover_data/c90/c90_control/holding/CFv2_ctrl_c90.gcc_kpp.20180930_2130z.nc4` |
| 2 | `Figure2.py` | `kpp_standalone_data/samples/` (via `ChemicalCase.py`); map tiles downloaded by contextily |
| 3 | `Figure3.py` | `kpp_standalone_data/gckpp_EdgeList.csv`, stiff species list from step 2 |
| 4 | `Figure4.py` | `kpp_standalone_data/standalone_output/experiment4_results.csv` |
| 5 | `Figure5.jl` | timings from the run logs in `discover_data/*/logs` (entered in the script) |
| 6 | `Figure6.py` | c90 control and twilight `gcc_kpp` output, 2018-10-05 21z |
| 7 | `Figure7.py` | c360 `mls_inst_1hr_glo_L1440x721_p28` output, 2024-09-08 21z, 46.4 hPa |
| 8 | `Figure8.py` | c360 `xgc_tavg_1hr_glo_L1440x721_slv` and `chm_inst_1hr_glo_L1440x721_v72` output, 2024-09-08 |
| 9 | `Figure9.py` | `discover_data/c360_4month_timeseries/*.csv` |
| S1 | `FigureS1.py` | same as Figure 1 |
| S3 | `FigureS3.py` | same as Figure 6 |
| S4–S49 | — | `figs/supplemental_*/` (made on Discover) |

## License

Code: MIT. Data: CC-BY-4.0. The KPP-generated files `kpp_standalone/gckpp_*.F90` are produced by the Kinetic PreProcessor which is distributed under GPLv3.

## References

Li, E. W., Sturm, P. O., Silva, S. J., Barber, V. A., & Keller, C. A. (2025). Characterizing the speed of chemical cycling in the atmosphere. *Geophysical Research Letters*, 52(4), e2024GL111021. https://doi.org/10.1029/2024GL111021

Rodriguez, B. L. G., Sturm, P. O., Getter, D., & Silva, S. J. (2026). Emergent conservation in atmospheric chemical mechanisms. arXiv:2605.27271. https://doi.org/10.48550/arXiv.2605.27271

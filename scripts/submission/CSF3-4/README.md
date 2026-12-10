# General Info

The scripts are written in python or bash and can be run on CSF3 directly or from your local machine. The scripts need be stored in `~/bin` and need to be made executable by running `[sudo] chmod u+x foo`. The script can be invoked from any directory by calling its name and specifing the name of the input file and the number of cores required for the calculation. A help message is displayed when the script is called without any arguments. The queue manager on **CSF3** is SLURM.

## Scripts

**orca/orca_rungen** - ORCA 6.1.1 (`-o5` for ORCA 5.0.4), NBO7 (`-nbo`), g-xTB (`--gxtb`)

**multiwfn/m_rungen** - Multiwfn (Use for MEP, NCI, QTAIM, IGMH, Spin Density, IBO, MOs)

**gaussian/gaussian_rungen** - Gaussian16 (default) or Gaussian09 (`-g 09`), NBO7 (g16 only)

**ensemble_analyser/enan_rungen** - ensemble_analyzer (conformer ensemble refinement with ORCA)

**crest/sub_crest** - CREST GFN2 conformer search (`-ch` charge, `-u` unpaired electrons, `-solv` ALPB solvent or `none`, `-e` energy window, `-E` conda env with crest, default `crest_env`)

**xtb/sub_xtb** - xTB 6.6.0 GFN2 geometry optimisation (`-ch` charge, `-u` unpaired electrons, `-solv` ALPB solvent or `none`)

All scripts take `-c` cores, `-t` wall time in SLURM format (e.g. `2-0`) and `-s` to submit; without `-s` they only write `run.sh`.


## Example

`orca_rungen -i test.inp -c 20 -s`

This will create a `run.sh` file in the current directory and will submit the calculation specified in `test.inp` to the `multicore` queue and allocates 20 cores.

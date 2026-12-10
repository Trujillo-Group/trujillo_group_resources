# Ensemble Analyser submission script for CSF3

# ================================

`enan_rungen` sets up a SLURM job that refines a conformer ensemble (e.g. from GOAT or CREST) with [ensemble_analyzer](https://github.com/andre-cloud/ensemble_analyzer) (EnAn). EnAn takes every conformer through a series of steps, e.g. cheap single points → DFT opt + freq → high-level single points. Between steps it removes duplicates and high-energy conformers, so only the relevant ones reach the expensive methods.

Copy `enan_rungen` **and the `enan_protocols/` folder** to your `~/bin` on CSF3. Running the script writes two files to the current directory:

- `protocol.json` - the steps EnAn will run
- `run_enan.sh` - the submission script (submit with `sbatch run_enan.sh`, or use `-s`)

The script is set up for **CSF3 only** (ORCA 6.1.1).

## Setup (once)

Install the group's fork of ensemble_analyzer (needed for `-g`) into a conda environment called `enan` (Python ≥ 3.10):

```bash
pip install git+https://github.com/JamesOBrien2/ensemble_analyzer.git
```

To use a different environment, pass its name or path with `-E`.

#### Available options:

```bash
$ enan_rungen
Usage: enan_rungen -i <ensemble.xyz> -P <protocol.json | template> [-c <cores>] [-g <cores per job>]
                   [-p <partition>] [-t <time>] [-T <K>] [-a <jobid>] [-n <name>] [-E <env>] [-x "<args>"] [-G] [-f] [-s]

  -i  ensemble (multi-frame xyz, e.g. GOAT *.finalensemble.xyz)
  -P, --protocol  protocol file, or a template name from enan_protocols/ (list them with -l)
  -c  cores (default 40)              -g  cores per conformer job, e.g. -c 32 -g 8 runs 4 at once
  -p, --partition  (default multicore)   -t, --time  wall time (default 4-0)
  -T, --temp  temperature / K (default 298.15); replaces __T__ in the protocol
  -a  job id to wait for (afterok), e.g. the GOAT job making the ensemble
  -n  job name (default enan_<ensemble stem>); scancel -n <name> stops the restart chain
  -E, --env  conda env (name or path) with ensemble_analyzer (default enan)
  -x  extra ensemble_analyzer arguments, quoted, e.g. -x "--include-H"
  -G, --gxtb  load the private g-xTB 2.0.1 module (for g-xTB steps through ORCA ExtOpt)
  -f  overwrite an existing protocol.json here
  -s  submit after writing run_enan.sh
  -l  list the protocol templates and exit
```

## Protocol templates

| Template | Steps | Use for |
|---|---|---|
| `minima_wb97x3c` | wB97X-3c SP → r2SCAN-3c opt + freq → wB97M-D4rev/def2-TZVP(-f) SP | **default** |
| `minima_wb97m_opt` | r2SCAN-3c opt → wB97M-D4rev/def2-TZVP(-f) opt + freq | small ensembles, when r2SCAN-3c geometries are not good enough |
| `ts_wb97m` | wB97M-D4rev/def2-TZVP(-f) SP (keeps 5 clusters) → OptTS + freq | transition-state ensembles |

All templates are for neutral singlets in the gas phase. For anything else, copy a template, edit it, and pass your copy to `-P`.

**TS:** copy `ts_wb97m` and fill in `loc_freq` (the 0-based atoms that move in the reaction, e.g. `[[7, 8, 6]]`) and `min_localization` (the % of the imaginary mode that must sit on those atoms; check it against the imaginary mode of your seed TS). Conformers whose imaginary mode is not on the reacting atoms are dropped.

## Writing your own protocol

A protocol has one block per step, numbered from `"0"`. The most useful keys are below; the full list is in the [ensemble_analyzer docs](https://github.com/andre-cloud/ensemble_analyzer/blob/main/docs/source/user_guide/protocol.md).

| Key | Meaning |
|---|---|
| `functional`, `basis` | method and basis set (no basis needed for `-3c` methods) |
| `opt`, `freq`, `ts` | optimisation, frequencies, TS search; none of them = single point |
| `charge`, `mult` | charge and multiplicity (default 0 and 1) |
| `solvent` | `{"solvent": "toluene", "smd": true}` = SMD(toluene); `"smd": false` = CPCM |
| `add_input` | extra ORCA input, e.g. `"! TightSCF DEFGRID3"` |
| `constraints` | freeze bonds `[i, j]`, angles `[i, j, k]` or dihedrals `[i, j, k, l]` |
| `skip_opt_fail` | drop conformers that fail to optimise instead of stopping |
| `comment` | a note printed in the output |

- `charge`, `mult` and `solvent` are set **per step**, so change them in every step.
- Atom numbers start at 0, as in ORCA.
- Put `%freq temp __T__ end` in `add_input` on freq steps, so ORCA uses the same temperature as `-T`.

Example step with SMD(toluene):

```json
"1": {
    "functional": "r2SCAN-3c",
    "opt": true,
    "freq": true,
    "solvent": {"solvent": "toluene", "smd": true},
    "add_input": "%freq temp __T__ end"
}
```

## Good to know

- **Restarts:** if a job fails or runs out of time, it resubmits itself (up to 3 times) and carries on from the last finished conformer. To stop it for good use `scancel -n <job name>`; a plain `scancel <job id>` just triggers the next restart.
- **Output:** the job runs in `/scratch/$USER/enan_*`. Results and logs are copied back to your folder at the end, and 15 min before the time limit. Large ORCA files (`.gbw`, `.densities`) stay on scratch.
- **Parallel conformers:** `-g` runs several smaller ORCA jobs at once, e.g. `-c 40 -g 10` runs four 10-core jobs. This is usually faster for small and medium molecules.
- **Chaining jobs:** `-a <jobid>` waits for e.g. a GOAT job to finish, so you can submit both at once.

## Example usage

```bash
$ enan_rungen -i goat.finalensemble.xyz -P minima_wb97x3c -s
```

Runs the default template on 40 cores and submits it.

```bash
$ enan_rungen -i ts_conformers.xyz -P my_ts_protocol.json -s
```

Runs your filled-in copy of `ts_wb97m`.

```bash
$ enan_rungen -i goat.finalensemble.xyz -P my_protocol.json -c 40 -g 10 -T 403.15 -a 1234567 -s
```

Runs your own protocol at 403.15 K, four 10-core conformer jobs at a time, starting once job 1234567 (the GOAT job) has finished. Follow it with `tail -f enan.out`.

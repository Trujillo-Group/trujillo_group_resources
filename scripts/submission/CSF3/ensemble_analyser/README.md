# enan_rungen: ensemble_analyzer on CSF3

`enan_rungen` writes (and with `-s` submits) a SLURM job that refines a conformer ensemble, e.g. from GOAT or CREST, with [ensemble_analyzer](https://github.com/andre-cloud/ensemble_analyzer) (EnAn). EnAn runs each conformer through a series of ORCA steps and removes duplicates and high-energy conformers between steps. See the [EnAn documentation](https://github.com/andre-cloud/ensemble_analyzer/tree/main/docs/source/user_guide) for how it works.

## Setup (once)

1. Install [EnAn](https://github.com/andre-cloud/ensemble_analyzer) into a conda env called `enan`:

   ```bash
   module load apps/binapps/conda/miniforge3/26.9.4-0
   conda create -y -n enan python=3.12
   conda run -n enan pip install ensemble-analyzer networkx
   ```

2. Copy `enan_rungen` **and the `enan_protocols/` folder** to `~/bin` on CSF3, then run `chmod u+x ~/bin/enan_rungen`.

## Usage

```bash
enan_rungen -i <ensemble.xyz> -P <template or protocol.json> [-c 40] [-g <cores per conformer>] [-t 4-0] [-T 298.15] [-a <jobid>] [-s]
```

| Flag | Meaning |
|---|---|
| `-P`, `--protocol` | template name (list them with `-l`) or your own protocol file |
| `-c` / `-g` | total cores / cores per conformer job (`-c 40 -g 10` runs four at once) |
| `-t`, `--time` / `-T`, `--temp` | wall time / temperature in K (replaces `__T__` in the protocol) |
| `-a` | wait for another job first, e.g. the GOAT job making the ensemble |
| `-E`, `--env` | conda env with EnAn (default `enan`) |
| `-s` | submit; without it only `protocol.json` and `run_enan.sh` are written |

Run `enan_rungen` with no arguments for the full list.

## Templates

| Template | Steps | Use for |
|---|---|---|
| `minima_wb97x3c` | wB97X-3c SP → r2SCAN-3c opt + freq → wB97M-D4rev/def2-TZVP(-f) SP | minima (default) |
| `minima_wb97m_opt` | r2SCAN-3c opt → wB97M-D4rev/def2-TZVP(-f) opt + freq | small ensembles needing better geometries |
| `ts_wb97m` | wB97M-D4rev/def2-TZVP(-f) OptTS + freq | transition states |

The templates are for neutral singlets in the gas phase. For anything else, copy one, edit it and pass the copy to `-P`. The [protocol guide](https://github.com/andre-cloud/ensemble_analyzer/blob/main/docs/source/user_guide/protocol.md) lists every key, e.g. `"solvent": {"solvent": "toluene", "smd": true}`, `charge` and `mult`, which are set per step. Atom indices start at 0.

For `ts_wb97m`, copy it and fill in `loc_freq` with the reacting atoms, e.g. `[[0, 1, 2, 3], [4, 5, 6, 7, 8, 9]]` (0-based, one group per fragment). EnAn then checks that each conformer's imaginary mode involves those atoms.

## Good to know

- A job that fails or runs out of time resubmits itself (up to 3 times) and continues. Stop it with `scancel -n <job name>`.
- The job runs in `/scratch`. Results are copied back at the end and 15 min before the time limit.

## Example

```bash
enan_rungen -i goat.finalensemble.xyz -P minima_wb97x3c -s
```

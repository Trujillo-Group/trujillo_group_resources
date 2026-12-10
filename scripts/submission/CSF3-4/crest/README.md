# CREST submission script for CSF3

`sub_crest` writes a SLURM job script (`run.sh`) for a CREST GFN2 conformer search and, with `-s`, submits it. CSF3 has no CREST module, so the job runs CREST from a conda environment, by default `~/.conda/envs/crest_env`.

## One-time setup: create `crest_env`

On a CSF3 login node:

```bash
module load apps/binapps/conda/miniforge3/26.9.4-0
conda create -y -n crest_env -c conda-forge --override-channels crest xtb "libopenblas=*=*openmp*"
```

This takes about a minute and installs CREST 3.0.2 and xtb 6.8.0 (December 2026). The env lands in `~/.conda/envs/crest_env`, which is where `sub_crest` looks for it.

- `libopenblas=*=*openmp*` matters: the default pthreads build of OpenBLAS prints thousands of `Detect OpenMP Loop and this application may hang` warnings under CREST and can hang the job.
- The conda module is only needed to create or update the env. The job script puts `crest_env/bin` on `PATH` directly, so it loads no conda module.
- If that miniforge version is withdrawn, pick another one from `module avail 2>&1 | grep miniforge`.

Check the install:

```bash
~/.conda/envs/crest_env/bin/crest --version
~/.conda/envs/crest_env/bin/xtb --version
```

To use a differently named env, or one at another path, pass it with `-E` (e.g. `-E crest_new` or `-E ~/envs/crest`). `sub_crest` stops with an error if the env has no `crest` executable.

## Install the script

Copy `sub_crest` to `~/bin` on CSF3 and run `chmod u+x ~/bin/sub_crest`.

## Usage

```bash
sub_crest -i input.xyz [-c cores] [-p partition] [-t time] [-ch charge] [-u unpaired electrons] \
          [-solv solvent] [-e energy window] [-E conda env] [-s]
```

| Flag | Meaning | Default |
|------|---------|---------|
| `-i` | input geometry (`.xyz`) | required |
| `-c` | cores | 4 |
| `-p` | `serial`, `multicore_small` (≤ 40 cores) or `multicore` (≤ 168 cores) | `serial` for 1 core, else `multicore` |
| `-t` | wall time, SLURM format (`2-0`, `12:00:00`) | `2-0` |
| `-ch` | charge | 0 |
| `-u` | number of unpaired electrons | 0 |
| `-solv` | ALPB solvent, or `none` for gas phase | `acetonitrile` |
| `-e` | energy window / kcal mol⁻¹ | 3 |
| `-E` | conda env (name in `~/.conda/envs` or path) | `crest_env` |
| `-s` | submit; without it only `run.sh` is written | off |

Example: `sub_crest -i ethanol.xyz -c 8 -solv water -s`

The job runs in `/scratch/$USER`, writes the CREST log to `crest.out` in the submit directory, and copies all CREST files (`crest_best.xyz`, `crest_conformers.xyz`, …) back when it finishes.

See the [CREST tutorial](../../../../tutorials/CREST/README.md) for choosing the energy window and pruning conformers.

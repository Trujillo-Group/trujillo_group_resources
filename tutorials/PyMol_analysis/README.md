# Analysis tutorials: ORCA → Multiwfn → PyMOL

Short, worked examples of the electronic-structure analyses the group uses. Every tutorial has the same three parts:

0. **Theory**: what the analysis shows, in a few lines.
1. **Calculations on CSF3**: one ORCA job, then [`m_rungen`](../../scripts/submission/CSF3/multiwfn/m_rungen) (Multiwfn) to make the cube/text files.
2. **Figure in PyMOL**: the plugin from [`scripts/analysis/PyMol`](../../scripts/analysis/PyMol/README.md) that draws it.

| Tutorial | Example | What you see |
| --- | --- | --- |
| [ESP](ESP/README.md) | CF<sub>3</sub>I | σ-hole on iodine |
| [MOs](MOs/README.md) | formaldehyde | HOMO (n<sub>O</sub>) and LUMO (π*<sub>C=O</sub>) |
| [NCI](NCI/README.md) | water trimer | three O–H···O hydrogen bonds |
| [NBO](NBO/README.md) | water dimer | n<sub>O</sub> → σ*<sub>O–H</sub> donation |
| [QTAIM](QTAIM/README.md) | salicylaldehyde | intramolecular H-bond BCP and ring CPs |
| [IGMH](IGMH/README.md) | pyridine···ICF<sub>3</sub> | halogen bond between two fragments |
| [IBO](IBO/README.md) | Cl<sup>−</sup> + CH<sub>3</sub>Br S<sub>N</sub>2 | curly arrows from orbitals along the IRC |
| [Spin density](Spin/README.md) | ·SiMe<sub>3</sub> | where the unpaired electron sits |
| [Electric field](Electric_Field/README.md) | *p*-nitroaniline | field around a push–pull molecule |

## One-time setup

**CSF3**: put `orca_rungen` ([scripts/submission/CSF3/orca](../../scripts/submission/CSF3/orca)) and `m_rungen` ([scripts/submission/CSF3/multiwfn](../../scripts/submission/CSF3/multiwfn)) in `~/bin` and make them executable (`chmod u+x ~/bin/orca_rungen ~/bin/m_rungen`). `m_rungen` creates `~/multiwfn/settings.ini` (no GUI) the first time it runs. If `m_rungen` is then "command not found", `~/bin` is not on your `PATH`: add `export PATH=$HOME/bin:$PATH` to `~/.bashrc` and log in again.

**Local machine**: install PyMOL and copy the [`PyMol`](../../scripts/analysis/PyMol) folder somewhere, e.g. `~/bin/PyMol`. Adding these two lines to `~/.pymolrc` styles every session:

```
run ~/bin/PyMol/Style.py
setPretty
```

## The common workflow

All examples use **r<sup>2</sup>SCAN-3c**: cheap, good geometries and densities for molecules this size. For real projects use the level of theory of your project (the analysis single point should match the method you report).

```bash
# CSF3: optimise (each structure in its own folder)
orca_rungen -i CF3I.inp -c 1 -p serial -s
# when it has finished: make the analysis files from the .gbw
m_rungen -i CF3I.gbw --esp -p serial -c 1 -s
```

Small jobs like these start far sooner on `-p serial -c 1` than on the multicore queue.

Then copy the results to your machine (`scp` or `rsync`) and, in PyMOL:

```
load CF3I.xyz, mol
bns mol, grey85
run ~/bin/PyMol/esp_plugin.py
ESP
```

Every plugin command prints its options with `help <command>` (e.g. `help ESP`). To save a figure: `ray 1600, 1200` then `png figure.png, dpi=300` gives a transparent background (for slides and figure panels); `wray figure.png, 1600, 1200` saves it on white. Each tutorial folder has the `.pml` used for its figure, so you can open it in PyMOL and change the view.

`m_rungen -h` lists all options:

| Flag | Makes | PyMOL command |
| --- | --- | --- |
| `--esp` | `density.cub`, `totesp.cub`, `surfanalysis.txt` | `ESP`, `EFIELD`, `EFIELD_lines` |
| `--mo 7,8` | `<job>_mo_7.cub`, `<job>_mo_8.cub` | `MOs` (Style.py) |
| `--nci` | `func1.cub`, `func2.cub` | `NCI` |
| `--qtaim` | `CPprop.txt` | `QTAIM` |
| `--igmh 1-11/12-16` | `sl2r.cub`, `dg_inter.cub`, `atmdg.txt` | `IGMH` |
| `--ibo 14,15` | `<job>_ibo_14.cub`, ... (from the `.loc` file) | `IBO` |
| `--spin` | `spindensity.cub` | `SPIN` |

NBO is not a Multiwfn analysis: ORCA runs it with the `NBO` keyword (`orca_rungen -nbo`) and `NBO_E2` reads the ORCA output.

Orbital numbers: ORCA numbers MOs from 0. Give `m_rungen` the numbers exactly as printed in the ORCA output; it converts them for Multiwfn.

Older, longer guides for the same analyses with other programs (Gaussian, AIMAll, VMD, Jmol) are in [MEP](../MEP), [NBO](../NBO), [AIMAll](../AIMAll), [NCI_Plot](../NCI_Plot) and [NCI_VISUALISATION](../NCI_VISUALISATION).

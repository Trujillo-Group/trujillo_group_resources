# Holy grail of Analyses Visualisation
Majority of work done by Jonathan Di Pietro - Extended `Style.py` (originally by Rob Paton), developed `esp_plugin.py`, `nci_plugin.py` \
Work done by James O'Brien - Expanded existing plugin scripts to include `nbo_plugin.py`, `qtaim_plugin.py`, `igmh_plugin.py`, `ibo_plugin.py`, `spin_plugin.py`, `electric_field_plugin.py` (the electric-field figures follow Jonathan Da Luz's VMD workflow)

These scripts allow for the easy visualisation of various analyses techniques through the PyMol software.
The cube files and text files they read are made on CSF3 with [`m_rungen`](../../submission/CSF3/multiwfn/m_rungen) (Multiwfn) from an ORCA `.gbw` file.

Step-by-step examples for every analysis are in [`tutorials/PyMol_analysis`](../../../tutorials/PyMol_analysis/README.md).

## Setup

Copy this folder anywhere (we use `~/bin/PyMol`). No paths inside the scripts need editing: `Style.py` finds `colours.py` and the plugins in its own folder. Only two things point at the folder:
- `~/.pymolrc`: add `run /path/to/PyMol/Style.py` and `setPretty`, so every session starts styled.
- the tutorial `.pml` files, which `run ~/bin/PyMol/<plugin>.py`. If you put the folder elsewhere, change that path, or symlink it: `ln -s /path/to/PyMol ~/bin/PyMol`.

Load `Style.py` with `run`, not `import`. It finds its folder through PyMOL's `run`.

## Use

Recommended use of these requires the following in PyMol:

    ( Load styling )
    1. run /path/to/Style.py
    ( Load the structure and apply styling )
    2. load job.xyz, mol
    3. bns mol, grey85
    ( Load relevant plugin, e.g. ESP )
    4. run /path/to/esp_plugin.py
    ( Run ESP plugin )
    5. ESP density.cub, totesp.cub, surfanalysis.txt
    ( Set up PyMol for figure )
    6. setPretty
    7. ray 1500
    8. png esp.png

Every command prints its usage with `help <command>`, e.g. `help ESP`.

## Scripts
- [`Style.py`](Style.py): Loads a clean PyMol styling developed by Jonathan Di Pietro (`bns`, `bnsg` (gray75 carbons), `setPretty`, `wray` (save a PNG on an opaque white background), `MOs`, `MOs2`, `Add_VDW`)
- [`*_plugin.py`](.): Loads the results of the relevant analyses in to PyMol for visualisation

| Plugin | Command(s) | Reads (`m_rungen` flag) |
| --- | --- | --- |
| [`esp_plugin.py`](esp_plugin.py) | `ESP` | `density.cub`, `totesp.cub`, `surfanalysis.txt` (`--esp`) |
| [`nci_plugin.py`](nci_plugin.py) | `NCI` | `func1.cub`, `func2.cub` (`--nci`) |
| [`qtaim_plugin.py`](qtaim_plugin.py) | `QTAIM` | `CPprop.txt` (`--qtaim`) |
| [`igmh_plugin.py`](igmh_plugin.py) | `IGMH` | `sl2r.cub`, `dg_inter.cub` (`--igmh FRAGS`) |
| [`ibo_plugin.py`](ibo_plugin.py) | `IBO` | `<job>_ibo_<MO>.cub` (`--ibo MOs`) |
| [`spin_plugin.py`](spin_plugin.py) | `SPIN` | `spindensity.cub` (`--spin`) |
| [`nbo_plugin.py`](nbo_plugin.py) | `NBO_E2` | ORCA/Gaussian output with the NBO E(2) table (ORCA `! NBO`, `orca_rungen -nbo`) |
| [`electric_field_plugin.py`](electric_field_plugin.py) | `EFIELD`, `EFIELD_lines` | `totesp.cub` (`--esp`); uses `Ex.cub`, `Ey.cub`, `Ez.cub` instead when they sit next to it |
| `Style.py` | `MOs`, `MOs2` | `<job>_mo_<MO>.cub` (`--mo MOs`) |
